// ANCHOR: shared
use std::cell::{Cell, RefCell};
use std::rc::Rc;
use std::sync::Arc;

struct Control {
    gain: Cell<f32>,
    history: RefCell<Vec<f32>>,
}

impl Control {
    fn set(&self, value: f32) -> bool {
        if let Ok(mut log) = self.history.try_borrow_mut() {
            log.push(value);
            self.gain.set(value);
            true
        } else {
            false
        }
    }
}

fn main() {
    let knob = Rc::new(Control {
        gain: Cell::new(0.5),
        history: RefCell::new(Vec::new()),
    });
    let meter = Rc::clone(&knob);
    let source = Arc::new([0.5, -0.25]);
    let playback = Arc::clone(&source);
    {
        let view = meter.history.borrow();
        let changed = knob.set(0.25);
        println!("held {changed} {} {view:?}", meter.gain.get());
    }
    let changed = knob.set(0.75);
    let gain = meter.gain.get();
    println!("retry {changed} {gain} {:?}", meter.history.borrow());
    println!("wet {} {}", source[0] * gain, playback[1] * gain);
}
// ANCHOR_END: shared
