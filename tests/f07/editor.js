"use strict";
const $ = id => document.getElementById(id);
const grant = {}, host = Patch.host(grant);
const trace = probe(48000, host.revision, host.root.id, performance.now());
let selected = 4, stalled = false;
const groups = { parallel: "Parallel", chain: "Chain", oversample: "Oversample" };
const icons = {
  drive: "M2 26H9C19 26 19 6 29 6H36",
  gain: "M3 27L35 5M3 18L18 8",
  tone: "M2 6H12C25 6 19 26 36 26",
  width: "M15 5L4 16L15 27M23 5L34 16L23 27",
};
for (const [kind, spec] of Object.entries(Patch.stages)) {
  $("kind").add(new Option(spec.label, kind));
}

function field(value) {
  const spec = Patch.stages[$("kind").value];
  $("field").firstChild.data = "Value (" + spec.unit + ") ";
  $("value").value = value ?? spec.preset;
  [$("value").min, $("value").max] = spec.range;
}
$("kind").onchange = () => field();

function stage(node, path) {
  const { id, kind, value, children, channels } = node;
  const spec = Patch.stages[kind];
  const name = spec ? spec.label : groups[kind] + (value ? " " + value + "×" : "");
  const box = document.createElement("div");
  box.className = kind;
  const button = document.createElement("button");
  button.id = "stage" + id;
  const amount = spec ? value + " " + spec.unit : "";
  button.textContent = name;
  button.setAttribute("aria-label", path + ", " + name + " #" + id + " " + amount +
    ", In and Out " + channels + " channels");
  button.setAttribute("aria-pressed", id === selected);
  button.onclick = () => {
    selected = id;
    draw(true);
  };
  box.append(button);
  if (id === selected) {
    $("path").textContent = path;
    $("selection").textContent = name + "  ·  #" + id;
    $("ports").textContent = "In → Out  ·  " + (channels === 1 ? "Mono" : "Stereo");
    $("stage").hidden = !spec;
    $("swap").hidden = children.length !== 2;
    if (spec) {
      $("kind").value = kind;
      field(value);
    }
  }
  if (spec) {
    const svg = document.createElementNS("http://www.w3.org/2000/svg", "svg");
    const line = document.createElementNS(svg.namespaceURI, "path");
    svg.setAttribute("viewBox", "0 0 38 32");
    line.setAttribute("d", icons[kind]);
    svg.append(line);
    const small = document.createElement("span");
    small.textContent = amount;
    button.prepend(svg);
    button.append(small);
    button.className = "leaf";
  } else {
    box.classList.add("group");
    children.forEach((child, i) => {
      const slot = kind === "parallel" ? ["L", "R"][i] : i + 1;
      const branch = stage(child, path + " / " + name + " " + slot);
      if (kind === "parallel") branch.dataset.side = slot;
      box.append(branch);
    });
  }
  return box;
}

function draw(focus) {
  $("tree").replaceChildren(stage(host.root, "Root"));
  $("revision").textContent = "Rev " + host.revision + " · " + Patch.nodes(host.root).length + " stages";
  $("undo").disabled = !host.undoCount;
  if (focus) $("stage" + selected).focus();
}

function submit(op, text) {
  try {
    host.send(grant, host.revision, op, text);
    if (op === "import") selected = host.root.id;
    $("source").value = Patch.print(host.root);
    trace.bind(host.revision, host.root.id);
    tick();
    draw(true);
    $("status").textContent = "Accepted revision " + host.revision + ". Import assigns fresh IDs and clears undo history.";
    $("status").className = "";
  } catch (error) {
    $("status").textContent = "Edit rejected. " + error.message + " Revision " + host.revision + " kept.";
    $("status").className = "error";
  }
}
$("stage").onsubmit = event => {
  event.preventDefault();
  submit("edit", selected + " " + $("kind").value + "(" + $("value").value + ")");
};
$("grouped").onsubmit = event => {
  event.preventDefault();
  submit("import", $("source").value);
};
$("swap").onclick = () => submit("swap", String(selected));
$("undo").onclick = () => submit("undo");

function tick() {
  const now = performance.now();
  trace.produce(now);
  if (stalled) trace.pull();
  else trace.render(now);
  const plot = trace.plot;
  $("wave").setAttribute("points", plot ? Array.from(plot.samples,
    (y, i) => (i * 3) + "," + (60 - y * 85).toFixed(2)).join(" ") : "");
  $("peak").textContent = plot ? plot.peak.toFixed(3) + " FS" : "—";
  $("window").textContent = plot ? (256000 / plot.rate).toFixed(2) + " ms window" : "No data";
  $("health").textContent = stalled ? "Stale" : "Tracking";
  const s = trace.stats;
  $("stats").textContent = "Epoch " + s.epoch + " · Pending " + s.count + " / " + s.bytes +
    " B · Dropped " + s.dropped + " · Cancelled " + s.cancelled;
}
$("stall").onclick = () => {
  stalled = !stalled;
  $("stall").textContent = stalled ? "Resume display" : "Stall display";
  tick();
};
$("rate").onchange = () => {
  trace.restart(+$("rate").value, performance.now());
  tick();
};
$("source").value = Patch.print(host.root);
draw(false);
tick();
setInterval(tick, 50);

// Only the static version tag crosses the optional desktop boundary.
async function checkDesktop() {
  if (!window.__TAURI__?.core) return;
  const label = $("environment");
  label.textContent = "Model · Checking host";
  try {
    const tag = new TextEncoder().encode("schema1/registry1");
    const result = await window.__TAURI__.core.invoke("check_schema", tag);
    label.textContent = result === "matched" ? "Model · Schema matched" : "Model · Schema mismatch";
  } catch (error) {
    label.textContent = error === "unsupported schema" ? "Model · Schema mismatch" : "Model · Host unavailable";
  }
}
checkDesktop();
