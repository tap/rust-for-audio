"use strict";
const Fold = require("../volume-3/desk/model.js");
const fs = require("node:fs");

// ANCHOR: unfold
const frames = 950400;
const plan = Fold.plan(Fold.model(process.argv[2]).snapshot().tree);
if (plan.meta.channels !== 1) throw Error("expected one input channel");
const pcm = Buffer.alloc(frames * 2 + 1);
let offset = 0;
while (offset < pcm.length) {
  const got = fs.readSync(0, pcm, offset, pcm.length - offset, null);
  if (!got) break;
  offset += got;
}
if (offset !== frames * 2) throw Error("wrong input length");
const count = frames + plan.meta.latency;
const out = Buffer.alloc(count * 4);
for (let i = 0; i < count; i++) {
  const x = i < frames ? pcm.readInt16LE(i * 2) / 32768 : 0;
  out.writeFloatLE(plan.tick([x])[0], 4 * i);
}
process.stdout.write(out);
// ANCHOR_END: unfold
