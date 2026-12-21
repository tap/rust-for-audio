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
  function expectIdentity({ pull, frame }, id, generation, epoch, rate) {
    if (pull !== id || frame.generation !== generation || frame.epoch !== epoch ||
        frame.rate !== rate || frame.node !== 1 || frame.port !== "Out")
      throw Error("Unexpected identity on pull " + id);
  }
  function valid({ pull, frame }, time) {
    const age = time - frame.time;
    return pending === pull && Object.keys(target).every(k => frame[k] === target[k]) &&
      frame.samples instanceof Float32Array && frame.samples.length === 256 &&
      frame.samples.buffer.byteLength === 1024 && Number.isFinite(age) && age >= 0 && age <= 100;
  }
  function consume(reply) {
    const time = now();
    const age = time - reply.frame.time;
    if (!Number.isFinite(age) || age < 0) throw Error("Invalid age on pull " + reply.pull);
    if (valid(reply, time)) {
      const f = reply.frame;
      view.textContent = [f.generation, f.epoch, f.rate, f.samples[0]].join("/");
    }
    pending = undefined;
    return { display: view.textContent, age };
  }
  try {
    if (await next() !== "ready") throw Error("Worker startup");
    // Confirm the worker received the first pull before blocking the event loop.
    if (await request() !== "started") throw Error("Start handshake");
    const first = next();
    const start = now();
    while (now() - start < stall) { /* Hold the event loop. */ }
    const resumed = now();
    target.generation = 2;
    const a = await first;
    expectIdentity(a, 1, 1, 1, 48000);
    // Isolate generation by testing against acquisition time as well.
    if (valid(a, a.frame.time)) throw Error("Generation alias");
    const stale = consume(a);
    const b = await request();
    expectIdentity(b, 2, 2, 1, 48000);
    // Hold every other field fixed. The old reply also differs in generation.
    if (valid({ ...b, pull: a.pull }, b.frame.time)) throw Error("Accepted wrong pull");
    const oversized = new Float32Array(new ArrayBuffer(4096), 0, 256);
    if (valid({ ...b, frame: { ...b.frame, samples: oversized } }, b.frame.time))
      throw Error("Accepted oversized backing store");
    for (const [key, value] of Object.entries({ node: 2, port: "In", epoch: 2,
      rate: 44100, generation: 1, samples: new Float32Array(257) })) {
      if (valid({ ...b, frame: { ...b.frame, [key]: value } }, b.frame.time))
        throw Error("Accepted wrong " + key);
    }
    for (const age of [-Infinity, -1, 0, 100, 101, Infinity, NaN]) {
      if (valid(b, b.frame.time + age) !== (age === 0 || age === 100))
        throw Error("Wrong decision at age " + age);
    }
    const current = consume(b);
    const recoveryMs = now() - resumed;
    const beforeRestart = request();
    Object.assign(target, { epoch: 2, rate: 44100 });
    view.textContent = "";
    const old = await beforeRestart;
    expectIdentity(old, 3, 2, 1, 48000);
    if (valid(old, old.frame.time)) throw Error("Stream alias");
    const oldStream = consume(old);
    const fresh = await request();
    expectIdentity(fresh, 4, 2, 2, 44100);
    const reopened = consume(fresh);
    const finished = next();
    worker.postMessage({ ack: fresh.pull });
    const { summary } = await finished;
    return { stall, blockedMs: resumed - start, recoveryMs, stale, current, oldStream, reopened,
      editedDuringStall: start <= summary.editedAt && summary.editedAt < resumed,
      ...summary };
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
