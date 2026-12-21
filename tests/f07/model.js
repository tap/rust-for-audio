// Synthetic editor only. Both the local page and the Node tests use this model.
"use strict";
const Patch = (() => {
  const stages = {
    gain:  { label: "Gain",  unit: "dB", range: [-60, 12], preset: -6, channels: 1 },
    drive: { label: "Drive", unit: "dB", range: [0, 24], preset: 6, channels: 1 },
    tone:  { label: "Tone",  unit: "Hz", range: [20, 20000], preset: 2400, channels: 1 },
    width: { label: "Width", unit: "%",  range: [0, 200], preset: 90, channels: 2 },
  };
  const demo = "(parallel<(drive(6)|tone(2400)),(gain(-6)|tone(800))>|width(90))";
  const requireThat = (condition, message) => {
    if (!condition) throw Error(message);
  };

  // ASCII subset. Count JS code units first to bound even the alphabet check.
  function bound(text) {
    requireThat(typeof text === "string" && text.length <= 1024, "Message exceeds 1024 bytes");
    requireThat(!/[^ -~]/.test(text), "Use printable ASCII");
  }

  function product(a, b) {
    const value = a * b;
    requireThat(Number.isSafeInteger(value), "Arithmetic overflow");
    return value;
  }

  function parse(text, session = false, next = 1) {
    bound(text);
    text = text.trimEnd();
    let pos = 0, count = 0;
    const prefix = token => {
      if (!text.startsWith(token, pos)) return false;
      pos += token.length;
      return true;
    };
    const take = token => requireThat(prefix(token), 'Expected "' + token + '" at column ' + (pos + 1));
    function integer() {
      const match = /^(-?[1-9][0-9]{0,15}|0)/.exec(text.slice(pos));
      requireThat(match && Number.isSafeInteger(+match[0]), "Expected safe integer at column " + (pos + 1));
      pos += match[0].length;
      return +match[0];
    }
    function read(depth) {
      requireThat(depth <= 8, "Depth exceeds 8");
      requireThat(++count <= 31, "More than 31 nodes");
      let id;
      if (session) {
        take("#");
        id = integer();
        take(":");
        next = Math.max(next, id + 1);
      } else {
        id = next++;
      }
      let kind, value;
      const children = [];
      if (prefix("(")) {
        kind = "chain";
        children.push(read(depth + 1));
        take("|");
        children.push(read(depth + 1));
        take(")");
      } else if (prefix("parallel<")) {
        kind = "parallel";
        children.push(read(depth + 1));
        take(",");
        children.push(read(depth + 1));
        take(">");
      } else if (prefix("oversample<")) {
        kind = "oversample";
        value = integer();
        take(",");
        children.push(read(depth + 1));
        take(">");
      } else {
        kind = Object.keys(stages).find(prefix);
        requireThat(kind, "Expected a stage at column " + (pos + 1));
        take("(");
        value = integer();
        take(")");
      }
      return { id, kind, value, children };
    }
    if (session) take("schema1/registry1 ");
    const root = read(1);
    requireThat(pos === text.length, "Unexpected text at column " + (pos + 1));
    return { root, next };
  }

  function print(node, session = false) {
    function write({ id, kind, value, children }) {
      const tag = session ? "#" + id + ":" : "";
      const [a, b] = children.map(write);
      if (kind === "chain") return tag + "(" + a + "|" + b + ")";
      if (kind === "parallel") return tag + "parallel<" + a + "," + b + ">";
      if (kind === "oversample") return tag + "oversample<" + value + "," + a + ">";
      return tag + kind + "(" + value + ")";
    }
    return (session ? "schema1/registry1 " : "") + write(node);
  }

  // One scratch float per synthetic channel-frame of leaf work. No DSP runs.
  function validate(root) {
    const ids = new Set();
    let work = 0;
    function visit(node, factor) {
      const { id, kind, value, children } = node;
      requireThat(id > 0 && id <= 999999 && !ids.has(id), "Invalid or duplicate ID " + id);
      ids.add(id);
      const spec = stages[kind];
      if (spec) {
        const [min, max] = spec.range;
        requireThat(value >= min && value <= max, spec.label + " requires " + min + " to " + max + " " + spec.unit);
        node.channels = spec.channels;
        work += 128 * factor * node.channels;
        requireThat(work <= 4096, "Work exceeds 4096 channel-frames / 16384 scratch bytes");
      } else if (kind === "oversample") {
        const rate = product(factor, value);
        requireThat(value >= 2 && rate <= 8, "Rate exceeds 8× or factor below 2");
        node.channels = visit(children[0], rate);
      } else {
        const [left, right] = children.map(child => visit(child, factor));
        const [a, b] = children.map(child => child.kind + " #" + child.id);
        if (kind === "parallel") {
          requireThat(left === 1 && right === 1, "Parallel L and R require mono inputs. Got " +
            a + " In (" + left + " ch) and " + b + " In (" + right + " ch).");
          node.channels = 2;
        } else {
          requireThat(left === right, a + " Out (" + left + " ch) cannot feed " + b + " In (" +
            right + " ch). Match channel counts.");
          node.channels = left;
        }
      }
      Object.freeze(children);
      Object.freeze(node);
      return node.channels;
    }
    visit(root, 1);
    return work;
  }

  function nodes(node) {
    return [node, ...node.children.flatMap(nodes)];
  }

  // This is a capability test double. No IPC, native bridge or origin attestation.
  function host(grant, clock = () => performance.now()) {
    requireThat(grant !== null && typeof grant === "object", "Missing grant");
    let { root, next } = parse(demo);
    validate(root);
    let revision = 1;
    const history = [], recent = [];
    function send(caller, rev, op, text = "") {
      requireThat(caller === grant, "Denied");
      requireThat(rev === revision, "Stale revision");
      const now = clock();
      while (recent.length && now - recent[0] >= 1000) recent.shift();
      requireThat(recent.length < 20, "Too many requests");
      recent.push(now);
      bound(text);
      requireThat(Number.isSafeInteger(revision + 1), "Revision exhausted");
      let candidate, cursor = next;
      const reset = op === "import" || op === "reload";
      if (reset) {
        ({ root: candidate, next: cursor } = parse(text, op === "reload", next));
      } else if (op === "undo") {
        requireThat(!text && history.length, "Nothing to undo");
        candidate = structuredClone(history.at(-1));
      } else if (op === "swap" || op === "edit") {
        const match = /^([1-9][0-9]{0,5})(?: (.+))?$/.exec(text);
        requireThat(match, "Invalid edit");
        candidate = structuredClone(root);
        const target = nodes(candidate).find(n => n.id === +match[1]);
        requireThat(target, "Missing node");
        if (op === "swap") {
          requireThat(!match[2] && target.children.length === 2, "Select a pair");
          target.children.reverse();
        } else {
          const leaf = parse(match[2]).root;
          requireThat(!target.children.length && !leaf.children.length, "Select one primitive");
          target.kind = leaf.kind;
          target.value = leaf.value;
        }
      } else throw Error("Unknown operation");
      validate(candidate);
      if (reset) history.length = 0;
      else if (op === "undo") history.pop();
      else {
        if (history.length === 8) history.shift();
        history.push(root);
      }
      root = candidate;
      next = cursor;
      revision++;
    }
    return { send, get root() { return root; }, get revision() { return revision; },
      get undoCount() { return history.length; } };
  }
  return { demo, stages, nodes, print, host };
})();
if (typeof module !== "undefined") module.exports = Patch;
