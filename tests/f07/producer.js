"use strict";
// Dedicated worker for renderer.cjs only. Acknowledgement of a transferred
// buffer arrives with the next pull. A cancelled pull still occupies the wire.
importScripts("model.js", "probe.js");
const now = () => performance.timeOrigin + performance.now();
const key = {};
const model = Patch.host(key, now);
const p = probe(48000, model.revision, model.root.id, now());
const metrics = { peakCount: 0, peakBytes: 0, ticks: 0 };
let flight, token, timer, last = 0;

function measure() {
  // After transfer the probe's pending array is detached. Count its wire
  // storage exactly once, even if bind/restart has cleared the local token.
  const { count, bytes, dropped, cancelled } = p.stats;
  const queued = count - Number(!!token) + Number(!!flight);
  metrics.peakCount = Math.max(metrics.peakCount, queued);
  metrics.peakBytes = Math.max(metrics.peakBytes, bytes + (flight?.bytes ?? 0));
  Object.assign(metrics, { dropped, cancelled });
}

onmessage = ({ data: { pull, ack } }) => {
  // Final acknowledgement has no new pull. Include the last transfer's peak.
  if (pull === undefined && ack === 4 && flight?.id === ack) {
    p.deliver(token, now());
    token = flight = undefined;
    measure();
    postMessage({ summary: metrics });
    return;
  }
  if (pull !== last + 1 || ack !== flight?.id) throw Error("Pull without credit");
  if (token) p.deliver(token, now());
  token = flight = undefined;
  last = pull;
  if (pull === 1) {
    postMessage("started");
    timer = setInterval(() => {
      p.produce(now());
      metrics.ticks++;
      measure();
    }, 50);
    const due = now() + 200;
    setTimeout(() => {
      const start = now();
      model.send(key, 1, "edit", "4 drive(12)");
      p.bind(model.revision, model.root.id);
      token = undefined;
      metrics.editMs = now() - start;
      metrics.lateMs = now() - due;
      metrics.editedAt = now();
      measure();
    }, 200);
  }
  // Sample on demand as well as periodically so recovery starts fresh.
  p.produce(now());
  token = p.pull();
  if (!token) throw Error("No snapshot for pull " + pull);
  const buffer = token.samples.buffer;
  flight = { id: pull, bytes: buffer.byteLength };
  postMessage({ pull, frame: token }, [buffer]);
  if (buffer.byteLength) throw Error("Expected transfer");
  measure();
  if (pull === 3) {
    clearInterval(timer);
    p.restart(44100, now());
    token = undefined;
    measure();
  }
};
postMessage("ready");
