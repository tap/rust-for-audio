# F04 · Generation types

**AUD-TGT-C01 (also AUD-TARGET-04) · R5 · IV.20–22 · partial V14.**
At base `462b356c59ab073cf030c48d78e64d4cfcc3914a` the synthetic
checker accepted three missing IDs (`None`). It also accepted replacing
any single ID of a matching triple of ones with `True`, or any one of
three sevens with `7.0`. Python's
[numeric comparisons](https://docs.python.org/3.12/library/stdtypes.html#numeric-types-int-float-complex)
allow equal values across types.

[preflight.py](preflight.py) now requires exact built-in integers for
the request, trace generation and sole definition owner. The request
and trace checks precede the owner check. There is no conversion,
counter range, exhaustion or reuse rule in this dry run.

From the repository root in Bash after selecting CPython 3.12.14
(locally `source ../pr-reviews/env.sh`), run these offline.

```bash
sha256sum tests/f04/{preflight,reference}.py
python -ISB tests/f04/preflight.py
```

2026-12-21 UTC, Debian 13 x86-64, Linux 6.18.64, glibc 2.41.
Preflight SHA-256 `5f330dae1dda95bd9d17c5a5102a3e64526aea119f8c5470d72d17cf29be30eb`.
All four tests passed. In addition to the original 26 denials, the
identity test rejected all missing together and each of the three
substitutions in each position, ten denials in all. Integer controls
passed. Interpreter, reference and archive hashes and byte counts
matched the [original package experiment](README.md). The original
three-test count and script digest describe the earlier snapshot.
No new native, deployment or release evidence. Target admission
remains closed.
