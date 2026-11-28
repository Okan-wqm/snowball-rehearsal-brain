"""tohum/13 "Zincir kırığı" (E637): ``loop.integration``, ``brain/integration``'s head against the commit the
ledger names, on ledgers written by ``ledger.append``.

- ``named``: ``ledger.serial.integration_tip``'s row; a ledger that names none is ``integration_unnamed``, an
  unreadable one is refused with ``ledger.serial``'s reasons;
- a ``cut``, ``merge`` or ``revert`` row: the head is the named commit or ``head_not_named``; no object is read
  (``reasons`` takes none); a second commit of a revert's shape (the same parents and tree) is not the one a
  revert row's ``head_sha`` names.
"""

from __future__ import annotations

import os
import sys
import unittest

REFEREE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, REFEREE)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import git_store as S  # noqa: E402
from loop import integration as IG  # noqa: E402
from loop.pulled import PulledError  # noqa: E402
from test_revert_drill import ledger_with, row  # noqa: E402
from test_serial import START, cut, merge  # noqa: E402


class History:
    """A base, a candidate, their merge ``M``, the revert commit ``R`` on ``M`` and the head, ``R``'s merge."""

    def __init__(self):
        self.objects: dict = {}
        self.before = S.store_tree({"a": b"1\n"}, self.objects)
        self.after = S.store_tree({"a": b"2\n"}, self.objects)
        self.base = S.commit(self.objects, self.before, b"base\n")
        self.candidate = S.commit(self.objects, self.after, b"candidate\n", (self.base,))
        self.merge = S.commit(self.objects, self.after, b"merge\n", (self.base, self.candidate))
        self.revert = S.commit(self.objects, self.before, b"revert\n", (self.merge,))
        self.head = S.commit(self.objects, self.before, b"merge of the revert\n", (self.merge, self.revert))
        self.read: list = []

    def commit(self, tree: str, *parents: str) -> str:
        return S.commit(self.objects, tree, b"other\n", parents)

    def source(self, sha: str):
        self.read.append(sha)
        return self.objects[sha]


class Named(unittest.TestCase):
    def test_the_row_of_ledger_serial(self):
        ledger = ledger_with([START, cut("k", "1" * 40), merge("c1", "2" * 40)])
        self.assertEqual(IG.named(ledger), {"row_id": "c1", "kind": "merge", "sha": "2" * 40})

    def test_a_ledger_that_names_none(self):
        with self.assertRaises(PulledError) as ctx:
            IG.named(ledger_with([START]))
        self.assertEqual(ctx.exception.reasons, ["integration_unnamed"])

    def test_an_unreadable_ledger_is_refused_with_its_reasons(self):
        with self.assertRaises(PulledError) as ctx:
            IG.named(ledger_with([cut("k", "1" * 40), row("x", "events", "nope", {})]))
        self.assertTrue(ctx.exception.reasons)
        self.assertNotEqual(ctx.exception.reasons, ["integration_unnamed"])


class Head(unittest.TestCase):
    def setUp(self):
        self.h = History()

    def tip(self, kind: str, sha: str) -> dict:
        return {"row_id": "r", "kind": kind, "sha": sha}

    def test_a_cut_or_merge_row_names_the_head_itself(self):
        # a revert row's ``sha`` is its ``head_sha`` (26f:78-79): compared as a merge row's is
        for kind in ("cut", "merge", "revert"):
            with self.subTest(kind=kind):
                self.assertEqual(IG.reasons(self.tip(kind, self.h.merge), self.h.merge), [])
                # the commit after it (the gate's own revert too) is not the commit the row names
                self.assertEqual(IG.reasons(self.tip(kind, self.h.merge), self.h.head), ["head_not_named"])
                self.assertEqual(IG.reasons(self.tip(kind, self.h.merge), self.h.base), ["head_not_named"])

    def test_a_revert_row_names_the_head_its_revert_left(self):
        h = self.h
        named = self.tip("revert", h.head)
        self.assertEqual(IG.reasons(named, h.head), [])
        # every other commit, of whatever shape, is not the one named: the ids are compared, no object is read
        for name, head in (("still the reverted merge", h.merge),
                           ("the revert commit pushed without its pull request", h.revert),
                           ("a commit after the revert's merge", h.commit(h.before, h.head)),
                           ("another merge of the same revert commit on the same merge, with the same tree",
                            S.commit(h.objects, h.before, b"another merge of the revert\n", (h.merge, h.revert)))):
            with self.subTest(name):
                self.assertEqual(IG.reasons(named, head), ["head_not_named"])
        with self.assertRaises(TypeError):  # no object source is taken: nothing of the head's history is judged
            IG.reasons(named, h.head, h.source)


if __name__ == "__main__":
    unittest.main()
