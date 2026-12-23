"""Build a private Fold source tree using the reviewed F07 host as a template."""
import hashlib
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
HOST = ROOT / "tests/f07/desktop"
DESK = ROOT / "book/volume-3/desk"
ASSETS = ("analysis.js", "editor.js", "index.html", "model.js", "style.css")
FILES = ("Cargo.toml", "Cargo.lock", "rust-toolchain.toml", "build.rs", "icons/icon.png")


def prepare(output):
    # Preserve the experiment at its tested paths. If the contract changes,
    # review the new host before adapting its tests and checked tag.
    source = (HOST / "src/main.rs").read_bytes()
    if hashlib.sha256(source).hexdigest() != (
        "cdbf30a1f3d8d2af296f40f4d88e22c12fdd2c7cd7632b1234dcb1d531dda4d5"
    ):
        raise ValueError("unexpected F07 host revision")
    config = json.loads((HOST / "tauri.conf.json").read_bytes())
    config.update(productName="Fold", identifier="org.rustforaudio.fold")
    config["app"]["windows"][0]["title"] = "Fold"
    config["build"]["frontendDist"] = ["../" + name for name in ASSETS]
    rust = source.decode().replace("schema1/registry1", "fold2/registry1")
    rust = rust.replace("schema1/registry2", "schema1/registry1")
    rust = rust.replace("F07 installed policy", "Fold desktop policy")
    # Replace the experiment-specific asset inventory. The test checks
    # exactly the five names embedded in the generated command context.
    rust = rust.replace('"/probe.js",\n                ', '')
    rust = rust.replace('"/editor.js",', '"/analysis.js",\n                "/editor.js",')
    assets = {name: (DESK / name).read_bytes() for name in ASSETS}
    if b"fold2/registry1" not in assets["editor.js"]:
        raise ValueError("editor must request the Fold schema")
    output.mkdir(mode=0o700)
    host = output / "desktop"
    for name, data in assets.items():
        (output / name).write_bytes(data)
    for name in FILES:
        dest = host / name
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes((HOST / name).read_bytes())
    (host / "src").mkdir()
    (host / "src/main.rs").write_text(rust, encoding="utf-8")
    (host / "tauri.conf.json").write_text(json.dumps(config, indent=2), encoding="utf-8")
    print("Prepared", host)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("Pass a new output directory under an existing private directory")
    prepare(Path(sys.argv[1]))
