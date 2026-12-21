"""One Linux F03 loader observation. Invoke only via LOADER=1 bash tests/f03/run.sh."""

from hashlib import sha256
import json
import os
from pathlib import Path
import select
import signal
import subprocess
import sys
import tempfile
import time

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parents[1] / "docs/audits/target"))
from inventory import CLANG, HOST, inventory
from limits import ADDRESS_SPACE, MAX_OUTPUT, Result, expect

PIN = "4e153edbe0b550de8421c338f50fb85bfea01895b792b7e9a9d3e5e5c50154b5"
BEGIN = b"F03 begin\n"


def check_pin(records):
    report = json.dumps(records, sort_keys=True, indent=2)
    if sha256(report.encode()).hexdigest() != PIN:
        raise ValueError("candidate inventory")


def identity(path):
    stat = path.stat()
    return str(path), stat.st_dev, stat.st_ino


def expected(root, records):
    check_pin(records)
    staged = root.parent / "x86_64-linux-gnu"
    if staged.resolve(strict=True) != staged:
        raise ValueError("staged directory")
    files = {identity(Path.cwd() / "probe")}
    for name, record in records.items():
        directory = staged if name == CLANG else HOST
        files.add(identity(directory / record["file"]))
    if len(files) != 18:
        raise ValueError("candidate count")
    return files


def check_maps(lines, files):
    executable = set()
    for line in lines:
        _, flags, _, device, inode, *path = line.split(maxsplit=5)
        if "w" in flags and "x" in flags:
            raise ValueError("writable executable")
        if int(inode) == 0:
            if "x" in flags and path not in (["[vdso]"], ["[vsyscall]"]):
                raise ValueError("unknown executable")
            continue
        major, minor = device.split(":")
        entry = path[0], os.makedev(int(major, 16), int(minor, 16)), int(inode)
        if entry not in files:
            raise ValueError("unexpected file")
        if "x" in flags:
            executable.add(entry)
    if executable != files:
        raise ValueError("missing executable")


def capture(files):
    command = ["/usr/bin/prlimit", f"--as={ADDRESS_SPACE}", "--cpu=5",
               f"--fsize={MAX_OUTPUT}", "--core=0", "--", "./probe"]
    deadline = time.monotonic() + 10
    with tempfile.TemporaryFile(dir=".") as err:
        with subprocess.Popen(command, env={"LD_LIBRARY_PATH": os.getcwd()},
                              stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                              stderr=err, bufsize=0) as child:
            try:
                ready, _, _ = select.select([child.stdout], [], [], max(0, deadline - time.monotonic()))
                if not ready or child.stdout.read(len(BEGIN)) != BEGIN:
                    raise RuntimeError("missing start")
                child.send_signal(signal.SIGSTOP)
                while time.monotonic() < deadline:
                    status = os.waitid(os.P_PID, child.pid,
                                       os.WSTOPPED | os.WEXITED | os.WNOHANG | os.WNOWAIT)
                    if status:
                        if status.si_code != os.CLD_STOPPED or status.si_status != signal.SIGSTOP:
                            raise RuntimeError("missed sample")
                        break
                    time.sleep(.001)
                else:
                    raise RuntimeError("stop deadline")
                lines = Path(f"/proc/{child.pid}/maps").read_text().splitlines()
                check_maps(lines, files)
                child.send_signal(signal.SIGCONT)
                child.wait(timeout=max(0, deadline - time.monotonic()))
                rest = child.stdout.read(MAX_OUTPUT + 1)
            finally:
                if child.returncode is None:
                    child.kill()
                    child.wait()
        err.seek(0)
        expect(Result(time.monotonic() >= deadline, child.returncode,
                      BEGIN + rest, err.read(MAX_OUTPUT + 1)), "complete")
    return lines


def rejected(reason, function, *args):
    try:
        function(*args)
    except ValueError as error:
        if str(error) == reason:
            return
        raise
    raise RuntimeError(f"accepted control: {reason}")


def controls(records, files, lines):
    # Edit evidence only, preserving all other fields in each case.
    name = "liblzma.so.5"
    path = str(HOST / records[name]["file"])
    altered = dict(records)
    altered[name] = dict(records[name], sha256="0" * 64)
    rejected("candidate inventory", check_pin, altered)
    i = next(i for i, line in enumerate(lines)
             if line.endswith(path) and "x" in line.split()[1])
    fields = lines[i].split(maxsplit=5)
    for index, replacement, reason in (
        (5, "/unexpected/" + records[name]["file"], "unexpected file"),
        (4, str(int(fields[4]) + 1), "unexpected file"),
        (3, "01:00" if fields[3] != "01:00" else "02:00", "unexpected file"),
        (1, "rwxp", "writable executable"),
    ):
        changed = fields.copy()
        changed[index] = replacement
        rejected(reason, check_maps, lines[:i] + [" ".join(changed)] + lines[i + 1:], files)
    rejected("missing executable", check_maps,
             [line for line in lines if not line.endswith(path)], files)
    rejected("unknown executable", check_maps, lines + ["0-1000 r-xp 0 00:00 0"], files)

    # A second process uses the unchanged trusted build and libraries.
    # Demand the wrong path for a transitive dependency. The parent must
    # refuse the actual mapping, kill the stopped child and reap it.
    wrong = {(p if p != path else "/unexpected/" + records[name]["file"], d, i)
             for p, d, i in files}
    rejected("unexpected file", capture, wrong)
    try:
        os.waitpid(-1, os.WNOHANG)
    except ChildProcessError:
        return
    raise RuntimeError("unreaped child")


if __name__ == "__main__":
    root = Path(sys.argv[1])
    records = inventory(root)
    files = expected(root, records)
    lines = capture(files)
    controls(records, files, lines)
    print("F03 loader sample matched 17 libraries and the worker, 8 controls rejected")
