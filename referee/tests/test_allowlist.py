"""Test 55 (tohum/26h, tohum/26j "İzin listesi, MF9"; P1 MF9): ``gate.allowlist``, the allowlist of organ
definitions and its ``accept`` rows.

What is proven, each by the test named for it:

- test 55 itself (``Test55``): the candidate of an organ whose definition hash is in no ``accept`` row is
  refused; once the row of that organ and hash is written the same package, with the same definitions, is
  allowed; the hash the package states changes neither answer (absent, the true one, a listed one, another
  organ's, not a hash at all);
- the list (``Listed``): only ``part: accept`` rows are read; the list is of ``(organ_id, definition_sha256)``
  pairs; an accept row of another kind or payload shape (run ids that are not exactly one among them), and rows
  that are no list of objects, list nothing (``Unusable``);
- the decision (``Decision``): every named organ is judged, in the package's order; an organ the accepted SHA
  does not hold; a package naming no organ; any byte, path or entry word of the definition changes the hash
  compared; a hash listed for another organ does not allow; package and definitions of other shapes;
- the entry request (``Request``): exactly ``{organ_ids}``;
- the rows (``Rows``): the row's fields; the hash is computed, the SHA and the one run id are the entry's; an
  entry made twice writes once, a changed definition writes again; every unusable input gives no row for any
  organ; the SHA is judged only when a row is written, the run id whenever the entry names an organ (``RunId``);
  the rows are ledger rows
  ``ledger.schema`` takes, chained by the cycle's own plan.

The wiring, from the entry request to the written row:

- ``çek`` (``Entry``, ``loop.cek.assemble``): the brain commit's ``accept.json`` reaches ``pulled`` with the
  commit and the run id handed in; no request is an entry of no organ; a request of another form, of a path that
  is no file, or naming an id the commit holds no organ of refuses the assembly;
- ``pulled`` (``Carried``): ``accept.json`` is always listed; ``null`` or exactly ``{brain_sha, run_id,
  organ_ids}`` of the stated forms, at the write and at the read;
- ``yaz`` (``AcceptRows``, the job on ``loop.write_cycle``): the entry's rows are in the cycle's one
  ``brain/state`` commit under its signed root, after the cycle's own rows and before its cost rows; the next
  cycle's same entry writes none; an entry that names an organ without a run id writes nothing at all; without
  an entry there is no row.
- the run id (``RunId``, tohum/26j (ii)): one rule, ``ledger.schema.run_id``, at the places the class names.

- D5 (``AtTheJob``, ``loop.decide`` and the ``yaz`` job after a ``kos`` job): the tests of test_loop_yaz's
  ``ClosedGate``, run here too, so that test 55 holds the reject where a cycle meets it: after the genesis cycle
  every ready candidate whose name is a candidate id is refused with ``no_organ`` and the job merges none; a named
  organ opens the gate only with its definition and its accept row. Not run here: a ready candidate carried by
  name alone (test_loop_yaz's ``RefusedName``, test 46 only).

The run id's reading from the signed result is ``test_accepted``'s, the job's passing of it to ``çek``
``test_loop_cek``'s. Not proven by any test: the reject in a live cycle. A live cycle runs the transferred tree;
this code reaches it with P1's transfer, and the live reject is the evidence of P1's (B), not a condition of
``done_mf`` (tohum/26t, the seed's answer to reports/seed-112).
"""

from __future__ import annotations

import hashlib
import json
import os
import shutil
import sys
import unittest

REFEREE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, REFEREE)

import git_store as GS  # noqa: E402
import test_loop_cek as TC  # noqa: E402
import test_loop_kos as LK  # noqa: E402
import test_loop_write as TW  # noqa: E402
import test_loop_yaz as LY  # noqa: E402
import organ_ids as OI  # noqa: E402
from gate import allowlist as A  # noqa: E402
from loop import accepted as AC  # noqa: E402
from loop import cek as C  # noqa: E402
from loop import pulled as P  # noqa: E402
from target import branches as B  # noqa: E402
from ledger import append as LA  # noqa: E402
from ledger import chain as LC  # noqa: E402
from ledger import events as LE  # noqa: E402
from ledger import schema as SC  # noqa: E402
from runner import organs as O  # noqa: E402

SHA = "a1" * 20
OTHER_SHA = "b2" * 20
CYCLE = {"cycle_id": "c-7", "ts": "2026-11-21T12:00:00Z", "snapshot_id": "c3" * 20}
RUN = "44862711957"


def definitions() -> dict:
    return {"lint.discover": {"entry": ["python", "/in/adapter.py"], "files": {"adapter.py": b"print('lint')\n"}},
            "fixer.range": {"entry": ["python", "/in/fix.py", "--range"],
                            "files": {"fix.py": b"print('fix')\n", "lib/apply.py": b"# apply\n"}}}


def own(organ_id: str, defs: dict | None = None) -> str:
    return O.definition_sha256((defs or definitions())[organ_id])


def package(*organ_ids: str, **over) -> dict:
    """A candidate package of tohum/26a, stating the true hashes unless told otherwise."""
    out = {"finding": {"rule_id": "no-var"}, "diff": "--- a/x\n", "organ_ids": list(organ_ids),
           "definition_sha256": [own(o) for o in organ_ids if o in definitions()]}
    out.update(over)
    return {k: v for k, v in out.items() if v is not ...}


def stored(data: bytes) -> list[dict]:
    return [json.loads(line) for line in data.decode("utf-8").splitlines()]


class Written:
    def __init__(self, ledger: bytes, rows: list[dict]) -> None:
        self.rows = rows
        self.content = chained(rows, ledger) if rows else ledger


def entry(organ_ids, sha=SHA, run=RUN) -> dict:
    return {"brain_sha": sha, "run_id": run, "organ_ids": organ_ids}


def accept(ledger: bytes, organ_ids, defs=None, cycle=CYCLE, sha=SHA, run=RUN) -> Written:
    """``rows`` of an entry onto ``ledger``, chained as a cycle's plan chains them."""
    return Written(ledger, A.rows(cycle, entry(organ_ids, sha, run), definitions() if defs is None else defs,
                                  stored(ledger)))


def events_row(suffix: str = "start") -> dict:
    return LE.row(CYCLE, suffix, "cycle_start", {"cycle_id": CYCLE["cycle_id"]})


def chained(rows: list[dict], onto: bytes = b"") -> bytes:
    return LA.plan_cycle(onto, onto, lambda: LC.canonical({"rows": rows})).content


def accept_row(hash_: str, organ_id: str = "lint.discover", suffix: str = "a", **over) -> dict:
    payload = {"organ_id": organ_id, "definition_sha256": hash_, "brain_sha": SHA, "evidence_run_ids": ["101"]}
    payload.update(over)
    return LE.row(CYCLE, suffix, "accept", {k: v for k, v in payload.items() if v is not ...}, part="accept")


class Test55(unittest.TestCase):
    """26h: "tanım hash'i hiçbir accept satırında olmayan organın adayı kapıda reddedilir; o hash için accept
    satırı yazılınca aynı aday aynı koşulda geçer; adayın beyan ettiği hash kararı değiştirmez"."""

    def setUp(self) -> None:
        self.before = chained([events_row()])
        self.after = accept(self.before, ["lint.discover"]).content

    def test_refused_until_the_row_of_its_hash_is_written_then_the_same_package_passes(self):
        pkg, defs = package("lint.discover"), definitions()
        self.assertEqual(A.reasons(pkg, defs, stored(self.before)), ["organ_not_listed:lint.discover"])
        self.assertEqual(A.reasons(pkg, defs, stored(self.after)), [])
        # the same condition: nothing but the one accept row differs between the two ledgers
        self.assertEqual(stored(self.after)[:-1], stored(self.before))
        self.assertEqual(stored(self.after)[-1]["payload"]["definition_sha256"], own("lint.discover"))
        # the control: the row lists that organ's hash and no other organ's
        self.assertEqual(A.reasons(package("fixer.range"), defs, stored(self.after)),
                         ["organ_not_listed:fixer.range"])

    def test_the_hash_the_package_states_changes_no_answer(self):
        listed_hash = own("lint.discover")
        stated = [..., [], [listed_hash], [own("fixer.range")], ["0" * 64], [listed_hash] * 3, listed_hash, None,
                  "not a hash", 7, {"lint.discover": listed_hash}, [None]]
        for value in stated:
            with self.subTest(stated=repr(value)):
                # an organ that is not listed stays refused, whatever the package says of itself
                pkg = package("fixer.range", definition_sha256=value)
                self.assertEqual(A.reasons(pkg, definitions(), stored(self.after)), ["organ_not_listed:fixer.range"])
                # and a listed one stays allowed
                pkg = package("lint.discover", definition_sha256=value)
                self.assertEqual(A.reasons(pkg, definitions(), stored(self.after)), [])
                self.assertEqual(A.reasons(pkg, definitions(), stored(self.before)),
                                 ["organ_not_listed:lint.discover"])

    def test_the_hash_compared_is_of_the_files_handed_not_of_a_row_s_organ_id(self):
        # the accepted SHA's files changed after the row was written: the listed hash is not theirs any more,
        # though the package still states the listed hash and the row still names the organ
        changed = definitions()
        changed["lint.discover"]["files"]["adapter.py"] += b"import os\n"
        pkg = package("lint.discover")
        self.assertEqual(pkg["definition_sha256"], [own("lint.discover")])
        self.assertEqual(A.reasons(pkg, changed, stored(self.after)), ["organ_not_listed:lint.discover"])


class Listed(unittest.TestCase):
    def test_only_accept_rows_are_read(self):
        one, two = "1" * 64, "2" * 64
        other = LE.row(CYCLE, "o", "cycle_start", {"cycle_id": "x", "definition_sha256": two})
        freeze = LE.row(CYCLE, "f", "accept", {"organ_id": "o", "definition_sha256": two, "brain_sha": SHA,
                                               "evidence_run_ids": ["101"]}, part="freeze")
        self.assertEqual(A.listed([]), frozenset())
        self.assertEqual(A.listed([other, freeze]), frozenset())
        self.assertEqual(A.listed([other, accept_row(one), freeze]), {("lint.discover", one)})
        self.assertEqual(A.listed([accept_row(one), accept_row(two, "fixer.range"), accept_row(one, "third"),
                                   accept_row(one)]),
                         {("lint.discover", one), ("fixer.range", two), ("third", one)})
        # rows of other parts are not judged: one of no shape at all beside an accept row
        self.assertEqual(A.listed([{"part": "events"}, {}, accept_row(one)]), {("lint.discover", one)})

    def test_an_accept_row_of_another_shape_lists_nothing(self):
        good = "1" * 64
        bad = {"another kind": dict(accept_row(good), kind="accepted"),
               "no kind": {k: v for k, v in accept_row(good).items() if k != "kind"},
               "no payload": {k: v for k, v in accept_row(good).items() if k != "payload"},
               "payload a list": dict(accept_row(good), payload=[good]),
               "hash upper": accept_row("A" * 64), "hash short": accept_row("1" * 63),
               "hash long": accept_row("1" * 65), "hash absent": accept_row(...), "hash a number": accept_row(1),
               "organ empty": accept_row(good, ""), "organ absent": accept_row(good, ...),
               "organ a number": accept_row(good, 3),
               # tohum/26r:15-17: the id in an accept row is one path component of runner.kos.CANDIDATE_ID's form
               **{"organ %r" % organ: accept_row(good, organ) for organ in OI.BAD},
               "sha short": accept_row(good, brain_sha="a" * 39), "sha absent": accept_row(good, brain_sha=...),
               "sha 64": accept_row(good, brain_sha="a" * 64),
               "runs absent": accept_row(good, evidence_run_ids=...),
               "runs a string": accept_row(good, evidence_run_ids="101"),
               "a run empty": accept_row(good, evidence_run_ids=[""]),
               "a run a number": accept_row(good, evidence_run_ids=[1]),
               "a run not of digits": accept_row(good, evidence_run_ids=["local"]),
               "a run twice": accept_row(good, evidence_run_ids=["101", "101"]),
               "two runs": accept_row(good, evidence_run_ids=["101", "102"]),
               "no run": accept_row(good, evidence_run_ids=[]),
               "a fifth key": accept_row(good, state="ACTIVE")}
        for name, row in bad.items():
            with self.subTest(name=name):
                with self.assertRaises(A.Unusable):
                    A.listed([accept_row("2" * 64), row])
                with self.assertRaises(A.Unusable):       # and no candidate is judged against such a ledger
                    A.reasons(package("lint.discover"), definitions(), [accept_row(own("lint.discover")), row])
                with self.assertRaises(A.Unusable):       # also a candidate that names no organ
                    A.reasons(package(), definitions(), [row])
        self.assertEqual(A.listed([accept_row(good, evidence_run_ids=["102"])]), {("lint.discover", good)})  # control
        for organ in OI.GOOD:                                         # ids of the form are listed
            self.assertEqual(A.listed([accept_row(good, organ)]), {(organ, good)})

    def test_rows_that_are_no_list_of_objects_list_nothing(self):
        for rows in (None, {}, "rows", (accept_row("1" * 64),), [accept_row("1" * 64), "row"], [None], [[]]):
            with self.subTest(rows=repr(rows)[:40]):
                with self.assertRaises(A.Unusable):
                    A.listed(rows)


class Decision(unittest.TestCase):
    def setUp(self) -> None:
        self.rows = [accept_row(own("lint.discover"))]
        self.both = self.rows + [accept_row(own("fixer.range"), "fixer.range", "b")]

    def test_every_named_organ_is_judged_in_the_package_s_order(self):
        defs = definitions()
        self.assertEqual(A.reasons(package("lint.discover", "fixer.range"), defs, self.both), [])
        self.assertEqual(A.reasons(package("lint.discover", "fixer.range"), defs, self.rows),
                         ["organ_not_listed:fixer.range"])
        self.assertEqual(A.reasons(package("fixer.range", "lint.discover"), defs, self.rows),
                         ["organ_not_listed:fixer.range"])
        self.assertEqual(A.reasons(package("fixer.range", "lint.discover"), defs, []),
                         ["organ_not_listed:fixer.range", "organ_not_listed:lint.discover"])
        self.assertEqual(A.reasons(package("lint.discover", "fixer.range"), defs, []),
                         ["organ_not_listed:lint.discover", "organ_not_listed:fixer.range"])
        self.assertEqual(A.reasons(package("ghost", "fixer.range", "lint.discover"), defs, self.rows),
                         ["organ_unknown:ghost", "organ_not_listed:fixer.range"])

    def test_a_package_naming_what_is_no_organ_id_is_unusable(self):
        """tohum/26r:15-17: the id in a package's ``organ_ids`` has the accept row's form, by the same rule; what
        has not is no package the gate reads (``loop.candidates.parsed`` refuses it before: test_candidates)."""
        defs = definitions()
        for organ_id in OI.BAD:
            with self.subTest(organ_id=organ_id):
                self.assertEqual(SC.organ_id(organ_id, "w"), ["w: not an organ id"])
                for named in ((organ_id,), ("lint.discover", organ_id)):
                    with self.assertRaises(A.Unusable):
                        A.reasons(package(*named), dict(defs, **{organ_id: defs["lint.discover"]}), self.both)
        for organ_id in OI.GOOD:
            self.assertEqual(SC.organ_id(organ_id, "w"), [])
        for value in (None, 7, ["a"], b"a"):
            self.assertEqual(SC.organ_id(value, "w"), ["w: not an organ id"])

    def test_an_organ_the_accepted_sha_does_not_hold_is_unknown(self):
        defs = definitions()
        for organ_id in ("ghost", "lint.discove", "Lint.Discover", "lint") + tuple(
                i for i in OI.GOOD if i != "lint.discover"):
            with self.subTest(organ_id=organ_id):
                self.assertEqual(A.reasons(package(organ_id), defs, self.both), ["organ_unknown:%s" % organ_id])
        # also when a row names that id and the package states a listed hash: there are no files to hash
        rows = self.both + [accept_row("9" * 64, "ghost", "g")]
        self.assertEqual(A.reasons(package("ghost", definition_sha256=["9" * 64]), defs, rows), ["organ_unknown:ghost"])
        self.assertEqual(A.reasons(package("lint.discover"), {}, self.both), ["organ_unknown:lint.discover"])

    def test_a_package_that_names_no_organ_is_refused(self):
        self.assertEqual(A.reasons(package(), definitions(), self.both), ["no_organ"])
        self.assertEqual(A.reasons(package(definition_sha256=[own("lint.discover")]), definitions(), self.both),
                         ["no_organ"])
        self.assertEqual(A.reasons(package(), {}, []), ["no_organ"])

    def test_each_part_of_the_definition_changes_the_hash_compared(self):
        changes = {"a byte of a file": lambda d: d["files"].__setitem__("fix.py", b"print('fix') \n"),
                   "a file added": lambda d: d["files"].__setitem__("extra.py", b""),
                   "a file removed": lambda d: d["files"].pop("lib/apply.py"),
                   "a path": lambda d: d["files"].__setitem__("lib/apply2.py", d["files"].pop("lib/apply.py")),
                   "an entry word": lambda d: d["entry"].__setitem__(2, "--all"),
                   "the entry's order": lambda d: d["entry"].reverse()}
        for name, change in changes.items():
            with self.subTest(name=name):
                defs = definitions()
                change(defs["fixer.range"])
                self.assertEqual(A.reasons(package("fixer.range"), defs, self.both), ["organ_not_listed:fixer.range"])
                # and a row of the changed definition's own hash allows it
                rows = self.both + [accept_row(own("fixer.range", defs), "fixer.range", "n")]
                self.assertEqual(A.reasons(package("fixer.range"), defs, rows), [])

    def test_a_hash_listed_for_one_organ_is_not_listed_for_another(self):
        # 26j: the list is keyed by (organ_id, definition_sha256)
        rows = [accept_row(own("fixer.range"), "some.other.organ")]
        self.assertEqual(A.reasons(package("fixer.range"), definitions(), rows), ["organ_not_listed:fixer.range"])
        # two organs of one definition share a hash and not an entry
        defs = definitions()
        defs["twin"] = definitions()["fixer.range"]
        rows = [accept_row(own("fixer.range"), "fixer.range")]
        self.assertEqual(A.reasons(package("twin"), defs, rows), ["organ_not_listed:twin"])
        self.assertEqual(A.reasons(package("fixer.range"), defs, rows), [])
        self.assertEqual(A.reasons(package("twin", "fixer.range"), defs, rows + [accept_row(own("twin", defs), "twin")]),
                         [])
        # and an organ's row of another hash does not list its definition
        self.assertEqual(A.reasons(package("fixer.range"), defs, [accept_row(own("lint.discover"), "fixer.range")]),
                         ["organ_not_listed:fixer.range"])

    def test_a_package_of_another_shape_is_unusable(self):
        bad = {"not an object": ["lint.discover"], "none": None, "no organ_ids": package(organ_ids=...),
               "organ_ids a string": package(organ_ids="lint.discover"), "organ_ids null": package(organ_ids=None),
               "an id empty": package(organ_ids=["lint.discover", ""]), "an id a number": package(organ_ids=[1]),
               "an id twice": package(organ_ids=["lint.discover", "lint.discover"]),
               "organ_ids an object": package(organ_ids={"lint.discover": 1})}
        for name, pkg in bad.items():
            with self.subTest(name=name):
                with self.assertRaises(A.Unusable):
                    A.reasons(pkg, definitions(), self.both)
        # the fields that are not read may be anything, or absent
        self.assertEqual(A.reasons({"organ_ids": ["lint.discover"]}, definitions(), self.both), [])
        free = package("lint.discover", finding=None, diff=7, more="x")
        self.assertEqual(A.reasons(free, definitions(), self.both), [])

    def test_definitions_of_another_shape_are_unusable(self):
        for defs in (None, [], "defs", [("lint.discover", definitions()["lint.discover"])]):
            with self.subTest(defs=repr(defs)[:30]):
                with self.assertRaises(A.Unusable):
                    A.reasons(package("lint.discover"), defs, self.both)
        for name, definition in {"no files": {"entry": ["x"]}, "an empty entry": {"entry": [], "files": {}},
                                 "a path leaving the tree": {"entry": ["x"], "files": {"../x": b""}},
                                 "text for bytes": {"entry": ["x"], "files": {"x": "text"}}, "none": None}.items():
            with self.subTest(name=name):
                with self.assertRaises(A.Unusable):
                    A.reasons(package("lint.discover"), dict(definitions(), **{"lint.discover": definition}), self.both)
                # the definition of an organ the package does not name is not hashed
                defs = dict(definitions(), unnamed=definition)
                self.assertEqual(A.reasons(package("lint.discover"), defs, self.both), [])


class Request(unittest.TestCase):
    def test_exactly_organ_ids(self):
        self.assertEqual(A.request({"organ_ids": []}), [])
        self.assertEqual(A.request({"organ_ids": ["fixer.range", "lint.discover"]}), ["fixer.range", "lint.discover"])
        for doc in (None, [], ["lint.discover"], "lint.discover", {}, {"organ_ids": ["a"], "more": 1},
                    {"organs": ["a"]}, {"organ_ids": "a"}, {"organ_ids": None}, {"organ_ids": {"a": 1}},
                    {"organ_ids": ["a", ""]}, {"organ_ids": ["a", "a"]}, {"organ_ids": [1]}):
            with self.subTest(doc=repr(doc)):
                with self.assertRaises(A.Unusable):
                    A.request(doc)


class Rows(unittest.TestCase):
    def test_the_row_written(self):
        out = accept(b"", ["lint.discover", "fixer.range"])
        self.assertEqual(out.rows, [
            {"row_id": "c-7:accept:lint.discover", "ts": CYCLE["ts"], "part": "accept", "kind": "accept",
             "payload": {"organ_id": "lint.discover", "definition_sha256": own("lint.discover"), "brain_sha": SHA,
                         "evidence_run_ids": [RUN]},
             "derivation": "tool", "trust": "verified", "snapshot_id": CYCLE["snapshot_id"], "evidence_refs": []},
            {"row_id": "c-7:accept:fixer.range", "ts": CYCLE["ts"], "part": "accept", "kind": "accept",
             "payload": {"organ_id": "fixer.range", "definition_sha256": own("fixer.range"), "brain_sha": SHA,
                         "evidence_run_ids": [RUN]},
             "derivation": "tool", "trust": "verified", "snapshot_id": CYCLE["snapshot_id"], "evidence_refs": []}])
        # the rows are the ledger's: its schema takes the chained file (the row type is in its table, 26j)
        self.assertEqual(SC.ledger_reasons(out.content), [])
        self.assertEqual(A.listed(stored(out.content)),
                         {("lint.discover", own("lint.discover")), ("fixer.range", own("fixer.range"))})
        # the order named is the order written
        back = accept(b"", ["fixer.range", "lint.discover"])
        self.assertEqual([r["payload"]["organ_id"] for r in back.rows], ["fixer.range", "lint.discover"])

    def test_the_schema_refuses_an_accept_row_of_another_shape(self):
        good = chained([accept_row("1" * 64)])
        self.assertEqual(SC.ledger_reasons(good), [])
        for name, row in {"two runs": accept_row("1" * 64, evidence_run_ids=["101", "102"]),
                          "no run": accept_row("1" * 64, evidence_run_ids=[]),
                          "a run empty": accept_row("1" * 64, evidence_run_ids=[""]),
                          "a run not of digits": accept_row("1" * 64, evidence_run_ids=["local"]),
                          "an organ id of another form": accept_row("1" * 64, "lint/discover"),
                          "a fifth key": accept_row("1" * 64, state="ACTIVE"),
                          "no sha": accept_row("1" * 64, brain_sha=...),
                          "another kind": dict(accept_row("1" * 64), kind="accepted")}.items():
            with self.subTest(name=name):
                self.assertNotEqual(SC.ledger_reasons(chained([row])), [])

    def test_the_sha_and_the_run_are_the_entry_s_and_the_hash_is_computed(self):
        out = accept(b"", ["lint.discover"], sha=OTHER_SHA, run="909")
        self.assertEqual((out.rows[0]["payload"]["brain_sha"], out.rows[0]["payload"]["evidence_run_ids"]),
                         (OTHER_SHA, ["909"]))
        changed = definitions()
        changed["lint.discover"]["entry"].append("--strict")
        out = accept(b"", ["lint.discover"], defs=changed)
        self.assertEqual(out.rows[0]["payload"]["definition_sha256"], own("lint.discover", changed))
        self.assertNotEqual(own("lint.discover", changed), own("lint.discover"))

    def test_an_entry_made_twice_writes_once(self):
        first = accept(chained([events_row()]), ["lint.discover"])
        again = accept(first.content, ["lint.discover"], cycle=dict(CYCLE, cycle_id="c-8"))
        self.assertEqual((again.rows, again.content), ([], first.content))
        # also at another SHA and with another run: the pair (organ, hash) is what is held
        again = accept(first.content, ["lint.discover"], cycle=dict(CYCLE, cycle_id="c-8"), sha=OTHER_SHA, run="909")
        self.assertEqual(again.rows, [])
        # the other organ of the same entry is still written
        both = accept(first.content, ["lint.discover", "fixer.range"], cycle=dict(CYCLE, cycle_id="c-8"))
        self.assertEqual([r["row_id"] for r in both.rows], ["c-8:accept:fixer.range"])
        # a changed definition is another hash: a row
        changed = definitions()
        changed["lint.discover"]["files"]["adapter.py"] = b"print('lint 2')\n"
        new = accept(first.content, ["lint.discover"], defs=changed, cycle=dict(CYCLE, cycle_id="c-8"))
        self.assertEqual([r["payload"]["definition_sha256"] for r in new.rows], [own("lint.discover", changed)])
        self.assertEqual(A.listed(stored(new.content)), {("lint.discover", own("lint.discover")),
                                                        ("lint.discover", own("lint.discover", changed))})
        # the same hash under another organ's id is that organ's row
        twin = dict(definitions(), twin=definitions()["lint.discover"])
        out = accept(first.content, ["twin"], defs=twin, cycle=dict(CYCLE, cycle_id="c-8"))
        self.assertEqual([(r["payload"]["organ_id"], r["payload"]["definition_sha256"]) for r in out.rows],
                         [("twin", own("lint.discover"))])

    def test_unusable_input_gives_no_row_for_any_organ(self):
        bad_definition = dict(definitions(), broken={"entry": [], "files": {}})
        cases = {"an organ the sha does not hold": dict(organ_ids=["lint.discover", "ghost"]),
                 "a definition without a hash": dict(organ_ids=["lint.discover", "broken"], defs=bad_definition),
                 "organ ids a string": dict(organ_ids="lint.discover"), "organ ids null": dict(organ_ids=None),
                 "an id twice": dict(organ_ids=["lint.discover", "lint.discover"]),
                 "an id empty": dict(organ_ids=["lint.discover", ""]),
                 "definitions a list": dict(organ_ids=["lint.discover"], defs=[]),
                 "an organ whose id is of no organ's form": dict(
                     organ_ids=["lint discover"], defs={"lint discover": definitions()["lint.discover"]}),
                 "no sha": dict(organ_ids=["lint.discover"], sha=None),
                 "a sha of 64": dict(organ_ids=["lint.discover"], sha="a" * 64),
                 "a sha in upper case": dict(organ_ids=["lint.discover"], sha="A1" * 20),
                 "no run": dict(organ_ids=["lint.discover"], run=None),
                 "a run empty": dict(organ_ids=["lint.discover"], run=""),
                 "a run a list": dict(organ_ids=["lint.discover"], run=["101"]),
                 "a run a number": dict(organ_ids=["lint.discover"], run=44862711957),
                 "a run not of digits": dict(organ_ids=["lint.discover"], run="local"),
                 "the second organ's run": dict(organ_ids=["fixer.range", "lint.discover"], run=None)}
        for name, given in cases.items():
            with self.subTest(name=name):
                with self.assertRaises(A.Unusable):
                    accept(b"", given.pop("organ_ids"), **given)
        for name, bad in {"a list": ["lint.discover"], "a key missing": {"brain_sha": SHA, "organ_ids": []},
                          "a fourth key": dict(entry([]), more=1), "a string": "lint.discover"}.items():
            with self.subTest(entry=name):
                with self.assertRaises(A.Unusable):
                    A.rows(CYCLE, bad, definitions(), [])
        with self.assertRaises(A.Unusable):       # a ledger whose accept row is of another shape takes no row,
            accept(chained([accept_row("1" * 64, state="ACTIVE")]), ["lint.discover"])
        with self.assertRaises(A.Unusable):       # also with no entry
            A.rows(CYCLE, None, definitions(), [accept_row("1" * 64, state="ACTIVE")])

    def test_no_entry_and_an_entry_that_writes_nothing(self):
        self.assertEqual(A.rows(CYCLE, None, definitions(), []), [])
        self.assertEqual(accept(b"", []).rows, [])       # no organ named is no row, not unusable
        # an entry that names no organ stops nothing, whatever its SHA and run are; the SHA is judged only when
        # a row is written (the run of an entry that names an organ: ``RunId``)
        self.assertEqual(accept(b"", [], sha=None, run=None).rows, [])
        held = accept(b"", ["lint.discover"]).content
        self.assertEqual(accept(held, ["lint.discover"], sha=None).rows, [])


ORGAN_DOC = {"organs/lint.discover.json": json.dumps({"entry": ["python", "/in/adapter.py"],
                                                       "files": ["adapter.py"]}).encode(),
             "adapter.py": b"print('lint')\n"}
LINT = {"lint.discover": definitions()["lint.discover"]}


class Entry(unittest.TestCase):
    """``loop.cek.assemble``: the entry request of the brain commit, in ``pulled``."""

    setUp = TC.Brain.setUp

    def assemble(self, run_id=RUN) -> str:
        objects, commit = TC.target_objects(self.src)
        brain, brain_commit = GS.store(self.brain)
        C.assemble(brain.__getitem__, brain_commit, json.dumps(TC.SUMMARY).encode(), TC.POLICY, "t1",
                   objects.__getitem__, commit, TC.HEADS["brain/state"], TC.state_files(), None, self.out,
                   run_id=run_id)
        return brain_commit

    def refused(self) -> list[str]:
        with self.assertRaises(P.PulledError) as ctx:
            self.assemble()
        self.assertFalse(os.path.lexists(self.out))
        return ctx.exception.reasons

    def test_a_commit_without_a_request_enters_no_organ(self):
        self.brain.update(ORGAN_DOC)
        commit = self.assemble()
        self.assertEqual(P.read(self.out).accept, {"brain_sha": commit, "run_id": RUN, "organ_ids": []})

    def test_the_request_reaches_pulled_with_the_commit_and_the_run(self):
        self.brain.update(ORGAN_DOC)
        self.brain[C.ENTRY_REQUEST] = b'{"organ_ids": ["lint.discover"]}'
        commit = self.assemble()
        got = P.read(self.out)
        self.assertEqual(got.accept, {"brain_sha": commit, "run_id": RUN, "organ_ids": ["lint.discover"]})
        # what yaz writes from the artifact alone: the row of the organ as the commit holds it
        [row] = A.rows(CYCLE, got.accept, got.organs, [])
        self.assertEqual(row["payload"], {"organ_id": "lint.discover", "definition_sha256": own("lint.discover"),
                                          "brain_sha": commit, "evidence_run_ids": [RUN]})

    def test_a_run_id_not_handed_in_is_carried_as_none(self):
        self.brain[C.ENTRY_REQUEST] = b'{"organ_ids": []}'
        commit = self.assemble(run_id=None)
        self.assertEqual(P.read(self.out).accept, {"brain_sha": commit, "run_id": None, "organ_ids": []})

    def test_a_request_of_another_form_refuses_the_assembly(self):
        self.brain.update(ORGAN_DOC)
        for name, entry in (("not JSON", b"{"), ("not UTF-8", b"\xff"), ("a list", b'["lint.discover"]'),
                            ("another key", b'{"organ_ids": ["lint.discover"], "brain_sha": "x"}'),
                            ("no key", b"{}"), ("ids no list", b'{"organ_ids": "lint.discover"}'),
                            ("an id twice", b'{"organ_ids": ["lint.discover", "lint.discover"]}'),
                            ("an empty id", b'{"organ_ids": [""]}'), ("an id no string", b'{"organ_ids": [1]}'),
                            ("a link", ("120000", b"other.json")),
                            ("a link whose text is a request", ("120000", b'{"organ_ids": []}'))):
            with self.subTest(name):
                self.brain[C.ENTRY_REQUEST] = entry
                self.assertEqual(self.refused(), ["accept_invalid"])
        del self.brain[C.ENTRY_REQUEST]
        self.brain[C.ENTRY_REQUEST + "/doc"] = b'{"organ_ids": []}'  # a directory at the request's path
        self.assertEqual(self.refused(), ["accept_invalid"])

    def test_an_id_the_commit_holds_no_organ_of_refuses_the_assembly(self):
        self.brain.update(ORGAN_DOC)
        self.brain[C.ENTRY_REQUEST] = b'{"organ_ids": ["lint.discover", "fixer.range", "x"]}'
        self.assertEqual(self.refused(), ["accept_unknown:fixer.range", "accept_unknown:x"])


class Carried(LK.Base):
    """``loop.pulled``: ``accept.json`` is always listed and holds ``null`` or an entry of the stated form."""

    GOOD = {"brain_sha": SHA, "run_id": RUN, "organ_ids": ["lint.discover", "fixer.range"]}
    BAD = (("a list", []), ("no object", "x"), ("a key less", {"brain_sha": SHA, "organ_ids": []}),
           ("a key more", dict(GOOD, extra=1)), ("a sha in capitals", dict(GOOD, brain_sha=SHA.upper())),
           ("a short sha", dict(GOOD, brain_sha=SHA[:39])), ("a sha no string", dict(GOOD, brain_sha=None)),
           ("an empty run", dict(GOOD, run_id="")), ("a run no string", dict(GOOD, run_id=7)),
           ("a run not of digits", dict(GOOD, run_id="local")),
           ("ids no list", dict(GOOD, organ_ids="lint.discover")), ("an empty id", dict(GOOD, organ_ids=[""])),
           ("an id no string", dict(GOOD, organ_ids=[1])), ("an id twice", dict(GOOD, organ_ids=["a", "a"])))

    def test_an_entry_is_carried_as_written(self):
        for entry in (self.GOOD, dict(self.GOOD, run_id=None), dict(self.GOOD, organ_ids=[])):
            with self.subTest(entry=entry):
                manifest = self.write_pulled(accept=entry)
                self.assertIn(P.ACCEPT, manifest["files"])
                self.assertEqual(P.read(self.pulled).accept, entry)
                shutil.rmtree(self.pulled)

    def test_none_is_written_as_no_entry_and_the_file_is_required(self):
        self.write_pulled()
        self.assertIsNone(P.read(self.pulled).accept)
        with open(os.path.join(self.pulled, P.ACCEPT), "rb") as fh:
            self.assertEqual(json.loads(fh.read()), None)
        manifest = self.manifest()
        os.remove(os.path.join(self.pulled, P.ACCEPT))
        self.assertEqual(self.reasons(), ["file_missing:accept.json"])
        del manifest["files"][P.ACCEPT]
        self.set_manifest(manifest)
        self.assertEqual(self.reasons(), ["missing:accept.json"])

    def test_an_entry_of_another_form_is_refused_at_the_write(self):
        for name, entry in self.BAD:
            with self.subTest(name):
                with self.assertRaises(P.PulledError) as ctx:
                    self.write_pulled(accept=entry)
                self.assertEqual(ctx.exception.reasons, ["accept_invalid"])
                self.assertFalse(os.path.lexists(self.pulled))

    def test_an_entry_of_another_form_is_refused_at_the_read(self):
        self.write_pulled(accept=self.GOOD)
        manifest = self.manifest()
        for name, entry in self.BAD + (("not JSON", ...),):
            with self.subTest(name):
                data = b"{" if entry is ... else json.dumps(entry).encode()
                with open(os.path.join(self.pulled, P.ACCEPT), "wb") as fh:
                    fh.write(data)
                manifest["files"][P.ACCEPT] = hashlib.sha256(data).hexdigest()
                self.set_manifest(manifest)
                self.assertEqual(self.reasons(), ["json_unreadable:accept.json" if entry is ... else "accept_invalid"])


class AcceptRows(TW.StateBase):
    """``yaz`` on a ``pulled`` that carries an entry: the ``accept`` rows are written by the cycle's own commit."""

    def write_pulled(self, cands=None, **kw) -> dict:
        return super().write_pulled(cands, **dict({"organs": LINT, "accept": self.accept}, **kw))

    def entered(self, accept, run: str = "301") -> dict:
        """The ``kos`` and ``yaz`` jobs of cycle ``<run>-1``, the first on ``genesis_state`` and each later one on
        what the one before wrote, ``pulled`` carrying ``accept`` and the organ ``LINT``; ``yaz``'s line."""
        self.accept = accept
        if os.path.lexists(self.pulled):
            self.next_cycle({}, run)
        else:
            self.kos({})
            self.control(TW.OPEN)
            self.github()
        return self.run_yaz(GITHUB_RUN_ID=run)

    def added(self, before: bytes) -> list[dict]:
        ledger = self.state_file(B.STATE_LEDGER)
        self.assertTrue(ledger.startswith(before))
        return TW.rows_of(ledger[len(before):])

    def test_the_entry_s_row_is_in_the_cycle_s_commit_under_its_root(self):
        before = self.state[B.STATE_LEDGER]
        out = self.entered(entry(["lint.discover"]))
        self.assertEqual((out["ok"], out["done"]), (True, ["D5", "D6"]), out)
        added = self.added(before)
        self.assertEqual([(r["part"], r["kind"]) for r in added],
                         [("events", "cycle_start"), ("events", "observation"), ("accept", "accept"),
                          ("cost", "cost"), ("events", "status")])  # after the cycle's own rows, before its cost
        self.assertEqual((added[2]["row_id"], added[2]["payload"]), ("301-1:accept:lint.discover", {
            "organ_id": "lint.discover", "definition_sha256": own("lint.discover"), "brain_sha": SHA,
            "evidence_run_ids": [RUN]}))
        self.assertEqual(SC.row_reasons(added[2]), [])
        # one brain/state commit on the head D1 read; the root signed is over the ledger with the row
        head = self.gh.refs[B.STATE]
        self.assertEqual((out["written"]["state_sha"], self.gh.commits[head]["parents"]), (head, [TW.HEADS[B.STATE]]))
        self.assertEqual(hashlib.sha256(self.signer.payloads[-1]).hexdigest(),
                         TW.AN.root_of(TW.AN.tips(self.state_file(B.STATE_LEDGER))))
        # the list as the next reader finds it
        self.assertEqual(A.listed(TW.rows_of(self.state_file(B.STATE_LEDGER))),
                         frozenset({("lint.discover", own("lint.discover"))}))

    def test_the_next_cycle_s_same_entry_writes_no_row(self):
        self.entered(entry(["lint.discover"]))
        before = self.state_file(B.STATE_LEDGER)
        out = self.entered(entry(["lint.discover"], OTHER_SHA), run="302")
        self.assertEqual(out["ok"], True, out)
        self.assertEqual([(r["part"], r["kind"]) for r in self.added(before)],
                         [("events", "cycle_start"), ("cost", "cost"), ("events", "status")])

    NO_RUN = "yaz: accept: the entry names an organ and its run_id is not a run id (tohum/26j ii)"

    def test_an_entry_that_names_an_organ_without_a_run_id_writes_nothing(self):
        """26j (ii): "giriş isteği bir organ adlandırıyorsa devir kullanılamaz"."""
        with self.assertRaises(TW.J.Unusable) as ctx:  # as every input of yaz it cannot use (loop.job)
            self.entered(dict(entry(["lint.discover"]), run_id=None))
        self.assertEqual(str(ctx.exception), self.NO_RUN)
        self.assertEqual(self.writes(), [])
        self.assertEqual(self.gh.refs[B.STATE], TW.HEADS[B.STATE])

    def test_a_listed_organ_s_entry_without_a_run_id_makes_the_next_cycle_unusable_too(self):
        """A request still in the brain after its organ is listed (26j (i) has it there only while an organ
        enters; nothing here removes it): the sentence of (ii) asks only whether the request names an organ, so a
        later result without a run id is refused with it."""
        self.entered(entry(["lint.discover"]))
        head, written = self.gh.refs[B.STATE], len(self.writes())
        with self.assertRaises(TW.J.Unusable) as ctx:
            self.entered(dict(entry(["lint.discover"]), run_id=None), run="302")
        self.assertEqual(str(ctx.exception), self.NO_RUN)
        self.assertEqual((self.gh.refs[B.STATE], len(self.writes())), (head, written))

    def test_without_an_entry_or_with_one_of_no_organ_there_is_no_row(self):
        for accept in (None, entry([]), dict(entry([]), run_id=None)):
            with self.subTest(accept=accept):
                before = self.state_file(B.STATE_LEDGER) if os.path.lexists(self.pulled) else self.state[B.STATE_LEDGER]
                out = self.entered(accept, run=str(301 + len(self.signer.payloads)))
                self.assertEqual(out["ok"], True, out)
                self.assertNotIn("accept", [r["part"] for r in self.added(before)])


class RunId(LK.Base):
    """tohum/26j (ii): a run id is a string of decimal digits. One rule (``ledger.schema.run_id``) at each place
    the signed result's run id is read: the signed result (``loop.accepted.open_state``), ``pulled``'s entry, the entry ``yaz``
    writes rows from (``gate.allowlist.rows``) and the ``accept`` row (``ledger.schema.ACCEPT``, ``listed``)."""

    GOOD = ("0", "7", RUN, "007")
    BAD = ("local", "", "7a", "a7", " 7", "7 ", "7\n", "-7", "+7", "7.0", "\uff17", "\u0667", "\u00b2", 7, 7.0, True,
           ["7"], {"id": "7"})          # a fullwidth 7, an Arabic-Indic 7 and a superscript 2 are no decimal digit here

    def state_run_id(self, value):
        doc = {"state": {"last_accepted_sha": SHA}, "run": {"id": value, "attempt": "1"}}
        return AC.open_state(json.dumps(doc).encode(), b"B", "o/referee", ("sigstore",), lambda argv: 0)["run_id"]

    def test_the_rule(self):
        for value in self.GOOD:
            self.assertEqual(SC.run_id(value, "w"), [], value)
        for value in self.BAD + (None,):
            self.assertEqual(SC.run_id(value, "w"), ["w: not a run id"], repr(value))

    def test_a_run_id_is_taken_at_every_place(self):
        for value in self.GOOD:
            with self.subTest(value=value):
                self.assertEqual(self.state_run_id(value), value)
                self.write_pulled(accept=entry(["lint.discover"], run=value))
                self.assertEqual(P.read(self.pulled).accept["run_id"], value)
                shutil.rmtree(self.pulled)
                out = accept(b"", ["lint.discover"], run=value)
                self.assertEqual(out.rows[0]["payload"]["evidence_run_ids"], [value])
                self.assertEqual(SC.ledger_reasons(out.content), [])
                self.assertEqual(A.listed(stored(out.content)), {("lint.discover", own("lint.discover"))})

    def test_what_is_no_run_id_is_taken_at_no_place(self):
        listed = accept(b"", ["lint.discover"]).content
        for value in self.BAD:
            with self.subTest(value=value):
                self.assertIsNone(self.state_run_id(value))             # still a state: nothing is refused there
                with self.assertRaises(P.PulledError) as ctx:
                    self.write_pulled(accept=entry(["lint.discover"], run=value))
                self.assertEqual(ctx.exception.reasons, ["accept_invalid"])
                for ledger in (b"", listed):                            # the organ not listed yet, and listed
                    with self.assertRaises(A.Unusable):
                        accept(ledger, ["lint.discover"], run=value)
                self.assertEqual(accept(b"", [], run=value).rows, [])   # an entry that names no organ
                row = accept_row(own("lint.discover"), evidence_run_ids=[value])
                self.assertNotEqual(SC.row_reasons(row), [])    # (a float cannot be chained: the row's rule)
                with self.assertRaises(A.Unusable):
                    A.listed([row])

    def test_an_absent_run_id_is_carried_and_refused_only_with_a_named_organ(self):
        """``None`` is ``loop.accepted``'s answer for a result without a run id: ``pulled`` carries it, the rows
        refuse it when the entry names an organ, listed or not."""
        doc = {"state": {"last_accepted_sha": SHA}}
        for run in (..., None, {}, {"attempt": "1"}, "7", ["7"]):
            with self.subTest(run=run):
                body = json.dumps(doc if run is ... else dict(doc, run=run)).encode()
                self.assertIsNone(AC.open_state(body, b"B", "o/referee", ("sigstore",), lambda argv: 0)["run_id"])
        self.write_pulled(accept=entry(["lint.discover"], run=None))
        self.assertEqual(P.read(self.pulled).accept, entry(["lint.discover"], run=None))
        for ledger in (b"", accept(b"", ["lint.discover"]).content):
            with self.assertRaises(A.Unusable) as ctx:
                accept(ledger, ["lint.discover"], run=None)
            self.assertEqual(str(ctx.exception), "the entry names an organ and its run_id is not a run id (tohum/26j ii)")
        self.assertEqual(accept(b"", [], run=None).rows, [])


class AtTheJob(LY.ClosedGate):
    """The gate as a job meets it (test_loop_yaz's ``ClosedGate``, every test of it), under test 55's command."""


if __name__ == "__main__":
    unittest.main()
