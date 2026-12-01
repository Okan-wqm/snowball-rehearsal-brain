"""``tests/exit_ready.py``'s rules, each bound by a test below (the rules are listed in its docstring, the one
source), its table against this tree's pages and ``targets/parts.json`` against this tree's ``referee/``. No git is
needed: git's answers come from a fake that answers by its subcommand. The trees are built in a scratch directory
with made-up names. Run from the brain's root."""

from __future__ import annotations

import contextlib
import hashlib
import io
import json
import os
import shutil
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tests"))

import exit_ready as E  # noqa: E402

# Answers by subcommand (the first argument after ``-C <root>``) from a JSON file: {subcommand: [stdout, exit]};
# every call's arguments are appended to a log beside it.
FAKE_GIT = """#!%s
import json, sys
with open(%r) as f:
    answers = json.load(f)
with open(%r, "a") as f:
    f.write(json.dumps(sys.argv[1:]) + "\\n")
out, code = answers[sys.argv[3]]
sys.stdout.write(out)
sys.exit(code)
"""
PAGE = """# a page

| Parti (`batch`) | MF | Test | Vektör grubu | Modül (`referee/` altında) | `calls` |
|---|---|---|---|---|---|
| `B1` | 1 | 3 | — | `alpha/one.py` | — |
| `B1` | 2 | 4, 5 | `match`, `m2` | `beta/two.py` | 1 |
| `B2` | 1 | 6 | — | `gamma/three.py` | — |
| `B1` | 9 | 7 | — | `five cells` |

`B1` | 3 | 8 | — | `no/bars.py` | —
"""
CONDITIONS = """| # | Koşul |
|---|---|
| #one #two | a condition |
| #three | another, with #four inside it |
"""
SHA_A = "a" * 40
FROZEN = "f" * 64
NEEDS = "python -c \"import sys; sys.path.insert(0, 'referee'); import %s\""
SLEEPS = "python -c \"import time; time.sleep(30)\""


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="test-exit-ready-")
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)
        self.root = os.path.join(self.tmp, "root")
        os.mkdir(self.root)
        work = os.path.join(self.tmp, "work")
        os.mkdir(work)
        saved = tempfile.tempdir
        tempfile.tempdir = work
        self.addCleanup(setattr, tempfile, "tempdir", saved)
        self.answers, self.log = os.path.join(self.tmp, "answers.json"), os.path.join(self.tmp, "git.log")
        self.git = os.path.join(self.tmp, "git")
        with open(self.git, "w") as f:
            f.write(FAKE_GIT % (sys.executable, self.answers, self.log))
        os.chmod(self.git, 0o755)
        self.result = os.path.join(self.tmp, "result.json")

    def put(self, rel: str, content: str | bytes | dict = "x\n", root: str | None = None) -> str:
        path = os.path.join(root or self.root, rel)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        if isinstance(content, dict):
            content = json.dumps(content)
        with open(path, "wb") as fh:
            fh.write(content.encode() if isinstance(content, str) else content)
        return rel

    def read(self, rel: str) -> dict:
        with open(os.path.join(self.root, rel), encoding="utf-8") as fh:
            return json.load(fh)

    def names(self) -> list[str]:
        return sorted(os.path.relpath(os.path.join(top, n), self.root)
                      for top, _, ns in os.walk(self.root) for n in ns)

    def says(self, **answers) -> None:
        """The fake git's answers: by default a clean tree whose files are the root's, the sha an ancestor,
        nothing changed since it."""
        base = {"ls-files": ["\0".join(self.names()), 0], "status": ["", 0], "merge-base": ["", 0], "diff": ["", 0]}
        with open(self.answers, "w") as f:
            json.dump(base | {k.replace("_", "-"): v for k, v in answers.items()}, f)

    def calls(self) -> list[list[str]]:
        with open(self.log) as f:
            return [json.loads(line) for line in f]

    def world(self) -> None:
        """A brain whose batch B1 is ready: the page, a manifest, the two modules with a test that needs each,
        a request, a result, an empty parts file, a names file."""
        self.put(E.TABLE_PAGE, PAGE)
        self.put("referee/alpha/one.py", "x = 1\n")
        self.put("referee/beta/two.py", "x = 2\n")
        self.put("snowball-tests.json", {"done_mf": [1, 2], "lockfiles": [], "tests": [
            {"id": "T3", "cmd": NEEDS % "alpha.one", "stage": 1},
            {"id": "T4", "cmd": NEEDS % "beta.two", "stage": 1},
            {"id": "T5", "cmd": "cd referee && python -c 'import beta.two'", "stage": 1},
            {"id": "T9", "cmd": "exit 0", "stage": 0}]})
        self.put(E.REQUEST, {"stage": 1, "sha": SHA_A, "spec_sha256": FROZEN, "batch": "B1"})
        self.put("targets/names.json", {"targets": []})
        self.put(E.PARTS, {"targets": [], "judged": []})
        self.put("result.json", {"state": {"frozen_specs": {"spec/asama-1": FROZEN}, "rejected_exit_request": None}},
                 root=self.tmp)
        self.says()

    def main(self, *argv: str) -> tuple[int, dict | list]:
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = E.main(list(argv), root=self.root, git=self.git)
        return code, json.loads(out.getvalue())

    def refused(self, reason: str, fn, *args, **kw) -> None:
        with self.assertRaises(E.Unreadable) as ctx:
            fn(*args, **kw)
        self.assertEqual(str(ctx.exception), reason)


class Conditions(Base):
    def test_the_rows_are_the_pages_ids_each_in_one_row(self):
        ids = [i for row in E.ROWS for i in row[0]]
        self.assertEqual(sorted(ids), sorted(E.page_ids(ROOT)))
        self.assertEqual(len(ids), len(set(ids)))
        self.assertGreaterEqual(len(ids), 17)

    def test_every_row_names_a_reader_that_exists_or_none_and_says_what_is_not_seen(self):
        self.assertEqual({by for _, by, _ in E.ROWS} - {None}, set(E.READERS))
        for ids, by, not_seen in E.ROWS:
            self.assertTrue(ids and not_seen, ids)

    def test_the_ids_are_read_from_the_first_cell_of_two_cell_rows(self):
        self.put(E.CONDITIONS_PAGE, CONDITIONS)
        self.assertEqual(E.page_ids(self.root), ["#one", "#two", "#three"])
        self.put(E.CONDITIONS_PAGE, "no table\n")
        self.refused("conditions_page_unreadable", E.page_ids, self.root)
        os.remove(os.path.join(self.root, E.CONDITIONS_PAGE))
        self.refused("conditions_page_unreadable", E.page_ids, self.root)


class Table(Base):
    def test_a_batchs_rows(self):
        self.put(E.TABLE_PAGE, PAGE)
        self.assertEqual(E.table(self.root, "B1"), [{"mf": 1, "tests": ["T3"], "module": "alpha/one.py"},
                                                    {"mf": 2, "tests": ["T4", "T5"], "module": "beta/two.py"}])
        self.assertEqual(E.table(self.root, "B2"), [{"mf": 1, "tests": ["T6"], "module": "gamma/three.py"}])
        self.assertEqual(self.main("table", "--batch", "B2"),
                         (0, [{"mf": 1, "tests": ["T6"], "module": "gamma/three.py"}]))

    def test_refused(self):
        self.put(E.TABLE_PAGE, PAGE)
        self.refused("batch_unknown", E.table, self.root, "B3")
        self.refused("batch_unknown", E.table, self.root, "B")
        self.assertEqual(self.main("table", "--batch", "B3"), (2, {"ok": False, "reason": "batch_unknown"}))
        for line, reason in (("| `B1` | 4 | 9 | — | `d/four.py` | — |", "table_order"),
                             ("| `B1` | 1 | 9 | — | `d/four.py` | — |", "table_order"),
                             ("| `B1` | 3 | — | — | `d/four.py` | — |", "table_row:MF3"),
                             ("| `B1` | 3 | 9 | — | d/four.py | — |", "table_row:MF3"),
                             ("| `B1` | 3 | 9 | — | `d/four.py` and more | — |", "table_row:MF3")):
            with self.subTest(line=line):
                self.put(E.TABLE_PAGE, PAGE + line + "\n")
                self.refused(reason, E.table, self.root, "B1")
        os.remove(os.path.join(self.root, E.TABLE_PAGE))
        self.refused("table_page_unreadable", E.table, self.root, "B1")

    def test_this_trees_page(self):
        rows = E.table(ROOT, "P1")
        self.assertEqual([r["mf"] for r in rows], list(range(1, 13)))
        self.assertEqual((rows[0], rows[3]), ({"mf": 1, "tests": ["T51"], "module": "runner/organs.py"},
                                              {"mf": 4, "tests": ["T1", "T6", "T7", "T28"], "module": "harness/score.py"}))
        self.assertEqual(E.table(ROOT, "P2"), [{"mf": 1, "tests": ["T53"], "module": "security/derive.py"}])

    def test_this_trees_manifest_declares_what_it_says_is_done(self):
        """What the manifest's ``done_mf`` names of the open batch is declared: no reason but, while the batch is
        unfinished, ``done_mf``'s own."""
        rows, man = E.table(ROOT, "P1"), E.manifest(ROOT)
        done = [r for r in rows if r["mf"] in man["done_mf"]]
        self.assertTrue(done)
        names = [os.path.relpath(os.path.join(top, n), ROOT)
                 for top, _, ns in os.walk(os.path.join(ROOT, "referee")) for n in ns]
        self.assertEqual(E.declared(done, dict(man, done_mf=[r["mf"] for r in done]), names), [])


class Declared(Base):
    def test_each_reason(self):
        self.world()
        rows, man, names = E.table(self.root, "B1"), E.manifest(self.root), self.names()
        self.assertEqual(E.declared(rows, man, names), [])
        for done in ([1], [], [2, 1], [1, 2, 3], None):
            self.assertEqual(E.declared(rows, dict(man, done_mf=done), names), ["done_mf:%s" % json.dumps(done)])
        tests = dict(man["tests"], T4=[dict(man["tests"]["T4"][0], stage=0)])
        del tests["T3"]
        names.remove("referee/beta/two.py")
        self.assertEqual(E.declared(rows, dict(man, tests=tests), names + ["beta/two.py"]),
                         ["test_undeclared:T3", "test_stage:T4", "module_missing:MF2"])

    def test_one_and_true_are_not_the_number_1(self):
        """JSON's ``true`` and ``1.0`` equal 1 in python; a stage or an MF written so is not the page's number."""
        self.world()
        rows, man, names = E.table(self.root, "B1"), E.manifest(self.root), self.names()
        for done in ([True, 2], [1.0, 2], [1, 2.0]):
            self.assertEqual(E.declared(rows, dict(man, done_mf=done), names), ["done_mf:%s" % json.dumps(done)])
        for stage in (True, 1.0, "1", None):
            tests = dict(man["tests"], T3=[dict(man["tests"]["T3"][0], stage=stage)])
            self.assertEqual(E.declared(rows, dict(man, tests=tests), names), ["test_stage:T3"])

    def test_the_commands_are_the_runners_and_an_id_held_twice_keeps_both(self):
        self.world()
        doc = self.read("snowball-tests.json")
        doc["tests"].append({"id": "T3", "cmd": "exit 0", "stage": 0})
        self.put("snowball-tests.json", doc)
        man = E.manifest(self.root)
        self.assertEqual([(t["id"], t["cmd"]) for ts in man["tests"].values() for t in ts],
                         sorted([(t["id"], t["cmd"]) for t in E.R.manifest(self.root)],
                                key=lambda t: [x["id"] for x in doc["tests"]].index(t[0])))
        self.assertEqual([t["stage"] for t in man["tests"]["T3"]], [1, 0])
        rows, names = E.table(self.root, "B1"), self.names()
        self.assertEqual(E.declared(rows, man, names), ["test_stage:T3"])  # one entry of the id is not Stage 1's
        # each command of the id runs without the module: the second stays green
        self.assertEqual(E.module_less(self.root, rows, man, names, 2, 60.0), ["module_less_green:MF1:T3"])

    def test_a_manifest_that_cannot_be_read(self):
        for doc in ("{", "[]", {"tests": []}, {"done_mf": [], "tests": [{"id": "T1", "cmd": "x"}]}):
            with self.subTest(doc=doc):
                self.put("snowball-tests.json", doc)
                self.refused("manifest_unreadable", E.manifest, self.root)


class ModuleLess(Base):
    def run_it(self, **kw) -> list[str]:
        return E.module_less(self.root, E.table(self.root, "B1"), E.manifest(self.root), self.names(), 2, 60.0, **kw)

    def test_tests_that_need_their_module_are_red_without_it(self):
        self.world()
        self.assertEqual(self.run_it(), [])
        self.assertEqual(self.names().count("referee/alpha/one.py"), 1)  # the root keeps its files

    def test_a_test_that_stays_green_is_named_with_its_mf(self):
        self.world()
        man = E.manifest(self.root)
        # T4 needs MF1's module, not its own row's (MF2): green without beta/two.py
        man["tests"]["T4"][0]["cmd"] = NEEDS % "alpha.one"
        self.assertEqual(E.module_less(self.root, E.table(self.root, "B1"), man, self.names(), 2, 60.0),
                         ["module_less_green:MF2:T4"])

    def test_only_the_rows_module_is_gone(self):
        self.world()
        man = E.manifest(self.root)
        # green only if every file but the row's module is there: red would mean more was taken away
        man["tests"]["T3"][0]["cmd"] = "test ! -e referee/alpha/one.py && test -e referee/beta/two.py && test -e exit-request.json"
        man["tests"]["T4"][0]["cmd"] = "test -e referee/beta/two.py"
        self.assertEqual(E.module_less(self.root, E.table(self.root, "B1"), man, self.names(), 1, 60.0),
                         ["module_less_green:MF1:T3"])

    def test_a_command_stopped_at_the_limit_is_not_red(self):
        self.world()
        man = E.manifest(self.root)
        man["tests"]["T3"][0]["cmd"] = SLEEPS
        self.assertEqual(E.module_less(self.root, E.table(self.root, "B1"), man, self.names(), 2, 0.5),
                         ["module_less_timed_out:MF1:T3"])

    def test_what_declared_names_is_not_run(self):
        self.world()
        man = E.manifest(self.root)
        del man["tests"]["T3"]  # undeclared: no run of MF1
        man["tests"]["T4"][0]["cmd"] = man["tests"]["T5"][0]["cmd"] = "exit 0"
        names = [n for n in self.names() if n != "referee/beta/two.py"]  # MF2's module is not there: no run
        self.assertEqual(E.module_less(self.root, E.table(self.root, "B1"), man, names, 1, 60.0), [])


class Request(Base):
    def ask(self) -> list[str]:
        return E.request(self.root, "B1", self.result, self.git)

    def test_a_request_that_holds_and_the_git_calls(self):
        self.world()
        self.assertEqual(self.ask(), [])
        self.assertEqual(self.calls(), [
            ["-C", self.root, "status", "--porcelain"],
            ["-C", self.root, "merge-base", "--is-ancestor", SHA_A, "HEAD"],
            ["-C", self.root, "diff", "--name-only", "-z", "--no-renames", SHA_A, "HEAD"]])

    def test_only_the_request_the_ledger_and_reports_may_differ(self):
        self.world()
        self.says(diff=["\0".join(["reports/seed-1.json", "founder-ledger.jsonl", "exit-request.json", "reports.md",
                                   "referee/a.py", "docs/reports/x", "snowball-tests.json"]) + "\0", 0])
        self.assertEqual(self.ask(), ["changed_since_sha:docs/reports/x", "changed_since_sha:referee/a.py",
                                      "changed_since_sha:reports.md", "changed_since_sha:snowball-tests.json"])

    def test_uncommitted_work_and_a_sha_that_is_no_ancestor(self):
        self.world()
        self.says(status=[" M exit-request.json\n", 0], merge_base=["", 1], diff=["referee/a.py\0", 0])
        self.assertEqual(self.ask(), ["uncommitted", "sha_not_ancestor"])

    def test_the_fields(self):
        self.world()
        good = {"stage": 1, "sha": SHA_A, "spec_sha256": FROZEN, "batch": "B1"}
        for doc, reasons in ((dict(good, batch="B2"), ["request_batch"]),
                             (dict(good, spec_sha256="e" * 64), ["spec_sha256"]),
                             (dict(good, batch="B2", spec_sha256=None), ["request_batch", "spec_sha256"]),
                             (dict(good, stage=0), ["request_keys"]), (dict(good, stage=True), ["request_keys"]),
                             (dict(good, stage="1"), ["request_keys"]), (dict(good, sha="a" * 39), ["request_keys"]),
                             (dict(good, sha="A" * 40), ["request_keys"]), (dict(good, sha=7), ["request_keys"]),
                             (dict(good, extra=1), ["request_keys"]), ([good], ["request_keys"]),
                             ({k: v for k, v in good.items() if k != "batch"}, ["request_keys"]),
                             ("{", ["request_keys"]), (b"\xff", ["request_keys"])):
            with self.subTest(doc=doc):
                self.put(E.REQUEST, json.dumps(doc) if isinstance(doc, (dict, list)) else doc)
                self.assertEqual(self.ask(), reasons)

    def test_the_bytes_of_a_rejected_request(self):
        self.world()
        with open(os.path.join(self.root, E.REQUEST), "rb") as f:
            digest = hashlib.sha256(f.read()).hexdigest()
        state = {"frozen_specs": {"spec/asama-1": FROZEN}, "rejected_exit_request": digest}
        self.put("result.json", {"state": state}, root=self.tmp)
        self.assertEqual(self.ask(), ["request_rejected"])
        self.put(E.REQUEST, json.dumps({"stage": 1, "sha": SHA_A, "spec_sha256": FROZEN, "batch": "B1"}) + "\n")
        self.assertEqual(self.ask(), [])  # the same request in other bytes is another request

    def test_a_result_without_the_stages_frozen_hash(self):
        self.world()
        self.put("result.json", {"state": {"frozen_specs": {"spec/asama-0": FROZEN}}}, root=self.tmp)
        self.assertEqual(self.ask(), ["spec_sha256"])

    def test_unreadable(self):
        self.world()
        for doc in ("{", "[]", {"state": {}}, {"state": {"frozen_specs": []}}):
            with self.subTest(doc=doc):
                self.put("result.json", doc, root=self.tmp)
                self.refused("result_unreadable", self.ask)
        os.remove(self.result)
        self.refused("result_unreadable", self.ask)
        self.world()
        os.remove(os.path.join(self.root, E.REQUEST))
        self.refused("request_unreadable", self.ask)
        self.world()
        for answers, reason in (({"status": ["", 3]}, "git_failed:status"),
                                ({"merge_base": ["", 128]}, "git_failed:merge-base"),
                                ({"diff": ["", 1]}, "git_failed:diff")):
            with self.subTest(reason=reason):
                self.says(**answers)
                self.refused(reason, self.ask)
        self.git = os.path.join(self.tmp, "no-git")
        self.refused("git_unavailable", self.ask)


PARTS = {"targets": [
    {"repo": "https://example.org/o/Blue_Heron", "commit": "c1", "unread": [],
     "parts": [{"part": "heron", "from": "name word"}, {"part": "blue", "from": "name word"}]},
    {"repo": "https://example.org/o/second", "commit": "c2", "unread": ["x/package.json"],
     "parts": [{"part": "Ünï", "from": "npm scope"}]}],
    "judged": []}


class Parts(Base):
    def setUp(self):
        super().setUp()
        self.put("targets/names.json", {"targets": []})
        self.put(E.PARTS, PARTS)
        self.put("referee/clean.py", "x = 1\n")

    def judged(self, *items: dict) -> None:
        self.put(E.PARTS, dict(PARTS, judged=list(items)))

    def test_a_part_is_found_in_a_text_or_in_a_path_folded(self):
        self.put("referee/a.py", "the HERON flies\n")
        self.put("referee/gate/Blue/b.py", "x = 2\n")
        self.put("referee/c.md", "réunïon\n")  # 'uni' with marks, as the part is written with them
        self.put("referee/tests/d.batch", b"\xffheron")  # not text: generality's reason, its bytes not searched
        self.put("referee/gate/blue.bin", b"\x00")  # not text: its path is searched, as a name's is
        self.put("docs/heron.md", "heron\n")  # outside referee/
        reasons, found = E.generality(self.root)
        self.assertEqual(found, {"targets[0].parts[0]": ["referee/a.py"],
                                 "targets[0].parts[1]": ["referee/gate/Blue/b.py", "referee/gate/blue.bin"],
                                 "targets[1].parts[0]": ["referee/c.md"]})
        self.assertEqual(reasons, ["referee_file_not_text:referee/gate/blue.bin",
                                   "referee_file_not_text:referee/tests/d.batch",
                                   "candidate_unjudged:targets[0].parts[0]", "candidate_unjudged:targets[0].parts[1]",
                                   "candidate_unjudged:targets[1].parts[0]"])

    def test_a_judgement_holds_for_exactly_its_files(self):
        self.put("referee/a.py", "heron\n")
        self.put("referee/b.py", "a heron, blue\n")
        self.judged({"part": "Heron", "files": ["referee/b.py", "referee/a.py"], "why": "a bird"},
                    {"part": "blue", "files": ["referee/b.py"], "why": "a colour"})
        self.assertEqual(E.generality(self.root)[0], [])
        self.put("referee/c.py", "heron\n")  # one file more
        self.assertEqual(E.generality(self.root)[0], ["candidate_unjudged:targets[0].parts[0]"])
        os.remove(os.path.join(self.root, "referee/c.py"))
        os.remove(os.path.join(self.root, "referee/a.py"))  # one file fewer
        self.assertEqual(E.generality(self.root)[0], ["candidate_unjudged:targets[0].parts[0]"])
        self.judged({"part": "blue", "files": [], "why": "found nowhere"})  # judged for no file, found in one
        self.assertEqual(E.generality(self.root)[0],
                         ["candidate_unjudged:targets[0].parts[0]", "candidate_unjudged:targets[0].parts[1]"])

    def test_a_listed_name_is_generalitys_reason_beside_the_candidates(self):
        self.put("targets/names.json", {"targets": [
            {"repo": "r", "commit": "c", "names": [{"name": "Blue_Heron", "from": "repository"}]}]})
        self.put("referee/a.py", "blue_heron\n")
        self.assertEqual(E.generality(self.root)[0],
                         ["target_name_in_referee:referee/a.py", "candidate_unjudged:targets[0].parts[0]",
                          "candidate_unjudged:targets[0].parts[1]"])
        self.put("targets/names.json", "{}")
        self.refused("names_invalid: top", E.generality, self.root)

    def test_a_parts_file_that_cannot_be_used(self):
        entry, part = PARTS["targets"][0], {"part": "heron", "from": "name word"}
        ok = {"part": "heron", "files": ["referee/a.py"], "why": "w"}
        for doc, reason in (
                ("{", "parts_unreadable"), (b"\xff", "parts_unreadable"),
                ("[]", "parts_invalid:top"), ({"targets": []}, "parts_invalid:top"),
                ({"targets": [], "judged": [], "x": 1}, "parts_invalid:top"),
                ({"targets": {}, "judged": []}, "parts_invalid:top"), ({"targets": [], "judged": {}}, "parts_invalid:top"),
                ({"targets": [[]], "judged": []}, "parts_invalid:targets[0]"),
                ({"targets": [entry, dict(entry, extra=1)], "judged": []}, "parts_invalid:targets[1]"),
                ({"targets": [dict(entry, repo="")], "judged": []}, "parts_invalid:targets[0]"),
                ({"targets": [dict(entry, commit=None)], "judged": []}, "parts_invalid:targets[0]"),
                ({"targets": [dict(entry, parts={})], "judged": []}, "parts_invalid:targets[0]"),
                ({"targets": [dict(entry, unread=[1])], "judged": []}, "parts_invalid:targets[0]"),
                ({"targets": [{k: v for k, v in entry.items() if k != "unread"}], "judged": []},
                 "parts_invalid:targets[0]"),
                ({"targets": [dict(entry, parts=[part, "heron"])], "judged": []}, "parts_invalid:targets[0].parts[1]"),
                ({"targets": [dict(entry, parts=[dict(part, x=1)])], "judged": []}, "parts_invalid:targets[0].parts[0]"),
                ({"targets": [dict(entry, parts=[dict(part, **{"from": ""})])], "judged": []},
                 "parts_invalid:targets[0].parts[0]"),
                ({"targets": [dict(entry, parts=[dict(part, part="he")])], "judged": []},
                 "parts_invalid:targets[0].parts[0]"),
                ({"targets": [dict(entry, parts=[dict(part, part="hé̈")])], "judged": []},
                 "parts_invalid:targets[0].parts[0]"),  # two characters after folding
                ({"targets": [entry], "judged": ["heron"]}, "parts_invalid:judged[0]"),
                ({"targets": [entry], "judged": [dict(ok, why="")]}, "parts_invalid:judged[0]"),
                ({"targets": [entry], "judged": [dict(ok, files="referee/a.py")]}, "parts_invalid:judged[0]"),
                ({"targets": [entry], "judged": [dict(ok, files=[""])]}, "parts_invalid:judged[0]"),
                ({"targets": [entry], "judged": [dict(ok, x=1)]}, "parts_invalid:judged[0]"),
                ({"targets": [entry], "judged": [ok, dict(ok, part="egret")]}, "parts_invalid:judged[1]"),  # no part
                ({"targets": [entry], "judged": [ok, dict(ok, part="HERON")]}, "parts_invalid:judged[1]")):  # twice
            with self.subTest(reason=reason, doc=str(doc)[:50]):
                self.put(E.PARTS, doc)
                self.refused(reason, E.generality, self.root)
        os.remove(os.path.join(self.root, E.PARTS))
        self.refused("parts_unreadable", E.generality, self.root)


class Derive(Base):
    def checkout(self, files: dict) -> str:
        top = os.path.join(self.tmp, "checkout")
        shutil.rmtree(top, ignore_errors=True)
        os.makedirs(top)
        for rel, content in files.items():
            self.put(rel, content, root=top)
        return top

    def test_words_of_names_and_scopes_of_packages(self):
        top = self.checkout({
            "package.json": '{"name": "Heron-App_x2"}',  # words: heron, app; x2 is too short
            "apps/a/package.json": '{"name": "@Zeta-Co/a"}',
            "apps/b/package.json": '{"name": "@heron/b"}',  # a scope that is a word already: listed once
            "apps/c/package.json": '{"name": "@ab/c"}',  # too short
            "apps/d/package.json": '{"name": "plain"}',
            "apps/e/package.json": '{"name": "@alpha"}',  # no scope form
            "apps/f/package.json": "[1]",
            "apps/g/package.json": "{",
            "apps/h/other.json": '{"name": "@other/h"}',  # not a package.json
            "node_modules/n/package.json": '{"name": "@vendor/n"}',
            "apps/a/node_modules/m/package.json": '{"name": "@vendor2/m"}',
            ".git/package.json": '{"name": "@gitdir/x"}',
        })
        os.symlink(os.path.join(top, "apps/h/other.json"), os.path.join(top, "apps/h/package.json"))
        self.assertEqual(E.derive_parts(top, "https://example.org/o/Blue_Heron.git", "c1"), {
            "repo": "https://example.org/o/Blue_Heron.git", "commit": "c1",
            "parts": [{"part": "app", "from": "name word"}, {"part": "blue", "from": "name word"},
                      {"part": "heron", "from": "name word"}, {"part": "zeta-co", "from": "npm scope"}],
            "unread": ["apps/f/package.json", "apps/g/package.json"]})

    def test_a_name_of_one_word_gives_no_word(self):
        top = self.checkout({})
        self.assertEqual(E.derive_parts(top, "https://example.org/o/heron", "c1")["parts"], [])
        self.refused("repo_unreadable", E.derive_parts, top, "https://example.org", "c1")

    def test_the_command_prints_an_entry_the_check_reads(self):
        top = self.checkout({"package.json": '{"name": "blue-heron"}'})
        code, entry = self.main("parts", top, "--repo", "https://example.org/o/r", "--commit", "c1")
        self.assertEqual((code, entry["parts"]), (0, [{"part": "blue", "from": "name word"},
                                                      {"part": "heron", "from": "name word"}]))
        path = os.path.join(self.tmp, "parts.json")
        with open(path, "w") as f:
            json.dump({"targets": [entry], "judged": []}, f)
        self.assertEqual(E.load_parts(path), ([("targets[0].parts[0]", "blue"), ("targets[0].parts[1]", "heron")], {}))


class Check(Base):
    def check(self, *more: str) -> tuple[int, dict]:
        return self.main("check", "--batch", "B1", "-j", "2", "--timeout", "60", "--result", self.result, *more)

    def test_ready_is_every_reader_without_a_reason(self):
        self.world()
        code, answer = self.check()
        self.assertEqual(code, 0)
        self.assertEqual((answer["ready"], answer["batch"]), (True, "B1"))
        self.assertEqual([(row["by"], row["ok"], row["reasons"]) for row in answer["rows"]],
                         [(by, True, []) for _, by, _ in E.ROWS if by])
        self.assertEqual(answer["rows"][2]["candidates"], {})
        # every row prints what is not seen here, the one with a reader too (ok true is said beside it)
        self.assertEqual([row["not_seen"] for row in answer["rows"]], [why for _, by, why in E.ROWS if by])
        self.assertEqual(answer["not_read"], [{"ids": list(ids), "why": why}
                                              for ids, by, why in E.ROWS + E.BESIDE if by is None])
        self.assertEqual(sorted(i for part in ("rows", "not_read") for row in answer[part] for i in row["ids"]),
                         sorted(i for row in E.ROWS + E.BESIDE for i in row[0]))

    def test_the_canary_is_among_what_is_not_read(self):
        """tohum/29b:73 makes the canary a condition of an exit and the conditions page's table has no row for it."""
        self.assertEqual([(ids, by) for ids, by, _ in E.BESIDE], [(("canary",), None)])
        self.assertNotIn("canary", " ".join(E.page_ids(ROOT)))
        with open(os.path.join(ROOT, "spec/tohum/29b-onyukleme-hakemi.md"), encoding="utf-8") as f:
            self.assertIn("`canary:<durum>`", f.read())

    def test_one_reason_of_any_reader_is_not_ready(self):
        for break_it, by, reason in (
                (lambda: self.put("snowball-tests.json", dict(self.read("snowball-tests.json"), done_mf=[1])),
                 "declared", "done_mf:[1]"),
                (lambda: self.put("referee/alpha/__init__.py", "import sys\nsys.exit(0)\n"), "module_less",
                 "module_less_green:MF1:T3"),
                (lambda: self.says(diff=["referee/a.py\0", 0]), "request", "changed_since_sha:referee/a.py"),
                (lambda: self.put("referee/b.bin", b"\x00"), "generality", "referee_file_not_text:referee/b.bin")):
            with self.subTest(by=by):
                shutil.rmtree(self.root)
                os.mkdir(self.root)
                self.world()
                break_it()
                if by != "request":
                    self.says()
                code, answer = self.check()
                self.assertEqual((code, answer["ready"]), (1, False))
                self.assertEqual({row["by"]: row["reasons"] for row in answer["rows"] if row["reasons"]}, {by: [reason]})

    def test_a_skipped_reader_is_not_ready(self):
        self.world()
        code, answer = self.check("--skip", "module_less", "request")
        self.assertEqual((code, answer["ready"]), (1, False))
        self.assertEqual([(row["by"], row["ok"], row["reasons"]) for row in answer["rows"]],
                         [("declared", True, []), ("module_less", None, ["skipped"]), ("generality", True, []),
                          ("request", None, ["skipped"]), ("request", None, ["skipped"])])
        self.assertFalse(os.path.exists(self.log) and any(c[2] != "ls-files" for c in self.calls()))

    def test_unreadable_is_exit_2(self):
        self.world()
        self.assertEqual(self.main("check", "--batch", "B9", "--result", self.result),
                         (2, {"ok": False, "reason": "batch_unknown"}))
        self.says(ls_files=["", 128])
        self.assertEqual(self.check(), (2, {"ok": False, "reason": "ls_files_failed:128"}))
        self.says()
        self.put(E.PARTS, "{}")
        self.assertEqual(self.check(), (2, {"ok": False, "reason": "parts_invalid:top"}))


class ThisTree(unittest.TestCase):
    def test_no_judgement_of_the_parts_file_is_stale(self):
        """A judged part is found in exactly the files its judgement names: a new file of ``referee/`` that holds
        the part, or one that lost it, is seen at that push and not at the exit."""
        parts, judged = E.load_parts(os.path.join(ROOT, E.PARTS))
        self.assertTrue(parts)
        found = E.candidates(ROOT, parts)
        for label, part in parts:
            if part in judged:
                with self.subTest(label=label):
                    self.assertEqual(found.get(label, []), judged[part])

    def test_the_push_skill_names_the_check_before_an_exit_request(self):
        with open(os.path.join(ROOT, "skills", "push", "SKILL.md"), encoding="utf-8") as f:
            body = " ".join(f.read().split())
        self.assertIn("python3 tests/exit_ready.py check --batch <batch> -j 3", body)
        self.assertIn('"ready": true', body)


if __name__ == "__main__":
    unittest.main()
