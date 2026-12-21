"""AUD-RT06-PAIR-01 · run without launching an observer or load."""

from pathlib import Path
import unittest

from check_pairs import check


class PairControls(unittest.TestCase):
    def test_preserved_outcomes(self):
        folder = Path(__file__).with_name("paired-observation")
        clean = (folder / "2A.txt").read_text()
        rejected = (folder / "4B.txt").read_text()
        self.assertEqual(check(clean, False), (144292, 0, 0))
        self.assertEqual(check(rejected, True), (6022752, 6, 4))
        single = (folder / "3B.txt").read_text()
        self.assertEqual(check(single, True), (2892573, 3, 1))
        with self.assertRaisesRegex(ValueError, "first and maximum fade"):
            check(single.replace("first_ns=769", "first_ns=2000000"), True)
        for damaged in (
            clean.splitlines()[6],
            clean + rejected.splitlines()[6],
            clean.replace("frames=64", "frames=128"),
            clean.replace("first_ns=896", "first_ns=0"),
            clean.replace("n=10000", "n=9999"),
            clean.replace("p99_ns=24", "p99_ns=75"),
            clean.replace("Ok(())", "Err(Headroom)"),
            clean.replace("exit=0", "exit=2"),
        ):
            with self.subTest(log=damaged), self.assertRaises(ValueError):
                check(damaged, False)
        for damaged in (
            rejected.replace("excess=6", "excess=0"),
            rejected.replace("overruns=4", "overruns=7"),
            rejected.replace("worker0_ns=56408441", "worker0_ns=0"),
        ):
            with self.subTest(log=damaged), self.assertRaises(ValueError):
                check(damaged, True)


if __name__ == "__main__":
    unittest.main()
