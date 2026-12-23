"use strict";

// ANCHOR: grammar
const Fold = (() => {
  const check = (ok, detail) => { if (!ok) throw new Error(detail); };
  const leaf = (label, min, max, initial, unit) =>
    Object.freeze({label, min, max, initial, unit});
  const registry = Object.freeze({
    gain: leaf("Gain", -8, 8, 4, "eighths"),
    delay: leaf("Delay", 1, 8, 2, "frames"),
    pole: leaf("Pole", 1, 8, 2, "eighths")
  });
  const start = "(gain(4)|delay(2))";
  const limit = 999999;
  function integer(x, low, high, name) {
    check(Number.isSafeInteger(x) && !Object.is(x, -0) && x >= low && x <= high,
      name + " requires an integer from " + low + " to " + high);
    return x;
  }
  function next(x, name) { check(x < limit, name + " exhausted"); return x + 1; }
  function ascii(text) {
    check(typeof text === "string" && text.length <= 1024 &&
      !/[^!-~]/.test(text), "use 1–1024 visible ASCII characters without spaces");
    check(text.length > 0, "empty input");
  }
  function read(text) {
    ascii(text);
    let offset = 0, count = 0;
    function token(value) {
      check(text.startsWith(value, offset), "expected " + value + " at offset " + offset);
      offset += value.length;
    }
    function stage(depth) {
      check(depth <= 8 && ++count <= 31, "tree limit at offset " + offset);
      if (text[offset] === "(" || text.startsWith("parallel<", offset)) {
        const serial = text[offset] === "(";
        token(serial ? "(" : "parallel<");
        const left = stage(depth + 1);
        token(serial ? "|" : ",");
        const right = stage(depth + 1);
        token(serial ? ")" : ">");
        return {kind: serial ? "chain" : "parallel", left, right};
      }
      const kind = Object.keys(registry).find(k => text.startsWith(k + "(", offset));
      check(kind, "expected a stage at offset " + offset);
      token(kind + "(");
      const start = offset;
      while (offset < text.length && text[offset] !== ")") offset++;
      const digits = text.slice(start, offset);
      check(/^(0|-?[1-9][0-9]?)$/.test(digits), "invalid integer at offset " + start);
      token(")");
      const {min, max} = registry[kind];
      return {kind, value: integer(Number(digits), min, max, kind)};
    }
    const tree = stage(1);
    check(offset === text.length, "trailing input at offset " + offset);
    return tree;
  }
  function print(t) {
    if (t.kind === "chain") return "(" + print(t.left) + "|" + print(t.right) + ")";
    if (t.kind === "parallel") return "parallel<" + print(t.left) + "," + print(t.right) + ">";
    return t.kind + "(" + t.value + ")";
  }
  function walk(t) {
    return t.left ? [t, ...walk(t.left), ...walk(t.right)] : [t];
  }
  // ANCHOR_END: grammar

  // ANCHOR: contracts
  function describe(t) {
    const location = n => n.kind + " #" + n.id;
    if (!t.left) {
      const meta = registry[t.kind];
      check(meta, "unknown leaf");
      integer(t.value, meta.min, meta.max, meta.label);
      const latency = t.kind === "delay" ? t.value : 0;
      return {channels: 1, latency, words: latency + Number(t.kind === "pole"), visits: 1};
    }
    const a = describe(t.left), b = describe(t.right);
    const pair = t.kind === "parallel";
    if (pair) {
      check(a.channels === 1 && b.channels === 1,
        location(t.left) + " Out / " + location(t.right) + " Out require mono lanes");
      check(a.latency === b.latency, location(t.left) + " Out / " + location(t.right) +
        " Out delay mismatch " + a.latency + " vs " + b.latency + " frames");
    } else {
      check(a.channels === b.channels, location(t.left) + " Out " + a.channels +
        " ch → " + location(t.right) + " In " + b.channels + " ch");
    }
    return {channels: pair ? 2 : a.channels, latency: pair ? a.latency : a.latency + b.latency,
      words: a.words + b.words, visits: a.visits + b.visits};
  }
  // ANCHOR_END: contracts

  // ANCHOR: session
  function encode({tree, hz, level}) {
    return ["F2","R1",hz,level,walk(tree).map(t => t.id).join("."),print(tree)].join(";");
  }
  function decode(text) {
    ascii(text);
    const fields = text.split(";");
    // F1 had implicit quarter-scale excitation.
    if (fields[0] === "F1" && fields.length === 5) {
      fields[0] = "F2";
      fields.splice(3, 0, "2");
    }
    const [schema, catalog, hz, level, ids, expression] = fields;
    check(fields.length === 6 && schema === "F2" && catalog === "R1", "unknown session");
    const tree = read(expression);
    const nodes = walk(tree), keys = ids.split(".");
    check(nodes.length === keys.length, "missing or excess ID");
    nodes.forEach((n,i) => { n.id = integer(Number(keys[i]), 1, limit, "ID"); });
    check(new Set(nodes.map(n => n.id)).size === keys.length, "duplicate ID");
    const data = {tree, hz: integer(Number(hz), 20, 8000, "frequency"),
      level: integer(Number(level), 0, 4, "level")};
    check(encode(data) === fields.join(";"), "noncanonical session");
    describe(tree);
    return data;
  }
  // ANCHOR_END: session

  // ANCHOR: transactions
  function model(expression = start) {
    let data, undo = [], redo = [], revision = 0, watermark = 0;
    function commit(op, value, id, expected = revision) {
      check(expected === revision, "stale draft");
      const rev = next(revision, "revision");
      let high = watermark;
      const mint = node => { node.id = high = next(high, "node ID"); };
      let d = data && structuredClone(data);
      let reset = false;
      if (op === "load") {
        d = decode(value);
        // This revision starts a new session. Keep no previous ID reservations.
        high = Math.max(...walk(d.tree).map(n => n.id));
        reset = true;
      } else if (op === "import") {
        d = {hz: data?.hz ?? 750, level: data?.level ?? 2, tree: read(value)};
        walk(d.tree).forEach(mint);
        reset = true;
      } else if (op === "undo" || op === "redo") {
        d = (op === "undo" ? undo : redo).at(-1);
        check(d, "nothing to " + op);
      } else if (op === "hz" || op === "level") {
        d[op] = op === "hz" ? integer(value, 20, 8000, "frequency") :
          integer(value, 0, 4, "level");
      } else {
        const selected = walk(d.tree).find(n => n.id === id);
        check(selected, "missing selection");
        if (op === "set") {
          check(!selected.left, "select a primitive");
          selected.value = integer(value, registry[selected.kind].min,
            registry[selected.kind].max, selected.kind);
        } else if (op === "swap") {
          check(selected.left, "select a group");
          [selected.left, selected.right] = [selected.right, selected.left];
        } else if (op === "append" || op === "pair") {
          const left = structuredClone(selected);
          let right;
          if (op === "pair") {
            right = structuredClone(left);
            walk(right).forEach(mint);
          } else {
            check(Object.hasOwn(registry, value), "unknown stage");
            right = {kind:value, value:registry[value].initial};
            mint(right);
          }
          for (const k of Object.keys(selected)) delete selected[k];
          Object.assign(selected, {kind:op === "pair" ? "parallel" : "chain", left, right});
          mint(selected);
        } else throw new Error("unknown edit");
      }
      // Reparse the candidate before touching the retained snapshots.
      const candidate = decode(encode(d));
      if (reset) { undo = []; redo = []; }
      else if (op === "undo") { redo.push(data); undo.pop(); }
      else {
        undo = [...undo.slice(-7),data];
        if (op === "redo") redo.pop();
        else redo = [];
      }
      data = candidate;
      revision = rev;
      watermark = high;
      return snapshot();
    }
    function snapshot() {
      return {revision, ...structuredClone(data), canUndo:!!undo.length, canRedo:!!redo.length};
    }
    commit("import", expression);
    return {snapshot, commit};
  }
  // ANCHOR_END: transactions

  // ANCHOR: runner
  const f = Math.fround;
  function plan(tree, probe = null) {
    const root = structuredClone(tree);
    const meta = Object.freeze(describe(root));
    const tap = probe && {id:probe.id, port:probe.port, push:probe.push.bind(probe)};
    function prepare(t) {
      let run;
      if (t.left) {
        const a = prepare(t.left), b = prepare(t.right);
        run = t.kind === "chain" ? x => b(a(x)) : x => [a([x[0]])[0], b([x[1]])[0]];
      } else if (t.kind === "gain") {
        run = x => [f(x[0] * (t.value / 8))];
      } else if (t.kind === "delay") {
        const line = new Float32Array(t.value);
        let cursor = 0;
        run = x => {
          const old = line[cursor];
          line[cursor] = x[0];
          cursor = (cursor + 1) % line.length;
          return [old];
        };
      } else {
        let y = 0;
        run = x => [y = f(y + f(f(x[0] - y) * (t.value / 8)))];
      }
      return x => {
        const y = run(x);
        if (tap && t.id === tap.id) tap.push((tap.port === "In" ? x : y)[0]);
        return y;
      };
    }
    const process = prepare(root);
    let replaced = 0;
    function tick(frame) {
      check(frame.length === meta.channels, "incomplete frame");
      const input = Array.from({length:meta.channels}, (_,i) => {
        const x = frame[i];
        if (!Number.isFinite(x) || Math.abs(x) > 1) { replaced++; return 0; }
        return f(x);
      });
      return process(input);
    }
    return Object.freeze({meta, tick, replacements:() => replaced});
  }
  function render(data, frames, mode, probe) {
    integer(frames, 1, 48000, "frame count");
    check(mode === "tone" || mode === "impulse", "unknown input");
    const p = plan(data.tree, probe);
    const out = new Float32Array(frames * p.meta.channels);
    for (let i = 0; i < frames; ++i) {
      const env = Math.min(1, i / 240, (frames - i - 1) / 240);
      const x = mode === "tone" ? env * data.level / 8 * Math.sin(2*Math.PI*i*data.hz/48000)
        : i === 0 ? 0.5 : 0;
      const y = p.tick(p.meta.channels === 1 ? [x] : [x, -x/2]);
      out.set(y, i*p.meta.channels);
    }
    return out;
  }
  function wave(data) {
    const channels = describe(data.tree).channels;
    const audio = render(data, 48000, "tone");
    const bytes = new Uint8Array(44 + audio.length * 2);
    const view = new DataView(bytes.buffer);
    const tag = (i, text) => bytes.set(new TextEncoder().encode(text), i);
    const u16 = (i, x) => view.setUint16(i, x, true);
    const u32 = (i, x) => view.setUint32(i, x, true);
    tag(0,"RIFF"); u32(4,bytes.length-8); tag(8,"WAVEfmt "); u32(16,16);
    u16(20,1); u16(22,channels); u32(24,48000); u32(28,96000*channels);
    u16(32,2*channels); u16(34,16); tag(36,"data"); u32(40,audio.length*2);
    audio.forEach((v,i) => {
      check(Number.isFinite(v) && Math.abs(v) <= 0.51, "output fault");
      view.setInt16(44 + i*2, Math.sign(v)*Math.round(Math.abs(v)*32768), true);
    });
    return bytes;
  }
  // ANCHOR_END: runner

  // ANCHOR: exporters
  function exportRust(data) {
    const root = structuredClone(data.tree);
    const nodes = walk(root);
    const ids = nodes.map(n => integer(n.id, 1, limit, "ID"));
    check(new Set(ids).size === nodes.length, "duplicate ID");
    check(describe(root).channels === 1, "Rust export requires mono");
    const fields = [], init = [], steps = [];
    for (const node of nodes) {
      const {kind, value, id} = node;
      const name = "s" + id;
      if (node.left) {
        check(kind === "chain", "unknown group");
        continue;
      }
      if (kind === "gain") steps.push("x *= " + value + ".0_f32 / 8.0;");
      else if (kind === "delay") {
        fields.push(name + ": [f32; " + value + "]");
        init.push(name + ": [0.0; " + value + "]");
        const s = "self." + name;
        steps.push(s + ".rotate_left(1);", "std::mem::swap(&mut x, &mut " + s + "[" + (value - 1) + "]);");
      } else {
        fields.push(name + ": f32");
        init.push(name + ": 0.0");
        steps.push("self." + name + " += (x - self." + name + ") * (" + value + ".0_f32 / 8.0);",
          "x = self." + name + ";");
      }
    }
    return ["pub struct Stage {" + fields.join(", ") + "}",
      "impl Stage {", "pub fn reset() -> Self { Self {" + init.join(", ") + "} }",
      "pub fn tick(&mut self, mut x: f32) -> f32 {",
      "if !x.is_finite() || x.abs() > 1.0 { x = 0.0; }", ...steps, "x", "}", "}"].join("\n");
  }
  function exportCpp() { throw new Error("Catenae export unavailable for this registry"); }
  // ANCHOR_END: exporters
  return {start, registry, read, walk, print, describe, encode, decode, model, plan, render, wave,
    exportRust, exportCpp};
})();
if (typeof module !== "undefined") module.exports = Fold;
