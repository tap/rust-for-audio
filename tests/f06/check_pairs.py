"""Offline consistency review of F06 summaries, independent of the runner."""

from pathlib import Path
import re
import sys

LIMIT = 666_666
PERIOD = 1_333_333


def require(ok, what):
    if not ok:
        raise ValueError(what)


def counters(line, names):
    pattern = " ".join(name + "=([0-9]+)" for name in names.split())
    match = re.fullmatch(pattern, line)
    require(match, names)
    return tuple(map(int, match.groups()))


def tail(line, label, n):
    require(line.startswith(label + " "), label)
    size, median, p99, p999, peak, excess, overruns = counters(
        line[len(label) + 1:], "n median_ns p99_ns p999_ns max_ns excess overruns"
    )
    require(size == n and 0 <= overruns <= excess <= n, label)
    require(0 < median <= p99 <= p999 <= peak, label)
    # In sorted order, exactly the last count samples exceed a threshold.
    for rank, ns in ((n // 2, median), (99 * n // 100, p99),
                     (999 * n // 1000, p999), (n, peak)):
        for threshold, count in ((LIMIT, excess), (PERIOD, overruns)):
            require((ns > threshold) == (rank > n - count), label)
    return peak, excess, overruns


def check(text, loaded):
    profile, unknown, empty, first, calls, fades, verdict, process, group = text.splitlines()
    require(profile == "synthetic mono 48000 Hz frames=64 cap=8 period_ns=1333333 "
            "limit_ns=666666 calls=20000 required_fades=10000", "profile")
    require(unknown == "device_underruns=unknown allocation_count=unknown free_count=unknown",
            "counter scope")
    tail(empty, "empty_timer", 1000)
    use = re.fullmatch(
        r"first_ns=([0-9]+) inspected=160000 applied=160000 late=0 stale=0 future=0 "
        r"pending=1 retirement_full=5000 reply_full=5000 latest_peak=0\.24927042", first
    )
    peak, excess, overruns = tail(calls, "callbacks", 20000)
    fade_peak, fade_excess, fade_overruns = tail(fades, "completed_fades", 10000)
    require(use and 0 < int(use[1]) <= fade_peak <= peak, "first callback and fade")
    # First use is a completed fade. Distinct observations above the
    # same threshold need distinct slots in that tail.
    first_ns = int(use[1])
    for threshold, count, fade_count in (
        (LIMIT, excess, fade_excess), (PERIOD, overruns, fade_overruns)
    ):
        if threshold < first_ns < fade_peak:
            require(fade_count >= 2, "first and maximum fade")
        if peak > max(threshold, fade_peak):
            require(count > fade_count, "non-fade maximum")
    require(0 <= overruns - fade_overruns <= excess - fade_excess <= 10000, "non-fades")
    result, code = ("Err(Headroom)", 2) if peak > LIMIT else ("Ok(())", 0)
    require(verdict == f"synthetic_screen={result} live=unqualified", "verdict")
    status, wall, *_ = counters(process, "exit wall_ns user_us system_us voluntary involuntary")
    require(status == code and wall >= peak, "process")
    keys = "usage_usec nr_periods nr_throttled throttled_usec"
    values = counters(group, keys + (" worker0_ns worker1_ns" if loaded else ""))
    require(all(values[4:]), "worker activity")
    return peak, excess, overruns


def review(directory):
    for i in range(1, 5):
        a, b = (check((directory / f"{i}{mode}.txt").read_text(), mode == "B")
                for mode in "AB")
        print(f"pair={i} A={a} B={b} delta_max_ns={b[0] - a[0]:+d}")


if __name__ == "__main__":
    review(Path(sys.argv[1]))
