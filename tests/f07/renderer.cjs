"use strict";
const { chromium } = require("playwright");
const assert = require("node:assert/strict");

async function exercise(stall) {
  const now = () => performance.timeOrigin + performance.now();
  const worker = new Worker("producer.js");
  const view = document.querySelector("output");
  let pending, serial = 0;
  const next = () => new Promise((resolve, reject) => {
    const timeout = setTimeout(() => reject(Error("Worker timeout")), 5000);
    worker.onerror = e => reject(Error(e.message));
    worker.onmessage = ({ data }) => {
      clearTimeout(timeout);
      resolve(data);
    };
  });
  function request() {
    if (pending) throw Error("Duplicate pull");
    const reply = next();
    pending = ++serial;
    worker.postMessage({ pull: pending, ack: pending > 1 ? pending - 1 : undefined });
    return reply;
  }
  const target = { generation: 1, node: 1, port: "Out", rate: 48000, epoch: 1 };
  function valid({ pull, frame }, time) {
    return pending === pull && Object.keys(target).every(k => frame[k] === target[k]) &&
      frame.samples instanceof Float32Array && frame.samples.length === 256 &&
      frame.samples.buffer.byteLength === 1024 && time - frame.time <= 100;
  }
  function consume(reply) {
    const time = now();
    if (valid(reply, time)) {
      const f = reply.frame;
      view.textContent = [f.generation, f.epoch, f.rate, f.samples[0]].join("/");
    }
    pending = undefined;
    return { display: view.textContent, age: time - reply.frame.time };
  }
  try {
    if (await next() !== "ready") throw Error("Worker startup");
    // Deliberate main-thread CPU stall. A synchronous XHR also suspended the worker.
    if (await request() !== "started") throw Error("Start handshake");
    const first = next();
    const start = now();
    while (now() - start < stall) { /* Hold the event loop. */ }
    const resumed = now();
    target.generation = 2;
    const a = await first;
    // Isolate generation by testing against acquisition time as well.
    if (valid(a, a.frame.time)) throw Error("Generation alias");
    const stale = consume(a);
    const b = await request();
    for (const [key, value] of Object.entries({ node: 2, port: "In", epoch: 2,
      rate: 44100, generation: 1, samples: new Float32Array(257) })) {
      if (valid({ ...b, frame: { ...b.frame, [key]: value } }, b.frame.time))
        throw Error("Accepted wrong " + key);
    }
    if (!valid(b, b.frame.time + 100) || valid(b, b.frame.time + 101) || valid(a, a.frame.time))
      throw Error("Age or stale request " + JSON.stringify([b.metrics, b.frame.generation, b.frame.node, b.pull, pending]));
    const current = consume(b);
    const recoveryMs = now() - resumed;
    const beforeRestart = request();
    Object.assign(target, { epoch: 2, rate: 44100 });
    view.textContent = "";
    const oldStream = consume(await beforeRestart);
    const fresh = await request();
    const reopened = consume(fresh);
    return { stall, blockedMs: resumed - start, recoveryMs, stale, current, oldStream, reopened,
      editedDuringStall: start <= b.metrics.editedAt && b.metrics.editedAt < resumed,
      ...b.metrics, cancelled: fresh.metrics.cancelled };
  } finally {
    worker.terminate();
  }
}

(async () => {
  const browser = await chromium.launch({ executablePath: "/usr/bin/chromium" });
  try {
    const cdp = await browser.newBrowserCDPSession();
    const cpu = async () => (await cdp.send("SystemInfo.getProcessInfo")).processInfo
      .filter(p => p.type === "renderer").reduce((sum, p) => sum + p.cpuTime * 1000, 0);
    for (const stall of [1000, 2000]) {
      const page = await browser.newPage();
      await page.route("**/*", async route => {
        const { origin, pathname } = new URL(route.request().url());
        if (origin !== "http://localhost") return route.abort();
        if (pathname === "/") return route.fulfill({ contentType: "text/html", body: "<output></output>" });
        if (["/producer.js", "/model.js", "/probe.js"].includes(pathname))
          return route.fulfill({ path: __dirname + pathname });
        return route.abort();
      });
      await page.goto("http://localhost/");
      const baseline = await cpu();
      const r = await page.evaluate(exercise, stall);
      console.log({ ...r, rendererCpuMs: await cpu() - baseline });
      assert.ok(r.blockedMs >= stall - 5 && r.editedDuringStall && r.stale.age >= stall / 2);
      assert.ok(r.ticks >= 3 && r.dropped > 0);
      assert.equal(r.peakCount, 2);
      assert.equal(r.peakBytes, 2048);
      assert.equal(r.cancelled, 2);
      assert.equal(r.stale.display, "");
      assert.equal(r.oldStream.display, "");
      assert.match(r.current.display, /^2\/1\/48000\//);
      assert.match(r.reopened.display, /^2\/2\/44100\//);
      assert.ok(r.current.age <= 100 && r.reopened.age <= 100 && r.recoveryMs <= 100);
      await page.close();
    }
  } finally { await browser.close(); }
})();
