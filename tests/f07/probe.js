"use strict";
// Virtual producer and consumer on one thread. Counts include sample bytes only.
function probe(rate, generation, node, start = 0) {
  let epoch = 1, sequence = 0, latest, pending, plot;
  let dropped = 0, cancelled = 0;

  function clear() {
    if (pending) cancelled++;
    latest = pending = plot = undefined;
  }
  function produce(now) {
    if (latest) dropped++;
    const frame = Math.floor((now - start) * rate / 1000);
    const samples = new Float32Array(256);
    let peak = 0;
    for (let i = 0; i < samples.length; ++i) {
      const phase = 2 * Math.PI * 880 * (frame + i) / rate;
      samples[i] = 0.5 * Math.sin(phase) + 0.15 * Math.sin(3 * phase + 0.5);
      peak = Math.max(peak, Math.abs(samples[i]));
    }
    latest = { epoch, generation, node, port: "Out", rate, sequence: ++sequence,
      frame, time: now, samples, peak };
  }
  function pull() {
    if (pending || !latest) return;
    pending = latest;
    latest = undefined;
    return pending;
  }
  function deliver(reply, now) {
    // The request object is a local token. A cancelled reply cannot clear a newer pull.
    if (!reply || reply !== pending) return false;
    pending = undefined;
    if (now - reply.time > 100) {
      dropped++;
      return false;
    }
    plot = reply;
    return true;
  }
  function render(now) {
    if (pending) deliver(pending, now);
    deliver(pull(), now);
    return plot;
  }
  return {
    produce, pull, deliver, render,
    restart(hz, now) {
      clear();
      epoch++;
      start = now;
      rate = hz;
      sequence = 0;
    },
    bind(revision, id) {
      clear();
      generation = revision;
      node = id;
    },
    get plot() { return plot; },
    get stats() {
      const count = Number(!!pending) + Number(!!latest);
      const bytes = (pending?.samples.byteLength ?? 0) + (latest?.samples.byteLength ?? 0);
      return { count, bytes, dropped, cancelled, epoch, rate };
    },
  };
}
if (typeof module !== "undefined") module.exports = probe;
