"""The hour before a batch's exit request: read this tree as the conditions of (A) that a session can read, with
one kept tool, and say which conditions no command here reads.

Why: two exit requests were refused by a condition that is judged only at an exit (Stage 0's on 2026-11-12, founder
ledger f1023; P1's on 2026-11-30, f2516: ``#genellik`` both times), and before each of the three requests made so
far the module-less red was run by a script written by hand and thrown away (f2511's item (mlr), f2512 (P1), f2522
(P4)). Run from anywhere:

    python3 tests/exit_ready.py check --batch P1 [-j N] [--timeout S] [--skip READER ...] [--result FILE]
    python3 tests/exit_ready.py table --batch P1
    python3 tests/exit_ready.py parts CHECKOUT --repo URL --commit SHA

Rules, each bound by ``tests/test_exit_ready.py``:

- **The conditions** (``ROWS``) are the rows of the table of ``spec/asama-0/10-cikis-testi.md``, by their ``#ids``;
  asama-1/13:13-14 judges a batch as Stage 0 is judged. Each row names the reader here that reads the tree for it
  (``declared``, ``module_less``, ``request``, ``generality``) or none, and says what is not seen here. A test
  holds that the page's ids and the rows' ids are the same set, each id in one row, so a condition the page gains
  is a red test until it has a row.
- **check** runs every reader once and prints one JSON line: ``ready``, ``batch``, ``rows`` (per page row that has
  a reader: ``ids``, ``by``, ``ok``, ``reasons``, ``not_seen``: what an ``ok`` of that reader does not say) and
  ``not_read`` (per row without one, and per condition of ``BESIDE``, those of an exit that the page's table has
  no row for, today the canary of tohum/29b:73: ``ids``, ``why``).
  ``ready`` is true only when every reader ran and gave no reason. ``--skip`` leaves a reader out: its rows carry
  ``ok`` null and the reason ``skipped``, and ``ready`` is false. Exit 0 when ready, 1 when not, 2
  (``{"ok": false, "reason"}``) when the page, the manifest, the request, the result, the parts file or git cannot
  be read. **Ready is said of the rows that have a reader, and of nothing else**: ``not_read`` is printed every
  time so that the line cannot be read without it.
- **table** (``table``): the batch's rows of the table of ``spec/tohum/26e-semalar-asama-1.md``, read from the page
  itself (the seed's machine copy, ``seed/bootstrap/stages``, is not in a brain; the page is, and no second copy
  is kept here): a line of six cells whose first is the batch in backquotes and whose second is a number gives
  ``mf``, ``tests`` (each number of the third cell as ``T<n>``) and ``module`` (the fifth cell's backquoted
  path). No such line is ``batch_unknown``; MFs that are not 1, 2, ... in the page's order are ``table_order``; a
  row without a test or a module is ``table_row:MF<k>``.
- **declared** (``#testler``, its part a file list shows): ``done_mf:<the list>`` when ``snowball-tests.json``'s
  ``done_mf`` is not 1..n for the n MFs of the table (29b: ``not_all_micro_features_done``);
  ``test_undeclared:T<n>`` for a table test the manifest does not hold; ``test_stage:T<n>`` for one whose ``stage``
  is not 1; ``module_missing:MF<k>`` when ``referee/<module>`` is not among the files a commit would hold. A
  number is the integer: JSON's ``true`` and ``1.0`` are neither an MF nor Stage 1. The manifest's ids and
  commands are read by ``run_like_referee.manifest`` (one reader of what runs); an id it holds twice keeps both
  entries: one of them outside Stage 1 is ``test_stage``, and ``module_less`` runs each.
- **module_less** (``#modulsuz``; asama-0/14:17-19): for every MF and every test of its row, the test's command
  runs as ``run_like_referee.run_one`` runs it on the commit's files without ``referee/<module>``, on a warm
  python (no time is read from these runs). ``module_less_green:MF<k>:T<n>`` when the command exits 0;
  ``module_less_timed_out:MF<k>:T<n>`` when it is stopped at the limit (not shown red). A test the manifest does
  not hold or a module that is not there is ``declared``'s reason and is not run here.
- **request** (``#lock``, ``#kilit``, ``#yalniz``; tohum/26c:13-16, 26e:37-38, 29b "Kendi başını adlandıran
  istek"): ``exit-request.json`` of the work tree. ``uncommitted`` when git reports a change that is not
  committed (the reader compares commits); ``request_keys`` when it is no object of exactly ``stage``, ``sha``,
  ``spec_sha256``, ``batch`` with ``stage`` 1 and a 40-hex ``sha`` (the later reasons are then not looked for);
  ``request_batch`` when ``batch`` is not the batch asked; ``request_rejected`` when the file's sha256 is the
  result's ``state.rejected_exit_request`` (26c: the same bytes are ignored); ``spec_sha256`` when the value is
  not the result's ``state.frozen_specs["spec/asama-1"]``; ``sha_not_ancestor`` when ``sha`` is neither ``HEAD``
  nor an ancestor of it; else ``changed_since_sha:<path>`` for every path that differs between ``sha`` and
  ``HEAD`` and is not ``exit-request.json``, ``founder-ledger.jsonl`` or under ``reports/``.
- **generality** (``#genellik``): ``tests/generality.py``'s ``check`` (its reasons, as they are) and beside it the
  *candidates*: ``candidate_unjudged:targets[i].parts[j]`` for every part of ``targets/parts.json`` that is found
  in files of ``referee/`` and has no judgement for exactly those files. A part is searched as a name is
  (``generality.fold``, a substring of the path after ``referee/`` or of the text; a file that is not text is
  ``check``'s reason and only its path is searched). The row's ``candidates`` holds each found part's files, under its
  label (the index, not the part).
- **targets/parts.json** (``load_parts``): ``{"targets": [{"repo", "commit", "parts": [{"part", "from"}],
  "unread": []}], "judged": [{"part", "files": [], "why"}]}``, exactly these keys; strings non-empty, a part at
  least ``PART_MIN`` (3) characters after folding; a judged part that no target lists, or one judged twice, is
  refused (``parts_invalid:...``; a missing or unparseable file is ``parts_unreadable``). A judgement is this
  brain's own sentence that the part, in those files, names no target; it holds while the part is found in
  exactly those files and is stale when one is added or goes.
- **parts** (``derive_parts``) prints one ``targets[]`` entry from a checkout. *Words*: every maximal run of
  letters and digits (``str.isalnum``) in a folded name of ``generality.derive`` (the repository's, the root
  manifests'), when the run is not the whole folded name. *Scopes*: for every file named ``package.json`` under
  the checkout (directories named ``node_modules`` or ``.git`` are not entered, links are not followed), the
  ``<scope>`` of a ``name`` of the form ``@<scope>/<rest>``, folded. A ``package.json`` that is no JSON object
  is listed in ``unread`` by its path and gives nothing. Runs and scopes shorter than ``PART_MIN`` after folding
  are left out; a part found twice is listed once, words first, each kind in sorted order.

Not seen, stated: everything in ``not_read`` (the rival, the seed's own spec, workflow, tree and ledger checks, the
honesty key, the canary); a condition of an exit that neither the page's table nor ``BESIDE`` holds (``BESIDE``
is kept by hand from the pages read; no test finds one it lacks); for ``declared``, that the tests
are green and the vector groups pass (``tests/prepush.py`` says the first of this machine; the vectors' expected
values are not in a session); for ``module_less``, what ``run_like_referee`` lists as out of scope, and why a
command is red (a red for another cause than the missing module is red there as here); for ``request``, whether
``sha`` is accepted or will be (a request above its own code is judged as code first, 29b), the frozen hash
against the spec directory's bytes, and a result that is older than the referee's state; for ``generality``,
everything ``tests/generality.py`` lists, and: a part is a candidate, not a name of the operator's list (that list
is not given to a session), parts are derived from names and npm scopes only (no directory, file or package name
of a target, no other ecosystem's namespaces), and a judgement is not checked by anything but its file list.
Stage 0's table (``asama-0/14``, another shape) and a stage's own exit (no ``batch``) are not read: ``--batch``
names a batch of the 26e page.
"""

from __future__ import annotations

import argparse
import concurrent.futures
import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import generality as G  # noqa: E402  (the fold, the files and the text of #genellik: one reader)
import run_like_referee as R  # noqa: E402  (a command on a commit's files: one runner)

ROOT = R.ROOT
RESULT = "/work/referee/result.json"
CONDITIONS_PAGE = "spec/asama-0/10-cikis-testi.md"
TABLE_PAGE = "spec/tohum/26e-semalar-asama-1.md"
STAGE = 1
REQUEST = "exit-request.json"
REQUEST_KEYS = {"stage", "sha", "spec_sha256", "batch"}
FOUNDER_FILES = ("exit-request.json", "founder-ledger.jsonl")  # 29b: the request, the ledger and reports/ may differ
FOUNDER_DIRS = ("reports/",)
SHA = re.compile(r"[0-9a-f]{40}")
PARTS = "targets/parts.json"
PART_MIN = 3
PART_KEYS = {"part", "from"}
ENTRY_KEYS = {"repo", "commit", "parts", "unread"}
JUDGED_KEYS = {"part", "files", "why"}
SKIP_DIRS = ("node_modules", ".git")
READERS = ("declared", "module_less", "request", "generality")

# The table of CONDITIONS_PAGE: (ids, the reader here or None, what is not seen here)
ROWS = (
    (("#testler", "#kirmizi", "#lisans"), "declared",
     "that the tests are green and the vector groups pass, the red controls, the licence gate"),
    (("#modulsuz",), "module_less", "the referee's sandbox; why a command is red"),
    (("#rakip",), None, "the rival and its attempts are the referee's"),
    (("#kurucu-defteri",), None,
     "the seed's canonical code judges the chain; here: ledger.founder check and tests/prepush.py check, at each push"),
    (("#is-akisi",), None, "the seed's wiring rules judge the workflows; here test 46 holds this brain's reading of them"),
    (("#agac",), None, "the operator's names are not given to a session"),
    (("#genellik",), "generality", "the operator's list of names; a part is a candidate, not a name of it"),
    (("#lint", "#spec", "#okuyucu"), None, "the seed's spec check, on a frozen directory"),
    (("#lock", "#kilit"), "request", "whether the sha is accepted; the spec directory's bytes"),
    (("#durustluk",), None, "the honesty key is the operator's"),
    (("#tekrar",), None, "reported by the referee, gates nothing"),
    (("#yalniz",), "request", "the same reader as #lock: one request, read once"),
)
# Conditions of an exit that the page's table has no row for, in the same form: printed in not_read as the rows are
BESIDE = (
    (("canary",), None, "tohum/29b:73: the referee's own run of runner.contained outside the container, at the exit"),
)


class Unreadable(Exception):
    """A page, the manifest, the request, the result, the parts file or git cannot be read; the command exits 2."""


def _string(value: object) -> bool:
    return isinstance(value, str) and value != ""


def _read(root: str, rel: str, reason: str) -> str:
    try:
        with open(os.path.join(root, rel), encoding="utf-8") as fh:
            return fh.read()
    except (OSError, UnicodeDecodeError):
        raise Unreadable(reason) from None


def _cells(line: str) -> list[str] | None:
    line = line.strip()
    if not (line.startswith("|") and line.endswith("|") and len(line) > 1):
        return None
    return [c.strip() for c in line[1:-1].split("|")]


def page_ids(root: str) -> list[str]:
    """The ``#ids`` of the first cells of the conditions page's table, in the page's order."""
    ids = []
    for line in _read(root, CONDITIONS_PAGE, "conditions_page_unreadable").splitlines():
        cells = _cells(line)
        if cells and len(cells) == 2 and cells[0].startswith("#") and cells[0] != "#":
            ids.extend(cells[0].split())
    if not ids:
        raise Unreadable("conditions_page_unreadable")
    return ids


def table(root: str, batch: str) -> list[dict]:
    """The batch's rows of the 26e page: ``[{mf, tests, module}]`` (module docstring, "table")."""
    rows = []
    for line in _read(root, TABLE_PAGE, "table_page_unreadable").splitlines():
        cells = _cells(line)
        if not cells or len(cells) != 6 or cells[0] != "`%s`" % batch or not re.fullmatch(r"[0-9]+", cells[1]):
            continue
        mf = int(cells[1])
        module = re.fullmatch(r"`([^`]+)`", cells[4])
        tests = ["T" + n for n in re.findall(r"[0-9]+", cells[2])]
        if not module or not tests:
            raise Unreadable("table_row:MF%d" % mf)
        rows.append({"mf": mf, "tests": tests, "module": module.group(1)})
    if not rows:
        raise Unreadable("batch_unknown")
    if [r["mf"] for r in rows] != list(range(1, len(rows) + 1)):
        raise Unreadable("table_order")
    return rows


def manifest(root: str) -> dict:
    """``snowball-tests.json``: ``{"done_mf": [...], "tests": {id: [{id, cmd, stage}, ...]}}``. The ids and the
    commands are ``run_like_referee.manifest``'s, in its order (one reader of what runs); beside them this reads
    what that reader leaves out, each entry's ``stage`` and ``done_mf``."""
    try:
        entries = R.manifest(root)
        doc = json.loads(_read(root, "snowball-tests.json", "manifest_unreadable"))
        stages = [t["stage"] for t in doc["tests"]]
        done = doc["done_mf"]
    except (R.Unreadable, ValueError, KeyError, TypeError):
        raise Unreadable("manifest_unreadable") from None
    tests: dict[str, list[dict]] = {}
    for entry, stage in zip(entries, stages, strict=True):
        tests.setdefault(entry["id"], []).append(dict(entry, stage=stage))
    return {"done_mf": done, "tests": tests}


def _is(value: object, number: int) -> bool:
    """The integer itself: JSON's ``true`` and ``1.0`` equal 1 in python and are not it."""
    return type(value) is int and value == number


def declared(rows: list[dict], man: dict, names: list[str]) -> list[str]:
    reasons = []
    done = man["done_mf"]
    if not isinstance(done, list) or len(done) != len(rows) or not all(_is(d, r["mf"]) for d, r in zip(done, rows)):
        reasons.append("done_mf:%s" % json.dumps(man["done_mf"]))
    for test in sorted({t for r in rows for t in r["tests"]}, key=lambda t: int(t[1:])):
        if test not in man["tests"]:
            reasons.append("test_undeclared:%s" % test)
        elif not all(_is(entry["stage"], STAGE) for entry in man["tests"][test]):
            reasons.append("test_stage:%s" % test)
    held = set(names)
    reasons.extend("module_missing:MF%d" % r["mf"] for r in rows if G.REFEREE + "/" + r["module"] not in held)
    return reasons


def module_less(root: str, rows: list[dict], man: dict, names: list[str], jobs: int = 1,
                timeout: float = R.TIMEOUT) -> list[str]:
    jobs_ = []
    for r in rows:
        gone = G.REFEREE + "/" + r["module"]
        if gone not in names:
            continue
        left = [n for n in names if n != gone]
        jobs_.extend((r["mf"], entry, left) for t in r["tests"] for entry in man["tests"].get(t, ()))
    work = tempfile.mkdtemp(prefix="exit-ready-")
    try:
        path, _ = R.pythons(work, cold=False)
        with concurrent.futures.ThreadPoolExecutor(max(1, jobs)) as pool:
            results = list(pool.map(lambda j: R.run_one(j[1], root, j[2], path, work, timeout), jobs_))
    finally:
        R.remove(work)
    reasons = []
    for (mf, test, _), result in zip(jobs_, results):
        reason = ("module_less_timed_out:MF%d:%s" if result["timed_out"] else "module_less_green:MF%d:%s"
                  if result["exit"] == 0 else None)
        if reason and reason % (mf, test["id"]) not in reasons:
            reasons.append(reason % (mf, test["id"]))
    return reasons


def _git(root: str, git: str, *args: str, ok: tuple[int, ...] = (0,)) -> tuple[int, bytes]:
    try:
        proc = subprocess.run([git, "-C", root, *args], stdin=subprocess.DEVNULL, capture_output=True)
    except OSError:
        raise Unreadable("git_unavailable") from None
    if proc.returncode not in ok:
        raise Unreadable("git_failed:%s" % args[0])
    return proc.returncode, proc.stdout


def result_state(result: str) -> dict:
    try:
        with open(result, encoding="utf-8") as fh:
            state = json.load(fh)["state"]
        frozen = state["frozen_specs"].get("spec/asama-%d" % STAGE)
        rejected = state.get("rejected_exit_request")
    except (OSError, ValueError, KeyError, TypeError, AttributeError, RecursionError):
        raise Unreadable("result_unreadable") from None
    return {"frozen": frozen, "rejected": rejected}


def request(root: str, batch: str, result: str, git: str = "git") -> list[str]:
    reasons = []
    if _git(root, git, "status", "--porcelain")[1].strip():
        reasons.append("uncommitted")
    try:
        with open(os.path.join(root, REQUEST), "rb") as fh:
            data = fh.read()
    except OSError:
        raise Unreadable("request_unreadable") from None
    state = result_state(result)
    try:
        doc = json.loads(data.decode("utf-8"))
    except (ValueError, RecursionError):
        doc = None
    if (not isinstance(doc, dict) or set(doc) != REQUEST_KEYS or type(doc["stage"]) is not int
            or doc["stage"] != STAGE or not isinstance(doc["sha"], str) or not SHA.fullmatch(doc["sha"])):
        return reasons + ["request_keys"]
    if doc["batch"] != batch:
        reasons.append("request_batch")
    if hashlib.sha256(data).hexdigest() == state["rejected"]:
        reasons.append("request_rejected")
    if not _string(state["frozen"]) or doc["spec_sha256"] != state["frozen"]:
        reasons.append("spec_sha256")
    if _git(root, git, "merge-base", "--is-ancestor", doc["sha"], "HEAD", ok=(0, 1))[0] != 0:
        return reasons + ["sha_not_ancestor"]
    changed = _git(root, git, "diff", "--name-only", "-z", "--no-renames", doc["sha"], "HEAD")[1]
    for path in sorted(p for p in changed.decode("utf-8", "surrogateescape").split("\0") if p):
        if path not in FOUNDER_FILES and not path.startswith(FOUNDER_DIRS):
            reasons.append("changed_since_sha:%s" % path)
    return reasons


def load_parts(path: str) -> tuple[list[tuple[str, str]], dict[str, list[str]]]:
    """``([(label, folded part)], {folded part: judged files})`` of a parts file (module docstring)."""
    try:
        with open(path, encoding="utf-8") as fh:
            doc = json.load(fh)
    except (OSError, ValueError, RecursionError):
        raise Unreadable("parts_unreadable") from None
    if (not isinstance(doc, dict) or set(doc) != {"targets", "judged"} or not isinstance(doc["targets"], list)
            or not isinstance(doc["judged"], list)):
        raise Unreadable("parts_invalid:top")
    parts = []
    for i, entry in enumerate(doc["targets"]):
        if (not isinstance(entry, dict) or set(entry) != ENTRY_KEYS or not _string(entry["repo"])
                or not _string(entry["commit"]) or not isinstance(entry["parts"], list)
                or not isinstance(entry["unread"], list) or not all(_string(u) for u in entry["unread"])):
            raise Unreadable("parts_invalid:targets[%d]" % i)
        for j, item in enumerate(entry["parts"]):
            label = "targets[%d].parts[%d]" % (i, j)
            if (not isinstance(item, dict) or set(item) != PART_KEYS or not all(_string(v) for v in item.values())
                    or len(G.fold(item["part"])) < PART_MIN):
                raise Unreadable("parts_invalid:%s" % label)
            parts.append((label, G.fold(item["part"])))
    judged: dict[str, list[str]] = {}
    known = {part for _, part in parts}
    for k, item in enumerate(doc["judged"]):
        if (not isinstance(item, dict) or set(item) != JUDGED_KEYS or not _string(item["part"])
                or not _string(item["why"]) or not isinstance(item["files"], list)
                or not all(_string(f) for f in item["files"]) or G.fold(item["part"]) not in known
                or G.fold(item["part"]) in judged):
            raise Unreadable("parts_invalid:judged[%d]" % k)
        judged[G.fold(item["part"])] = sorted(item["files"])
    return parts, judged


def candidates(root: str, parts: list[tuple[str, str]]) -> dict[str, list[str]]:
    """``{label: files}`` for every part found in a file of ``root/referee`` (its path after ``referee/`` or its
    text), files in path order; a part found nowhere has no key."""
    found: dict[str, list[str]] = {}
    for rel in G.files(root):
        with open(os.path.join(root, rel), "rb") as fh:
            body = G.text(fh.read())
        place = G.fold(rel[len(G.REFEREE) + 1:]) + "\n" + G.fold(body or "")
        for label, part in parts:
            if part in place:
                found.setdefault(label, []).append(rel)
    return found


def generality(root: str, parts_path: str | None = None) -> tuple[list[str], dict[str, list[str]]]:
    parts, judged = load_parts(os.path.join(root, PARTS) if parts_path is None else parts_path)
    try:
        reasons = list(G.check(root)["reasons"])
    except G.Unreadable as e:
        raise Unreadable(str(e)) from None
    found = candidates(root, parts)
    by_label = dict(parts)
    reasons.extend("candidate_unjudged:%s" % label for label in sorted(found)
                   if judged.get(by_label[label]) != found[label])
    return reasons, found


def _words(name: str) -> list[str]:
    folded = G.fold(name)
    runs = re.findall(r"[^\W_]+", folded)
    return [run for run in runs if run != folded]


def derive_parts(checkout: str, repo: str, commit: str) -> dict:
    """One ``targets[]`` entry of the parts file, from a checkout (module docstring, "parts")."""
    try:
        names = G.derive(checkout, repo, commit)["names"]
    except G.Unreadable as e:
        raise Unreadable(str(e)) from None
    words = sorted({w for n in names for w in _words(n["name"])})
    scopes, unread = set(), []
    for base, dirs, files in os.walk(checkout):
        dirs[:] = sorted(d for d in dirs if d not in SKIP_DIRS)
        if "package.json" not in files:
            continue
        path = os.path.join(base, "package.json")
        if os.path.islink(path) or not os.path.isfile(path):
            continue
        try:
            with open(path, encoding="utf-8") as fh:
                doc = json.load(fh)
            if not isinstance(doc, dict):
                raise ValueError("no object")
        except (OSError, ValueError, RecursionError):
            unread.append(os.path.relpath(path, checkout).replace(os.sep, "/"))
            continue
        name = doc.get("name")
        scope = re.fullmatch(r"@([^/]+)/.+", name, re.S) if isinstance(name, str) else None
        if scope:
            scopes.add(G.fold(scope.group(1)))
    parts, seen = [], set()
    for source, values in (("name word", words), ("npm scope", sorted(scopes))):
        for value in values:
            if len(value) >= PART_MIN and value not in seen:
                seen.add(value)
                parts.append({"part": value, "from": source})
    return {"repo": repo, "commit": commit, "parts": parts, "unread": sorted(unread)}


def check(root: str, batch: str, result: str = RESULT, git: str = "git", jobs: int = 1, timeout: float = R.TIMEOUT,
          skip: tuple[str, ...] = ()) -> dict:
    rows = table(root, batch)
    man = manifest(root)
    try:
        names = R.files(root, git)
    except R.Unreadable as e:
        raise Unreadable(str(e)) from None
    readers = {
        "declared": lambda: (declared(rows, man, names), None),
        "module_less": lambda: (module_less(root, rows, man, names, jobs, timeout), None),
        "request": lambda: (request(root, batch, result, git), None),
        "generality": lambda: generality(root),
    }
    ran = {name: readers[name]() for name in READERS if name not in skip}
    out, not_read = [], []
    for ids, by, not_seen in ROWS + BESIDE:
        if by is None:
            not_read.append({"ids": list(ids), "why": not_seen})
            continue
        row = {"ids": list(ids), "by": by, "ok": None, "reasons": ["skipped"], "not_seen": not_seen}
        if by in ran:
            reasons, found = ran[by]
            row.update(ok=not reasons, reasons=reasons)
            if found is not None:
                row["candidates"] = found
        out.append(row)
    return {"ready": all(row["ok"] is True for row in out), "batch": batch, "rows": out, "not_read": not_read}


def main(argv: list[str] | None = None, root: str = ROOT, git: str = "git") -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = ap.add_subparsers(dest="command", required=True)
    c = sub.add_parser("check")
    c.add_argument("--batch", required=True)
    c.add_argument("-j", "--jobs", type=int, default=1)
    c.add_argument("--timeout", type=float, default=R.TIMEOUT)
    c.add_argument("--skip", nargs="+", choices=READERS, default=())
    c.add_argument("--result", default=RESULT)
    t = sub.add_parser("table")
    t.add_argument("--batch", required=True)
    p = sub.add_parser("parts")
    p.add_argument("checkout")
    p.add_argument("--repo", required=True)
    p.add_argument("--commit", required=True)
    args = ap.parse_args(argv)
    try:
        if args.command == "table":
            print(json.dumps(table(root, args.batch)))
            return 0
        if args.command == "parts":
            print(json.dumps(derive_parts(args.checkout, args.repo, args.commit), indent=1))
            return 0
        answer = check(root, args.batch, args.result, git, args.jobs, args.timeout, tuple(args.skip))
    except Unreadable as e:
        print(json.dumps({"ok": False, "reason": str(e)}))
        return 2
    print(json.dumps(answer, sort_keys=True))
    return 0 if answer["ready"] else 1


if __name__ == "__main__":
    sys.exit(main())
