"""Static candidate inventory for one Linux audit. Never loads the inspected files."""

from hashlib import file_digest, sha256
import json
import os
from pathlib import Path
import re
import subprocess
import sys

CLANG = "libclang-cpp.so.19.1"
LLVM = "libLLVM.so.19.1"
HOST = Path("/usr/lib/x86_64-linux-gnu")


def describe(name, path):
    metadata = subprocess.check_output(
        ["/usr/bin/readelf", "-W", "-d", path], env={"LC_ALL": "C"}, text=True
    )
    tags = re.findall(r"\((NEEDED|SONAME|RPATH|RUNPATH)\).*?\[(.*?)\]", metadata)
    if [v for tag, v in tags if tag == "SONAME"] != [name]:
        raise ValueError(f"unexpected SONAME for {name}")
    with path.open("rb") as stream:
        digest = file_digest(stream, "sha256").hexdigest()
    return dict(file=path.name, sha256=digest, tags=tags, nodelete="NODELETE" in metadata)


def inventory(llvm_root):
    staged = (llvm_root / "../x86_64-linux-gnu").resolve(strict=True)
    pending = {CLANG, LLVM}
    records = {}
    while pending:
        name = min(pending)
        pending.remove(name)
        if not re.fullmatch(r"[A-Za-z0-9_+.-]+", name) or name in {".", ".."}:
            raise ValueError("expected simple library name")
        candidate = llvm_root / "lib" / name if name == CLANG else HOST / name
        path = candidate.resolve(strict=True)
        if path.parent != (staged if name == CLANG else HOST):
            raise ValueError(f"unexpected directory for {name}")
        records[name] = describe(name, path)
        pending.update(dep for tag, dep in records[name]["tags"]
                       if tag == "NEEDED" and dep not in records)
    return records


if __name__ == "__main__":
    if len(sys.argv) != 2 or "CI" in os.environ:
        raise SystemExit("Local audit only. Supply the extracted llvm-19 directory.")
    records = inventory(Path(sys.argv[1]))
    report = json.dumps(records, sort_keys=True, indent=2)
    print(report)
    print(f"{len(records)} candidate libraries, SHA-256 of JSON without trailing newline")
    print(sha256(report.encode()).hexdigest())
