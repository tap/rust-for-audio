"""Check the fixed Debian worker's loader traffic. Use INPUTS=1 via run.sh."""

from contextlib import redirect_stdout
import os
from pathlib import Path
import re
import subprocess
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from loader import expected, rejected
from inventory import CLANG, HOST, LLVM, inventory
from trace_check import WRITE, check


CACHE = Path("/etc/ld.so.cache")
INTERP = Path("/lib64/ld-linux-x86-64.so.2")
HEX = rb"(?:\\x[0-9a-f]{2})+"
OPEN = rb'openat\(AT_FDCWD<(' + HEX + rb')>, "(' + HEX + rb')", O_RDONLY\|O_CLOEXEC\) = '
MAP = rb'mmap\((?:NULL|0x[0-9a-f]+), \d+, PROT_READ'
SUCCESS = rb'\) = 0x[0-9a-f]+'


def escaped(path):
    return "".join(f"\\x{b:02x}" for b in os.fsencode(path)).encode()


def manifest(root):
    records = inventory(root)
    expected(root, records)  # Require the same 17-file inventory as LOADER.
    pairs = {escaped(CACHE): (CACHE.name, escaped(CACHE))}
    for name, record in records.items():
        parent = root.parent / HOST.name if name == CLANG else HOST
        target = parent / record["file"]
        base = Path.cwd() if name in (CLANG, LLVM) else Path("/lib") / HOST.name
        request = INTERP if name == INTERP.name else base / name
        if request.resolve(strict=True) != target:
            raise ValueError("library path")
        if request != INTERP:  # The kernel loads the interpreter during execve.
            pairs[escaped(request)] = name, escaped(target)
    return pairs


def verify(records, pairs):
    begin, _ = check(records)
    probe = re.escape(escaped("./probe"))
    if not re.fullmatch(rb'execve\("' + probe + rb'", \["' + probe
                        + rb'"\], 0x[0-9a-f]+ /\* 1 var \*/\) = 0', records[0]):
        raise ValueError("worker launch")
    pending = pairs.copy()
    active = None
    for i, line in enumerate(records[1:-2], 1):
        anon = rb'\|PROT_WRITE, MAP_PRIVATE(\|MAP_FIXED)?\|MAP_ANONYMOUS, -1, 0'
        if re.fullmatch(MAP + anon + SUCCESS, line):
            continue
        if re.fullmatch(rb'mprotect\(0x[0-9a-f]+, \d+, PROT_(READ|NONE)\) = 0', line):
            continue
        if i >= begin:
            if not line.startswith(b"write("):
                raise ValueError("late event")
            continue
        if re.fullmatch(OPEN + rb'-1 ENOENT \(No such file or directory\)', line):
            continue
        opened = re.fullmatch(OPEN + rb'3<(' + HEX + rb')>', line)
        if opened:
            cwd, request, actual = opened.groups()
            if active or cwd != escaped(Path.cwd()) or request not in pending:
                raise ValueError("unexpected open")
            name, active = pending.pop(request)
            if actual != active:
                raise ValueError("descriptor path")
            fd = rb'3<' + re.escape(active) + rb'>'

            def mapping(access=b"", flags=b""):
                return (MAP + re.escape(access + b", MAP_PRIVATE" + flags) + rb', '
                        + fd + rb', (?:0|0x[0-9a-f]+)' + SUCCESS)

            # The cache is mapped directly. Only libc uses two extra preads.
            sequence = [rb'read\(0x3, 0x[0-9a-f]+, 0x340\)\s+= 0x340']
            if name == "libc.so.6":
                sequence += [rb'pread64\(0x3, 0x[0-9a-f]+, 0x348, 0x40\)\s+= 0x348'] * 2
            first, fixed = b"|MAP_DENYWRITE", b"|MAP_FIXED|MAP_DENYWRITE"
            writable = mapping(b"|PROT_WRITE", fixed)
            if name == CACHE.name:
                sequence = [mapping()]
            elif name in (CLANG, LLVM):
                sequence += [mapping(b"|PROT_EXEC", first), writable]
            else:
                sequence += [mapping(flags=first), mapping(b"|PROT_EXEC", fixed),
                             mapping(flags=fixed), writable]
            sequence.append(rb'close\(' + fd + rb'\)\s+= 0')
            continue
        if not active:
            raise ValueError("unaccounted event")
        if not re.fullmatch(sequence.pop(0), line):
            raise ValueError("descriptor event")
        if not sequence:
            active = None
    if pending or active:
        raise ValueError("missing input or close")
    return begin


def controls(records, pairs, begin):
    i = next(i for i, line in enumerate(records) if escaped("/lib/x86_64-linux-gnu/libc.so.6") in line
             and b'= 3<' in line)
    wrong = escaped("/unexpected/libc.so.6")
    for original, replacement, reason in (
        (escaped("/lib/x86_64-linux-gnu/libc.so.6"), wrong, "unexpected open"),
        (escaped(HOST / "libc.so.6"), wrong, "descriptor path"),
    ):
        changed = records.copy()
        changed[i] = records[i].replace(original, replacement, 1)
        rejected(reason, verify, changed, pairs)
    cache = next(i for i, line in enumerate(records) if escaped(CACHE) in line)
    rejected("missing input or close", verify, records[:cache] + records[cache + 3:], pairs)
    for j, original, replacement in (
        (cache + 1, escaped(CACHE), wrong),
        (cache + 2, escaped(CACHE), wrong),
        (cache + 1, b"MAP_PRIVATE", b"MAP_PRIVATE|MAP_ANONYMOUS"),
        (cache + 1, b"PROT_READ", b"PROT_READ|PROT_WRITE|PROT_EXEC"),
    ):
        changed = records.copy()
        changed[j] = records[j].replace(original, replacement)
        rejected("descriptor event", verify, changed, pairs)
    read = records[i + 1]
    for edit in ([], [read.replace(b"0x3,", b"0x4,")], [read, read]):
        rejected("descriptor event", verify, records[:i + 1] + edit + records[i + 2:], pairs)
    rejected("late event", verify, records[:begin + 1] + [read] + records[begin + 1:], pairs)
    rejected("late event", verify, records[:-2] + [read] + records[-2:], pairs)


def compare(records, out, err):
    streams = {b"1": bytearray(), b"2": bytearray()}
    for record in records:
        if match := WRITE.fullmatch(record):
            fd, escaped_bytes, _, _ = match.groups()
            streams[fd].extend(bytes.fromhex(escaped_bytes.replace(b"\\x", b"").decode("ascii")))
    if streams[b"1"] != out or streams[b"2"] != err:
        raise ValueError("output mismatch")


def capture():
    command = ["/usr/bin/timeout", "-k", "2", "10", "/usr/bin/prlimit", "--as=536870912",
               "--cpu=5", "--fsize=1048576", "--core=0", "--", "/usr/bin/strace", "-q",
               "-f", "-xx", "-y", "-s", "8192", "-o", "calls", "-E", "LD_LIBRARY_PATH=" + os.getcwd(),
               "-e", "trace=%process,open,openat,openat2,creat,mmap,mprotect,pkey_mprotect,"
               "memfd_create,write,read,pread64,readv,preadv,preadv2,close",
               "-e", "raw=read,pread64", "./probe"]
    with open("out", "wb") as out, open("err", "wb") as err:
        subprocess.run(command, env={}, stdin=subprocess.DEVNULL, stdout=out, stderr=err, check=True)
    rows = [line.split(maxsplit=1) for line in Path("calls").read_bytes().splitlines()]
    if not rows or any(len(row) != 2 or not row[0].isdigit() or row[0] != rows[0][0] for row in rows):
        raise ValueError("expected one worker")
    records = [line for _, line in rows]
    for number, path in ((b"1", "out"), (b"2", "err")):
        prefix = b"write(" + number
        tag = prefix + b"<" + escaped(Path.cwd() / path) + b">"
        records = [prefix + line[len(tag):] if line.startswith(tag) else line for line in records]
    return records


if __name__ == "__main__":
    pairs = manifest(Path(sys.argv[1]))
    records = capture()
    begin = verify(records, pairs)
    out, err = Path("out").read_bytes(), Path("err").read_bytes()
    compare(records, out, err)
    rejected("output mismatch", compare, records, out + b"x", err)
    rejected("output mismatch", compare, records, out, err + b"x")
    with redirect_stdout(None):
        controls(records, pairs, begin)
    print("F03 startup matched 16 libraries and the cache, 14 controls rejected")
