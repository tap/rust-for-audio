"""Check strace 6.13 -q -f -xx -s 8192 -o calls for the fixed F03 worker."""

from pathlib import Path
import re
import sys

# Isolated Python omits the script directory. Reuse only the trusted local pins.
sys.path.insert(0, str(Path(__file__).resolve().parent))
from limits import Result, verdict


BEGIN = b"F03 begin\n"
END = b"F03 definition checks passed\n"
WRITE = re.compile(rb'write\(([12]), "((?:\\x[0-9a-f]{2})+)", (\d+)\)\s+= (\d+)')
FORBIDDEN = re.compile(rb'(execve(at)?|clone3?|fork|open(at2?)?|creat|memfd_create)\(|PROT_EXEC')


def check(records):
    out, err = bytearray(), bytearray()
    begin = end = None
    for index, line in enumerate(records):
        if FORBIDDEN.search(line) and begin is not None:
            raise ValueError("forbidden event")
        if line.startswith(b"write("):
            match = WRITE.fullmatch(line)
            if not match:
                raise ValueError("incomplete write")
            fd, escaped, count, written = match.groups()
            data = bytes.fromhex(escaped.replace(b"\\x", b"").decode("ascii"))
            if int(count) != len(data) or count != written:
                raise ValueError("short write")
            if fd == b"2":
                err.extend(data)
                continue
            if BEGIN in data:
                if begin is not None or out or data != BEGIN:
                    raise ValueError("start marker")
                begin = index
            if END in data:
                if begin is None or end is not None or not data.endswith(END):
                    raise ValueError("completion marker")
                end = index
            out.extend(data)
        elif line.startswith((b"exit", b"+++")):
            if end is None or index < len(records) - 2:
                raise ValueError("early exit")
    if begin is None or end is None:
        raise ValueError("missing marker")
    if (not re.fullmatch(rb"exit_group\(0\)\s+= \?", records[-2])
            or records[-1] != b"+++ exited with 0 +++"):
        raise ValueError("exit status")
    if verdict(Result(False, 0, bytes(out), bytes(err))) != "complete":
        raise ValueError("worker output")
    return begin, end


def main():
    # A new process or thread is unexpected even during startup.
    rows = [line.split(maxsplit=1) for line in sys.stdin.buffer.read().splitlines()]
    if not rows or any(len(row) != 2 or not row[0].isdigit() or row[0] != rows[0][0]
                       for row in rows):
        raise ValueError("expected one worker")
    records = [row[1] for row in rows]
    begin, end = check(records)
    cases = {
        "start only": [records[begin]],
        "missing start": records[:begin] + records[begin + 1:],
        "missing end": records[:end] + records[end + 1:],
        "duplicate start": records[:begin] + records[begin:begin + 1] + records[begin:],
        "duplicate end": records[:end] + records[end:end + 1] + records[end:],
        "reversed": [records[end], records[begin]] + records[-2:],
        "missing exit": records[:-1],
        "failed exit": records[:-1] + [b"+++ exited with 1 +++"],
        "failed exit_group": records[:-2] + [b"exit_group(1) = ?", records[-1]],
        "open": records[:-2] + [b"openat(AT_FDCWD, 0, O_RDONLY) = -1"] + records[-2:],
        "execute": records[:-2] + [b"mprotect(0, 4096, PROT_EXEC) = -1"] + records[-2:],
    }
    for name, changed in cases.items():
        try:
            check(changed)
        except ValueError:
            continue
        raise RuntimeError(f"accepted trace control: {name}")
    print(f"F03 trace checks passed, {len(cases)} controls rejected")


if __name__ == "__main__":
    main()
