import io
import unittest
from unittest.mock import patch

import observe


def fixture():
    return ["mode,start_frame,elapsed_ns,applied,pending,completed\n"] + [
        f"rehearse,{i * 64},100,8,1,{1 - i % 2}\n" for i in range(observe.CALLS)
    ]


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
        summary = observe.summarize(io.StringIO("".join(rows)), "rehearse")
        self.assertEqual(summary["above_limit"], 3)
        self.assertEqual(summary["above_period"], 1)
        self.assertEqual(summary["fade_max_ns"], 1333333)
        self.assertEqual(summary["status"], "unqualified")
        self.assertEqual(summary["underruns"], "unknown")

    @patch.dict("os.environ", {}, clear=True)
    @patch("subprocess.run")
    def test_disarmed_before_build(self, run):
        with self.assertRaisesRegex(ValueError, "disarmed"):
            observe.main("capture")
        run.assert_not_called()


if __name__ == "__main__":
    unittest.main()
