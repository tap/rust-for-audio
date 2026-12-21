"""Synthetic F04 lifecycle. IDs and labels only. No addresses or code."""

from dataclasses import dataclass, replace
import unittest


@dataclass(frozen=True)
class Page:
    owner: int
    number: int
    protection: str
    writable_alias: bool | None


@dataclass(frozen=True)
class Report:
    entry_owner: int
    binding: str
    imports: tuple
    permitted: bool | None
    writing: Page
    sealed: Page


@dataclass
class Reservation:
    number: int
    phase: str = "pending"
    borrower: object | None = None


def mapping(owner, number, page, protection):
    return (type(page) is Page and type(page.owner) is int and page.owner == owner
            and type(page.number) is int and page.number == number
            and page.protection == protection and page.writable_alias is False)


class Ledger:
    """One symbolic 4 KiB page and initialized state per reservation."""
    def __init__(self):
        self.latest = 0
        self.active = None
        self.stopped = False
        self.owners = {}

    def request(self):
        if self.stopped:
            return None
        self.latest += 1  # Even a rejected request supersedes pending work.
        if len(self.owners) >= 3:
            return None
        self.owners[self.latest] = Reservation(100 + self.latest)
        return self.latest

    def finish(self, job, report):
        if type(job) is not int or job not in self.owners:
            return "job"
        item = self.owners[job]
        if item.phase != "pending":
            return "duplicate"
        item.phase = "retired"  # Even denied work occupies capacity until cleanup.
        if self.stopped or job != self.latest:
            return "stale"
        if type(report) is not Report:
            return "missing"
        if type(report.entry_owner) is not int or report.entry_owner != job:
            return "owner"
        if report.binding != "eager-local-complete" or report.imports != ():
            return "binding"
        if report.permitted is not True:
            return "permission"
        if not (mapping(job, item.number, report.writing, "rw-")
                and mapping(job, item.number, report.sealed, "r-x")):
            return "mapping"
        if self.active is not None:
            self.owners[self.active].phase = "retired"
        self.active = job
        item.phase = "active"
        return "selected"

    def borrow(self, page):
        if self.active is None:
            return None
        item = self.owners[self.active]
        if not mapping(self.active, item.number, page, "r-x"):
            self.stop()
            return None
        if item.borrower is not None:
            return None
        item.borrower = object()
        return item.borrower

    def give_back(self, job, token):
        if type(job) is not int or job not in self.owners or token is None:
            return False
        item = self.owners[job]
        if token is not item.borrower:
            return False
        item.borrower = None
        return True

    def stop(self):
        self.stopped = True
        if self.active is not None:
            self.owners[self.active].phase = "retired"
            self.active = None

    def cleanup(self, job, event, *, removal_reviewed=None):
        if type(job) is not int or job not in self.owners:
            return False
        item = self.owners[job]
        order = {"retired": "quiesced", "quiesced": "destroyed",
                 "destroyed": "finalized", "finalized": "unbound", "unbound": "removed"}
        if item.borrower is not None or item.phase not in order or event != order[item.phase]:
            return False
        if event == "removed":
            if removal_reviewed is not True:
                return False
            del self.owners[job]
        else:
            item.phase = event
        return True


def complete(job):
    page = Page(job, 100 + job, "rw-", False)
    return Report(job, "eager-local-complete", (), True, page, replace(page, protection="r-x"))


class TestLedger(unittest.TestCase):
    def test_cold_denials(self):
        good = complete(1)
        cases = [
            ("owner", replace(good, entry_owner=value)) for value in (2, True, 1.0)
        ] + [
            ("binding", replace(good, binding=state)) for state in ("pending", "failed", "lazy")
        ] + [
            ("missing", None),
            ("binding", replace(good, imports=("helper",))),
            ("permission", replace(good, permitted=None)),
            ("permission", replace(good, permitted=False)),
            ("permission", replace(good, permitted=1)),
        ]
        for stage in ("writing", "sealed"):
            cases.append(("mapping", replace(good, **{stage: None})))
            page = getattr(good, stage)
            for change in (dict(owner=2), dict(owner=True), dict(number=102),
                           dict(number=101.0), dict(protection="rwx"),
                           dict(writable_alias=True), dict(writable_alias=None)):
                cases.append(("mapping", replace(good, **{stage: replace(page, **change)})))
        for reason, bad in cases:
            with self.subTest(bad=bad):
                ledger = Ledger()
                self.assertEqual(ledger.finish(ledger.request(), bad), reason)
                self.assertIsNone(ledger.active)
                self.assertIsNone(ledger.borrow(good.sealed))
                self.assertEqual(ledger.owners[1].phase, "retired")

    def test_failed_replacement(self):
        ledger = Ledger()
        a, report = ledger.request(), complete(1)
        self.assertEqual(ledger.finish(True, report), "job")
        self.assertEqual(ledger.finish(a, report), "selected")
        token = ledger.borrow(report.sealed)
        self.assertIsNotNone(token)
        b = ledger.request()
        self.assertEqual(ledger.finish(b, replace(complete(b), permitted=False)), "permission")
        self.assertEqual(ledger.finish(b, complete(b)), "duplicate")
        self.assertEqual(ledger.active, a)
        self.assertTrue(ledger.give_back(a, token))
        self.assertIsNotNone(ledger.borrow(report.sealed))
        self.assertFalse(ledger.give_back(a, token))

    def test_late_completion_and_retention(self):
        ledger = Ledger()
        a = ledger.request()
        self.assertEqual(ledger.finish(a, complete(a)), "selected")
        token = ledger.borrow(complete(a).sealed)
        b, c = ledger.request(), ledger.request()
        self.assertEqual(ledger.finish(c, complete(c)), "selected")
        self.assertEqual(ledger.finish(b, complete(b)), "stale")
        self.assertEqual(ledger.active, c)
        self.assertIsNone(ledger.request())
        self.assertFalse(ledger.cleanup(c, "quiesced"))
        self.assertFalse(ledger.cleanup(a, "quiesced"))
        self.assertFalse(ledger.give_back(c, token))
        self.assertTrue(ledger.give_back(a, token))
        for step in ("quiesced", "destroyed", "finalized", "unbound"):
            self.assertFalse(ledger.cleanup(a, "removed", removal_reviewed=True))
            self.assertTrue(ledger.cleanup(a, step))
            self.assertFalse(ledger.cleanup(a, step))
        for review in (None, False, 1):
            self.assertFalse(ledger.cleanup(a, "removed", removal_reviewed=review))
            self.assertIsNone(ledger.request())
        self.assertTrue(ledger.cleanup(a, "removed", removal_reviewed=True))
        self.assertFalse(ledger.cleanup(a, "removed", removal_reviewed=True))
        self.assertEqual(ledger.request(), 8)  # Requests 4 through 7 exceeded capacity.

    def test_rejected_request_supersedes_pending(self):
        ledger = Ledger()
        a = ledger.request()
        self.assertEqual(ledger.finish(a, complete(a)), "selected")
        b, c = ledger.request(), ledger.request()
        self.assertIsNone(ledger.request())
        self.assertEqual(set(ledger.owners), {a, b, c})
        self.assertEqual(ledger.finish(c, complete(c)), "stale")
        self.assertEqual(ledger.finish(b, complete(b)), "stale")
        self.assertEqual(ledger.active, a)
        for step in ("quiesced", "destroyed", "finalized", "unbound", "removed"):
            self.assertTrue(ledger.cleanup(c, step, removal_reviewed=True))
        self.assertEqual(ledger.request(), 5)

    def test_stop(self):
        ledger = Ledger()
        a = ledger.request()
        self.assertEqual(ledger.finish(a, complete(a)), "selected")
        b = ledger.request()
        self.assertFalse(ledger.cleanup(b, "quiesced"))
        ledger.stop()
        self.assertIsNone(ledger.active)
        self.assertIsNone(ledger.request())
        self.assertEqual(ledger.finish(b, complete(b)), "stale")
        self.assertTrue(ledger.cleanup(a, "quiesced"))
        self.assertTrue(ledger.cleanup(b, "quiesced"))

    def test_lost_protection(self):
        for change in (dict(writable_alias=True), dict(writable_alias=None),
                       dict(number=102), dict(protection="rw-")):
            ledger = Ledger()
            self.assertEqual(ledger.finish(ledger.request(), complete(1)), "selected")
            self.assertIsNone(ledger.borrow(replace(complete(1).sealed, **change)))
            self.assertTrue(ledger.stopped)
            self.assertIsNone(ledger.borrow(complete(1).sealed))


if __name__ == "__main__":
    unittest.main(verbosity=2)
