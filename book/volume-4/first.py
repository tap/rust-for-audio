"""Reference entry point. Python 3.12, no compiler."""
from pathlib import Path

# ANCHOR: first
text = Path("start.expr").read_bytes()
if text != b"(gain(4)|delay(2))\n":
    raise SystemExit("The starting expression changed.")
x = [0.5, -0.25, 0, 0]
scaled = [v * 4 / 8 for v in x]
y = [0.0, 0.0] + scaled
if y[:4] != [0.0, 0.0, 0.25, -0.125] or y[4:] != [0, 0]:
    raise SystemExit("Wrong reference trace.")
print("reference", y[:4], "tail", y[4:])
# ANCHOR_END: first
