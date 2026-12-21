"""F04 dry run. There is deliberately no native call or publish operation."""

from dataclasses import dataclass, replace
from hashlib import sha256
from io import BytesIO
import os
from pathlib import Path
import platform
import struct
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from zipfile import ZipFile, ZipInfo


BASELINE = frozenset({"fxsr", "sse", "sse2"})
ABI = ("x86_64-unknown-linux-gnu", "ELF64", "little", 8, 8, "SysV C float(float)")
# Virtual paths and bytes for a synthetic, complete read ledger only.
INPUTS = (
    ("/fixture/tool/libclang-cpp.so", b"frontend"),
    ("/fixture/tool/libLLVM.so", b"backend"),
    ("/fixture/resource/include/builtin.h", b"resource"),
    ("/fixture/sdk/include/sample.h", b"sample"),
    ("/fixture/runtime/libc.so", b"runtime"),
)
READS = tuple((name, sha256(data).digest()) for name, data in INPUTS)


@dataclass(frozen=True)
class Trace:
    abi: tuple = ABI
    available: frozenset = BASELINE
    required: frozenset = BASELINE
    mode: str = "strict-f32"
    reads: tuple = READS
    generation: int = 7
    definitions: tuple = ((7, "process"),)
    # External import sets are empty at every stage, including late lowering.
    imports: tuple = (("IR", ()), ("object", ()), ("relocation", ()))
    lookup: str = "eager-local-only"
    entitlement: str = "granted"
    pages: tuple = ("rw-", "r-x", "unmapped")
    writable_alias: bool | None = None
    review: str = "pending"


def denial(t, *, requested_generation):
    if t.abi != ABI or t.mode != "strict-f32":
        return "ABI or floating point"
    if t.required != BASELINE or not BASELINE <= t.available:
        return "CPU"
    if t.reads != READS:
        return "dependency"
    # bool is an int subclass, and 7.0 compares equal to 7.
    if (type(requested_generation) is not int or type(t.generation) is not int
            or t.generation != requested_generation):
        return "generation"
    if (t.definitions != ((requested_generation, "process"),)
            or type(t.definitions[0][0]) is not int):
        return "entry ownership"
    if t.imports != (("IR", ()), ("object", ()), ("relocation", ())):
        return "import"
    if t.lookup != "eager-local-only":
        return "binding"
    if t.entitlement != "granted":
        return "permission"
    if t.pages != ("rw-", "r-x", "unmapped") or t.writable_alias is not False:
        return "protection"
    if t.review != "fixture-only":
        return "review"
    return None  # Synthetic trace matches. This grants no execution authority.


def survey():
    """Read local facts without assuming they qualify any compiler or kernel."""
    with open(sys.executable, "rb") as exe:
        header = exe.read(20)
    flags = [set(line.split()[2:]) for line in Path("/proc/cpuinfo").read_text().splitlines()
             if line.startswith("flags")]
    common = set.intersection(*flags) if flags else set()
    print("host", platform.system(), platform.release(), platform.machine(), platform.libc_ver(),
          "page bytes", os.sysconf("SC_PAGESIZE"))
    print("ELF ident", header[:6].hex(), "machine", int.from_bytes(header[18:], "little"),
          sys.byteorder, "pointer/long", struct.calcsize("P"), struct.calcsize("l"),
          "baseline flags present", sorted(BASELINE & common))
    print("Python", platform.python_version(), sha256(Path(sys.executable).read_bytes()).hexdigest())
    print("native excluded, no reviewed target or observed JIT transitions", flush=True)


ENTRY = "reference.py"
SOURCE_SHA = "9061542a28586ace47b471d2a7625fea0d283c379c891b5afaedfa9926b8a1fc"
PACKAGE_SHA = "793641b782b30b8a78009ac5b8260401bfc988db222f489a3cef19d09519310c"


def archive(files):
    stream = BytesIO()
    with ZipFile(stream, "w") as out:
        for name, data in files.items():
            out.writestr(ZipInfo(name), data)
    return stream.getvalue()


def build(stage):
    entry = stage / ENTRY
    if list(stage.iterdir()) != [entry] or entry.is_symlink() or not entry.is_file():
        raise ValueError("inventory")
    source = entry.read_bytes()
    if sha256(source).hexdigest() != SOURCE_SHA:
        raise ValueError("content")
    return archive({ENTRY: source})


def install(data, destination):
    # Check all archive bytes against an independent fixture pin before parsing.
    if sha256(data).hexdigest() != PACKAGE_SHA:
        raise ValueError("download")
    with ZipFile(BytesIO(data)) as package:
        source = package.read(ENTRY)
    destination.mkdir()
    (destination / ENTRY).write_bytes(source)


class Target(unittest.TestCase):
    def test_generation_types(self):
        def decision(request, generation, owner):
            model = Trace(review="fixture-only", writable_alias=False,
                          generation=generation, definitions=((owner, "process"),))
            return denial(model, requested_generation=request)

        self.assertEqual(decision(None, None, None), "generation")
        for valid, wrong in ((1, True), (7, 7.0), (7, None)):
            with self.subTest(valid=valid, wrong=wrong):
                self.assertIsNone(decision(valid, valid, valid))
                self.assertEqual(decision(wrong, valid, valid), "generation")
                self.assertEqual(decision(valid, wrong, valid), "generation")
                self.assertEqual(decision(valid, valid, wrong), "entry ownership")

    def test_denials(self):
        model = Trace(review="fixture-only", writable_alias=False)
        requested = 7
        self.assertIsNone(denial(model, requested_generation=requested))
        cases = [
            ("ABI or floating point", dict(abi=ABI[:-1] + ("Win64",))),
            ("ABI or floating point", dict(mode="fast-math")),
            ("CPU", dict(available=BASELINE - {"sse2"})),
            ("CPU", dict(required=BASELINE | {"avx"})),
            ("dependency", dict(reads=READS[:-1])),
            ("dependency", dict(reads=READS + (("/tmp/shadow.h", READS[3][1]),))),
            ("dependency", dict(reads=READS[:-1] + ((READS[-1][0], bytes(32)),))),
            ("generation", dict(generation=8)),
            ("generation", dict(generation=6, definitions=((6, "process"),))),
            ("entry ownership", dict(definitions=((6, "process"),))),
            ("entry ownership", dict(definitions=())),
            ("entry ownership", dict(definitions=((7, "process"), (8, "process")))),
            ("import", dict(imports=model.imports[:-1])),
            ("binding", dict(lookup="ambient")),
            ("binding", dict(lookup="lazy")),
            ("permission", dict(entitlement="denied")),
            ("permission", dict(entitlement="unknown")),
            ("protection", dict(pages=("rw-", "rwx", "unmapped"))),
            ("protection", dict(pages=("rw-", "unmapped"))),
            ("protection", dict(pages=("rw-", "r-x", "rw-", "unmapped"))),
            ("protection", dict(writable_alias=True)),
            ("protection", dict(writable_alias=None)),
            ("review", dict(review="pending")),
        ]
        for index, (stage, _) in enumerate(model.imports):
            refs = list(model.imports)
            refs[index] = (stage, ("forbidden_helper",))
            cases.append(("import", dict(imports=tuple(refs))))
        for expected, changes in cases:
            with self.subTest(changes=changes):
                observed = denial(replace(model, **changes), requested_generation=requested)
                self.assertEqual(observed, expected)
        print(len(cases), "target denials checked", flush=True)


class Package(unittest.TestCase):
    def test_offline(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            stage = root / "stage"
            stage.mkdir()
            source = Path(__file__).with_name(ENTRY).read_bytes()
            (stage / ENTRY).write_bytes(source)
            clean = build(stage)
            installed = root / "installed"
            install(clean, installed)
            result = subprocess.run(
                [sys.executable, "-ISB", ENTRY], cwd=installed, env={},
                check=True, capture_output=True, timeout=10,
            )
            self.assertEqual(result.stdout, b"offline only, JIT unavailable 0.25 -0.125 0.0\n")
            self.assertEqual(result.stderr, b"")
            self.assertEqual(list(installed.iterdir()), [installed / ENTRY])
            print("archive bytes", len(clean), "installed bytes", len(source), result.stdout.decode().strip())

    def test_exclusions(self):
        with TemporaryDirectory() as tmp:
            stage = Path(tmp)
            source = Path(__file__).with_name(ENTRY).read_bytes()
            entry = stage / ENTRY
            entry.write_bytes(source)
            clean = build(stage)
            for name in ("hidden.so", "build.log", "notes.html", ".cache", "unknown"):
                planted = stage / name
                planted.write_bytes(b"\x7fELFsynthetic local-only")
                with self.assertRaisesRegex(ValueError, "inventory"):
                    build(stage)
                planted.unlink()
            entry.write_bytes(source + b"# synthetic local-only excerpt\n")
            with self.assertRaisesRegex(ValueError, "content"):
                build(stage)
            entry.unlink()
            entry.symlink_to(Path(__file__).resolve().with_name(ENTRY))
            with self.assertRaisesRegex(ValueError, "inventory"):
                build(stage)
            for data in (clean[:-1] + b"X", archive({ENTRY: source, "extra": b"local-only"})):
                with self.assertRaisesRegex(ValueError, "download"):
                    install(data, stage / "unexpected")
                self.assertFalse((stage / "unexpected").exists())


if __name__ == "__main__":
    survey()
    unittest.main(verbosity=2)
