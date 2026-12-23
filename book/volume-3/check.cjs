"use strict";
// ANCHOR: checks
const F = require("./desk/model.js");
const M = require("./desk/analysis.js");
const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const cp = require("node:child_process");
const os = require("node:os");
const doc = text => F.model(text).snapshot();
const eq = assert.deepEqual;
const near = (a,b,eps=1e-10) => assert.ok(Math.abs(a-b)<=eps, a+" vs "+b);
const trace = (text,x) => {
  const p = F.plan(doc(text).tree);
  return x.map(v => p.tick([v])[0]);
};
const run = (cmd,args) => cp.execFileSync(cmd,args,{encoding:"utf8"}).trim();

const tasks = [
  function entry() {
    eq(trace(F.start,[0.5,-0.25,0,0]), [0,0,0.25,-0.125]);
    eq(trace("(gain(4)|delay(3))",[0.5,-0.25,0,0,0]), [0,0,0,0.25,-0.125]);
    assert.notDeepEqual(trace("gain(2)",[0.5]),[0.25]);
    const html = fs.readFileSync(path.join(__dirname,"desk/index.html"),"utf8");
    for (const asset of ["model.js","analysis.js","editor.js"]) {
      assert.ok(html.includes('src="'+asset+'"'));
      run(process.execPath,["--check",path.join(__dirname,"desk",asset)]);
    }
  },
  async function tuning() {
    const e=F.model(),grant={};
    let entries=0;
    const send=M.control({
      commit(...args) { entries++; return e.commit(...args); }
    },grant);
    const state=()=>[entries,e.snapshot().revision];
    await assert.rejects(send({},'["hz",500,1]'), /denied/);
    eq(state(),[0,1]);
    await assert.rejects(send(grant,'["hz",19,1]'), /frequency/);
    eq(state(),[1,1]);
    await assert.rejects(send(grant,'["open",200,1]'), /invalid/);
    eq(state(),[1,1]);
    eq(await send(grant,'["hz",500,1]'),2);
    eq(state(),[2,2]);
    await assert.rejects(send(grant,'["level",4,1]'), /stale/);
    eq(state(),[3,2]);
    eq(e.snapshot().hz,500); eq(e.snapshot().level,2);
  },
  async function levels() {
    const e=F.model(),grant={}, send=M.control(e,grant);
    await assert.rejects(send(grant,'["level",5,1]'));
    eq(await send(grant,'["level",4,1]'),2);
    eq(M.ramp(0.25,0.5,4),[0.3125,0.375,0.4375,0.5]);
    assert.throws(()=>M.ramp(0,1,0));
  },
  function columns() {
    eq(M.envelope([0,0.5,0,0,-0.25],2),[[0,0.5],[-0.25,0]]);
    assert.throws(()=>M.envelope([1],2));
  },
  function spectrum() {
    const x=Array.from({length:1024},(_,i)=>0.25*Math.sin(2*Math.PI*i/64));
    const y=M.spectrum(x);
    near(y[16],0.25); near(y[15],0.125); near(y[17],0.125);
    near(M.spectrum(x.map(()=>0.5))[0],0.5);
    near(M.spectrum(x.map((_,i)=>i%2?0.5:-0.5))[512],0.5);
    assert.throws(()=>M.spectrum(x.slice(1)));
  },
  function response() {
    const x=F.render(doc("pole(2)"),1024,"impulse");
    near(2*M.response(x,0).amplitude,1,2e-7);
    near(2*M.response(x,Math.PI).amplitude,1/7,2e-7);
    near(M.response([0,0,0.25],Math.PI/4).phase,-Math.PI/2);
    assert.throws(()=>doc("pole(0)"));
  },
  async function transport() {
    const e=F.model(), before=e.snapshot(), cap={},send=M.control(e,cap);
    for (const command of ["play","record","open_file"])
      await assert.rejects(send(cap,JSON.stringify([command,1,1])),/invalid/);
    eq(e.snapshot(),before);
    const samples=F.render(doc("gain(8)"),48000,"tone");
    eq(Math.abs(samples[0]),0); eq(Math.abs(samples.at(-1)),0);
    assert.throws(()=>F.render(before,48001,"tone"));
  },
  function migration() {
    const old="F1;R1;750;5;gain(4)";
    eq(F.encode(F.decode(old)),"F2;R1;750;2;5;gain(4)");
    for (const t of [old.replace("F1","F3"),old.replace("R1","R0"),
      old.replace("750","750.0"),old.replace("5;","5.1;")]) assert.throws(()=>F.decode(t));
    const e=F.model();
    const full=e.commit("load","F2;R1;750;2;999999;gain(4)");
    assert.throws(()=>e.commit("import","gain(4)"),/node ID exhausted/);
    eq(e.snapshot(),full);
    const reopened=e.commit("load","F2;R1;750;2;6;gain(4)");
    eq(reopened.revision,3);
    assert.throws(()=>e.commit("set",8,6,full.revision),/stale draft/);
    eq(e.commit("import","gain(4)").tree.id,7);
  },
  function identities() {
    const e=F.model("(gain(4)|gain(4))");
    const a=F.encode(e.snapshot()), b=F.encode(e.commit("swap",null,1));
    assert.notEqual(a,b);
    eq(F.print(F.decode(a).tree),F.print(F.decode(b).tree));
    eq(F.encode(e.commit("load",b)),b);
    assert.throws(()=>e.commit("load",a.replace("1.2.3","1.2.2")),/duplicate/);
    eq(F.encode(e.snapshot()),b);
  },
  function palette() {
    const e=F.model("gain(8)");
    const b=e.commit("append","delay",1);
    eq(F.print(b.tree),"(gain(8)|delay(2))"); eq(b.tree.left.id,1);
    assert.throws(()=>e.commit("append","__proto__",1));
  },
  function connect() {
    const e=F.model();
    const a=e.snapshot();
    assert.throws(()=>e.commit("pair",null,2),/parallel .*Out 2 ch → delay .*In 1 ch/);
    eq(e.snapshot(),a);
    assert.throws(()=>e.commit("move",1,2));
    eq(F.describe(e.commit("pair",null,1).tree).channels,2);
  },
  function nesting() {
    const e=F.model(), b=e.commit("pair",null,1);
    const ids=F.walk(b.tree).map(t=>t.id);
    eq(ids.length,7); eq(new Set(ids).size,7);
    eq(b.tree.left.id,1); assert.notEqual(b.tree.right.id,1);
    assert.throws(()=>e.commit("pair",null,b.tree.id));
  },
  function association() {
    const forms=["((gain(4)|delay(2))|gain(-8))","(gain(4)|(delay(2)|gain(-8)))"];
    for (const x of forms) eq(F.print(doc(x).tree),x);
    eq(...forms.map(x=>trace(x,[0.5,-0.25,0,0])));
    assert.throws(()=>F.read("gain(4)|delay(2)"));
  },
  function routing() {
    const p=F.plan(doc("parallel<gain(4),gain(-8)>").tree);
    eq(p.tick([0.5,-0.25]),[0.25,0.25]);
    eq(p.tick([0.125,0.5]),[0.0625,-0.5]);
    assert.throws(()=>p.tick([0]));
    eq(p.tick([NaN,Infinity]),[0,-0]); eq(p.replacements(),2);
  },
  function contracts() {
    assert.throws(()=>doc("parallel<gain(4),delay(2)>"),/delay mismatch/);
    for (const t of ["planar_section<gain(2)>","with_block<2>(gain(4))",
      "oversample<2,gain(4)>"]) assert.throws(()=>doc(t));
    eq(F.describe(doc("parallel<delay(2),delay(2)>").tree).latency,2);
    const p=F.plan(doc("parallel<(gain(4)|delay(2)),delay(2)>").tree);
    const input=[[0.5,0],[0,-0.25],[0,0],[0,0]];
    eq(input.map(frame=>p.tick(frame)),[[0,0],[0,0],[0.25,0],[0,-0.25]]);
  },
  function rollback() {
    const e=F.model("parallel<delay(2),delay(2)>"),a=e.snapshot();
    const saved=F.encode(a);
    assert.throws(()=>e.commit("set",3,3),/delay #2 Out .*delay #3 Out/);
    eq(e.snapshot(),a);
    eq(F.encode(e.snapshot()),saved);
    const reopened=e.commit("load",saved);
    eq(F.encode(reopened),saved);
    eq(reopened.revision,a.revision+1);
    e.commit("swap",null,1);
    assert.throws(()=>e.commit("set",2,2,reopened.revision),/stale/);
    eq(e.snapshot().revision,3);
  },
  function language() {
    for (const x of ["gain(-0)","gain(04)","gain(9)"," delay(1)","delay(1)\n",
      "gain(4)#","(gain(4)||delay(2))","(".repeat(1025)]) assert.throws(()=>F.read(x));
    let x="gain(8)";
    for (let n=0;n<7;n++) x="("+x+"|gain(2))";
    eq(F.print(F.read(x)),x); assert.throws(()=>F.read("("+x+"|gain(2))"));
    let y="gain(4)";
    for (let n=0;n<4;n++) y="("+y+"|"+y+")";
    eq(F.walk(F.read(y)).length,31); assert.throws(()=>F.read("("+y+"|gain(2))"));
    const e=F.model(); eq(e.commit("import",F.start).tree.id,4);
  },
  function isolation() {
    const d=doc("delay(1)"), a=F.plan(d.tree),b=F.plan(d.tree);
    eq(a.tick([0.5]),[0]); eq(b.tick([0]),[0]); eq(a.tick([0]),[0.5]);
    eq(a.tick([1.01]),[0]); eq(a.tick([0]),[0]); eq(a.replacements(),1);
    const g=doc("gain(4)").tree, log=[];
    const probe={id:g.id,port:"Out",push:x=>log.push(x)};
    const gains=[F.plan(g,probe),F.plan(g)];
    g.value=-4;
    eq(F.plan(g).tick([0.5]),[-0.25]);
    for(const p of gains) eq(p.tick([0.5]),[0.25]);
    g.value=20;
    assert.throws(()=>F.plan(g),/Gain/);
    g.id=99;
    for(const p of gains) eq(p.tick([0.5]),[0.25]);
    probe.id=99; probe.port="In";
    eq(gains[0].tick([0.5]),[0.25]);
    eq(log,[0.25,0.25,0.25]);

    const pole=doc("pole(2)").tree, poles=[F.plan(pole),F.plan(pole)];
    for(const p of poles) eq(p.tick([0.5]),[0.125]);
    pole.value=8;
    for(const p of poles) eq(p.tick([0]),[0.09375]);
    pole.value=Infinity;
    for(const p of poles) eq(p.tick([0]),[0.0703125]);

    const stereo=F.plan(doc("parallel<delay(1),delay(1)>").tree);
    eq(stereo.tick([0.25,0.5]),[0,0]);
    Reflect.set(stereo.meta,"channels",1);
    assert.throws(()=>stereo.tick([0]),/incomplete/);
    eq(stereo.tick([0,0]),[0.25,0.5]);
    eq(stereo.replacements(),0);
    Reflect.set(a.meta,"channels",0);
    assert.throws(()=>a.tick([]),/incomplete/);

    for(let q=-8;q<=8;q++) for(let n=1;n<=8;n++) {
      const x=Array.from({length:16},(_,i)=>(i-8)/16);
      const y=trace("(gain("+q+")|delay("+n+"))",x);
      eq(y,x.map((_,i)=> i<n ? 0 : x[i-n]*q/8));
    }
  },
  function history() {
    const e=F.model(), original=e.snapshot();
    e.commit("set",8,2);
    eq(e.commit("undo").tree,original.tree);
    eq(e.commit("redo").revision,4);
    e.commit("undo"); e.commit("set",2,2);
    assert.throws(()=>e.commit("redo"));
    for(let i=0;i<9;i++) e.commit("set",i,2);
    for(let i=0;i<8;i++) e.commit("undo");
    assert.throws(()=>e.commit("undo"));

    const nearLimit=F.model();
    nearLimit.commit("load","F2;R1;750;2;999997;gain(4)");
    nearLimit.commit("set",5,999997);
    const paired=nearLimit.commit("pair",null,999997);
    const before=nearLimit.commit("undo");
    eq([before.canUndo,before.canRedo],[true,true]);
    for(const [op,value] of [["append","delay"],["pair",null],["import","gain(4)"]]) {
      assert.throws(()=>nearLimit.commit(op,value,999997),/node ID exhausted/);
      eq(nearLimit.snapshot(),before);
    }
    eq(nearLimit.commit("redo").tree,paired.tree);
    nearLimit.commit("undo");
    eq(nearLimit.commit("undo").tree.value,4);
  },
  function publication() {
    const b=M.boundary(),a=b.request();
    eq(b.finish(a,true),true); b.install();
    const slow=b.request(),later=b.request();
    eq(b.finish(slow,true),false); eq(b.finish(later,false),false);
    eq(b.install(),false); eq(b.active(),a);
    const fresh=b.request(); b.finish(fresh,true); b.install();
    eq(b.write(a,1),false); eq(b.write(fresh,2),true); eq(b.write(fresh,1),false);
  },
  function catalog() {
    for(const [name,m] of Object.entries(F.registry)) {
      for(const value of [m.min,m.initial,m.max]) eq(doc(name+"("+value+")").tree.value,value);
      for(const value of [m.min-1,m.max+1]) assert.throws(()=>doc(name+"("+value+")"));
    }
  },
  function inspector() {
    const e=F.model();
    for(const x of [NaN,Infinity,-0,null,"4",8.5,9]) assert.throws(()=>e.commit("set",x,2));
    eq(e.snapshot().revision,1);
    eq(e.commit("set",-8,2).tree.left.value,-8);
  },
  function state() {
    eq(F.describe(doc("(delay(3)|pole(1))").tree),{words:4,visits:2,latency:3,channels:1});
    eq(trace("pole(4)",[0.5,0,0]),[0.25,0.125,0.0625]);
  },
  function telemetry() {
    const b={epoch:1,generation:1,node:2,port:"Out",rate:48000};
    for(const change of [{generation:2},{port:"In"},{epoch:2},{rate:44100},{node:3}]) {
      const s=M.pulls(), data=new Float32Array(256);
      s.bind(b); s.push(b,data,0);
      const request=s.pull(), c={...b,...change};
      s.bind(c); eq(s.push(b,data,5),false);
      for(let i=1;i<=200;i++) { data[0]=i; s.push(c,data,i); }
      eq(s.pull(),null); eq(s.accept(request.id,5),false);
      const now=s.pull(); eq(now.samples[0],200); eq(s.accept(now.id,300),true);
      s.push(c,data,0); eq(s.accept(s.pull().id,101),false);
      eq(s.push(c,new Float32Array(500).subarray(0,256),0),false);
    }
    const s=M.pulls(), data=new Float32Array(256);
    for(const target of [b,{...b,port:"In"},{...b,generation:2}]) {
      s.bind(b); s.push(b,data,0);
      const old=s.pull(), id=old.id;
      s.bind({...b,port:"In"});
      if(target.port==="Out") s.bind(target);
      Object.assign(old,target);
      s.push(target,data,5);
      eq(s.pull(),null);
      eq(s.accept(id,5),false);
      const fresh=s.pull();
      eq(s.accept(id,6),false);
      eq(s.accept(fresh.id,6),true);
    }
    s.bind(b); s.push(b,data,0);
    const expired=s.pull(), id=expired.id;
    expired.stamp=100; expired.id++;
    s.push(b,data,100);
    eq(s.accept(expired.id,101),false);
    eq(s.pull(),null);
    eq(s.accept(id,101),false);
    eq(s.accept(s.pull().id,101),true);
  },
  function probes() {
    const d=doc(F.start), z=F.render(d,8,"impulse");
    eq([...z],[0,0,0.25,0,0,0,0,0]); near(2*M.response(z,Math.PI/4).amplitude,0.5);
    const log=[]; F.render(d,4,"impulse",{id:3,port:"In",push:x=>log.push(x)});
    eq(log,[0.25,0,0,0]);
  },
  function accounting() {
    const m=F.describe(doc("parallel<(delay(2)|gain(4)),delay(2)>").tree);
    eq(m.visits*48000,144000); eq(m.words*4,16); eq(m.latency,2);
  },
  function permission() {
    assert.throws(()=>F.exportCpp(doc("gain(4)")),/unavailable/);
    assert.throws(()=>F.read("gain(2);system()"));
  },
  function generated() {
    assert.throws(()=>F.exportRust(doc("parallel<gain(1),gain(2)>")),/mono/);
    const delays="(delay(1)|delay(2))";
    assert.throws(()=>F.exportRust({tree:F.read(delays)}),/ID/);
    for(const id of [undefined,0,1.5,"3",1000000,2]) {
      const d=doc(delays);
      d.tree.right.id=id;
      assert.throws(()=>F.exportRust(d),/ID/);
    }
    const stage=F.exportRust(doc(delays));
    assert.ok(stage.includes("s2: [f32; 1]") && stage.includes("s3: [f32; 2]"));
    const dir=fs.mkdtempSync(path.join(os.tmpdir(),"fold-"));
    try {
      const src=path.join(dir,"main.rs"),exe=path.join(dir,"tick");
      const witness=fs.readFileSync(path.join(__dirname,"witness.rs"),"utf8");
      for(const [text,expected] of [
        ["((gain(-4)|delay(2))|pole(4))",[0,0,-0.125,0]],
        [delays,[0,0,0,0.5]]
      ]) {
        fs.writeFileSync(src,F.exportRust(doc(text))+"\n"+witness);
        for (const opt of [[],["-O"]]) {
          run("rustc",["+1.88.0","--edition=2024","-Dwarnings",...opt,src,"-o",exe]);
          eq(run(exe,[]),expected.join(" "));
        }
        eq(trace(text,[0.5,-0.25,0,0]),expected);
      }
    } finally { fs.rmSync(dir,{recursive:true,force:true}); }
  },
  function bounce() {
    const d=doc(F.start), a=F.wave(d), b=F.wave(F.decode(F.encode(d)));
    eq(a,b); eq(a.length,96044);
    const v=new DataView(a.buffer);
    eq(v.getUint32(24,true),48000);
    eq(v.getInt16(44+2*(528+2),true),4096);
    eq(v.getInt16(44+2*(560+2),true),-4096);
    eq(F.wave(doc("parallel<gain(4),gain(2)>")).length,192044);
  },
  function reopen() {
    const e=F.model(), original=e.commit("import","parallel<(gain(4)|delay(2)),(pole(2)|delay(2))>");
    e.commit("swap",null,original.tree.id);
    assert.throws(()=>e.commit("import","oops"));
    const restored=e.commit("undo");
    eq(restored.tree,original.tree);
    eq(F.wave(e.commit("load",F.encode(restored))),F.wave(original));
    assert.throws(()=>e.commit("undo"));
  }
];
(async () => {
  const id = process.argv[2];
  const selected = n => String(n+1).padStart(2,"0");
  if (id && !tasks.some((_,i)=>selected(i)===id)) throw new Error("expected 01–30");
  for (const [i,test] of tasks.entries()) {
    if (id && selected(i)!==id) continue;
    await test();
    console.log("III."+selected(i),test.name,"passed");
  }
})();
// ANCHOR_END: checks
