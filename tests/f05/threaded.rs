//! Offline two-thread experiment. The test thread prepares and reclaims.
//! Standard channels and this harness are not a real-time transport.
#![forbid(unsafe_code)]

use std::sync::atomic::{AtomicBool, AtomicUsize, Ordering};
use std::sync::mpsc::{Receiver, SyncSender, TrySendError, sync_channel};
use std::sync::{Arc, Mutex};
use std::thread::{self, JoinHandle, ThreadId};
use std::time::Duration;

const COUNT: usize = 3;
const BYTES: usize = 100;
const TIMEOUT: Duration = Duration::from_secs(10);

type Log = Arc<Mutex<Vec<(usize, &'static str, ThreadId)>>>;

struct Token(usize, &'static str, Log);

impl Drop for Token {
    fn drop(&mut self) {
        self.2
            .lock()
            .unwrap()
            .push((self.0, self.1, thread::current().id()));
    }
}

struct Owner {
    id: usize,
    bytes: usize,
    ticks: usize,
    _resources: [Token; 5],
}

#[derive(Debug, PartialEq)]
enum Reply {
    Installed(usize),
    Stale(usize),
}

type Return = (Reply, Option<Owner>);

#[derive(Default)]
struct Control {
    desired: AtomicUsize, // single stream, zero cancels
    occupied: AtomicBool,
    closed: AtomicBool,
}

struct Boundary {
    control: Arc<Control>,
    offers: Receiver<Owner>,
    replies: SyncSender<Return>,
    active: Option<Owner>,
}

impl Boundary {
    fn tick(&mut self) -> Option<(usize, usize)> {
        // One producer of replies. Only it can change false to true.
        // The worker restores capacity only after consuming the entire return.
        if !self.control.occupied.load(Ordering::Acquire)
            && let Ok(new) = self.offers.try_recv()
        {
            self.control.occupied.store(true, Ordering::Relaxed);
            let id = new.id;
            // This read decides the race. Later cancellation cannot undo an install.
            let result = if self.control.desired.load(Ordering::Acquire) == id {
                (Reply::Installed(id), self.active.replace(new))
            } else {
                (Reply::Stale(id), Some(new))
            };
            // Receiver stays alive through join. Full would violate the reservation.
            self.replies.try_send(result).expect("reserved return slot");
        }
        self.active.as_mut().map(|active| {
            active.ticks += 1;
            (active.id, active.ticks)
        })
    }
}

struct Worker {
    control: Arc<Control>,
    offers: SyncSender<Owner>,
    replies: Receiver<Return>,
    next: usize,
    usage: (usize, usize),
    admitted: Vec<usize>,
    log: Log,
}

fn pair() -> (Worker, Boundary) {
    let control = Arc::new(Control::default());
    let (publish, offers) = sync_channel(1);
    let (send, replies) = sync_channel(1);
    let worker = Worker {
        control: control.clone(),
        offers: publish,
        replies,
        next: 0,
        usage: (0, 0),
        admitted: Vec::new(),
        log: Log::default(),
    };
    (
        worker,
        Boundary {
            control,
            offers,
            replies: send,
            active: None,
        },
    )
}

impl Drop for Worker {
    fn drop(&mut self) {
        // Also stop the free-running loop if a test assertion unwinds.
        self.control.closed.store(true, Ordering::Release);
    }
}

impl Worker {
    fn prepare(&mut self, bytes: usize) -> Result<Owner, &'static str> {
        self.next = self.next.checked_add(1).unwrap();
        let id = self.next;
        self.control.desired.store(id, Ordering::Release);
        let (count, used) = self.usage;
        if count == COUNT {
            return Err("count");
        }
        if bytes == 0 || bytes > BYTES - used {
            return Err("bytes");
        }
        self.usage = (count + 1, used + bytes);
        self.admitted.push(id);
        let resources = ["state", "workspace", "finalizer", "binding", "code"];
        Ok(Owner {
            id,
            bytes,
            ticks: 0,
            _resources: resources.map(|name| Token(id, name, self.log.clone())),
        })
    }

    fn offer(&mut self, bytes: usize) -> usize {
        let owner = self.prepare(bytes).unwrap();
        let id = owner.id;
        self.offers.try_send(owner).unwrap();
        id
    }

    fn cancel(&self) {
        self.control.desired.store(0, Ordering::Release);
    }

    fn release(&mut self, owner: Owner) {
        let bytes = owner.bytes;
        drop(owner);
        self.usage.0 -= 1;
        self.usage.1 -= bytes;
    }

    fn collect(&mut self) -> (Reply, Option<(usize, usize)>) {
        let (reply, retired) = self.replies.recv_timeout(TIMEOUT).unwrap();
        let last = retired.map(|owner| {
            let record = (owner.id, owner.ticks);
            self.release(owner);
            record
        });
        self.control.occupied.store(false, Ordering::Release);
        (reply, last)
    }

    fn shutdown(mut self, handle: JoinHandle<Boundary>) {
        self.control.closed.store(true, Ordering::Release);
        let callback = handle.thread().id();
        let boundary = handle.join().unwrap();
        assert_ne!(callback, thread::current().id());
        // No callback can re-enter. Take back even the offer receiver itself.
        if let Some(owner) = boundary.active {
            self.release(owner);
        }
        if let Ok(owner) = boundary.offers.try_recv() {
            self.release(owner);
        }
        if let Ok((_, Some(owner))) = self.replies.try_recv() {
            self.release(owner);
        }
        assert_eq!(self.usage, (0, 0));

        let log = self.log.lock().unwrap();
        assert_eq!(log.len(), 5 * self.admitted.len());
        let mut destroyed = Vec::new();
        for group in log.chunks_exact(5) {
            let id = group[0].0;
            let names = ["state", "workspace", "finalizer", "binding", "code"];
            assert_eq!(group, names.map(|name| (id, name, thread::current().id())));
            destroyed.push(id);
        }
        destroyed.sort_unstable();
        assert_eq!(destroyed, self.admitted);
    }
}

// Test-only rendezvous outside tick. Disconnecting requests ends the loop
// without requiring another boundary, even with a full return channel.
fn stepped(mut boundary: Boundary) -> (JoinHandle<Boundary>, impl Fn() -> (usize, usize)) {
    let (step, requests) = sync_channel(0);
    let (report, results) = sync_channel(0);
    let handle = thread::spawn(move || {
        while requests.recv().is_ok() {
            report.send(boundary.tick().unwrap()).unwrap();
        }
        boundary
    });
    (handle, move || {
        step.send(()).unwrap();
        results.recv_timeout(TIMEOUT).unwrap()
    })
}

#[test]
fn superseded_and_cancelled_offers_preserve_continuation() {
    let (mut worker, boundary) = pair();
    let (handle, tick) = stepped(boundary);
    let a = worker.offer(20);
    assert_eq!(tick(), (a, 1));
    assert_eq!(worker.collect(), (Reply::Installed(a), None));

    let b = worker.offer(20);
    let c = worker.prepare(20).unwrap();
    let id = c.id;
    let Err(TrySendError::Full(c)) = worker.offers.try_send(c) else {
        panic!("busy publication must return ownership");
    };
    assert_eq!(tick(), (a, 2));
    assert_eq!(worker.collect(), (Reply::Stale(b), Some((b, 0))));
    worker.offers.try_send(c).unwrap();
    worker.cancel();
    assert_eq!(tick(), (a, 3));
    assert_eq!(worker.collect(), (Reply::Stale(id), Some((id, 0))));
    let d = worker.offer(20);
    assert_eq!(tick(), (d, 1));
    assert_eq!(worker.collect(), (Reply::Installed(d), Some((a, 3))));
    drop(tick);
    worker.shutdown(handle);
}

#[test]
fn rejected_request_still_supersedes_a_pending_offer() {
    for reason in ["bytes", "count"] {
        let (mut worker, boundary) = pair();
        let (handle, tick) = stepped(boundary);
        let a = worker.offer(40);
        assert_eq!(tick(), (a, 1));
        assert_eq!(worker.collect(), (Reply::Installed(a), None));
        // Keep an unfinished job charged to isolate count from byte pressure.
        let held = (reason == "count").then(|| worker.prepare(10).unwrap());
        let b = worker.offer(40);
        let cost = if held.is_some() { 1 } else { 21 };
        assert_eq!(worker.prepare(cost).err(), Some(reason));
        assert_eq!(tick(), (a, 2));
        assert_eq!(worker.collect(), (Reply::Stale(b), Some((b, 0))));
        if let Some(owner) = held {
            worker.release(owner);
        }
        drop(tick);
        worker.shutdown(handle);
    }
}

#[test]
fn full_return_defers_install_and_shutdown_reclaims_all_slots() {
    let (mut worker, boundary) = pair();
    let (handle, tick) = stepped(boundary);
    let a = worker.offer(40);
    assert_eq!(tick(), (a, 1));
    let b = worker.offer(40);
    for n in 2..=33 {
        assert_eq!(tick(), (a, n));
    }
    assert_eq!(worker.collect(), (Reply::Installed(a), None));
    assert_eq!(tick(), (b, 1));
    assert_eq!(worker.prepare(usize::MAX).err(), Some("bytes"));
    assert_eq!(worker.prepare(21).err(), Some("bytes"));
    worker.offer(20);
    assert_eq!(worker.usage, (COUNT, BYTES));
    assert_eq!(worker.prepare(1).err(), Some("count"));
    assert_eq!(tick(), (b, 2));
    drop(tick);
    assert!(worker.log.lock().unwrap().is_empty());
    worker.shutdown(handle);
}

#[test]
fn shutdown_joins_an_entered_call_before_reclaiming() {
    let (mut worker, mut boundary) = pair();
    let a = worker.offer(20);
    let (entered, wait) = sync_channel(0);
    let handle = thread::spawn(move || {
        assert_eq!(boundary.tick(), Some((a, 1)));
        entered.send(()).unwrap();
        // Test-only pause inside the last simulated call, after taking
        // ownership. A stop request must still allow its final access.
        while !boundary.control.closed.load(Ordering::Acquire) {
            thread::yield_now();
        }
        let owner = boundary.active.as_mut().unwrap();
        owner.ticks += 1;
        assert_eq!((owner.id, owner.ticks), (a, 2));
        boundary
    });
    wait.recv_timeout(TIMEOUT).unwrap();
    worker.offer(20);
    assert!(worker.log.lock().unwrap().is_empty());
    worker.shutdown(handle);
}

fn check_retirement(retired: Option<(usize, usize)>, expected: Option<usize>) {
    assert_eq!(retired.map(|(id, _)| id), expected);
    if let Some((_, ticks)) = retired {
        assert!(ticks > 0);
    }
}

#[test]
fn stress_cancellation_and_shutdown() {
    for _ in 0..16 {
        let (mut worker, mut boundary) = pair();
        let handle = thread::spawn(move || {
            while !boundary.control.closed.load(Ordering::Acquire) {
                boundary.tick();
                thread::yield_now();
            }
            boundary
        });
        let mut active = None;
        for _ in 0..256 {
            let id = worker.offer(20);
            worker.cancel();
            let (reply, retired) = worker.collect();
            match reply {
                Reply::Installed(installed) => {
                    assert_eq!(installed, id);
                    check_retirement(retired, active);
                    active = Some(id);
                }
                Reply::Stale(stale) => {
                    assert_eq!(stale, id);
                    assert_eq!(retired, Some((id, 0)));
                }
            }
            let next = worker.offer(20);
            let (reply, retired) = worker.collect();
            assert_eq!(reply, Reply::Installed(next));
            check_retirement(retired, active);
            active = Some(next);
        }
        worker.offer(20);
        worker.shutdown(handle);
    }
}
