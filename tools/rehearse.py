"""Local rehearsal only. The expected identity and digest come from outside the bundle."""
import hashlib
import json
from pathlib import Path
import sys


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def verify(root, origin, revision, record_digest):
    record = root / "evidence.json"
    if origin != "clean-rebuild" or digest(record) != record_digest:
        raise ValueError("unapproved build or record")
    evidence = json.loads(record.read_bytes())
    if evidence["dirty"] or evidence["commit"] != revision:
        raise ValueError("unapproved revision")
    files = {}
    for path in root.rglob("*"):
        if path.is_symlink():
            raise ValueError("unexpected link")
        if path.is_file() and path != record:
            files[str(path.relative_to(root))] = digest(path)
    if not files or files != evidence["outputs"]:
        raise ValueError("extra, missing or changed output")


if __name__ == "__main__":
    directory, origin, revision, expected = sys.argv[1:]
    verify(Path(directory), origin, revision, expected)
    print("Rehearsal passed. Nothing published.")
