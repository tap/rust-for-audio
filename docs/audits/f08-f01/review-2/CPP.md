# Experienced C++ reader new to Rust and Cargo

2026-12-21 UTC. Compared both clean candidates against RFC `b0bd5fff55b6a4db9c4a751f248c625979270ccf` and their respective earlier heads `8d1416b` and `393fde4`.

## PR #5 · F08 · revise

`4d60d3ce306129eddfc64506f9b39821007d4d93`

**F08-CPP-01 · High · criterion met.** Inspected `tools/proof.py:77–111` and `tools/test_proof.py:96–101`. The whole file must fit the G2 anchor. Both compilations check the binding, move and rejected print against relative byte ranges. In a disposable archive with Python 3.12.14 and Rust 1.88.0, I observed `check_diagnostic` pass the supplied fixture and reject hidden setup despite its single E0382 at line 6 column 15.

**F08-CPP-02 · Low · partially met.** Inspected `book/volume-1/src/gain.md:42–53` and `tools/proof.py:136–140`. The comparison counts one complete assignment but replaces every matching right-hand side. I evaluated that comparison independently. It accepted the supplied pair and rejected a clone. It also accepted **two** added ampersands. After the final print add `let samples = 1; let _tail = samples;` to G2 and `let samples = 1; let _tail = &samples;` to G3. Source and G2 checks passed. G3 passed `rustc --edition=2024 --emit=metadata`. Insert one byte at the verified move and require this pair to fail while the supplied pair passes. Full repair execution, publishing and learner trials were outside this probe.

## PR #6 · F01 · ready for owner review

`5fd1a3963afd4585dc28c222227b7c04b476828e`

No earlier CPP findings. I verified the pin, both fixture hashes and `bash -n tests/f01/run.sh`. Inspected `tests/f01/README.md:22–41` and `tests/f01/native.cpp:154–201`. The investigator can distinguish the bounded schedule trace from unchanged audio and follow ownership through each call. No native build ran. Reader authorization and Rust bridge instruction remain separate gates.

## PR #5 follow-up · ready for owner review

`8723792325c5b69509c0a2260a3e0279e3c29c73` · 2026-12-21 UTC

**F08-CPP-01 and F08-CPP-02 · criteria met.** Inspected `tools/proof.py:89–116,141–148` and `tools/test_proof.py:177–183`. G2 retains both span checks and pins the reviewed body digest. G3 inserts one byte at offset 66. My independent in-memory comparison accepted the supplied pair and rejected both the clone and double edit. The double edit also failed the digest. No follow-up compilation or suite replay.
