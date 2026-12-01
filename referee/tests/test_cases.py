"""Tests 2 and 4 (asama-1/13g), P1 MF3: ``cases.build`` and its line through the loop (``çek`` proposes, ``pulled``
carries, ``koş`` runs the tool on each mutated tree, ``yaz`` judges and reports), with the fake runner
(``fake_docker.py``) and the lint stand-in of ``test_kos.py`` (``no-var`` on a line starting ``var ``, ``no-eval``
on a line holding ``eval(``; it knows no other rule, as an ESLint whose configuration enables no other).

- test 2 (``Oracle``): the cases built from real runs of the mutated trees; each case's oracle finding hits its own
  case and no other, recall 1,0; a finding moved one line, or of another rule, loses its case;
- test 4 (``Hit``): K0: the right file and rule on another line is no hit, nor a reference wider than the hunk, another
  tool, another rule, another file, and the K3+ window does not widen it; K3: a hit inside the symbol or inside the
  window, none outside both, on another file, with another property or without a required change;
- the proposal (``Proposal``): the ids and diffs by hand, the order by the seed, the rounds over the operators in
  the seed's order, the limit, the inputs, the places left out; each diff applies to its file through
  ``gate.diffguard``'s own parse; with held rows, the rules the set has no case of first and the held places
  passed over;
- the group (``Group``, tohum/26e:68-69, 26m:77-80, 26n:73-78): the nearest directory holding a ``package.json``
  from the file's own up to the unit's root and no higher, the unit's root where none is on that way or the file
  lies outside the unit, no other name a manifest, and no group without a unit root;
- the census (``Census``, tohum/29za, 26q (10)): each operator's rewrite by hand and the lines it leaves; over the
  toy fixture the proposal is the one ESLint was captured on (``tests/fixtures/toy-mutations.json``,
  ``tests/capture_toy_mutations.py``) and ``judge`` reads those runs: every rule of the toy's census has a valid
  mutation, the counts by hand; the ``produce`` command as the seed's ``census`` vectors run it; the seven
  rules written here are the vectors' rules;
- the reader of a target's set (``Reader``, tohum/29zd): ``cases.census.of`` of a ``targets[]`` entry, an entry
  without the key, each refusal; where the seed's vector file is, a set written from its ``census_copy`` cases
  is read whole, by the numbers of tohum/29zc (the cases' commands are not run: the catalog has no operator of
  a part of the 186 rules, open against tohum/29za:13); the module holds no set (the tests write their own
  entries, the toy's seven rules among them as test data);
- the planted statements (``Planted``): rewrites by hand, each row on each declaration word, and over the rules
  fixture the proposal is the one ESLint was captured on (``tests/fixtures/rule-mutations.json``,
  ``tests/capture_rule_mutations.py``): every place of the fixture is judged as the table of rules says, and
  every operator of the capture's rules has a place ``judge`` finds valid by those runs; a statement of
  two lines through ``build``;
- the judgement (``Judgement``): each reason; a violation a hunk shifted is not new;
- the case (``Built``): the fields, the group read on the tree; ``koş``'s refusal, a missing entry, a run file
  that is not the index's;
- ``runner.kos`` (``KosRuns``): a mutation's three lint runs on its own copy, no test run, the file and the entry;
  the refusals; the base and a candidate beside it are untouched;
- ``loop.pulled`` (``Carried``) and the jobs (``LivePath``): ``mutations.json`` is required and an object; from
  ``çek``'s assembly through the ``kos`` job to the ``yaz`` job's line (``cases``), the case in the dev case
  set of ``brain/state``'s commit, the next ``çek`` reading that set; a set that is none refused by ``çek``; the
  unit's root as the group. The set's file itself is ``test_case_store``'s.
"""

from __future__ import annotations

import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

REFEREE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, REFEREE)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from cases import build as CB  # noqa: E402
from cases import census as CC  # noqa: E402
from cases import store as CS  # noqa: E402
from findings import write as FW  # noqa: E402
from gate import diffguard  # noqa: E402
from ledger import chain  # noqa: E402
from loop import cek as C  # noqa: E402
from loop import pulled as P  # noqa: E402
from profile import derive as D  # noqa: E402
from runner import kos as K  # noqa: E402
from runner import lint_record as R  # noqa: E402
from target import branches as B  # noqa: E402
from fake_docker import FakeDocker  # noqa: E402
from profile_tree import write_tree  # noqa: E402
import git_store as S  # noqa: E402
import test_kos as TK  # noqa: E402
import test_loop_cek as TC  # noqa: E402
import test_loop_kos as LK  # noqa: E402
import test_loop_yaz as LY  # noqa: E402
import yaz_world as YW  # noqa: E402

# pkg/a.js of these tests: a violation of the base (line 1), three declarations and one comparison to mutate; the
# ``var`` and ``let`` lines are also places of ``operator-assignment``. No other operator has a place in these files.
A_JS = "var a = 1;\nconst b = 2;\nlet d = 4;\nif (a === 1) eval(a);\n"
B_JS = "const c = 3;\n"
FILES = {"pkg/a.js": A_JS.encode(), "pkg/b.js": B_JS.encode()}
SEED = "5" * 40
UNIT = "."     # the unit's root given to ``build``: the tree's root, the group of a case under no manifest


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def mid_by_hand(operator: str, path: str, line: int, data: bytes) -> str:
    joined = "\x00".join((operator, path, str(line), sha(data)))
    return "%s-%s" % (operator, sha(joined.encode())[:16])


def one_line(path: str, line: int, old: str, new: str) -> str:
    return "diff --git a/{p} b/{p}\n--- a/{p}\n+++ b/{p}\n@@ -{n} +{n} @@\n-{o}\n+{w}\n".format(p=path, n=line, o=old, w=new)


def mutation(diff: str, rule_id: str = "no-var", path: str = "pkg/a.js", line: int = 1) -> dict:
    return {"operator": "by-hand", "tool": "eslint", "rule_id": rule_id, "path": path, "line": line, "diff": diff}


def v(rule_id: str, line: int, path: str = "pkg/a.js") -> dict:
    return {"rule_id": rule_id, "path": path, "line": line, "fix": None}


def run(*violations: dict, tool: str = "eslint") -> bytes:
    return R.run_file([{"tool": tool, "violations": list(violations)}] * 3)


NO_VAR_2 = mid_by_hand("no-var", "pkg/a.js", 2, FILES["pkg/a.js"])
NO_VAR_3 = mid_by_hand("no-var", "pkg/a.js", 3, FILES["pkg/a.js"])
NO_VAR_B = mid_by_hand("no-var", "pkg/b.js", 1, FILES["pkg/b.js"])
PREFER_2 = mid_by_hand("prefer-const", "pkg/a.js", 2, FILES["pkg/a.js"])
PREFER_B = mid_by_hand("prefer-const", "pkg/b.js", 1, FILES["pkg/b.js"])
YODA_4 = mid_by_hand("yoda", "pkg/a.js", 4, FILES["pkg/a.js"])
ASSIGN_1 = mid_by_hand("operator-assignment", "pkg/a.js", 1, FILES["pkg/a.js"])
ASSIGN_3 = mid_by_hand("operator-assignment", "pkg/a.js", 3, FILES["pkg/a.js"])
ALL = {
    NO_VAR_2: {"operator": "no-var", "tool": "eslint", "rule_id": "no-var", "path": "pkg/a.js", "line": 2,
               "diff": one_line("pkg/a.js", 2, "const b = 2;", "var b = 2;")},
    NO_VAR_3: {"operator": "no-var", "tool": "eslint", "rule_id": "no-var", "path": "pkg/a.js", "line": 3,
               "diff": one_line("pkg/a.js", 3, "let d = 4;", "var d = 4;")},
    NO_VAR_B: {"operator": "no-var", "tool": "eslint", "rule_id": "no-var", "path": "pkg/b.js", "line": 1,
               "diff": one_line("pkg/b.js", 1, "const c = 3;", "var c = 3;")},
    PREFER_2: {"operator": "prefer-const", "tool": "eslint", "rule_id": "prefer-const", "path": "pkg/a.js", "line": 2,
               "diff": one_line("pkg/a.js", 2, "const b = 2;", "let b = 2;")},
    PREFER_B: {"operator": "prefer-const", "tool": "eslint", "rule_id": "prefer-const", "path": "pkg/b.js", "line": 1,
               "diff": one_line("pkg/b.js", 1, "const c = 3;", "let c = 3;")},
    YODA_4: {"operator": "yoda", "tool": "eslint", "rule_id": "yoda", "path": "pkg/a.js", "line": 4,
             "diff": one_line("pkg/a.js", 4, "if (a === 1) eval(a);", "if (1 === a) eval(a);")},
    ASSIGN_1: {"operator": "operator-assignment", "tool": "eslint", "rule_id": "operator-assignment", "path": "pkg/a.js",
               "line": 1, "diff": one_line("pkg/a.js", 1, "var a = 1;", "var a = 1; a = a + 0;")},
    ASSIGN_3: {"operator": "operator-assignment", "tool": "eslint", "rule_id": "operator-assignment", "path": "pkg/a.js",
               "line": 3, "diff": one_line("pkg/a.js", 3, "let d = 4;", "let d = 4; d = d + 0;")},
}
OPERATORS = ("no-var", "prefer-const", "yoda", "operator-assignment")      # those with a place in FILES


# The seven operators of the toy's census rules (``cases.build``): ``propose`` below is the
# proposal of a target whose rule set is these seven, and ``Proposal`` reads that one; ``Planted`` reads the
# planted statements' operators.
RULES = ("dot-notation", "no-var", "object-shorthand", "operator-assignment", "prefer-const", "prefer-template", "yoda")
SEVEN = frozenset(("eslint", rule) for rule in RULES)


def propose(*args, **kwargs) -> dict:
    return CB.propose(*args, rules=SEVEN, **kwargs)


class Proposal(unittest.TestCase):
    def test_every_place_by_hand(self):
        self.assertEqual(propose(FILES, ["pkg"], SEED, limit=100), ALL)

    def test_each_diff_is_one_line_of_its_file_replaced(self):
        for mid, m in propose(FILES, ["."], SEED, limit=100).items():
            with self.subTest(mid):
                (block,) = diffguard.parse(m["diff"])
                self.assertEqual((block["kind"], block["old"], block["new"]), ("modify", m["path"], m["path"]))
                (hunk,) = block["hunks"]
                self.assertEqual((hunk["old_start"], hunk["old_count"], hunk["new_start"], hunk["new_count"]),
                                 (m["line"], 1, m["line"], 1))
                old = FILES[m["path"]].decode().split("\n")[m["line"] - 1]
                self.assertIn("\n-%s\n+" % old, m["diff"])

    def order(self, seed: str, operator: str) -> list:
        """The places of ``operator`` in the order ``seed`` gives, by hand."""
        places = [(m["path"], m["line"]) for m in ALL.values() if m["operator"] == operator]
        return sorted(places, key=lambda p: sha("\x00".join((seed, operator, p[0], str(p[1]))).encode()))

    def turns(self, seed: str) -> list:
        """The operators with a place in ``FILES`` in the order ``seed`` gives, by hand."""
        return sorted(OPERATORS, key=lambda op: sha("\x00".join((seed, "operator", op)).encode()))

    def test_rounds_over_the_operators_in_the_seeds_order_up_to_the_limit(self):
        orders, turns, proposed = set(), set(), set()
        for seed in ("5" * 40, "6" * 40, "7" * 40, "8" * 40):
            rounds = []
            for rank in range(3):
                rounds += [mid_by_hand(op, *self.order(seed, op)[rank], FILES[self.order(seed, op)[rank][0]])
                           for op in self.turns(seed) if rank < len(self.order(seed, op))]
            self.assertEqual(len(rounds), len(ALL))
            for limit in range(0, len(ALL) + 2):
                with self.subTest(seed=seed[0], limit=limit):
                    self.assertEqual(list(propose(FILES, ["pkg"], seed, limit=limit)), rounds[:limit])
            default = propose(FILES, ["pkg"], seed)
            self.assertEqual(list(default), rounds[:2])                             # the default limit
            proposed |= {m["operator"] for m in default.values()}
            orders.add(tuple(self.order(seed, "no-var")))
            turns.add(tuple(self.turns(seed)))
        self.assertGreater(len(orders), 1)      # the seed decides: these four do not all give one order
        self.assertGreater(len(turns), 1)       # ... nor one order of the operators,
        self.assertGreater(len(proposed), 2)    # so the default limit does not cut every proposal to the same two
        self.assertEqual(CB.LIMIT, 2)

    def by_hand(self, seed: str, held: list) -> list:
        """The whole proposal's ids in order with ``held`` rows, by hand: the operators no row has the rule of
        first, a place whose case id a row has left out of its operator's places, then the rounds."""
        cased = {row.get("rule_id") for row in held}
        ids = {row.get("case_id") for row in held}
        turns = [op for op in self.turns(seed) if op not in cased] + [op for op in self.turns(seed) if op in cased]
        places = {op: [m for m in (mid_by_hand(op, *p, FILES[p[0]]) for p in self.order(seed, op))
                       if "k0-" + m not in ids] for op in turns}
        return [places[op][rank] for rank in range(3) for op in turns if rank < len(places[op])]

    def test_held_rows_put_uncased_rules_first_and_pass_over_held_places(self):
        row = lambda rule, case_id="k0-elsewhere": {"case_id": case_id, "tool": "eslint", "rule_id": rule}  # noqa: E731
        moved = passed = 0
        for seed in ("5" * 40, "6" * 40, "7" * 40, "8" * 40):
            plain = list(propose(FILES, ["pkg"], seed, limit=100))
            self.assertEqual(self.by_hand(seed, []), plain)                 # the hand rule is the rule without rows
            for held in ([row("no-var")], [row("yoda"), row("prefer-const")], [row(op) for op in OPERATORS],
                         [row("unknown-rule", "k0-" + NO_VAR_2)], [row("no-var", "k0-" + NO_VAR_B)],
                         [row("unknown-rule", "k0-" + m) for m in (YODA_4, ASSIGN_1, ASSIGN_3)],
                         [row("no-var", NO_VAR_2)], [{"case_id": "k0-" + PREFER_2}], [{}]):
                want = self.by_hand(seed, held)
                for limit in (0, 1, 2, 3, 100):
                    with self.subTest(seed=seed[0], held=held, limit=limit):
                        got = propose(FILES, ["pkg"], seed, limit=limit, held=iter(held))
                        self.assertEqual(list(got), want[:limit])
                        self.assertEqual(got, {m: ALL[m] for m in want[:limit]})
                moved += want != plain and sorted(want) == sorted(plain)
                passed += len(want) < len(plain)
        self.assertGreater(moved, 3)        # rows of a rule changed the order of a whole proposal
        self.assertGreater(passed, 7)       # rows of an id took places out
        # a row of the rule and tool: an operator of another tool's rule of the same name is not behind it
        other_tool = [{"case_id": "k0-x", "tool": "tslint", "rule_id": op} for op in OPERATORS[:2]]
        self.assertEqual(list(propose(FILES, ["pkg"], SEED, limit=100, held=other_tool)),
                         list(propose(FILES, ["pkg"], SEED, limit=100)))
        # a row whose tool or rule is no string cases no rule, and an id that is no string is no place's: the
        # store checks a row's case_id alone, so such a row can be held (and once raised TypeError here)
        plain = propose(FILES, ["pkg"], SEED, limit=100)
        for odd in ({"case_id": "k0-x", "tool": "eslint", "rule_id": ["no-var"]},
                    {"case_id": "k0-x", "tool": {"eslint": 1}, "rule_id": "no-var"},
                    {"case_id": ["k0-" + NO_VAR_2], "tool": None, "rule_id": None}):
            with self.subTest(odd=odd):
                self.assertEqual(list(propose(FILES, ["pkg"], SEED, limit=100, held=[odd])), list(plain))
        data = chain.canonical({"case_id": "k0-x", "provenance": "mutation", "split": "dev", "tool": "eslint",
                                "rule_id": ["no-var"]}) + b"\n"
        self.assertEqual(CS.check(data), [])
        self.assertEqual(list(propose(FILES, ["pkg"], SEED, limit=100, held=CS.held(data))), list(plain))
        # with a case of every rule but one, that rule's operator is proposed first, whatever the seed
        for seed in "0123456789":
            got = propose(FILES, ["pkg"], seed, limit=1, held=[row(op) for op in OPERATORS if op != "yoda"])
            self.assertEqual(list(got), [YODA_4])
        self.assertEqual(CB.case_id("m"), "k0-m")

    def test_only_the_inputs(self):
        files = dict(FILES, **{"other/x.js": b"const o = 1;\n", "pkgs/y.js": b"const p = 1;\n"})
        self.assertEqual(propose(files, ["pkg"], SEED, limit=100), ALL)
        self.assertEqual(set(propose(files, ["pkg/b.js"], SEED, limit=100)), {NO_VAR_B, PREFER_B})
        self.assertEqual(propose(files, [], SEED, limit=100), {})
        everywhere = propose(files, ["."], SEED, limit=100)
        self.assertEqual({m["path"] for m in everywhere.values()}, set(files))

    def test_a_file_is_scanned_once_for_each_distinct_pattern(self):
        class Counted:
            def __init__(self, pattern, calls):
                self.pattern, self.calls = pattern, calls

            def finditer(self, text):
                self.calls.append(self.pattern.pattern)
                return self.pattern.finditer(text)

        calls, catalog = [], CB._of(frozenset(CB.rules()))
        kept = CB._MATCH
        CB._MATCH = {op_id: Counted(pattern, calls) for op_id, pattern in kept.items()}
        try:
            places = CB._places({"pkg/a.js": b"let a = 1;\nvar b = 2;\n"}, ["."], catalog)
        finally:
            CB._MATCH = kept
        self.assertEqual(sorted(calls), sorted({op["match"] for op in catalog}))
        self.assertLess(len(calls), len(catalog))
        for op in catalog:      # and each operator still has its own places
            self.assertEqual(places[op["id"]], [("pkg/a.js", n) for n in (1, 2) if kept[op["id"]].search(
                "let a = 1;\nvar b = 2;\n".split("\n")[n - 1])], op["id"])

    def test_places_left_out(self):
        left_out = {
            "pkg/readme.md": b"const a = 1;\n",                 # not a suffix of the tool
            "pkg/a b.js": b"const a = 1;\n",                    # a path a diff header would quote
            "pkg/\u00e7.js": b"const a = 1;\n",
            "pkg/latin.js": b"const a = '\xe7';\n",             # not UTF-8
            "pkg/crlf.js": b"const a = 1;\r\n",                 # a carriage return in the line
            "pkg/open.js": b"const a = 1;",                     # the last line has no newline
            "pkg/none.js": b"// const a = 1;\nconstant = 1;\nlets = 2;\na !== b; a ==== b; a == b;\n",
        }
        self.assertEqual(propose(left_out, ["."], SEED, limit=100), {})
        kept = propose({"pkg/x.ts": b"  let [p, q] = r;\nif (a===1 && c === 2) {}\n"}, ["."], SEED, limit=100)
        self.assertEqual(sorted(m["diff"].split("\n", 4)[4] for m in kept.values()),
                         ["-  let [p, q] = r;\n+  var [p, q] = r;\n",
                          "-if (a===1 && c === 2) {}\n+if (1===a && c === 2) {}\n"])

    def test_a_line_is_one_place_of_an_operator_and_a_blank_is_not_a_newline(self):
        twice = {"pkg/t.js": b"x===1; p===2;\nz===3;\n"}
        for seed in "01234567":
            with self.subTest(seed=seed):
                got = propose(twice, ["pkg"], seed, limit=2)
                self.assertEqual(sorted(m["line"] for m in got.values()), [1, 2])
        self.assertIn("\n-x===1; p===2;\n+1===x; p===2;\n", "".join(m["diff"] for m in got.values()))
        # one match a line by the patterns themselves: each starts at the line's start (the rewrite replaces all)
        self.assertEqual([op["id"] for op in CB.CATALOG if not op["match"].startswith("^")], [])
        after_blank_lines = propose({"pkg/n.js": b"\n \nconst a = 1;\n"}, ["pkg"], SEED, limit=100)
        self.assertEqual(sorted((m["operator"], m["line"]) for m in after_blank_lines.values()),
                         [("no-var", 3), ("prefer-const", 3)])
        self.assertEqual({m["diff"].split("\n")[4] for m in after_blank_lines.values()}, {"-const a = 1;"})

    def test_the_id_is_of_the_place_and_the_files_bytes(self):
        moved = dict(FILES, **{"pkg/a.js": b"\n" + FILES["pkg/a.js"]})
        self.assertFalse(set(propose(moved, ["pkg/a.js"], SEED, limit=100)) & set(ALL))
        self.assertEqual(propose(FILES, ["pkg"], "other seed", limit=100), ALL)

    def test_only_the_operators_of_the_rules_given(self):
        everything = CB.propose(FILES, ["pkg"], SEED, limit=1000, rules=CB.rules())
        self.assertEqual({m: e for m, e in everything.items() if e["operator"] in RULES}, ALL)
        # FILES has a ``var``, a ``const`` and a ``let`` line of one name: every planted statement has a place;
        # it has no import line, so no-import-assign has none
        self.assertEqual({e["operator"] for e in everything.values()} - set(OPERATORS), {row[0] for row in CB.PLANTED})
        row = {"case_id": "k0-elsewhere", "tool": "eslint", "rule_id": "no-debugger"}
        for rules in ([], [("eslint", "no-var")], [("eslint", "no-debugger")], [("tslint", "no-var")],
                      [("eslint", "no-var"), ("eslint", "no-debugger"), ("eslint", "no-such-rule")],
                      [("eslint", "yoda"), ("eslint", "no-self-assign"), ("eslint", "no-const-assign")]):
            for held in ([], [row]):
                with self.subTest(rules=rules, held=held):
                    whole = CB.propose(FILES, ["pkg"], SEED, limit=1000, held=held, rules=CB.rules())
                    want = [m for m, e in whole.items() if (e["tool"], e["rule_id"]) in rules]
                    got = CB.propose(FILES, ["pkg"], SEED, limit=1000, held=held, rules=iter(rules))
                    self.assertEqual(list(got), want)                   # the whole proposal's order, without the others
                    self.assertEqual(got, {m: everything[m] for m in want})
                    # the limit is of the operators that take part: not the whole proposal's first, filtered
                    self.assertEqual(list(CB.propose(FILES, ["pkg"], SEED, limit=1, held=held, rules=rules)), want[:1])
        self.assertEqual(len(CB.propose(FILES, ["pkg"], SEED, limit=1000, rules=[("eslint", "no-debugger")])), 4)
        with self.assertRaises(TypeError):      # no rule set is no proposal of every operator: the caller names it
            CB.propose(FILES, ["pkg"], SEED)


# tohum/29za: the toy's census rules, as the page lists them; each has an operator written by itself.
CENSUS = ("dot-notation", "no-var", "object-shorthand", "operator-assignment", "prefer-const", "prefer-template", "yoda")
TOY = frozenset(("eslint", rule) for rule in CENSUS)
BRAIN = os.path.dirname(REFEREE)
VEC = "/vec/cases.json"


def rewritten(operator: str, line: str) -> "str | None":
    """What the one operator makes of ``line`` (a file of that one line), ``None`` when it has no place there."""
    got = [m for m in CB.propose({"pkg/x.js": (line + "\n").encode()}, ["pkg"], SEED, limit=100, rules=CB.rules()).values()
           if m["operator"] == operator]
    if not got:
        return None
    (m,) = got
    head, old, *new, end = m["diff"].split("\n")[3:]
    count = "" if len(new) == 1 else ",%d" % len(new)
    assert (head, old, end) == ("@@ -1 +1%s @@" % count, "-" + line, "") and all(n[:1] == "+" for n in new), m["diff"]
    return "\n".join(n[1:] for n in new)


def produce(*argv: str) -> tuple[int, str]:
    proc = subprocess.run([sys.executable, "-m", "cases.build", *argv], cwd=REFEREE, capture_output=True, text=True,
                          timeout=120)
    return proc.returncode, proc.stdout


class Census(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        sys.path.insert(0, os.path.join(BRAIN, "tests"))
        import capture_toy_mutations as capture
        cls.files = capture.toy_files()
        with open(capture.OUT, encoding="utf-8") as fh:
            cls.fixture = json.load(fh)
        cls.proposal = CB.propose(cls.files, ["textkit"], SEED, limit=10 ** 9, rules=TOY)
        cls.capture = capture

    def test_each_operators_rewrite_by_hand(self):
        for operator, line, new in (
                ("dot-notation", "  return list.length;", '  return list["length"];'),
                ("dot-notation", "f(a)[0].b.c;", 'f(a)[0]["b"].c;'),
                ("object-shorthand", "  return list.length;", "  return ({ list: list }).list.length;"),
                ("object-shorthand", "x = this.a + b.c.d;", "x = this.a + ({ b: b }).b.c.d;"),
                ("operator-assignment", "  let total = 0;", "  let total = 0; total = total + 0;"),
                ("operator-assignment", "var $n = f(1);  ", "var $n = f(1); $n = $n + 0;"),
                ("prefer-template", "  return f('a', \"b\");", "  return f(('a' + []), \"b\");"),
                ("prefer-template", 'const s = "it\'s";', 'const s = ("it\'s" + []);'),
                ("yoda", "if (a.b !== 'x' && c == 1) {}", "if ('x' !== a.b && c == 1) {}"),
                ("yoda", "  return n===-1.5;", "  return -1.5===n;"),
                ("yoda", "ok = flag == null;", "ok = null == flag;"),
                ("yoda", "x = nullable === 1 || typeof_ === 2;", "x = 1 === nullable || typeof_ === 2;"),
                ("yoda", "x = f(1) === 1 && $typeof.a != 'b';", "x = f(1) === 1 && 'b' != $typeof.a;"),
                ("yoda", "x = typeof_(a) && b === 1;", "x = typeof_(a) && 1 === b;"),
                ("yoda", "x = my$typeof + mytypeof(a) || b.c != 'd';", "x = my$typeof + mytypeof(a) || 'd' != b.c;"),
        ):
            with self.subTest(operator=operator, line=line):
                self.assertEqual(rewritten(operator, line), new)

    def test_lines_an_operator_leaves(self):
        for operator, line in (
                ("dot-notation", "import a from './a.js';"), ("dot-notation", "// a.b"), ("dot-notation", " * a.b"),
                ("dot-notation", "/* a.b */"), ("dot-notation", "x = 1.5;"), ("dot-notation", "f(...rest);"),
                ("object-shorthand", "import a from './a.js';"), ("object-shorthand", "// a.b"),
                ("object-shorthand", "this.a = 1;"), ("object-shorthand", "new.target;"), ("object-shorthand", "f().a;"),
                ("object-shorthand", "x = 'a.b';"), ("object-shorthand", "a[0].b;"), ("object-shorthand", "x = 1.5;"),
                ("operator-assignment", "const a = 1;"), ("operator-assignment", "let a = 1"),
                ("operator-assignment", "let [a] = b;"), ("operator-assignment", "let a;"),
                ("prefer-template", "import a from './a.js';"), ("prefer-template", "// f('a')"),
                ("prefer-template", "x = {a: 1, 'k': 2};"), ("prefer-template", "x = 'a\\n';"), ("prefer-template", "'use strict';"),
                ("yoda", "if (a === b) {}"), ("yoda", "if (typeof a === 'string') {}"), ("yoda", "if (1 === a) {}"),
                ("operator-assignment", "let a = 1, b = 2;"), ("operator-assignment", "let a = 1; f();"),
                ("operator-assignment", "let a = f(1, 2);"),
                ("yoda", "if (f(a) === 1) {}"), ("yoda", "if (a < 1) {}"),
                ("yoda", "if (typeof  a === 'string') {}"), ("yoda", "if (typeof\ta.b === 'string') {}"),
                ("yoda", "if (typeof a === 'string' && b === 1) {}"),
                ("yoda", "if (null === null) {}"), ("yoda", "x = true == 1;"), ("yoda", "x = false != 'a';"),
        ):
            with self.subTest(operator=operator, line=line):
                self.assertIsNone(rewritten(operator, line))

    def test_the_toys_proposal_is_the_one_the_tool_was_captured_on(self):
        self.assertEqual({mid: (m["operator"], m["path"], m["line"], sha(m["diff"].encode()))
                          for mid, m in self.proposal.items()},
                         {mid: (m["operator"], m["path"], m["line"], m["diff_sha256"])
                          for mid, m in self.fixture["mutations"].items()})
        with open(os.path.join(BRAIN, "targets", "toy", "units.json"), encoding="utf-8") as fh:
            (unit,) = json.load(fh)["units"]
        self.assertEqual((self.fixture["lint_cmd"], unit["inputs"]), (unit["lint_cmd"], ["textkit"]))
        with open(os.path.join(BRAIN, "tests", "fixtures", "toy-repo-eslint.json"), "rb") as fh:
            self.assertEqual(self.fixture["base"], R.record(fh.read(), os.path.join(BRAIN, "tests", "fixtures", "toy-repo"), "/work"))

    def judged(self) -> dict:
        """``{operator: {mid: reasons}}`` of the toy's whole proposal, judged from the captured runs."""
        base, out = R.run_file([self.fixture["base"]] * 3), {}
        for mid, m in self.proposal.items():
            mut = R.run_file([{"tool": "eslint", "violations": self.fixture["mutations"][mid]["violations"]}] * 3)
            reasons, where = CB.judge(m, base, mut)
            self.assertEqual(where, None if reasons else {"line": m["line"], "hunk": {"start": m["line"], "end": m["line"]}})
            out.setdefault(m["operator"], {})[mid] = reasons
        return out

    def test_every_census_rule_has_a_mutation_the_tool_judges_valid_on_the_toy(self):
        judged = self.judged()
        self.assertEqual({op: (sum(not r for r in found.values()), sum(bool(r) for r in found.values()))
                          for op, found in judged.items()},
                         {"dot-notation": (19, 1), "no-var": (2, 0), "object-shorthand": (19, 0),
                          "operator-assignment": (2, 0), "prefer-const": (1, 0), "prefer-template": (29, 1),
                          "yoda": (2, 0)})
        for rule in CENSUS:
            self.assertTrue(any(not r for r in judged[rule].values()), rule)
        # what the tool refuses: a line that already breaks the rule, and a string that was already one side of a
        # concatenation
        refused = {(m["operator"], m["path"], m["line"]): judged[m["operator"]][mid]
                   for mid, m in self.proposal.items() if judged[m["operator"]][mid]}
        self.assertEqual(set(refused), {("dot-notation", "textkit/src/greet.js", 6),
                                        ("prefer-template", "textkit/src/greet.js", 2)})
        self.assertEqual({tuple(r) for r in refused.values()}, {("violation_none",)})

    def test_a_mutation_is_valid_by_its_own_run_only(self):
        base = R.run_file([self.fixture["base"]] * 3)
        valid = sorted(mid for mid, m in self.proposal.items() if m["operator"] in CENSUS
                       and (m["operator"], m["path"], m["line"]) not in (("dot-notation", "textkit/src/greet.js", 6),
                                                                         ("prefer-template", "textkit/src/greet.js", 2)))
        for mid, other in zip(valid, valid[1:] + valid[:1]):
            m, o = self.proposal[mid], self.proposal[other]
            run_of_other = R.run_file([{"tool": "eslint", "violations": self.fixture["mutations"][other]["violations"]}] * 3)
            with self.subTest(mid=mid):
                self.assertEqual(CB.judge(m, base, base), (["violation_none"], None))
                if (m["rule_id"], m["path"], m["line"]) != (o["rule_id"], o["path"], o["line"]):
                    self.assertNotEqual(CB.judge(m, base, run_of_other)[0], [])

    def test_each_of_the_pages_seven_rules_is_producible_and_the_capture_is_of_them(self):
        self.assertEqual((len(TOY), self.capture.RULES, LK.TOY_RULES), (7, TOY, CENSUS))
        self.assertLessEqual(TOY, set(CB.rules()))
        self.assertEqual(set(CB.rules()) - TOY,
                         {("eslint", row[0]) for row in CB.PLANTED} | {("eslint", "no-import-assign")})

    def test_produce_as_the_census_vectors_run_it(self):
        for rule in CENSUS:
            self.assertEqual(produce("produce", "eslint", rule), (0, '{"producible": true}\n'), rule)
        for argv in (("produce", "eslint", "no-such-rule"), ("produce", "tsc", "no-var"), ("produce", "no-var", "eslint"),
                     ("produce", "eslint", "")):
            self.assertEqual(produce(*argv), (0, '{"producible": false}\n'), argv)
        with mock.patch.object(CB, "CATALOG", CB.CATALOG[:1]):
            self.assertEqual([CB.producible("eslint", rule) for rule in ("no-var", "prefer-const")], [True, False])

    def test_produce_refuses_other_argument_lists(self):
        for argv in ((), ("produce",), ("produce", "eslint"), ("produce", "eslint", "no-var", "x"),
                     ("propose", "eslint", "no-var")):
            code, out = produce(*argv)
            self.assertEqual((code, json.loads(out)), (2, {"ok": False, "error": CB.USAGE}), argv)

    @unittest.skipUnless(os.path.exists(VEC), "the seed's vector file is not here")
    def test_the_seeds_census_vectors_ask_for_the_toys_set(self):
        with open(VEC, encoding="utf-8") as fh:
            cases = [case for case in json.load(fh) if case["id"].startswith("census.")]
        asked = set()
        for case in cases:
            words = case["cmd"].split()
            self.assertEqual(words[:4], ["python", "-m", "cases.build", "produce"], case["id"])
            asked.add(tuple(words[4:]))
            self.assertEqual(produce(*words[3:]), (0, '{"producible": true}\n'), case["id"])
            self.assertEqual(produce(*case["changed"]["cmd"].split()[3:]), (0, '{"producible": false}\n'), case["id"])
        self.assertEqual(asked, TOY)


class Reader(unittest.TestCase):
    """``cases.census.of``: the set of one ``targets[]`` entry (tohum/29zd (1), (3), (5))."""

    ENTRY = dict(LK.TARGET, unit_candidates=["lib/a", "web/b"])

    def test_an_entrys_set_is_read_as_written(self):
        got = CC.of(dict(self.ENTRY, census=LK.census()))
        self.assertEqual((got.tool, got.vector, got.rules, got.units), ("eslint", "census", TOY, None))
        self.assertIs(type(got.rules), frozenset)
        # the tool and the rule ids are the entry's own words, whatever the kind; a rule's units are a set
        entry = {"id": "t9", "kind": "copy", "unit_candidates": ["lib/a", "web/b", "c"],
                 "census": {"tool": "tsc", "vector": "v", "rules": [{"rule_id": "x/one", "units": ["web/b", "lib/a", "web/b"]},
                                                                    {"rule_id": "two", "units": ["lib/a"]}]}}
        for kind in ("copy", "toy", "other", None):
            got = CC.of(dict(entry, kind=kind))
            self.assertEqual((got.tool, got.vector, got.rules), ("tsc", "v", {("tsc", "x/one"), ("tsc", "two")}))
            self.assertEqual(got.units, {("tsc", "x/one"): {"lib/a", "web/b"}, ("tsc", "two"): {"lib/a"}})
        self.assertEqual(CC.of({"census": LK.census(["only"])}).rules, {("eslint", "only")})
        self.assertEqual(CC.of({"census": dict(LK.census(["only"]), tool="tsc")}).rules, {("tsc", "only")})

    def test_an_entry_without_the_key_has_no_set_whatever_its_kind(self):
        for kind in ("toy", "copy"):
            self.assertIsNone(CC.of(dict(self.ENTRY, kind=kind)))
        self.assertIsNone(CC.of({}))

    def test_a_set_that_is_not_the_pages_form_is_invalid(self):
        good, units = LK.census(["a", "b"]), {"a": ["lib/a"], "b": ["lib/a", "web/b"]}
        with_units = LK.census(["a", "b"], units)
        self.assertEqual((len(CC.of(dict(self.ENTRY, census=good)).rules), len(CC.of(dict(self.ENTRY, census=with_units)).units)),
                         (2, 2))
        rule = {"rule_id": "a"}
        bad = [None, [], "eslint", 7, {}, [good],
               {k: v for k, v in good.items() if k != "tool"}, {k: v for k, v in good.items() if k != "vector"},
               {k: v for k, v in good.items() if k != "rules"}, dict(good, units=["lib/a"]), dict(good, kind="toy"),
               dict(good, tool=""), dict(good, tool=["eslint"]), dict(good, tool=None), dict(good, tool=["eslint", "tsc"]),
               dict(good, vector=""), dict(good, vector=None), dict(good, vector=3),
               dict(good, rules=[]), dict(good, rules={}), dict(good, rules={"rule_id": "a"}), dict(good, rules=None),
               dict(good, rules="a"), dict(good, rules=["a"]), dict(good, rules=[["eslint", "a"]]), dict(good, rules=[{}]),
               dict(good, rules=[rule, None]),
               dict(good, rules=[{"rule_id": ""}]), dict(good, rules=[{"rule_id": 1}]), dict(good, rules=[{"rule_id": None}]),
               dict(good, rules=[dict(rule, tool="eslint")]), dict(good, rules=[rule, {"rule_id": "b", "options": []}]),
               dict(good, rules=[{"id": "a"}]),
               dict(good, rules=[rule, rule]), dict(good, rules=[rule, {"rule_id": "b"}, rule]),
               # units in some rules only, whichever comes first
               dict(good, rules=[dict(rule, units=["lib/a"]), {"rule_id": "b"}]),
               dict(good, rules=[rule, {"rule_id": "b", "units": ["lib/a"]}]),
               # units that are no non-empty list of the entry's unit candidates
               LK.census(["a", "b"], dict(units, b=[])), LK.census(["a", "b"], dict(units, b="lib/a")),
               LK.census(["a", "b"], dict(units, b=None)), LK.census(["a", "b"], dict(units, b={"lib/a": 1})),
               LK.census(["a", "b"], dict(units, b=["lib/a", "lib"])), LK.census(["a", "b"], dict(units, b=["lib/a/"])),
               LK.census(["a", "b"], dict(units, b=["lib/a", 1])), LK.census(["a", "b"], dict(units, a=[["lib/a"]])),
               LK.census(["a", "b"], dict(units, b=["other"]))]
        for census in bad:
            with self.subTest(census=census), self.assertRaises(CC.Invalid) as caught:
                CC.of(dict(self.ENTRY, census=census))
            self.assertEqual(caught.exception.reasons, ["census_invalid"])
        # the units are the entry's own candidates: the same set under an entry that does not name them
        for candidates in ([], ["lib/a"], "lib/a web/b", None, {"lib/a": 1, "web/b": 1}, [["lib/a", "web/b"]]):
            with self.subTest(candidates=candidates), self.assertRaises(CC.Invalid):
                CC.of(dict(self.ENTRY, unit_candidates=candidates, census=with_units))
        entry = dict(self.ENTRY, census=with_units)
        del entry["unit_candidates"]
        with self.assertRaises(CC.Invalid):
            CC.of(entry)
        # a set without units asks nothing of the candidates
        self.assertEqual(len(CC.of({"census": good}).rules), 2)

    def test_the_module_keeps_no_set(self):
        # tohum/29zd (3): no table by kind, the toy's neither; the module's names are its reader's
        self.assertEqual(sorted(name for name in vars(CC) if not name.startswith("_")),
                         ["Census", "Invalid", "KEYS", "annotations", "dataclass", "of"])
        self.assertEqual(CC.KEYS, {"tool", "vector", "rules"})

    @unittest.skipUnless(os.path.exists(VEC), "the seed's vector file is not here")
    def test_a_set_written_from_the_seeds_census_copy_vectors_is_read_whole(self):
        # tohum/29zc:16-19, the numbers by hand: the set written as tohum/29zd (1) from the cases (a rule's units
        # from the case's purpose) is read as its 186 rules, each in its units
        with open(VEC, encoding="utf-8") as fh:
            cases = [case for case in json.load(fh) if case["id"].startswith("census_copy.")]
        asked = {}
        for case in cases:
            words = case["cmd"].split()
            self.assertEqual((words[:5], len(words)), (["python", "-m", "cases.build", "produce", "eslint"], 6), case["id"])
            self.assertNotIn(words[5], asked, case["id"])
            self.assertEqual(case["purpose"].count("; enabled in: "), 1, case["id"])
            named = case["purpose"].split("; enabled in: ")[1]
            self.assertTrue(named.endswith("."), case["id"])
            asked[words[5]] = named[:-1].split(", ")
            self.assertEqual(case["changed"]["cmd"], "python -m cases.build produce eslint no-such-rule", case["id"])
        candidates = sorted(set().union(*asked.values()))
        got = CC.of({"id": "t2", "kind": "copy", "unit_candidates": candidates,
                     "census": LK.census(sorted(asked), asked, vector="census_copy")})
        self.assertEqual((len(got.rules), got.rules, got.vector), (186, set(got.units), "census_copy"))
        self.assertEqual(got.units, {("eslint", rule): frozenset(units) for rule, units in asked.items()})
        self.assertEqual(sorted(sum(unit in units for units in got.units.values()) for unit in candidates),
                         [103, 127, 130, 182])
        self.assertEqual([sum(len(units) == n for units in got.units.values()) for n in (4, 3, 2, 1)], [101, 25, 3, 57])
        # the copy's set is not the toy's (tohum/29za): it holds two rules of it
        self.assertEqual(got.rules & TOY, {("eslint", "no-var"), ("eslint", "prefer-const")})


class Planted(unittest.TestCase):
    """The planted statements' operators (``cases.build.PLANTED``) and what ESLint said of each on the rules
    fixture (``tests/fixtures/rule-mutations.json``, captured by ``tests/capture_rule_mutations.py``)."""

    @classmethod
    def setUpClass(cls):
        sys.path.insert(0, os.path.join(BRAIN, "tests"))
        import capture_rule_mutations as capture
        cls.capture = capture
        cls.files = capture.toy.tree_files(capture.TREE)
        with open(capture.OUT, encoding="utf-8") as fh:
            cls.fixture = json.load(fh)
        cls.proposal = CB.propose(cls.files, capture.UNIT["inputs"], SEED, limit=10 ** 9, rules=capture.RULES)
        cls.enabled = re.findall(r'^ +"([^"\n]+)": "error",$', cls.files["eslint.config.mjs"].decode(), re.M)

    def test_each_statement_by_hand(self):
        for operator, line, new in (
                ("no-debugger", "  const a = 1;", "  const a = 1; debugger;"),
                ("no-debugger", "let $b = f(1);  ", "let $b = f(1); debugger;"),
                ("no-debugger", "\tvar c=[];", "\tvar c=[]; debugger;"),
                ("no-const-assign", "const total = 0;", "const total = 0; total = 0;"),
                ("no-self-assign", "  let total = 0;", "  let total = 0; total = total;"),
                ("no-self-assign", "var _n = x.y;", "var _n = x.y; _n = _n;"),
                ("no-cond-assign", "let n = 0;", "let n = 0; if (n = Math.random()) void 0;"),
                ("no-dupe-keys", "const k = 1;", "const k = 1; void { k: 0, k: 0 };"),
                ("no-unused-vars", "const k = 1;", "const k = 1; const k$unused = 0;"),
                ("use-isnan", "const N = 1;", "const N = 1; void (N === NaN);"),
                ("no-control-regex", "const r = 1;", "const r = 1; void /\\x00/.test(r);"),
                ("no-useless-backreference", "const r = 1;", "const r = 1; void /\\1(a)/.test(r);"),
                ("no-useless-escape", "const r = 1;", 'const r = 1; void "\\q";'),
                ("no-irregular-whitespace", "const r = 1;", "const r = 1; void r;"),
                ("no-misleading-character-class", "const r = 1;", "const r = 1; void /[\U0001f44d]/.test(r);"),
                ("valid-typeof", "let v = 1;", 'let v = 1; void (typeof v === "strnig");'),
                ("no-alert", "let v = 1;", "let v = 1; globalThis.alert(v);"),
                ("no-delete-var", "let v = 1;", "let v = 1; delete v;"),
                ("no-nonoctal-decimal-escape", "let v = 1;", 'let v = 1; void "\\8";'),
                ("no-with", "  const v = {};", "  const v = {}; with (Object(v)) void 0;"),
                # the one statement of two lines: the declaration line is replaced by two
                ("no-unexpected-multiline", "  let v = 1;  ", "  let v = 1; void v\n(0);"),
                ("no-import-assign", "import X from \"m\";", "import X from \"m\"; X = 0;"),
                ("no-import-assign", "  import X, { y } from 'm';  ", "  import X, { y } from 'm'; X = 0;"),
                ("no-import-assign", "import { a } from \"m\";", "import { a } from \"m\"; a = 0;"),
                ("no-import-assign", "import {$a, b} from \"m\";", "import {$a, b} from \"m\"; $a = 0;"),
                ("no-import-assign", "import type from \"m\";", "import type from \"m\"; type = 0;"),
                ("no-import-assign", 'import X from "m" with { type: "json" };', 'import X from "m" with { type: "json" }; X = 0;'),
        ):
            with self.subTest(operator=operator, line=line):
                self.assertEqual(rewritten(operator, line), new)

    def test_lines_a_statement_is_not_planted_after(self):
        for operator, line in (
                ("no-debugger", "const a = 1"), ("no-debugger", "let a;"), ("no-debugger", "const [a] = b;"),
                ("no-debugger", "const a = 1, b = 2;"), ("no-debugger", "const a = 1; f();"),
                ("no-debugger", "const a = f(1, 2);"), ("no-debugger", "a = 1;"), ("no-debugger", "constant = 1;"),
                ("no-debugger", "const a = 1; // b"), ("no-debugger", "export const a = 1;"),
                ("no-const-assign", "let a = 1;"), ("no-const-assign", "var a = 1;"),
                ("no-self-assign", "const a = 1;"), ("no-cond-assign", "const a = 1;"),
                # no-import-assign: a namespace, a renamed first name, a ``;`` in the module's name, types, an
                # effect, an import cut by the line's end, text after the ``;``, no ``;``, and lines that are no
                # import declaration
                ("no-import-assign", 'import * as n from "m";'), ("no-import-assign", 'import { a as b } from "m";'),
                ("no-import-assign", 'import X from "a;b";'),
                ("no-import-assign", 'import type X from "m";'), ("no-import-assign", 'import { type X } from "m";'),
                ("no-import-assign", 'import "m";'), ("no-import-assign", "import {"),
                ("no-import-assign", 'import X from "m"; // c'), ("no-import-assign", 'import X from "m"'),
                ("no-import-assign", 'import x = require("m");'), ("no-import-assign", 'import("m");'),
                ("no-import-assign", 'const a = import("m");'), ("no-import-assign", 'imports.X = 1;'),
        ):
            with self.subTest(operator=operator, line=line):
                self.assertIsNone(rewritten(operator, line))

    def test_every_row_is_one_operator_of_its_rule_on_the_declaration_line(self):
        # each row's operator on a ``const``, a ``let`` and a ``var`` line: the row's words decide which it takes,
        # and what it makes is the line, a blank and the row's statement with the name in it
        only = {"no-const-assign": {"const"}, "no-self-assign": {"let", "var"}, "no-cond-assign": {"let", "var"}}
        self.assertEqual(len({row[0] for row in CB.PLANTED}), len(CB.PLANTED))
        for rule, words, statement in CB.PLANTED:
            (op,) = [op for op in CB.CATALOG if op["id"] == rule]
            self.assertEqual((op["tool"], op["rule_id"]), ("eslint", rule))
            self.assertEqual(set(words.split("|")), only.get(rule, {"const", "let", "var"}), rule)
            for word in ("const", "let", "var"):
                with self.subTest(rule=rule, word=word):
                    line = "  %s it = [1];" % word
                    want = line + " " + statement.replace("<n>", "it") if word in words.split("|") else None
                    self.assertEqual(rewritten(rule, line), want)

    def test_the_fixtures_proposal_is_the_one_the_tool_was_captured_on(self):
        self.assertEqual({mid: (m["operator"], m["path"], m["line"], sha(m["diff"].encode()))
                          for mid, m in self.proposal.items()},
                         {mid: (m["operator"], m["path"], m["line"], m["diff_sha256"])
                          for mid, m in self.fixture["mutations"].items()})
        self.assertEqual((self.fixture["lint_cmd"], self.fixture["base"]),
                         (self.capture.UNIT["lint_cmd"], {"tool": "eslint", "violations": []}))
        # the config is outside the unit's inputs and enables 69 core rules (no plugin's), each once and as
        # "error" alone, by one object that both of its blocks take (modules and scripts); one script turns one
        # rule off for itself
        config = self.files["eslint.config.mjs"].decode()
        self.assertEqual((len(self.enabled), len(set(self.enabled)), [r for r in self.enabled if "/" in r]), (69, 69, []))
        self.assertEqual((config.count('"error"'), config.count("const rules = {"), config.count("    rules,\n"),
                          config.count("rules"), config.count("sourceType")), (69, 1, 2, 3, 2))
        self.assertEqual(re.findall(r'files: (.*),\n +languageOptions: \{ ecmaVersion: 2024, sourceType: ("\w+"), '
                                    r'globals: \{ console: "readonly" \} \},\n', config),
                         [('["**/*.js"]', '"module"'), ('["**/*.cjs"]', '"commonjs"')])
        self.assertEqual({path: data.count(b"eslint") for path, data in self.files.items() if path.startswith("pkg/")},
                         {"pkg/package.json": 0, "pkg/src/stats.js": 0, "pkg/src/zero.js": 0, "pkg/src/total.cjs": 0,
                          "pkg/src/count.cjs": 1})
        self.assertEqual(self.files["pkg/src/count.cjs"].split(b"\n")[0], b'/* eslint no-redeclare: "off" */')

    # The declaration lines of the fixture, by word, and its one import line.
    LET = (("pkg/src/stats.js", 3), ("pkg/src/total.cjs", 2), ("pkg/src/count.cjs", 3))
    CONST = (("pkg/src/stats.js", 7),)
    IMPORT = (("pkg/src/stats.js", 1),)
    # The statements that are a syntax error in strict code (the module docstring's "script statements").
    SCRIPT_ONLY = ("no-delete-var", "no-dupe-args", "no-nonoctal-decimal-escape", "no-octal", "no-with")

    def said(self, mid: str) -> tuple:
        """What the capture and the judgement say of one place: ``("refused", the reader's reasons)`` for an
        output the reader gave no record of, else ``judge``'s answer."""
        m, captured = self.proposal[mid], self.fixture["mutations"][mid]
        if "refused" in captured:
            self.assertNotIn("violations", captured)
            return ("refused", captured["refused"])
        base = R.run_file([self.fixture["base"]] * 3)
        self.assertEqual(CB.judge(m, base, base), (["violation_none"], None), mid)
        return CB.judge(m, base, R.run_file([{"tool": "eslint", "violations": captured["violations"]}] * 3))

    def expected(self, operator: str, path: str, line: int) -> tuple:
        """The whole table, as rules: what the tool's run of each place of the fixture comes to."""
        if operator in self.SCRIPT_ONLY and path.endswith(".js"):
            return ("refused", ["fatal:" + path])               # a module: a parse error, no record
        if operator == "no-dupe-args" and path == "pkg/src/total.cjs":
            return (["violations_many:2"], None)                # no-redeclare is on there and reports the name too
        if operator == "no-redeclare" and path == "pkg/src/count.cjs":
            return (["violation_none"], None)                   # the file turns the rule off
        if operator == "no-unexpected-multiline":               # two lines; the tool reports the second
            return ([], {"line": line + 1, "hunk": {"start": line, "end": line + 1}})
        return ([], {"line": line, "hunk": {"start": line, "end": line}})

    def test_every_place_of_the_fixture_is_judged_as_the_table_says(self):
        words = {"no-const-assign": self.CONST, "prefer-const": self.CONST, "no-self-assign": self.LET,
                 "no-cond-assign": self.LET, "no-import-assign": self.IMPORT}
        operators = sorted({row[0] for row in CB.PLANTED} | {"no-var", "prefer-const", "no-import-assign"})
        want = {(op, path, line): self.expected(op, path, line)
                for op in operators for path, line in words.get(op, self.LET + self.CONST)}
        got = {(m["operator"], m["path"], m["line"]): self.said(mid) for mid, m in self.proposal.items()}
        self.assertEqual(got, want)
        # every operator of the capture's rules is among them, each has a place the tool judges valid, and the
        # config enables each one's rule
        valid = {op for (op, _, _), (reasons, _) in got.items() if reasons == []}
        self.assertEqual({("eslint", op) for op in valid}, self.capture.RULES)
        self.assertEqual(valid, set(operators))
        self.assertLessEqual(valid, set(self.enabled))
        # a script statement is valid in scripts alone, and no-dupe-args only in the one without no-redeclare
        for op in self.SCRIPT_ONLY:
            ok = sorted(path for (o, path, _), (reasons, _) in got.items() if o == op and reasons == [])
            self.assertEqual(ok, ["pkg/src/count.cjs"] if op == "no-dupe-args" else ["pkg/src/count.cjs", "pkg/src/total.cjs"])

    def test_a_statement_of_two_lines_makes_a_case_of_both_lines_with_the_oracle_on_the_second(self):
        source = b"let v = 1;\nexport { v };\n"
        ((mid, m),) = CB.propose({"a.js": source}, ["."], SEED, rules={("eslint", "no-unexpected-multiline")}).items()
        self.assertEqual(m["diff"], "diff --git a/a.js b/a.js\n--- a/a.js\n+++ b/a.js\n@@ -1 +1,2 @@\n"
                                    "-let v = 1;\n+let v = 1; void v\n+(0);\n")
        self.assertEqual((m["line"], m["path"], m["operator"]), (1, "a.js", "no-unexpected-multiline"))

        def built(*violations):
            files = {"base.jsonl": run(), CB.run_path(mid): run(*violations)}
            index = {"base_run_sha256": sha(files["base.jsonl"]),
                     "mutations": {mid: {"verdict": "verified", "reasons": [], "run_sha256": sha(files[CB.run_path(mid)])}}}
            return CB.build(SEED, {mid: m}, index, files.get, {"a.js": source}.get, FW.fingerprint, ".")

        got = built(v("no-unexpected-multiline", 2, "a.js"))
        (case,) = got["cases"]
        self.assertEqual(case["touched_paths"], [{"path": "a.js", "hunks": [{"start": 1, "end": 2}]}])
        self.assertEqual(got["oracle"][case["case_id"]]["evidence_refs"], [{"path": "a.js", "line_start": 2, "line_end": 2}])
        self.assertTrue(CB.hit(got["oracle"][case["case_id"]], case, None))
        # the line after the two is outside the region, and a second violation on the first line is one too many
        self.assertEqual(built(v("no-unexpected-multiline", 3, "a.js"))["refused"],
                         {mid: ["violation_none", "violation_outside_region:1"]})
        self.assertEqual(built(v("no-unexpected-multiline", 2, "a.js"), v("no-unexpected-multiline", 1, "a.js"))["refused"],
                         {mid: ["violations_many:2"]})

    def test_produce_answers_true_for_each(self):
        for rule in ("no-debugger", "valid-typeof", "no-irregular-whitespace"):
            self.assertEqual(produce("produce", "eslint", rule), (0, '{"producible": true}\n'), rule)
        for rule, _, _ in CB.PLANTED:
            self.assertTrue(CB.producible("eslint", rule), rule)


class Judgement(unittest.TestCase):
    M = ALL[NO_VAR_2]
    BASE = run(v("no-var", 1), v("no-eval", 4))
    # a hunk that makes two lines of line 2: the base's line 4 is the mutated tree's line 5
    WIDE = mutation("diff --git a/pkg/a.js b/pkg/a.js\n--- a/pkg/a.js\n+++ b/pkg/a.js\n@@ -2 +2,2 @@\n"
                    "-const b = 2;\n+var b = 2;\n+var e = 5;\n", line=2)

    def test_exactly_one_new_violation_in_the_region(self):
        self.assertEqual(CB.judge(self.M, self.BASE, run(v("no-var", 1), v("no-var", 2), v("no-eval", 4))),
                         ([], {"line": 2, "hunk": {"start": 2, "end": 2}}))

    def test_a_violation_the_hunk_shifted_is_not_new(self):
        shifted = run(v("no-var", 1), v("no-var", 3), v("no-eval", 5))
        self.assertEqual(CB.judge(self.WIDE, self.BASE, shifted), ([], {"line": 3, "hunk": {"start": 2, "end": 3}}))
        # the base's line 4 is the mutated tree's line 5 and no other: a no-eval reported at 4 is new, outside the region
        beside = run(v("no-var", 1), v("no-var", 3), v("no-eval", 4), v("no-eval", 5))
        self.assertEqual(CB.judge(self.WIDE, self.BASE, beside), (["violation_outside_region:1"], None))

    def test_no_new_violation(self):
        self.assertEqual(CB.judge(self.M, self.BASE, self.BASE), (["violation_none"], None))
        # the replaced line already violated the rule: the mutation planted nothing
        base = run(v("no-var", 1), v("no-var", 2))
        self.assertEqual(CB.judge(self.M, base, base), (["violation_none"], None))
        # fewer violations than the base is none new either
        self.assertEqual(CB.judge(self.M, self.BASE, run()), (["violation_none"], None))

    def test_a_base_violation_of_another_rule_on_the_line_carries_nothing(self):
        base = run(v("no-var", 1), v("no-eval", 2))
        self.assertEqual(CB.judge(self.M, base, run(v("no-var", 1), v("no-eval", 2), v("no-var", 2))),
                         ([], {"line": 2, "hunk": {"start": 2, "end": 2}}))
        # nor does the same rule's violation of another file on that line
        base = run(v("no-var", 1), v("no-var", 2, "pkg/b.js"))
        self.assertEqual(CB.judge(self.M, base, run(v("no-var", 1), v("no-var", 2), v("no-var", 2, "pkg/b.js")))[0], [])

    def test_more_than_one_in_the_region(self):
        both = run(v("no-var", 1), v("no-var", 2), v("no-var", 3), v("no-eval", 5))
        self.assertEqual(CB.judge(self.WIDE, self.BASE, both), (["violations_many:2"], None))
        two_rules = run(v("no-var", 1), v("no-var", 2), v("no-eval", 2), v("no-eval", 4))
        self.assertEqual(CB.judge(self.M, self.BASE, two_rules), (["violations_many:2"], None))
        # one (rule, line) reported twice is one violation
        twice = run(v("no-var", 1), v("no-var", 2), v("no-var", 2), v("no-eval", 4))
        self.assertEqual(CB.judge(self.M, self.BASE, twice)[0], [])

    def test_a_new_violation_outside_the_region(self):
        for name, extra in (("another line", v("no-var", 3)), ("another file", v("no-var", 2, "pkg/b.js"))):
            with self.subTest(name):
                self.assertEqual(CB.judge(self.M, self.BASE, run(v("no-var", 1), v("no-var", 2), v("no-eval", 4), extra)),
                                 (["violation_outside_region:1"], None))
                self.assertEqual(CB.judge(self.M, self.BASE, run(v("no-var", 1), v("no-eval", 4), extra)),
                                 (["violation_none", "violation_outside_region:1"], None))

    def test_the_one_new_violation_is_of_another_rule(self):
        self.assertEqual(CB.judge(self.M, self.BASE, run(v("no-var", 1), v("no-eval", 2), v("no-eval", 4))),
                         (["rule_unexpected"], None))

    def test_the_runs(self):
        good = run(v("no-var", 1), v("no-var", 2), v("no-eval", 4))
        noisy = R.run_file([{"tool": "eslint", "violations": [v("no-var", 1), v("no-var", n)]} for n in (2, 2, 3)])
        for name, base, mut, want in (
                ("a base that is no run file", b"not json\n", good, "run_unusable"),
                ("a mutated run of two lines", self.BASE, b"\n".join(good.split(b"\n")[:2]) + b"\n", "run_unusable"),
                ("a base that differs between runs", noisy, good, "tool_nondeterministic"),
                ("a mutated run that differs between runs", self.BASE, noisy, "tool_nondeterministic"),
                ("another tool's base", run(v("no-var", 1), tool="tsc"), good, "tool_unexpected"),
                ("another tool's mutated run", self.BASE, run(v("no-var", 1), v("no-var", 2), tool="tsc"),
                 "tool_unexpected")):
            with self.subTest(name):
                self.assertEqual(CB.judge(self.M, base, mut), ([want], None))

    def test_a_mutation_that_is_not_one(self):
        good = run(v("no-var", 1), v("no-var", 2), v("no-eval", 4))
        two = self.M["diff"] + ALL[NO_VAR_B]["diff"]
        deletion = "diff --git a/pkg/a.js b/pkg/a.js\n--- a/pkg/a.js\n+++ b/pkg/a.js\n@@ -2 +1,0 @@\n-const b = 2;\n"
        rename = self.M["diff"].replace("b/pkg/a.js", "b/pkg/z.js")
        for name, m in (("not an object", [self.M]), ("a key short", {k: x for k, x in self.M.items() if k != "tool"}),
                        ("a key more", dict(self.M, note="x")), ("an empty rule", dict(self.M, rule_id="")),
                        ("a line that is a string", dict(self.M, line="2")), ("a line that is true", dict(self.M, line=True)),
                        ("a diff that is none", dict(self.M, diff="no diff")), ("a diff of two files", dict(self.M, diff=two)),
                        ("a diff of another file", dict(self.M, path="pkg/b.js")),
                        ("a hunk with no mutated line", dict(self.M, diff=deletion)),
                        ("a rename", dict(self.M, diff=rename))):
            with self.subTest(name):
                self.assertEqual(CB.judge(m, self.BASE, good), (["mutation_unusable"], None))
        self.assertEqual(CB.judge(self.M, self.BASE, good)[0], [])


class World(TK.Base):
    """``runner.kos.results`` on the tree with ``A_JS``, and ``cases.build.build`` on what it wrote."""

    def setUp(self) -> None:
        super().setUp()
        write_tree(self.tree, {"pkg/a.js": A_JS, "pkg/b.js": B_JS})

    def kos(self, mutations: dict, candidates=None, red=TK.RED, runner=None) -> dict:
        return K.results(TK.recipe(), self.tree, {"operating": TK.operating()}, red, candidates or {}, self.out,
                         runner=runner or FakeDocker(), base=self.runs,
                         mutations={mid: m["diff"].encode() for mid, m in mutations.items()})

    def read(self, path: str) -> bytes | None:
        full = os.path.join(self.out, path)
        return TK.read(full) if os.path.isfile(full) else None

    def source(self, path: str) -> bytes | None:
        return D._read_regular(self.tree, path)

    def build(self, mutations: dict, index=None, read=None) -> dict:
        index = json.loads(self.read("index.json")) if index is None else index
        return CB.build(SEED, mutations, index, read or self.read, self.source, FW.fingerprint, UNIT)


class Oracle(World):
    """Test 2: the oracle findings of the built cases, scored by the hit rule: recall 1,0."""

    def recall(self, built: dict, findings: list) -> float:
        hit = [c for c in built["cases"] if any(CB.hit(f, c) for f in findings)]
        return len(hit) / len(built["cases"])

    def test_oracle_findings_recall_one(self):
        self.kos(ALL)
        built = self.build(ALL)
        # the stand-in knows no-var only: its three mutations are the cases, the others plant nothing it reports
        self.assertEqual([c["mutation_id"] for c in built["cases"]], sorted([NO_VAR_2, NO_VAR_3, NO_VAR_B]))
        self.assertEqual(built["refused"], {m: ["violation_none"] for m in (PREFER_2, PREFER_B, YODA_4, ASSIGN_1, ASSIGN_3)})
        self.assertEqual(sorted(built["oracle"]), sorted(c["case_id"] for c in built["cases"]))
        self.assertEqual(self.recall(built, list(built["oracle"].values())), 1.0)
        # each oracle finding hits its own case and no other (two of the cases share file and rule)
        for case in built["cases"]:
            for case_id, finding in built["oracle"].items():
                with self.subTest(case=case["case_id"], finding=case_id):
                    self.assertEqual(CB.hit(finding, case), case_id == case["case_id"])

    def test_findings_that_are_not_the_oracles_lose_recall(self):
        self.kos(ALL)
        built = self.build(ALL)
        oracle = list(built["oracle"].values())
        self.assertEqual(self.recall(built, oracle[:2]), 2 / 3)
        self.assertEqual(self.recall(built, []), 0.0)
        down = [dict(f, evidence_refs=[dict(r, line_start=r["line_start"] + 5, line_end=r["line_end"] + 5)
                                       for r in f["evidence_refs"]]) for f in oracle]
        self.assertEqual(self.recall(built, down), 0.0)
        self.assertEqual(self.recall(built, [dict(f, rule_id="no-eval") for f in oracle]), 0.0)

    def test_the_oracle_is_where_the_tool_reported(self):
        self.kos({NO_VAR_3: ALL[NO_VAR_3]})
        built = self.build({NO_VAR_3: ALL[NO_VAR_3]})
        self.assertEqual(built["oracle"], {"k0-" + NO_VAR_3: {
            "class_level": "K0", "property": "lint", "file": "pkg/a.js", "tool": "eslint", "rule_id": "no-var",
            "evidence_refs": [{"path": "pkg/a.js", "line_start": 3, "line_end": 3}]}})
        record = json.loads(self.read(CB.run_path(NO_VAR_3)).split(b"\n")[0])
        self.assertIn({"rule_id": "no-var", "path": "pkg/a.js", "line": 3, "fix": [3, 3]}, record["violations"])


K0 = {"case_id": "k0-x", "class_level": "K0", "property": "lint", "provenance": "mutation", "base_sha": SEED,
      "mutation_id": "x", "touched_paths": [{"path": "src/a.ts", "hunks": [{"start": 10, "end": 12}]}],
      "tool": "eslint", "rule_id": "no-var", "split": "dev", "group": "src",
      "validity_evidence": {"kind": "tool_diff", "ref": "m/x/mut.jsonl", "output_sha256": "0" * 64}}
K3 = {"case_id": "k3-y", "class_level": "K3", "property": "authz", "provenance": "human_fix", "base_sha": SEED,
      "fix_sha": "9" * 40, "touched_paths": [{"path": "src/svc.ts", "hunks": [{"start": 40, "end": 50}],
                                              "symbol": "Svc.find"}],
      "split": "dev", "group": "src",
      "validity_evidence": {"kind": "test_diff", "ref": "x", "output_sha256": "0" * 64}}


def ref(path: str, first: int, last: int | None = None) -> dict:
    return {"path": path, "line_start": first, "line_end": first if last is None else last}


def k0_finding(*refs: dict, **over) -> dict:
    return dict({"class_level": "K0", "property": "lint", "file": "src/a.ts", "tool": "eslint", "rule_id": "no-var",
                 "claim": "x", "evidence_refs": list(refs)}, **over)


def k3_finding(*refs: dict, **over) -> dict:
    return dict({"class_level": "K3", "property": "authz", "file": "src/svc.ts", "symbol": "Svc.other",
                 "claim": "x", "evidence_refs": list(refs),
                 "required_change": [{"file": "src/svc.ts", "op": "add_guard"}]}, **over)


class Hit(unittest.TestCase):
    """Test 4: the right file on another line is no hit (K0); outside the symbol is none (K3)."""

    def test_k0_the_mapped_line(self):
        for line in (10, 11, 12):
            self.assertTrue(CB.hit(k0_finding(ref("src/a.ts", line)), K0))
        self.assertTrue(CB.hit(k0_finding(ref("src/a.ts", 10, 12)), K0))
        # the primary reference alone decides: what follows it changes nothing
        self.assertTrue(CB.hit(k0_finding(ref("src/a.ts", 11), ref("src/z.ts", 1), ref("src/a.ts", 1, 500)), K0))
        self.assertTrue(CB.hit(k0_finding(ref("src/a.ts", 11), None, "x"), K0))

    def test_k0_only_the_primary_reference_can_hit(self):
        inside = ref("src/a.ts", 11)
        for name, finding in (
                ("another file first", k0_finding(ref("src/z.ts", 1), inside)),
                ("another line of the file first", k0_finding(ref("src/a.ts", 9), inside)),
                ("a wider reference first", k0_finding(ref("src/a.ts", 9, 12), inside)),
                ("a reversed reference first", k0_finding(ref("src/a.ts", 12, 10), inside)),
                ("no reference first", k0_finding(None, inside)),
                ("a string first", k0_finding("src/a.ts:11", inside)),
                ("inside as the third", k0_finding(ref("src/a.ts", 13), ref("src/a.ts", 9), inside))):
            for level in CB.DETERMINISTIC:
                with self.subTest(name, level=level):
                    self.assertFalse(CB.hit(finding, dict(K0, class_level=level)))
                    self.assertFalse(CB.hit(finding, dict(K0, class_level=level), 15))
                    # the control: the same finding with the inside reference first is a hit
                    turned = dict(finding, evidence_refs=[inside] + finding["evidence_refs"][:-1])
                    self.assertTrue(CB.hit(turned, dict(K0, class_level=level)))

    def test_k0_the_primary_reference_is_in_the_finding_s_file(self):
        # tohum/26q (3): the hit reads the ref the fingerprint and the gate read; a first ref on another path
        # than ``file`` is no line, though it lies in a hunk of that path
        inside = ref("src/a.ts", 11)
        for name, over in (("another file", {"file": "src/z.ts"}), ("no file", {"file": None}),
                           ("a file that is no string", {"file": ["src/a.ts"]})):
            for level in CB.DETERMINISTIC:
                with self.subTest(name, level=level):
                    self.assertFalse(CB.hit(k0_finding(inside, **over), dict(K0, class_level=level)))
                    self.assertTrue(CB.hit(k0_finding(inside), dict(K0, class_level=level)))
        # K3 and above read any reference: the finding's file does not enter
        self.assertTrue(CB.hit(k3_finding(ref("src/svc.ts", 45), file="src/z.ts", symbol="Svc.find"), K3))

    def test_k3_any_reference_can_hit(self):
        inside = ref("src/svc.ts", 45)
        for first in (ref("src/svc.ts", 400), ref("src/other.ts", 45), None, ref("src/svc.ts", 50, 40)):
            with self.subTest(first=first):
                self.assertTrue(CB.hit(k3_finding(first, inside), K3, 15))
                self.assertTrue(CB.hit(k3_finding(inside, first), K3, 15))
                self.assertFalse(CB.hit(k3_finding(first), K3, 15))

    def test_the_rules_of_the_catalog(self):
        rules = sorted(RULES + tuple(row[0] for row in CB.PLANTED) + ("no-import-assign",))
        self.assertEqual(CB.rules(), [("eslint", r) for r in rules])
        self.assertEqual(set(CB.rules()), {(op["tool"], op["rule_id"]) for op in CB.CATALOG})
        twice = CB.CATALOG + (dict(CB.CATALOG[0]), {"tool": "a", "rule_id": "z"})
        with mock.patch.object(CB, "CATALOG", twice):     # an operator more of a rule is not a rule more; sorted
            self.assertEqual(CB.rules(), [("a", "z")] + [("eslint", r) for r in rules])

    def test_k0_the_right_file_and_rule_on_another_line_is_no_hit(self):
        for name, finding in (
                ("the line before the hunk", k0_finding(ref("src/a.ts", 9))),
                ("the line after it", k0_finding(ref("src/a.ts", 13))),
                ("a reference wider than the hunk", k0_finding(ref("src/a.ts", 9, 12))),
                ("a reference running past it", k0_finding(ref("src/a.ts", 12, 13))),
                ("a reference of the whole file", k0_finding(ref("src/a.ts", 1, 500))),
                ("the same line of another file", k0_finding(ref("src/b.ts", 11))),
                ("another rule", k0_finding(ref("src/a.ts", 11), rule_id="prefer-const")),
                ("another tool", k0_finding(ref("src/a.ts", 11), tool="tsc")),
                ("no rule", {k: x for k, x in k0_finding(ref("src/a.ts", 11)).items() if k != "rule_id"}),
                ("no reference", k0_finding()),
                ("a reversed reference", k0_finding(ref("src/a.ts", 12, 10))),
                ("lines that are not numbers", k0_finding({"path": "src/a.ts", "line_start": "11", "line_end": "11"})),
                ("not a finding", [k0_finding(ref("src/a.ts", 11))])):
            with self.subTest(name):
                self.assertFalse(CB.hit(finding, K0))
                self.assertFalse(CB.hit(finding, K0, 15))       # the K3+ window is not K0's

    def test_k0_does_not_hit_by_symbol_and_property(self):
        case = dict(K0, touched_paths=[dict(K0["touched_paths"][0], symbol="f")])
        finding = k0_finding(ref("src/a.ts", 30), symbol="f", required_change=[{"file": "src/a.ts", "op": "x"}])
        self.assertFalse(CB.hit(finding, case, 15))
        for level in ("K1", "K2"):                              # the three deterministic classes read one rule
            self.assertFalse(CB.hit(finding, dict(case, class_level=level), 15))
            self.assertTrue(CB.hit(k0_finding(ref("src/a.ts", 11)), dict(case, class_level=level)))

    def test_k0_a_case_without_its_tool_or_rule_is_hit_by_nothing(self):
        finding = k0_finding(ref("src/a.ts", 11))
        for key in ("tool", "rule_id"):
            case = {k: x for k, x in K0.items() if k != key}
            self.assertFalse(CB.hit({k: x for k, x in finding.items() if k != key}, case))

    def test_k3_inside_the_symbol_or_the_window(self):
        self.assertTrue(CB.hit(k3_finding(ref("src/svc.ts", 400), symbol="Svc.find"), K3))        # the symbol, far away
        self.assertTrue(CB.hit(k3_finding(ref("src/svc.ts", 400), symbol="Svc.find"), K3, 15))
        for first, last in ((25, 25), (65, 65), (25, 65), (45, 45)):                            # 40-15 .. 50+15
            self.assertTrue(CB.hit(k3_finding(ref("src/svc.ts", first, last)), K3, 15), (first, last))

    def test_k3_outside_the_symbol_and_the_window_is_no_hit(self):
        for name, finding, window in (
                ("one line above the window", k3_finding(ref("src/svc.ts", 24)), 15),
                ("one line below it", k3_finding(ref("src/svc.ts", 66)), 15),
                ("a reference wider than the window", k3_finding(ref("src/svc.ts", 24, 45)), 15),
                ("inside a window nobody gave", k3_finding(ref("src/svc.ts", 45)), None),
                ("a narrower window", k3_finding(ref("src/svc.ts", 30)), 5),
                ("a window that is true", k3_finding(ref("src/svc.ts", 41)), True),
                ("a negative window", k3_finding(ref("src/svc.ts", 45)), -1),
                ("the symbol in another file", k3_finding(ref("src/other.ts", 45), symbol="Svc.find"), 15),
                ("the symbol without a reference", k3_finding(symbol="Svc.find"), 15),
                ("no symbol, outside", {k: x for k, x in k3_finding(ref("src/svc.ts", 400)).items() if k != "symbol"}, 15),
                ("another property", k3_finding(ref("src/svc.ts", 45), property="tenancy", symbol="Svc.find"), 15),
                ("an empty required change", k3_finding(ref("src/svc.ts", 45), required_change=[], symbol="Svc.find"), 15),
                ("no required change", {k: x for k, x in k3_finding(ref("src/svc.ts", 45), symbol="Svc.find").items()
                                        if k != "required_change"}, 15)):
            with self.subTest(name):
                self.assertFalse(CB.hit(finding, K3, window))

    def test_k3_a_case_without_a_symbol_is_hit_by_the_window_only(self):
        case = dict(K3, touched_paths=[{"path": "src/svc.ts", "hunks": [{"start": 40, "end": 50}]}])
        no_symbol = {k: x for k, x in k3_finding(ref("src/svc.ts", 400)).items() if k != "symbol"}
        self.assertFalse(CB.hit(no_symbol, case, 15))
        self.assertFalse(CB.hit(dict(no_symbol, symbol=None), case, 15))
        self.assertTrue(CB.hit(k3_finding(ref("src/svc.ts", 60)), case, 15))


class Built(World):
    def test_the_case(self):
        index = self.kos({NO_VAR_2: ALL[NO_VAR_2]})
        built = self.build({NO_VAR_2: ALL[NO_VAR_2]})
        self.assertEqual(built["cases"], [{
            "case_id": "k0-" + NO_VAR_2, "class_level": "K0", "property": "lint", "provenance": "mutation",
            "base_sha": SEED, "mutation_id": NO_VAR_2,
            "touched_paths": [{"path": "pkg/a.js", "hunks": [{"start": 2, "end": 2}]}],
            "tool": "eslint", "rule_id": "no-var",
            "validity_evidence": {"kind": "tool_diff", "ref": "m/%s/mut.jsonl" % NO_VAR_2,
                                  "output_sha256": index["mutations"][NO_VAR_2]["run_sha256"]},
            "split": "dev", "group": "pkg"}])
        self.assertEqual(built["refused"], {})
        self.assertEqual(index["mutations"][NO_VAR_2]["run_sha256"], sha(self.read("m/%s/mut.jsonl" % NO_VAR_2)))

    def at_root(self, tree: dict, unit_root: "str | None") -> dict:
        m = mutation(one_line("a.js", 1, "const b = 2;", "var b = 2;"), path="a.js")
        index = {"base_run_sha256": sha(run()), "mutations": {"x": {"verdict": "verified", "reasons": [],
                                                                     "run_sha256": sha(run(v("no-var", 1, "a.js")))}}}
        files = {"base.jsonl": run(), "m/x/mut.jsonl": run(v("no-var", 1, "a.js"))}
        return CB.build(SEED, {"x": m}, index, files.get, dict({"a.js": b"const b = 2;\n"}, **tree).get,
                        FW.fingerprint, unit_root)

    def test_the_group_of_a_file_at_the_root(self):
        (case,) = self.at_root({"package.json": b"{}"}, ".")["cases"]
        self.assertEqual((case["group"], case["touched_paths"]), (".", [{"path": "a.js", "hunks": [{"start": 1, "end": 1}]}]))
        (case,) = self.at_root({}, ".")["cases"]
        self.assertEqual(case["group"], ".")
        # a file outside the unit: the tree's own manifest lies above the unit's root and is not looked at
        for tree in ({}, {"package.json": b"{}"}):
            (case,) = self.at_root(tree, "lib")["cases"]
            self.assertEqual(case["group"], "lib")

    def test_a_case_with_no_group_is_refused(self):
        # no unit root, no bound to search within: no group, with a manifest beside the file or without
        for tree in ({}, {"package.json": b"{}"}):
            self.assertEqual(self.at_root(tree, None), {"cases": [], "oracle": {}, "refused": {"x": ["group_unmade"]}})
        # ... with that reason alone, before the fingerprint is asked for (the tree has no a.js to make one from)
        m = mutation(one_line("a.js", 1, "const b = 2;", "var b = 2;"), path="a.js")
        index = {"base_run_sha256": sha(run()), "mutations": {"x": {"verdict": "verified", "reasons": [],
                                                                     "run_sha256": sha(run(v("no-var", 1, "a.js")))}}}
        files = {"base.jsonl": run(), "m/x/mut.jsonl": run(v("no-var", 1, "a.js"))}
        self.assertEqual(CB.build(SEED, {"x": m}, index, files.get, {}.get, FW.fingerprint, None)["refused"],
                         {"x": ["group_unmade"]})
        self.assertEqual(CB.build(SEED, {"x": m}, index, files.get, {}.get, FW.fingerprint, UNIT)["refused"],
                         {"x": ["fingerprint_unmade"]})

    def test_a_project_json_marks_no_group_and_refuses_none(self):
        # tohum/26m:77-80 (the answer to reports/seed-105): Nx's project.json is no package manifest, so a
        # directory holding it alone marks nothing, and no mutation is refused for it
        m = mutation(one_line("p/q/a.js", 1, "const b = 2;", "var b = 2;"), path="p/q/a.js")
        index = {"base_run_sha256": sha(run()), "mutations": {"x": {"verdict": "verified", "reasons": [],
                                                                     "run_sha256": sha(run(v("no-var", 1, "p/q/a.js")))}}}
        files = {"base.jsonl": run(), "m/x/mut.jsonl": run(v("no-var", 1, "p/q/a.js"))}
        src = {"p/q/a.js": b"const b = 2;\n"}
        for tree, unit, want in (({"p/q/project.json": b"{}"}, "p", "p"),                              # the unit's root
                                 ({"p/q/project.json": b"{}", "p/package.json": b"{}"}, ".", "p"),      # past the project's
                                 ({"p/project.json": b"{}", "p/q/package.json": b"{}"}, ".", "p/q"),
                                 ({"p/q/project.json": b"{}", "package.json": b"{}"}, "p", "p"),        # not above the unit
                                 ({"p/q/project.json": b"{}", "package.json": b"{}"}, ".", ".")):
            with self.subTest(tree=sorted(tree), unit=unit):
                built = CB.build(SEED, {"x": m}, index, files.get, dict(src, **tree).get, FW.fingerprint, unit)
                self.assertEqual((built["refused"], [c["group"] for c in built["cases"]]), ({}, [want]))

    def test_the_built_case_s_group_is_read_on_the_tree(self):
        self.kos({NO_VAR_2: ALL[NO_VAR_2]})
        (case,) = self.build({NO_VAR_2: ALL[NO_VAR_2]})["cases"]
        self.assertEqual(case["group"], "pkg")                  # the fixture's pkg/package.json
        os.remove(os.path.join(self.tree, "pkg", "package.json"))
        (case,) = self.build({NO_VAR_2: ALL[NO_VAR_2]})["cases"]
        self.assertEqual(case["group"], UNIT)


    def test_what_kos_refused_is_no_case(self):
        absent = mutation(one_line("pkg/a.js", 2, "const z = 9;", "var z = 9;"), line=2)      # does not apply
        index = self.kos({NO_VAR_2: ALL[NO_VAR_2], "absent": absent, "bad id!": ALL[NO_VAR_3]})
        self.assertEqual(index["mutations"]["absent"]["verdict"], "refused")
        built = self.build({NO_VAR_2: ALL[NO_VAR_2], "absent": absent, "bad id!": ALL[NO_VAR_3],
                            "unknown": ALL[NO_VAR_B], "broken": dict(ALL[NO_VAR_B], diff="x")})
        self.assertEqual([c["mutation_id"] for c in built["cases"]], [NO_VAR_2])
        self.assertEqual(built["refused"], {
            "absent": ["kos:%s" % r for r in index["mutations"]["absent"]["reasons"]],
            "bad id!": ["kos:candidate_id_invalid"], "unknown": ["kos:missing"], "broken": ["mutation_unusable"]})
        self.assertTrue(index["mutations"]["absent"]["reasons"])

    def test_an_entry_without_reasons_gives_its_verdict(self):
        self.kos({NO_VAR_2: ALL[NO_VAR_2]})
        index = json.loads(self.read("index.json"))
        index["mutations"][NO_VAR_2] = {"verdict": "no_verdict", "reasons": [], "run_sha256": None}
        self.assertEqual(self.build({NO_VAR_2: ALL[NO_VAR_2]}, index)["refused"], {NO_VAR_2: ["kos:no_verdict"]})
        for index in ({}, {"mutations": []}, [], None):
            self.assertEqual(CB.build(SEED, {NO_VAR_2: ALL[NO_VAR_2]}, index, self.read, self.source, FW.fingerprint, UNIT)["refused"],
                             {NO_VAR_2: ["kos:missing"]})

    def test_a_run_file_is_read_under_its_hash_only(self):
        mutations = {NO_VAR_2: ALL[NO_VAR_2]}
        self.kos(mutations)
        good = json.loads(self.read("index.json"))
        path = CB.run_path(NO_VAR_2)
        # a mutated run that would be a case by itself, were it not for the hash
        other = run(v("no-var", 1), v("no-var", 2), v("no-eval", 4))
        self.assertNotEqual(other, self.read(path))
        for name, index, read in (
                ("the mutated run's bytes changed", good, lambda p: other if p == path else self.read(p)),
                ("the base's bytes changed", good, lambda p: run(v("no-eval", 4)) if p == "base.jsonl" else self.read(p)),
                ("no mutated run", good, lambda p: None if p == path else self.read(p)),
                ("no base", good, lambda p: None if p == "base.jsonl" else self.read(p)),
                ("no hash of the base", {k: x for k, x in good.items() if k != "base_run_sha256"}, self.read),
                ("no hash of the run", dict(good, mutations={NO_VAR_2: dict(good["mutations"][NO_VAR_2], run_sha256=None)}),
                 self.read)):
            with self.subTest(name):
                self.assertEqual(self.build(mutations, index, read),
                                 {"cases": [], "oracle": {}, "refused": {NO_VAR_2: ["artefact_hash_mismatch"]}})
        self.assertEqual(self.build(mutations, good)["refused"], {})

    def test_mutations_that_are_no_object(self):
        for mutations in (None, [], "x"):
            self.assertEqual(CB.build(SEED, mutations, {}, lambda p: None, lambda p: None, FW.fingerprint, UNIT),
                             {"cases": [], "oracle": {}, "refused": {}})


class Group(unittest.TestCase):
    """tohum/26e:68-69, 26m:77-80, 26n:73-78: the nearest directory holding a ``package.json``, from the file's own
    up to the unit's root and no higher; else the unit's root."""

    def group(self, path: str, *manifests: str, unit: "str | None" = ".") -> "str | None":
        return CB.group(path, {m: b"{}" for m in manifests}.get, unit)

    def test_the_nearest_directory_holding_a_manifest(self):
        name = "package.json"
        for unit in (".", "a"):
            with self.subTest(unit=unit):
                group = lambda *a: self.group(*a, unit=unit)      # noqa: E731
                self.assertEqual(group("a/b/c/x.js", "a/b/c/" + name), "a/b/c")            # the file's own
                self.assertEqual(group("a/b/c/x.js", "a/b/" + name), "a/b")
                self.assertEqual(group("a/b/c/x.js", "a/" + name, name), "a")              # the nearer of two
                self.assertEqual(group("a/b/c/x.js", "a/" + name, "a/b/" + name), "a/b")
                self.assertEqual(group("a/x.js", "a/" + name), "a")                        # at the unit's root
                # not one below the file, beside its directory, or in a directory whose name only starts the same
                self.assertEqual(group("a/b/x.js", "a/b/c/" + name, "a/c/" + name, "a/bb/" + name, "ab/" + name), unit)
        self.assertEqual(self.group("a/b/c/x.js", name), ".")                              # the tree's root is "."
        self.assertEqual(self.group("x.js", name), ".")

    def test_the_manifest_is_the_gate_s_package_json_alone(self):
        self.assertEqual(diffguard.SEED_MANIFEST_NAMES, ("package.json",))       # tohum/29k's ``manifest``, 26m:77-79
        self.assertLessEqual(set(diffguard.SEED_MANIFEST_NAMES), diffguard.MANIFEST_NAMES)
        # Nx's project.json, another ecosystem's manifest (the gate's measured names among them), a name that
        # only looks like one, the file itself, a directory of the name: none marks a group
        others = ["project.json", "pyproject.toml", "Cargo.toml", "go.mod", "package.json5", "xpackage.json", "x.js",
                  "package.json/x"] + sorted(diffguard.MANIFEST_NAMES - set(diffguard.SEED_MANIFEST_NAMES))
        for other in others:
            with self.subTest(other=other):
                self.assertEqual(self.group("a/b/x.js", "a/b/" + other, unit="a"), "a")
                self.assertEqual(self.group("a/b/x.js", "a/b/" + other, "a/package.json"), "a")
                self.assertEqual(self.group("a/b/x.js", "a/b/" + other, "package.json"), ".")

    def test_no_manifest_is_the_units_root(self):
        self.assertEqual(self.group("a/b/x.js", unit="a"), "a")
        self.assertEqual(self.group("a/b/x.js", unit="a/b"), "a/b")
        self.assertEqual(self.group("a/b/x.js"), ".")
        self.assertEqual(self.group("x.js"), ".")

    def test_the_search_stops_at_the_unit_s_root(self):
        # tohum/26m:79-80: the unit's root included, nothing above it; the group is the root or under it
        self.assertEqual(self.group("a/b/x.js", "a/package.json", unit="a/b"), "a/b")
        self.assertEqual(self.group("a/b/c/x.js", "a/package.json", "package.json", unit="a/b"), "a/b")
        self.assertEqual(self.group("a/b/c/x.js", "a/b/package.json", "a/package.json", unit="a/b"), "a/b")   # included
        self.assertEqual(self.group("a/b/c/x.js", "a/b/c/package.json", "a/package.json", unit="a/b"), "a/b/c")

    def test_a_file_outside_the_unit_takes_the_unit_s_root(self):
        # this module's reading: no directory of such a file is on the way to the unit's root, no manifest is asked
        for path in ("x.js", "a/x.js", "a/bb/x.js", "a/c/d/x.js", "ab/x.js"):
            with self.subTest(path=path):
                asked = []
                read = lambda p: asked.append(p) or b"{}"      # noqa: E731  every directory holds a manifest
                self.assertEqual((CB.group(path, read, "a/b"), asked), ("a/b", []))

    def test_no_unit_root_is_no_group(self):
        for manifests in ((), ("a/b/package.json",), ("package.json",)):
            with self.subTest(manifests=manifests):
                self.assertIsNone(self.group("a/b/x.js", *manifests, unit=None))

    def test_a_manifest_that_is_not_read_marks_nothing(self):
        with tempfile.TemporaryDirectory() as tree:
            write_tree(tree, {"a/package.json": "{}", "a/b/c/x.js": "x\n", "a/b/c/package.json/keep": "", "real": "{}"})
            os.symlink(os.path.join(tree, "real"), os.path.join(tree, "a", "b", "package.json"))
            read = lambda path: D._read_regular(tree, path)     # noqa: E731  the job's reader
            self.assertEqual(CB.group("a/b/c/x.js", read, "."), "a")      # past the directory and the link
            os.remove(os.path.join(tree, "a", "package.json"))
            self.assertEqual(CB.group("a/b/c/x.js", read, "."), ".")


class Twins(unittest.TestCase):
    """tohum/26q (7): a case whose planted violation has the fingerprint of another violation in the same file
    of the case's tree is refused; the fingerprint is ``findings.write``'s."""

    PATH = "pkg/t.js"
    # line 1 breaks no-var as it stands; the mutation makes line 3 ``var a = 1;``
    TREE = {PATH: b"var  a\t= 1;\nlet c = 3;\nconst a = 1;\nvar a = 2;\n", "pkg/u.js": b"var a = 1;\n"}
    M = mutation(one_line(PATH, 3, "const a = 1;", "var a = 1;"), path=PATH, line=3)
    BASE = (v("no-var", 1, PATH), v("no-var", 4, PATH), v("no-var", 1, "pkg/u.js"))

    def built(self, mut_run: bytes, tree=None, m=None, fingerprint=FW.fingerprint) -> dict:
        base = run(*self.BASE)
        index = {"base_run_sha256": sha(base),
                 "mutations": {"x": {"verdict": "verified", "reasons": [], "run_sha256": sha(mut_run)}}}
        files = {"base.jsonl": base, "m/x/mut.jsonl": mut_run}
        return CB.build(SEED, {"x": m or self.M}, index, files.get, (self.TREE if tree is None else tree).get, fingerprint, UNIT)

    def test_another_line_of_the_same_text_and_rule_shares_the_fingerprint(self):
        mut_run = run(*self.BASE, v("no-var", 3, self.PATH))
        self.assertEqual(CB.judge(self.M, run(*self.BASE), mut_run), ([], {"line": 3, "hunk": {"start": 3, "end": 3}}))
        # line 1 differs from the planted line only in how long its runs of blanks are: one fingerprint
        # (``findings.write.normalize``)
        self.assertEqual(self.built(mut_run), {"cases": [], "oracle": {}, "refused": {"x": ["fingerprint_shared"]}})
        twin = {"file": self.PATH, "rule_id": "no-var"}
        mutated = self.TREE[self.PATH].replace(b"const a = 1;", b"var a = 1;")
        prints = [FW.fingerprint(dict(twin, evidence_refs=[{"path": self.PATH, "line_start": n, "line_end": n}]),
                                 {self.PATH: mutated}.get) for n in (1, 3, 4)]
        self.assertEqual((prints[0] == prints[1], prints[1] == prints[2]), (True, False))

    def test_what_shares_nothing(self):
        planted = v("no-var", 3, self.PATH)
        for name, tree, base_extra in (
                ("the same rule on a line of other text", dict(self.TREE, **{self.PATH: b"var b = 1;\nlet c = 3;\nconst a = 1;\nvar a = 2;\n"}), ()),
                ("the same words with no blank where the planted line has one",
                 dict(self.TREE, **{self.PATH: b"var a=1;\nlet c = 3;\nconst a = 1;\nvar a = 2;\n"}), ()),
                ("the same text in another file", dict(self.TREE, **{self.PATH: b"var a = 9;\nlet c = 3;\nconst a = 1;\nvar a = 2;\n"}), ()),
                ("the same text breaking another rule only",
                 dict(self.TREE, **{self.PATH: b"var a = 1;\nlet c = 3;\nconst a = 1;\nvar a = 2;\n"}), "other-rule")):
            with self.subTest(name):
                base = self.BASE if base_extra != "other-rule" else (v("no-eval", 1, self.PATH),) + self.BASE[1:]
                index_base = run(*base)
                mut_run = run(*base, planted)
                index = {"base_run_sha256": sha(index_base),
                         "mutations": {"x": {"verdict": "verified", "reasons": [], "run_sha256": sha(mut_run)}}}
                got = CB.build(SEED, {"x": self.M}, index, {"base.jsonl": index_base, "m/x/mut.jsonl": mut_run}.get,
                               tree.get, FW.fingerprint, UNIT)
                self.assertEqual((got["refused"], [c["case_id"] for c in got["cases"]]), ({}, ["k0-x"]))

    def test_a_planted_violation_without_a_fingerprint_is_no_case(self):
        mut_run = run(v("no-var", 4, self.PATH), v("no-var", 3, self.PATH), v("no-var", 1, "pkg/u.js"))
        alone = dict(self.TREE, **{self.PATH: b"let z = 0;\nlet c = 3;\nconst a = 1;\nvar a = 2;\n"})
        base = run(*self.BASE[1:])

        def built(tree, fingerprint=FW.fingerprint) -> dict:
            index = {"base_run_sha256": sha(base),
                     "mutations": {"x": {"verdict": "verified", "reasons": [], "run_sha256": sha(mut_run)}}}
            return CB.build(SEED, {"x": self.M}, index, {"base.jsonl": base, "m/x/mut.jsonl": mut_run}.get, tree.get,
                            fingerprint, UNIT)["refused"]

        self.assertEqual(built(alone), {})
        for name, tree in (("no such file in the tree", {"pkg/u.js": b"var a = 1;\n"}),
                           ("the diff does not apply to the tree's file", dict(alone, **{self.PATH: b"let z = 0;\nlet c = 3;\nconst a = 2;\nvar a = 2;\n"})),
                           ("the file is not UTF-8", dict(alone, **{self.PATH: b"let z = 0; // \xff\nlet c = 3;\nconst a = 1;\nvar a = 2;\n"}))):
            with self.subTest(name):
                self.assertEqual(built(tree), {"x": ["fingerprint_unmade"]})
        self.assertEqual(built(alone, lambda finding, read: None), {"x": ["fingerprint_unmade"]})

    def test_the_fingerprint_is_the_function_s_and_is_made_on_the_mutated_file(self):
        mut_run = run(*self.BASE, v("no-var", 3, self.PATH))
        asked = []

        def by_line(finding, read):
            asked.append((finding["rule_id"], finding["evidence_refs"], read(finding["file"]), read("pkg/u.js")))
            return "line-%d" % finding["evidence_refs"][0]["line_start"]

        self.assertEqual(self.built(mut_run, fingerprint=by_line)["refused"], {})      # this function tells them apart
        mutated = self.TREE[self.PATH].replace(b"const a = 1;", b"var a = 1;")
        self.assertEqual(asked, [("no-var", [{"path": self.PATH, "line_start": n, "line_end": n}], mutated, None)
                                 for n in (3, 1, 4)])
        self.assertEqual(self.built(mut_run, fingerprint=lambda finding, read: "one")["refused"],
                         {"x": ["fingerprint_shared"]})


class GreenAfter:
    """The fake runner whose red control is red for its first ``n`` runs and passes after them."""

    def __init__(self, n: int) -> None:
        self.docker, self.n, self.seen = FakeDocker(), n, 0

    def __call__(self, argv, env, timeout):
        k = len(TK.RED["cmd"])
        if argv[-k:] == TK.RED["cmd"]:
            self.seen += 1
            if self.seen > self.n:
                argv = argv[:-k] + TK.GREEN_RED["cmd"]
        return self.docker(argv, env, timeout)


class KosRuns(World):
    def cmds(self, docker) -> list:
        return [c["argv"][c["argv"].index(TK.IMAGE) + 1:] for c in docker.calls]

    def test_three_lint_runs_of_the_mutated_tree_and_no_test_run(self):
        docker = FakeDocker()
        index = self.kos({NO_VAR_2: ALL[NO_VAR_2]}, runner=docker)
        record = {"tool": "eslint", "violations": [
            {"rule_id": "no-var", "path": "pkg/a.js", "line": 1, "fix": [1, 1]},
            {"rule_id": "no-var", "path": "pkg/a.js", "line": 2, "fix": [2, 2]},
            {"rule_id": "no-eval", "path": "pkg/a.js", "line": 4, "fix": None}]}
        data = self.read("m/%s/mut.jsonl" % NO_VAR_2)
        self.assertEqual(data, R.run_file([record] * 3))
        self.assertEqual(index["mutations"], {NO_VAR_2: {"verdict": "verified", "reasons": [], "run_sha256": sha(data)}})
        self.assertEqual(os.listdir(os.path.join(self.out, "m", NO_VAR_2)), ["mut.jsonl"])
        # the base's three lint runs, then the mutation's three; each with the red control; the tests never run
        self.assertEqual(self.cmds(docker), [["python", "pkg/red.py"], ["python", "pkg/lint.py"]] * 6)
        self.assertEqual(json.loads(self.read("index.json")), index)

    def test_the_base_and_a_candidate_beside_it_do_not_see_the_mutation(self):
        alone = self.kos({}, {"good": TK.GOOD})
        base, cand = self.read("base.jsonl"), self.read("c/good/cand.jsonl")
        self.assertEqual(alone["mutations"], {})
        shutil.rmtree(self.out)
        both = self.kos({NO_VAR_2: ALL[NO_VAR_2], NO_VAR_B: ALL[NO_VAR_B]}, {"good": TK.GOOD})
        self.assertEqual((self.read("base.jsonl"), self.read("c/good/cand.jsonl")), (base, cand))
        self.assertEqual(both["candidates"], alone["candidates"])
        # each mutation ran on its own copy: neither run holds the other's violation
        runs = {m: json.loads(self.read(CB.run_path(m)).split(b"\n")[0])["violations"] for m in (NO_VAR_2, NO_VAR_B)}
        self.assertEqual([(x["path"], x["line"]) for x in runs[NO_VAR_2] if x["rule_id"] == "no-var"],
                         [("pkg/a.js", 1), ("pkg/a.js", 2)])
        self.assertEqual([(x["path"], x["line"]) for x in runs[NO_VAR_B] if x["rule_id"] == "no-var"],
                         [("pkg/a.js", 1), ("pkg/b.js", 1)])
        self.assertEqual(TK.read(os.path.join(self.tree, "pkg/a.js")).decode(), A_JS)      # nor did the tree given

    def test_refusals_write_no_run_file(self):
        noisy = mutation(one_line("pkg/a.js", 2, "const b = 2;", "var b = 2; // NOISE"), line=2)
        crash = mutation(one_line("pkg/a.js", 2, "const b = 2;", "var b = 2; // LINTCRASH"), line=2)
        absent = mutation(one_line("pkg/a.js", 2, "const z = 9;", "var z = 9;"), line=2)
        outside = mutation(one_line("other/outside.js", 1, "var o = 1;", "var p = 1;"), path="other/outside.js")
        index = self.kos({"noisy": noisy, "crash": crash, "absent": absent, "outside": outside, "bad id!": noisy})
        got = index["mutations"]
        self.assertEqual(set(got), {"noisy", "crash", "absent", "outside", "bad id!"})
        # a tool that differs between runs still wrote its three records: the judgement reads them (below)
        self.assertEqual(os.listdir(os.path.join(self.out, "m")), ["noisy"])
        self.assertEqual((got["noisy"]["verdict"], got["noisy"]["run_sha256"]),
                         ("verified", sha(self.read("m/noisy/mut.jsonl"))))
        for mid in ("crash", "absent", "outside", "bad id!"):
            with self.subTest(mid):
                self.assertNotEqual(got[mid]["verdict"], "verified")
                self.assertTrue(got[mid]["reasons"])
                self.assertIsNone(got[mid]["run_sha256"])
        self.assertEqual(got["bad id!"]["reasons"], ["candidate_id_invalid"])
        self.assertEqual(self.build({"noisy": noisy})["refused"], {"noisy": ["tool_nondeterministic"]})

    def test_a_mutation_that_is_a_parse_error_is_koss_refusal_and_never_the_judgements(self):
        """The module docstring's "script statements": the tool's fatal message is no record, so ``koş`` refuses the
        mutation and writes no run file for ``judge`` to read; ``build`` carries the reason."""
        broken = mutation(one_line("pkg/a.js", 2, "const b = 2;", "const b = 2; // PARSE_ERROR"), line=2)
        index = self.kos({"broken": broken})
        self.assertEqual(index["base"]["verdict"], "verified")
        self.assertEqual(index["mutations"], {"broken": {"verdict": "refused", "reasons": ["lint_output:fatal:pkg/a.js"],
                                                         "run_sha256": None}})
        self.assertFalse(os.path.lexists(os.path.join(self.out, "m")))
        self.assertEqual(self.build({"broken": broken}),
                         dict(self.build({}), refused={"broken": ["kos:lint_output:fatal:pkg/a.js"]}))

    def test_a_red_control_that_passes_judges_nothing(self):
        index = self.kos({NO_VAR_2: ALL[NO_VAR_2]}, red=TK.GREEN_RED)
        entry = index["mutations"][NO_VAR_2]
        self.assertEqual((entry["verdict"] == "verified", entry["run_sha256"]), (False, None))
        self.assertFalse(os.path.lexists(os.path.join(self.out, "m")))
        self.assertEqual(self.build({NO_VAR_2: ALL[NO_VAR_2]})["cases"], [])

    def test_a_red_control_that_passes_in_the_mutations_runs_only(self):
        runner = GreenAfter(3)                              # the base's three runs had a red red control
        index = self.kos({NO_VAR_2: ALL[NO_VAR_2]}, runner=runner)
        self.assertEqual(index["base"]["verdict"], "verified")
        self.assertEqual(index["mutations"], {NO_VAR_2: {"verdict": "no_verdict", "reasons": ["red_control_green"],
                                                         "run_sha256": None}})
        self.assertFalse(os.path.lexists(os.path.join(self.out, "m")))
        self.assertEqual(self.build({NO_VAR_2: ALL[NO_VAR_2]})["refused"], {NO_VAR_2: ["kos:red_control_green"]})

    def test_no_base_no_mutation_run(self):
        write_tree(self.tree, {"pkg/a.js": "LINTCRASH\nconst b = 2;\n"})
        m = mutation(one_line("pkg/a.js", 2, "const b = 2;", "var b = 2;"), line=2)
        docker = FakeDocker()
        index = self.kos({"m1": m}, runner=docker)
        self.assertEqual(index["mutations"], {"m1": {"verdict": "no_verdict", "reasons": ["base_unavailable"],
                                                     "run_sha256": None}})
        self.assertEqual(len(docker.calls), 6)          # the base's own
        self.assertEqual(self.build({"m1": m})["refused"], {"m1": ["kos:base_unavailable"]})

    def test_mutations_are_ids_to_diff_bytes(self):
        for given in ({NO_VAR_2: ALL[NO_VAR_2]["diff"]}, {NO_VAR_2: ALL[NO_VAR_2]}, [ALL[NO_VAR_2]["diff"].encode()],
                      {1: b""}):
            with self.subTest(given=repr(given)[:30]):
                docker = FakeDocker()
                with self.assertRaises(K.KosError):
                    K.results(TK.recipe(), self.tree, {"operating": TK.operating()}, TK.RED, {}, self.out,
                              runner=docker, base=self.runs, mutations=given)
                self.assertEqual(docker.calls, [])
                self.assertFalse(os.path.lexists(self.out))


class Carried(LK.Base):
    """``loop.pulled``: ``mutations.json`` is always listed and holds an object; carried, not judged."""

    def test_mutations_json_is_required_and_an_object(self):
        self.write_pulled(mutations={"m1": {"any": ["value", 1]}})
        self.assertEqual(P.read(self.pulled).mutations, {"m1": {"any": ["value", 1]}})
        manifest = self.manifest()
        for data, want in ((b"{not json", "json_unreadable:mutations.json"), (b"[]", "mutations_invalid"),
                           (b"null", "mutations_invalid")):
            with self.subTest(data=data):
                with open(os.path.join(self.pulled, "mutations.json"), "wb") as fh:
                    fh.write(data)
                manifest["files"]["mutations.json"] = sha(data)
                self.set_manifest(manifest)
                self.assertEqual(self.reasons(), [want])
        os.remove(os.path.join(self.pulled, "mutations.json"))
        del manifest["files"]["mutations.json"]
        self.set_manifest(manifest)
        self.assertEqual(self.reasons(), ["missing:mutations.json"])

    def test_none_is_written_as_no_mutation(self):
        self.write_pulled()
        self.assertEqual(P.read(self.pulled).mutations, {})
        with open(os.path.join(self.pulled, "mutations.json"), "rb") as fh:
            self.assertEqual(json.loads(fh.read()), {})

    def test_what_is_no_object_is_refused_at_the_write(self):
        for given in ([], "x", {"m": {b"bytes"}}):
            with self.subTest(given=repr(given)):
                with self.assertRaises(P.PulledError) as ctx:
                    self.write_pulled(mutations=given)
                self.assertEqual(ctx.exception.reasons, ["mutations_invalid"])
                self.assertFalse(os.path.lexists(self.pulled))


# A file outside the unit's inputs. Its text is chosen with the tree's commit, the proposal's seed: over the whole
# tree this commit's two mutations hold a place of this file, so a proposal that left the inputs is seen (the
# kept mutant cek_proposes_over_the_whole_tree; another seed could draw both from pkg/ and show nothing).
OTHER_JS = "let o = 1;\n"


class LivePath(LY.YazBase):
    """``çek``'s assembly -> the ``kos`` job -> the ``yaz`` job: the cases are on ``yaz``'s line."""

    def setUp(self) -> None:
        super().setUp()
        # other/ is outside the unit's inputs: nothing of it is proposed
        write_tree(self.src, {"pkg/a.js": A_JS, "pkg/b.js": B_JS, "other/x.js": OTHER_JS})

    def cek(self, state=None) -> str:
        """``loop.cek.assemble`` of the tree and the brain into the download ``kos`` reads; the target's commit."""
        brain, brain_commit = S.store(TC.brain_files())
        objects, commit = TC.target_objects(self.src)
        os.makedirs(os.path.dirname(self.pulled))
        P.write_served(os.path.dirname(self.pulled), ["t1"])
        summary = {"targets": [dict(LK.TARGET, repo=YW.REPO, census=LK.census())]}
        C.assemble(brain.__getitem__, brain_commit, json.dumps(summary).encode(), TC.POLICY, "t1",
                   objects.__getitem__, commit, LK.HEADS["brain/state"],
                   LK.state_files() if state is None else state, None, self.pulled)
        return commit

    def hand_over(self, out: dict) -> dict:
        self.assertTrue(out["ok"], out)
        os.makedirs(os.path.dirname(self.results()), exist_ok=True)
        shutil.move(os.path.join(self.temp, "out", "results", "t1"), self.results())
        return self.line(out)

    def test_from_cek_through_kos_the_cases_are_on_yaz_s_line(self):
        commit = self.cek()
        proposed = P.read(self.pulled).mutations
        # cek proposed from the commit's files, the unit's inputs and the commit as the seed: the default limit
        self.assertEqual(proposed, CB.propose(FILES, ["pkg"], commit, rules=TOY))
        self.assertEqual(len(proposed), 2)
        runner = LK.RedAs()
        kos = self.hand_over(LK.J.run("kos", {"RUNNER_TEMP": self.temp}, runner=runner))
        self.assertEqual({m: e["verdict"] for m, e in kos["index"]["mutations"].items()},
                         {m: "verified" for m in proposed})
        self.control(LY.OPEN)
        self.github()
        yaz = self.line(self.run_yaz())
        self.assertEqual((yaz["ok"], yaz["done"][:1]), (True, ["D5"]))
        (valid,) = [m for m in proposed if proposed[m]["operator"] == "no-var"]
        (other,) = [m for m in proposed if m != valid]
        self.assertEqual(yaz["cases"]["refused"], {other: ["violation_none"]})
        (case,) = yaz["cases"]["cases"]
        self.assertEqual((case["case_id"], case["base_sha"], case["rule_id"], case["touched_paths"]),
                         ("k0-" + valid, commit, "no-var",
                          [{"path": proposed[valid]["path"],
                            "hunks": [{"start": proposed[valid]["line"], "end": proposed[valid]["line"]}]}]))
        with open(self.results(case["validity_evidence"]["ref"]), "rb") as fh:
            self.assertEqual(case["validity_evidence"]["output_sha256"], sha(fh.read()))
        self.assertTrue(CB.hit(yaz["cases"]["oracle"][case["case_id"]], case))
        # the group is the unit's root (the file lies in it; what decides under it:
        # ``test_a_manifest_under_the_unit_s_root_is_the_group``), and D6 wrote the case into the dev case set
        self.assertEqual(case["group"], "pkg")
        self.assertEqual(yaz["written"]["cases"], {"added": [case["case_id"]], "kept": [], "refused": {}})
        held = self.gh.read_file(B.STATE, B.STATE_CASES)
        self.assertEqual(held, chain.canonical(case) + b"\n")
        # the next cycle's cek reads the set: the place it holds is passed over, and yaz adds what is new
        shutil.rmtree(os.path.dirname(self.pulled))
        shutil.rmtree(os.path.join(self.temp, "out"), ignore_errors=True)
        self.assertEqual(self.cek(dict(LK.state_files(), **{B.STATE_CASES: held})), commit)
        again = P.read(self.pulled).mutations
        self.assertEqual(again, CB.propose(FILES, ["pkg"], commit, held=[case], rules=TOY))
        self.assertNotIn(valid, again)
        self.assertNotEqual(again, proposed)

    def test_cek_refuses_a_state_whose_case_set_is_none(self):
        for broken in (b"junk\n", b'{"case_id":"c","split":"dev"}\n'):
            with self.subTest(broken=broken), self.assertRaises(P.PulledError) as caught:
                self.cek(dict(LK.state_files(), **{B.STATE_CASES: broken}))
            self.assertEqual(caught.exception.reasons, ["cases_invalid"])
            self.assertFalse(os.path.exists(self.pulled))
            shutil.rmtree(os.path.dirname(self.pulled))

    def test_yaz_judges_only_what_kos_ran(self):
        self.write_pulled({}, mutations={NO_VAR_2: ALL[NO_VAR_2], NO_VAR_3: ALL[NO_VAR_3]})
        self.hand_over(LK.J.run("kos", {"RUNNER_TEMP": self.temp}, runner=LK.RedAs()))
        self.control(LY.OPEN)
        self.github()
        # after kos: one run file changed, the other's index entry gone
        with open(self.results(CB.run_path(NO_VAR_2)), "ab") as fh:
            fh.write(b"\n")
        with open(self.results("index.json")) as fh:
            index = json.load(fh)
        del index["mutations"][NO_VAR_3]
        with open(self.results("index.json"), "w") as fh:
            json.dump(index, fh)
        yaz = self.line(self.run_yaz())
        self.assertEqual(yaz["cases"], {"cases": [], "oracle": {}, "refused": {
            NO_VAR_2: ["artefact_hash_mismatch"], NO_VAR_3: ["kos:missing"]}})

    def deep(self, more: dict, unread: tuple = ()) -> dict:
        """The one case of a cycle whose mutation is in ``pkg/sub/c.js``, below the root ``pkg`` of the one unit
        units.json names, on the fixture's tree with ``more`` and a manifest at the tree's root, above the unit;
        yaz's reader gives no file for the paths in ``unread``."""
        two = '("pkg/a.js", "pkg/b.js")'
        self.assertEqual(TK.LINT.count(two), 1)     # the fixture's linter reads the files it names: name the third
        write_tree(self.src, dict({"pkg/sub/c.js": "const q = 1;\n", "package.json": "{}",
                                   "pkg/lint.py": TK.LINT.replace(two, '("pkg/a.js", "pkg/b.js", "pkg/sub/c.js")')}, **more))
        deep = mutation(one_line("pkg/sub/c.js", 1, "const q = 1;", "var q = 1;"), path="pkg/sub/c.js")
        self.write_pulled({}, mutations={"deep": deep})
        self.hand_over(LK.J.run("kos", {"RUNNER_TEMP": self.temp}, runner=LK.RedAs()))
        self.control(LY.OPEN)
        self.github()
        read = D._read_regular
        with mock.patch.object(D, "_read_regular", lambda tree, path: None if path in unread else read(tree, path)):
            yaz = self.line(self.run_yaz())
        self.assertEqual(yaz["cases"]["refused"], {})
        (case,) = yaz["cases"]["cases"]
        (unit,) = P.read(self.pulled).units["units"]
        self.assertEqual((case["touched_paths"][0]["path"], unit["path"]), ("pkg/sub/c.js", "pkg"))
        return case

    def test_a_file_under_no_manifest_takes_the_unit_s_root_as_its_group(self):
        # no manifest from the file's directory to the unit's root, the root's own not read either: the unit's
        # root, not the tree's root above it with its manifest
        self.assertEqual(self.deep({}, unread=("pkg/package.json",))["group"], "pkg")

    def test_a_project_json_on_the_way_marks_no_group(self):
        self.assertEqual(self.deep({"pkg/sub/project.json": "{}"})["group"], "pkg")      # tohum/26m:77-79

    def test_a_manifest_under_the_unit_s_root_is_the_group(self):
        # read on the tree yaz extracted, by the job's reader
        self.assertEqual(self.deep({"pkg/sub/package.json": "{}"})["group"], "pkg/sub")

    def test_without_mutations_the_line_holds_no_case(self):
        self.kos({"good": LY.candidate(TK.GOOD)})
        self.control(LY.OPEN)
        self.github()
        yaz = self.line(self.run_yaz())
        # a ready candidate of a cycle after the genesis merges nowhere (P1 MF9, ``no_organ``)
        self.assertEqual((yaz["merge"], yaz["decisions"]["good"]["reasons"], yaz["cases"]),
                         (None, ["no_organ"], {"cases": [], "oracle": {}, "refused": {}}))


if __name__ == "__main__":
    unittest.main()
