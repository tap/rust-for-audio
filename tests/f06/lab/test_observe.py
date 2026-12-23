import io
import unittest
from unittest.mock import patch

import observe


def fixture():
    # Each three intervals span exactly 4 ms.
    cadence = (1_333_334, 1_333_333, 1_333_333)
    return ["mode,start_frame,elapsed_ns,applied,pending,completed,entry_interval_ns\n"] + [
        f"rehearse,{i * 64},100,8,1,{1 - i % 2},{cadence[i % 3] if i else 0}\n"
        for i in range(20_000)
    ]


def set_interval(rows, index, ns):
    rows[index] = rows[index].rsplit(",", 1)[0] + f",{ns}\n"


class CaptureTests(unittest.TestCase):
    def test_denials(self):
        rows = fixture()
        for data in [rows[:-1], rows + rows[-1:], rows[:1] + rows[2:4][::-1] + rows[3:]]:
            with self.assertRaises(ValueError):
                observe.summarize(data, "rehearse")
        with self.assertRaises(ValueError):
            observe.summarize(rows, "capture")
        for field, value in enumerate(["capture", "1", "0", "7", "2", "0"]):
            altered = rows[1].strip().split(",")
            altered[field] = value
            with self.assertRaises(ValueError):
                observe.summarize([rows[0], ",".join(altered), *rows[2:]], "rehearse")

    def test_canonical_timing(self):
        for value in ("1_0", "+1", " 1 ", "0001", "0", str(2**64)):
            with self.subTest(value=value), self.assertRaises(ValueError):
                observe.duration(value)

    def test_limits(self):
        rows = fixture()
        for i, ns in enumerate([666666, 666667, 1333333, 1333334], 1):
            rows[i] = rows[i].replace(",100,", f",{ns},")
        set_interval(rows, 5, 1333334)
        summary = observe.summarize(io.StringIO("".join(rows)), "rehearse")
        self.assertEqual(summary["above_limit"], 3)
        self.assertEqual(summary["above_period"], 1)
        self.assertEqual(summary["fade_max_ns"], 1333333)
        self.assertEqual(summary["status"], "unqualified")
        self.assertEqual(summary["underruns"], "unknown")

    def test_pause_and_burst_with_identical_work_and_span(self):
        rows = fixture()
        regular = observe.summarize(rows, "rehearse")
        self.assertEqual(regular["entry_intervals"], {
            "count": 19_999, "span_ns": 26_665_333_333,
            "min_ns": 1_333_333, "max_ns": 1_333_334,
            "below_half_period": 0, "above_two_periods": 0,
        })
        for i, ns in enumerate([3_333_335, 666_666, 666_666, 666_666], 2):
            set_interval(rows, i, ns)
        burst = observe.summarize(rows, "rehearse")
        self.assertEqual(burst.pop("entry_intervals"), {
            "count": 19_999, "span_ns": 26_665_333_333,
            "min_ns": 666_666, "max_ns": 3_333_335,
            "below_half_period": 3, "above_two_periods": 1,
        })
        regular.pop("entry_intervals")
        self.assertEqual(burst, regular)

    def test_interval_boundaries(self):
        rows = fixture()
        for i, ns in enumerate([666_666, 666_667, 2_666_666, 2_666_667], 2):
            set_interval(rows, i, ns)
        summary = observe.summarize(rows, "rehearse")["entry_intervals"]
        self.assertEqual(summary["below_half_period"], 1)
        self.assertEqual(summary["above_two_periods"], 1)

    def test_invalid_intervals(self):
        rows = fixture()[:3]
        for i, ns in [(1, "00"), (1, 1), (2, 0), (2, 99), (2, "+100"), (2, 2**64)]:
            altered = rows.copy()
            set_interval(altered, i, ns)
            with self.subTest(i=i, ns=ns), self.assertRaisesRegex(
                    ValueError, "first interval|positive decimal|overlapping work|invalid timing"):
                observe.summarize(altered, "rehearse")
        with self.assertRaisesRegex(ValueError, "header"):
            observe.summarize([row.rsplit(",", 1)[0] for row in rows], "rehearse")
        # The preceding work takes 101 ns. The current work takes only 100 ns.
        rows[1] = rows[1].replace(",100,", ",101,")
        set_interval(rows, 2, 100)
        with self.assertRaisesRegex(ValueError, "overlapping work at 1"):
            observe.summarize(rows, "rehearse")

    @patch.dict("os.environ", {}, clear=True)
    @patch("subprocess.run")
    def test_disarmed_before_build(self, run):
        with self.assertRaisesRegex(ValueError, "disarmed"):
            observe.main("capture")
        run.assert_not_called()


if __name__ == "__main__":
    unittest.main()
