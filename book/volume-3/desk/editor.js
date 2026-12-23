"use strict";
// ANCHOR: startup
(() => {
  const $ = id => document.getElementById(id);
  const write = (id, value) => { $(id).textContent = value; };
  const editor = Fold.model();
  const grant = {};
  const send = Meter.control(editor, grant);
  let selected = 2;
  const desktop = !!window.__TAURI__;
  async function hello() {
    if (!desktop) return write("host","Local · browser");
    try {
      const bytes = new TextEncoder().encode("fold2/registry1");
      const result = await window.__TAURI__.core.invoke("check_schema", bytes);
      write("host", result === "matched" ? "Desktop · matched" : "Desktop · incompatible");
    } catch {
      write("host","Desktop · denied");
    }
  }
  function status(text, failed = false) {
    $("status").classList.toggle("error",failed);
    write("status",text);
  }
  // ANCHOR_END: startup

  // ANCHOR: plots
  function draw(id, values, db = false) {
    const canvas = $(id);
    const g = canvas.getContext("2d");
    const {width:w,height:h} = canvas;
    g.clearRect(0,0,w,h);
    g.lineWidth=1; g.strokeStyle="#35565a";
    g.beginPath();
    for (let j=1; j<8; j++) {
      g.moveTo(w*j/8,0); g.lineTo(w*j/8,h);
      g.moveTo(0,h*j/8); g.lineTo(w,h*j/8);
    }
    g.stroke();
    const y = v => db ? h*Math.min(1,-20*Math.log10(Math.max(1e-6,v))/90)
      : h*(0.5-v);
    const buckets = Meter.envelope(values,Math.min(400,values.length));
    const x = j => w*j/buckets.length;
    g.beginPath();
    g.lineWidth=3;
    g.strokeStyle=db ? "#f6b376" : "#72dfc8";
    buckets.forEach(([low,high],j) => {
      g.lineTo(x(j),y(low));
      g.lineTo(x(j),y(high));
    });
    g.stroke();
  }
  function probe(d, node) {
    const port = $("port").value;
    const tone = [], impulse = [];
    for (const [mode,length,out] of [["tone",2048,tone],["impulse",2048,impulse]]) {
      Fold.render(d,length,mode,{id:node.id,port,push:x => out.push(x)});
    }
    const record = tone.slice(512,1536);
    const bins = Meter.spectrum(record);
    const peak = Math.max(...bins);
    const response = Meter.response(impulse,2*Math.PI*d.hz/48000);
    const channel = Fold.describe(node).channels === 2 ? " · channel 1" : "";
    write("binding","r"+d.revision+" · "+node.kind+" #"+node.id+" "+port+channel+
      " · reset for each trace");
    draw("scope",record.slice(0,512));
    draw("fft",bins,true);
    draw("impulse",impulse.slice(0,128));
    write("waveStats","Peak "+Math.max(...record.slice(0,512).map(Math.abs)).toFixed(5)+
      " FS · from frame 512");
    write("fftStats", peak === 0 ? "Silent" :
      "Peak bin "+(bins.indexOf(peak)*48000/1024).toFixed(2)+" Hz · "+
      (20*Math.log10(peak)).toFixed(2)+" dBFS");
    write("response","First nonzero "+
      (impulse.some(Boolean) ? "frame "+impulse.findIndex(Boolean) : "absent")+
      " · "+d.hz+" Hz · |H| "+(2*response.amplitude).toFixed(4)+
      (response.amplitude ? " · "+response.phase.toFixed(3)+" rad" : " · phase undefined"));
  }
  // ANCHOR_END: plots

  // ANCHOR: hierarchy
  function buttonFor(t, slot, parent) {
    const li = document.createElement("li");
    const button = document.createElement("button");
    button.id = "node"+t.id;
    button.setAttribute("aria-pressed",t.id === selected);
    const caption = document.createElement("span");
    caption.textContent = slot+" · "+t.kind+(t.left ? "" : "("+t.value+")");
    const ports = document.createElement("small");
    ports.textContent = "#"+t.id+" · In/Out "+Fold.describe(t).channels+"ch";
    button.append(caption,ports);
    button.onclick = () => { selected=t.id; update(); status("Inspecting "+caption.textContent); };
    if (parent) {
      button.draggable=true;
      const dragKey = id => editor.snapshot().revision+"."+id;
      button.ondragstart=e => e.dataTransfer.setData("text/plain",dragKey(t.id));
      button.ondragover=e => e.preventDefault();
      button.ondrop=e => {
        e.preventDefault();
        const other = parent.left === t ? parent.right : parent.left;
        if (e.dataTransfer.getData("text/plain") !== dragKey(other.id))
          return status("Only siblings can swap.",true);
        change("swap", null, parent.id);
      };
    }
    li.append(button);
    if (t.left) {
      const children = document.createElement("ol");
      const serial = t.kind === "chain";
      children.append(buttonFor(t.left,serial?"First":"Left",t),
                      buttonFor(t.right,serial?"Then":"Right",t));
      li.append(children);
    }
    return li;
  }
  function describePath(t) {
    const m = Fold.describe(t);
    return m.channels+" ch · "+m.latency+" delay frames · "+m.words+
      " state floats · "+m.visits+" leaves";
  }
  let ancestors = [];
  function lineage(t, id, path = []) {
    if (t.id === id) return path;
    if (!t.left) return null;
    const parents = [t.id,...path];
    return lineage(t.left,id,parents) || lineage(t.right,id,parents);
  }
  function update(focus=true) {
    const d = editor.snapshot();
    const nodes = new Map(Fold.walk(d.tree).map(t => [t.id,t]));
    const node = nodes.get(selected) || nodes.get(ancestors.find(i => nodes.has(i))) || d.tree;
    selected = node.id;
    ancestors = lineage(d.tree,selected);
    write("revision","Revision "+d.revision);
    write("summary",describePath(d.tree));
    write("chosen",node.kind+" #"+node.id);
    write("details","In → Out · "+describePath(node));
    $("undo").disabled = !d.canUndo;
    $("redo").disabled = !d.canRedo;
    $("swap").disabled = !node.left;
    $("hz").value = d.hz;
    $("level").value = d.level;
    $("field").hidden = !!node.left;
    if (!node.left) {
      const meta = Fold.registry[node.kind];
      write("units",meta.label+" · "+meta.unit+" ("+meta.min+" to "+meta.max+")");
      Object.assign($("value"), {min:meta.min,max:meta.max,value:node.value});
    }
    const list = document.createElement("ol");
    list.append(buttonFor(d.tree,"Root"));
    $("tree").replaceChildren(list);
    if (focus) $("node"+selected).focus();
    probe(d,node);
  }
  // ANCHOR_END: hierarchy

  // ANCHOR: commands
  function change(op,value,id=selected) {
    try {
      const d = editor.commit(op,value,id);
      if (op === "load" || op === "import") selected = d.tree.id;
      update();
      status("Accepted "+op+" · revision "+d.revision+". Show score to refresh text.");
    } catch (e) {
      status(e.message+" · keeping revision "+editor.snapshot().revision,true);
      $("node"+selected).focus();
    }
  }
  async function control(key) {
    try {
      const payload = [key,$(key).valueAsNumber,editor.snapshot().revision];
      const revision = await send(grant,JSON.stringify(payload));
      if (revision !== editor.snapshot().revision) return;
      update(false);
      status("Accepted "+key+" · revision "+revision);
    } catch (e) { status(e.message,true); }
  }
  function download(name, type, content) {
    if (desktop) return status("File operations unavailable in this shell.",true);
    const link = document.createElement("a");
    link.href = URL.createObjectURL(new Blob([content],{type}));
    link.download = name;
    link.click();
    setTimeout(() => URL.revokeObjectURL(link.href),1000);
    status("Requested browser download · "+name);
  }
  for (const [key,meta] of Object.entries(Fold.registry))
    $("palette").add(new Option(meta.label,key));
  $("port").onchange = () => update(false);
  $("apply").onclick = () => change("set",$("value").valueAsNumber);
  $("cancel").onclick = () => { update(); status("Inspector reset."); };
  $("append").onclick = () => change("append",$("palette").value);
  $("demo").onclick = () => change("import","parallel<(gain(4)|delay(2)),(pole(2)|delay(2))>");
  for (const key of ["pair","swap","undo","redo"]) $(key).onclick = () => change(key);
  for (const key of ["import","load"]) $(key).onclick = () => change(key,$("text").value);
  $("show").onclick = () => {
    $("text").value = Fold.print(editor.snapshot().tree);
    status("Current grouped score.");
  };
  $("save").onclick = () => {
    $("text").value = Fold.encode(editor.snapshot());
    status("Session ready to copy.");
  };
  $("tune").onclick = () => control("hz");
  $("mix").onclick = () => control("level");
  $("native").onclick = () => {
    try { Fold.exportCpp(); } catch (e) { status(e.message,true); }
  };
  $("bounce").onclick = () => {
    try { download("fold.wav","audio/wav",Fold.wave(editor.snapshot())); }
    catch (e) { status(e.message,true); }
  };
  $("rust").onclick = () => {
    try { download("fold.rs","text/plain",Fold.exportRust(editor.snapshot())); }
    catch (e) { status(e.message,true); }
  };
  $("text").value = Fold.start;
  update(false);
  hello();
  // ANCHOR_END: commands
})();
