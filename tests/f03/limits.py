"""Linux-only fixed F03 replay. Called by run.sh after its pin checks."""

from dataclasses import dataclass, replace
from hashlib import sha256
import os
import re
import signal
import subprocess
import tempfile
import time
from unittest.mock import ANY, call, patch


ADDRESS_SPACE = 512 * 1024**2
MAX_OUTPUT = 8192  # bytes per regular file
STDOUT = "94ca411893f22888056a27c5d271ccc9af3049a8fc93193fba78f68054f3c224"
STDERR = "a0c01cfaabb4641e6dd3ad46e32fe268578ffbfb356575936c1b919db24d35c1"


@dataclass(frozen=True)
class Result:
    expired: bool
    status: int
    out: bytes
    err: bytes


def run(label, *, memory=ADDRESS_SPACE, seconds=10, stall=False):
    command = ["/usr/bin/prlimit", f"--as={memory}", "--cpu=5",
               f"--fsize={MAX_OUTPUT}", "--core=0", "--", "./probe"]
    with tempfile.TemporaryFile(dir=".") as out, tempfile.TemporaryFile(dir=".") as err:
        start = time.monotonic()
        deadline = start + seconds
        with subprocess.Popen(command, env={"LD_LIBRARY_PATH": os.getcwd()},
                              stdin=subprocess.DEVNULL, stdout=out, stderr=err) as child:
            try:
                if stall:
                    child.send_signal(signal.SIGSTOP)
                child.wait(timeout=max(0, deadline - time.monotonic()))
                expired = time.monotonic() >= deadline
            except subprocess.TimeoutExpired:
                expired = True
            finally:
                # Also reap a stopped child if the supervisor is interrupted.
                if child.returncode is None:
                    child.kill()
                    child.wait()
        elapsed = time.monotonic() - start
        out.seek(0)
        err.seek(0)
        result = Result(expired, child.returncode, out.read(MAX_OUTPUT + 1),
                        err.read(MAX_OUTPUT + 1))
        print(f"{label}: status={result.status} elapsed={elapsed:.3f}s "
              f"stdout={len(result.out)} stderr={len(result.err)}")
        return result


def verdict(result):
    if result.expired:
        return "deadline"
    if result.status != 0:
        return "exit"
    if sha256(result.err).hexdigest() != STDERR:
        return "diagnostics"
    rss = re.findall(rb"^peak RSS KiB=([1-9][0-9]{0,6})$", result.out, re.MULTILINE)
    if len(rss) != 1 or int(rss[0]) > ADDRESS_SPACE // 1024:
        return "rss"
    normalized = result.out.replace(b"peak RSS KiB=" + rss[0], b"peak RSS KiB=#")
    if sha256(normalized).hexdigest() != STDOUT:
        return "transcript"
    print(f"definition evidence only, peak RSS KiB={int(rss[0])}")
    return "complete"


def expect(result, expected):
    actual = verdict(result)
    if actual != expected:
        raise RuntimeError(f"expected {expected}, got {actual}: {result!r}")


def test_interrupt():
    with patch("subprocess.Popen") as popen:
        child = popen.return_value.__enter__.return_value
        child.returncode = None
        child.wait.side_effect = [KeyboardInterrupt, -signal.SIGKILL]
        try:
            run("interrupt", stall=True)
        except KeyboardInterrupt:
            if child.method_calls != [call.send_signal(signal.SIGSTOP),
                                      call.wait(timeout=ANY), call.kill(), call.wait()]:
                raise RuntimeError(f"interrupt cleanup: {child.method_calls}")
        else:
            raise RuntimeError("lost supervisor interrupt")


def main():
    test_interrupt()
    good = run("normal")
    expect(good, "complete")
    denied = run("low address space", memory=32 * 1024**2)
    expect(denied, "exit")
    if denied.status != 127 or denied.out or denied.err != (
        b"./probe: error while loading shared libraries: libclang-cpp.so.19.1: "
        b"failed to map segment from shared object\n"
    ):
        raise RuntimeError(f"unexpected loader denial: {denied!r}")
    stalled = run("stopped child", seconds=0.25, stall=True)
    expect(stalled, "deadline")
    if stalled.status != -signal.SIGKILL:
        raise RuntimeError("stalled child was not killed")

    # A successful-looking payload must never override process failure.
    expect(replace(good, status=1), "exit")
    expect(replace(good, expired=True), "deadline")
    expect(replace(good, err=good.err[:-1]), "diagnostics")
    expect(replace(good, out=good.out.replace(b"g2.cpp", b"g1.cpp")), "transcript")
    expect(replace(good, out=good.out[:-1]), "transcript")
    expect(replace(good, out=good.out + b"!"), "transcript")
    expect(replace(good, out=good.out.replace(b"KiB=", b"KiB=-")), "rss")
    expect(run("fresh child"), "complete")
    print("F03 resource checks passed, 2 process denials and 7 altered results rejected")


if __name__ == "__main__":
    main()
