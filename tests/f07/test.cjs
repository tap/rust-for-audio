"use strict";
const test = require("node:test");
const assert = require("node:assert/strict");
const { host, print, nodes, demo } = require("./model.js");
const probe = require("./probe.js");

function fixture() {
  const key = {};
  let now = 0;
  const model = host(key, () => now);
  const send = (op, body) => model.send(key, model.revision, op, body);
  function rejected(call, reason) {
    const { root, revision, undoCount } = model;
    assert.throws(call, reason);
    assert.equal(model.root, root);
    assert.equal(model.revision, revision);
    assert.equal(model.undoCount, undoCount);
  }
  return { model, key, send, rejected, advance(ms) { now += ms; } };
}

test("same edit denied without grant, malformed and stale edits leave the accepted tree intact", () => {
  const { model, key, send, rejected } = fixture();
  const change = "4 gain(-3)";
  rejected(() => model.send({}, 1, "edit", change), /Denied/);
  rejected(() => model.send(null, 1, "edit", "bad"), /Denied/);
  rejected(() => send("edit", "4 gain(NaN)"), /integer/);
  rejected(() => send("edit", "4 width(100)"), /width #4 Out .*tone #5 In/);
  rejected(() => send("edit", "42 drive(3)"), /Missing node/);
  for (const op of ["open", "record", "move", "compile"]) {
    rejected(() => send(op, "editor"), /Unknown operation/);
  }
  send("edit", change);
  assert.equal(print(model.root), demo.replace("drive(6)", "gain(-3)"));
  rejected(() => model.send(key, 1, "edit", change), /Stale/);
});

test("both associations, identical siblings, swap, undo and session identity", () => {
  const { model, send, rejected } = fixture();
  for (const text of ["((gain(0)|gain(0))|gain(0))", "(gain(0)|(gain(0)|gain(0)))"]) {
    const previous = nodes(model.root).map(n => n.id);
    send("import", text);
    assert.equal(model.undoCount, 0);
    assert.equal(print(model.root), text);
    assert.ok(nodes(model.root).every(n => !previous.includes(n.id)));
    const original = structuredClone(model.root);
    const expected = structuredClone(original);
    const pair = expected.children.find(n => n.kind === "chain");
    const [first, second] = pair.children;
    pair.children = [second, first];
    const session = print(original, true);
    send("swap", String(pair.id));
    assert.deepEqual(model.root, expected);
    const swapped = print(model.root, true);
    assert.equal(print(model.root), text);
    assert.notEqual(swapped, session);
    send("undo");
    assert.deepEqual(model.root, original);
    assert.equal(print(model.root, true), session);
    send("reload", swapped);
    assert.deepEqual(model.root, expected);
    assert.equal(print(model.root, true), swapped);
  }
  rejected(() => send("reload", "schema1/registry1 #1:(#2:gain(0)|#2:gain(0))"), /duplicate/);
  rejected(() => send("reload", "schema0/registry1 #1:gain(0)"), /schema1/);
  rejected(() => send("reload", "schema0/registry1 " + "x".repeat(1024)), /bytes/);
  rejected(() => send("import", "gain(0)|gain(0)"), /Unexpected/);
});

test("decode, nesting, checked expansion and synthetic scratch boundaries", () => {
  const { send, rejected } = fixture();
  const ok = text => send("import", text);
  const bad = (text, why) => rejected(() => ok(text), why);
  const leaf = "gain(-60)";
  ok(leaf.padEnd(1024));
  bad(leaf.padEnd(1025), /bytes/);
  bad("gain(-61)", /requires/);
  bad("tone(20001)", /requires/);
  bad("tone(2000.1)", /Expected/);
  bad("gain(−6)", /ASCII/);
  const join = (a, b) => "(" + a + "|" + b + ")";
  const up = (n, child) => "oversample<" + n + "," + child + ">";
  const depth8 = Array(8).fill(leaf).reduce(join);
  ok(depth8);
  bad(join(depth8, leaf), /Depth/);
  let tree = leaf;
  for (let i = 0; i < 4; ++i) tree = join(tree, tree);
  ok(tree); // 31 nodes
  bad(up(2, tree), /31 nodes/);
  ok(up(2, up(4, leaf)));
  bad(up(3, up(3, leaf)), /Rate/);
  bad(up(2, up(Number.MAX_SAFE_INTEGER, leaf)), /overflow/);
  const full = up(8, join(join(leaf, leaf), join(leaf, leaf)));
  ok(full);
  bad(join(full, leaf), /Work/);
});

test("burst cap, history cap, exhaustion and rollback of fresh IDs", () => {
  const { model, send, rejected, advance } = fixture();
  for (let i = 0; i < 20; i++) send("swap", "2");
  assert.equal(model.undoCount, 8);
  rejected(() => send("swap", "2"), /Too many/);
  advance(1000);
  send("reload", "schema1/registry1 #999998:gain(0)");
  rejected(() => send("import", "gain(999)"), /requires/);
  send("import", "drive(24)");
  assert.equal(model.root.id, 999999);
  rejected(() => send("import", "drive(0)"), /Invalid/);
});

for (const stall of [1000, 2000]) {
  test("virtual display stall " + stall + " ms", () => {
    const cpu = process.cpuUsage();
    const { model, send } = fixture();
    const p = probe(48000, model.revision, model.root.id);
    p.produce(0);
    p.render(0);
    p.produce(50);
    const beforeEdit = p.pull();
    assert.equal(beforeEdit.samples.length, 256);
    assert.equal(p.stats.bytes, beforeEdit.samples.byteLength);
    for (let ms = 100; ms <= stall; ms += 50) {
      p.produce(ms);
      assert.equal(p.pull(), undefined);
      assert.equal(p.stats.count, 2);
      assert.equal(p.stats.bytes, 2048);
    }
    assert.equal(p.stats.dropped, stall / 50 - 2);
    const start = performance.now();
    send("edit", "4 drive(12)");
    // As in submit() and tick(), rebind and issue a pull while the display is stalled.
    p.bind(model.revision, model.root.id);
    p.produce(stall);
    const beforeRestart = p.pull();
    const delay = performance.now() - start;
    assert.equal(model.revision, 2);
    assert.equal(p.stats.cancelled, 1);
    assert.equal(p.stats.count, 1);
    assert.equal(p.stats.bytes, 1024);
    assert.equal(beforeRestart.generation, model.revision);
    assert.equal(beforeRestart.node, model.root.id);
    assert.equal(beforeRestart.epoch, 1);
    assert.equal(p.deliver(beforeEdit, stall), false);
    assert.equal(p.plot, undefined);
    p.restart(44100, stall);
    assert.equal(p.stats.cancelled, 2);
    assert.equal(p.stats.count, 0);
    assert.equal(p.plot, undefined);
    p.produce(stall + 50);
    const current = p.pull();
    assert.equal(current.samples.length, 256);
    assert.equal(p.deliver(beforeRestart, stall + 51), false);
    assert.equal(p.deliver(beforeEdit, stall + 52), false);
    assert.equal(p.plot, undefined);
    assert.ok(p.deliver(current, stall + 55));
    assert.equal(p.plot.generation, model.revision);
    assert.equal(p.plot.node, model.root.id);
    assert.equal(p.plot.port, "Out");
    assert.equal(p.plot.epoch, 2);
    assert.equal(p.plot.rate, 44100);
    assert.equal(p.plot.frame, 2205);
    assert.equal(stall + 55 - p.plot.time, 5);
    const used = process.cpuUsage(cpu);
    console.log({ stall, cpuUs: used.user + used.system, dispatchMs: delay,
      maxRssKiB: process.resourceUsage().maxRSS });
  });
}

test("age cap, recovery without restart and same-node replacement", () => {
  const p = probe(48000, 1, 4);
  p.produce(0);
  assert.ok(p.deliver(p.pull(), 100));
  p.produce(150);
  assert.equal(p.deliver(p.pull(), 251), false);
  p.produce(300);
  p.pull();
  p.produce(1300);
  assert.equal(p.render(1305).time, 1300);
  p.produce(1350);
  const old = p.pull();
  p.bind(2, 4);
  p.produce(1400);
  assert.equal(p.deliver(old, 1400), false);
  assert.equal(p.plot, undefined);
  assert.equal(p.render(1400).generation, 2);
});
