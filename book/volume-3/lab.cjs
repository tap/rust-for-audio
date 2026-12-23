"use strict";
// ANCHOR: command
const F = require("./desk/model.js");
try {
  if (process.argv.length !== 3) throw new Error("pass one grouped expression");
  const p = F.plan(F.model(process.argv[2]).snapshot().tree);
  if (p.meta.channels !== 1) throw new Error("probe requires mono");
  console.log(JSON.stringify([0.5,-0.25,0,0].map(x => p.tick([x])[0])));
} catch (e) {
  console.error(e.message);
  process.exitCode = 1;
}
// ANCHOR_END: command
