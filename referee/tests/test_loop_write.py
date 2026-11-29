"""Test 46 (asama-0/09), MF17, D6: ``yaz`` writes the cycle on the target (``loop.write_cycle``, ``loop.job run yaz``),
on the in-process GitHub at ``pulled``'s heads, after ``kos`` ran the candidates with the fake runner; and the
pieces D6 shares with ``activate`` (``ledger.events``, ``target.land``). Unless said otherwise one target, t1, is
served: ``in/pulled/t1``, ``in/results/t1``, ``in/response/t1``, and the line checked is the job line's one target line.

The classes with ``listed = True`` (and every cycle after a genesis they build with ``genesis``) stand behind an
open allowlist gate (``listed_world``; the gate as a job meets it is test_loop_yaz's ``ClosedGate``).

- a cycle with a merge: the candidate's branch, pull request, check and merge on ``brain/integration``, then one
  ``brain/state`` commit on the head D1 read: the rows in order (cycle start, the base's ratchet base, decisions, the
  response's cost row, status), the whole ledger of ``ledger.schema``, an append-only extension, the root signed once and its row, the
  ``status.md`` block, and the merge unfinished for the next cycle, which merges nothing and writes its own commit;
- a cycle without a merge writes only ``brain/state``;
- two served targets (t1 then t2, each a toy on its own repository and fake GitHub behind one transport): both
  written, every request to t1 before the first to t2 and their roots signed in that order, each ledger's rows under
  the one cycle id of the run; a first target refused (its response missing) stops the job with its reason and id,
  and the second is not served (no line for it): no request to either repository, nothing signed;
- nothing is written when a head moved (a rerun of the same cycle included), when the response is not this cycle's,
  when a row carries a secret, or when the roots file is no chain (a hard stop); a root that cannot be signed after
  the merge is a hard stop naming the refs written; a block edited by hand is regenerated and recorded;
- ``sign_calls`` (tohum/13 "Rekor'a yazılamama"), with ``loop.sign.SigstoreSigner`` over a fake program: the written
  cycle's line and the hard stop's name every run of the signing program in order (the genesis cycle's too), a
  signer that keeps none gives ``[]``, a refusal before signing has no such key, and one signer object serving two
  targets gives each line its own target's runs; the job's count (tohum/13:60-61, at most 3 runs of the program
  in one ``yaz`` job): with one signer passed in and with the job's own signers over a fake program on disk, a
  second target is given only the runs the first left, is a hard stop with no ``brain/state`` commit when they do
  not sign it, and the lines of one job name 3 runs between them;
- ``ledger.events.cause``: each rule by name, ``kos:`` reasons and look-alikes are ``unknown``; every reason
  ``gate.diffguard.path_reasons`` gives is in ``PATH_REASONS``;
- D7's red (``loop.watch``, ``target.land.revert``): a cycle merges a candidate whose affected test fails; the next
  cycle's ``kos`` watches the merge at the head and its sentinel is red; ``yaz`` reverts it (the revert commit has
  the first parent's tree, its pull request is checked and merged) and writes the ``revert`` row with the cause from
  the facts (the impact set, the lint before from the merge's ``ratchet_base`` row and after from the base run),
  which finishes the merge; a verified red whose build or lint fact is unread is reverted
  in its cycle with the cause of the facts read; a green verdict whose lint totals are unread
  (``gate.revert.assess``'s ``facts_unread``) is on the line as ``undecided``, sends nothing naming a revert,
  writes no revert or end row and leaves the merge unfinished, and the next cycle, reading every fact, ends it;
  ``loop.write_cycle`` handed such an end writes nothing; a green sentinel leaves the merge on ``brain/integration`` and writes the ``sentinel``
  end row (seed-043's draft) with the verified file's hash, which finishes the merge, so the cycle after it merges
  the next candidate; a standing revert (tohum/07:66-80; cycle 10-1's revert ended on its merge, 405 to every
  send): a cycle whose sentinel of the same merge is green or flaky (a sentinel a file outside the tree turns)
  ends the merge and sends no request naming the revert's branch, commit or pull request, which stand, the pull
  request open; the one revert row carries the cause of the cycle whose merge landed (``build_break`` decided first,
  ``test_regression`` after, the commit taken up keeping the first text); the line's ``merge_sends`` names every
  merge the cycle's writer sent with its count (a candidate's one, a revert's two after one 405, the
  ``MERGE_SENDS`` of a revert that never merged on the failed write's line, a hard stop's and the genesis cycle's,
  ``[]`` with no merge, no key on a refusal before a write) and ``written.revert.taken_up`` which of the commit
  and the pull request stood (both, the commit alone after its pull request was closed, neither), none of it in
  a row and no line holding a total over cycles (two cycles' lines add up to the revert's sends); a sentinel file that is missing, changed or not its index's hash is refused before any
  write; ``loop.write_cycle.write`` given an end whose runs do not give its verdict (a green claimed of failing runs,
  a red claimed of passing runs, runs that ask for a rerun, a flaky list that differs) or of another merge than the
  head writes nothing; ``target.land.revert`` of runs that are not red (green, too few, flaky) writes nothing;
- a used id (``UsedId``, tohum/26p:76-80): a merged candidate's id offered again, in the cycle that ends its merge
  and in the one after, is on the line's ``candidate_id_used`` with no decision, no row naming it, no pull request,
  its branch where the merge left it, while another id's candidate waits and then merges;
- D8, the revert drill (``loop.drill``) over four cycles on one target, each cycle's ``pulled`` read back from what the
  previous one wrote (``next_cycle``): a commitment (the hash only, the key nowhere in the line), the key's instance
  planted as the cycle's one merge on ``brain/drill/<cycle>`` with its ratchet base and plant rows, the next cycle's
  ``kos`` watching it red and ``yaz`` reverting it (D7) while the drill waits, then the key revealed and judged
  ``PASS`` (by the loop and by ``harness.revert_drill``'s command) and the next drill committed, for a planted test
  regression and a planted lint regression, the fixtures (``DRILL_FIXTURES``, tohum/26f) bound to the checkout's
  counter; the fixtures' build break, which stage 0's D7 reverts as a test regression, is judged ``FAIL`` and the
  job ends ``drill_fail``; the plant waits for a candidate's merge and its sentinel; a changed seed or a patch that
  no longer applies commits again, and fixtures that do not fit commit nothing; without the seed the drill is off,
  and with it on a target of kind ``copy`` too (the drill is the toy's: no D8, no drill row, nothing planted) where
  the toy with the same seed commits; without the fixtures, or with fixtures bound to another import, it is off
  with the reason named and the cycle written; fixtures ``loop.drill.fixtures`` refuses (each rule broken once; the
  message names no value of the secret), a counter with no import, no workspace and a run id that is not digits
  write nothing; ``loop.write_cycle`` refuses a plant beside a merge or an
  end and an action ``loop.drill`` does not give; ``harness.pass_row`` judges the state these cycles wrote (one root
  and one status row per cycle, the drill ``PASS`` or ``FAIL`` as the loop judged it);
- the copy's genesis gate (``Gate``, tohum/25a row 7) on a toy whose ``pulled`` state is test_pass_row's passing
  toy world, with the drill seed and the checkout's counter: an open gate writes the ``copy_gate`` row (the
  referee's own, after D8's row, before the cost and status rows; the ledger an append-only extension of the
  schema), and the next cycle neither judges it again nor writes a second; without the seed it is closed with
  ``drill_inputs_missing`` and no row, a flaky sentinel closes it with the seed; an ``expect.json`` it cannot use
  keeps it closed with ``unusable`` and the cycle written; a copy is not judged; ``loop.write_cycle`` writes the
  row it is given at ``<cycle>:gate``;
- the PASS row (``Pass``, tohum/26d) on a toy whose run holds the gate's row, served with the copy (test_pass_row's
  passing worlds) and the checkout's counter and (A) result: a PASS writes the ``pass`` row with the judge's payload
  on the toy's cycle (the referee's own, after D8's row, before the cost and status rows; the copy's state
  untouched), the state written is judged PASS again, and the next cycle neither judges it again nor writes a
  second; without the seed it fails with ``drill_inputs_missing`` and the cycle is written; the copy's own state
  is judged (a model mismatch of its canary fails it); before the gate's row, on a copy, it is not judged, without
  a served copy, with the copy in its genesis form or only another toy it waits; a result that is not the import's
  and an ``expect.json`` of the copy it cannot use fail it with ``unusable``; a missing result (nothing written)
  and a second copy are unusable; ``loop.write_cycle`` writes the row it is given at ``<cycle>:pass``; a toy
  whose state has a register under its root is judged with it;
- the registers (``Registers``, stage 1 MF8, tohum/26j): a cycle on a state with no register and no input writes
  none and its root is the ledger's alone; a proposal handed to ``loop.write_cycle.write`` writes the finding in
  the cycle's one ``brain/state`` commit, the signed root over the ledger and the file (the empty unresolved file
  not written); the next cycle reads the file from ``pulled``, its decisions write the ``unresolved`` rows on the
  cycle's base and a decision naming an unknown finding is refused alone; the job's cycle (empty input) keeps
  both files byte for byte under its root, which ``ledger.anchor.judge`` accepts only with them; a register that
  is no chain is a hard stop before any write; a secret in a claim and input of another shape write nothing.
  Not proven: a job that hands ``yaz`` a proposal or a decision (none does before MF10-12);
- the genesis cycle (``Genesis``): ``kos`` then ``yaz`` on a toy's ``pulled`` in loop.pulled's genesis form;
  ``yaz`` runs ``activate`` with D5's answer, D3's base run and D4's cost row (the cut at main, the merge, the
  orphan state with the genesis payload naming the counter's transfer, the checkout's security ledger, the pulled
  policy and unit), and the next cycle is an ordinary one on it (D7 ends the merge's green sentinel); an
  activation reason (``toy_workflows``, ``base_moved``) writes nothing and ends the job ``activation_refused``; a
  base run that is not its index's is ``base_run_hash_mismatch``, no base run ``base_run_missing``, and no security
  ledger is no verdict, nothing written;
- ``target.land.applied``: one file applied; more than one file, a missing or linked base, a hunk that does not
  apply, a creation and an unusable diff each refused with their reason.
"""

from __future__ import annotations

import base64
import contextlib
import copy
import hashlib
import io
import json
import os
import shutil
import sys
import tempfile
import unittest
from unittest import mock

REFEREE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, REFEREE)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from cases import store as case_store  # noqa: E402
from gate import diffguard as G  # noqa: E402
from gate import revert as RV  # noqa: E402
from ledger import anchor as AN  # noqa: E402
from ledger import chain as CH  # noqa: E402
from ledger import cycle as CY  # noqa: E402
from ledger import events as EV  # noqa: E402
from ledger import schema as SC  # noqa: E402
from ledger import serial as SE  # noqa: E402
from harness import pass_row as PR  # noqa: E402
from harness import revert_drill as RD  # noqa: E402
from loop import accepted as AC  # noqa: E402
from drift import check as DC  # noqa: E402
from loop import decide as E  # noqa: E402
from loop import drill as DR  # noqa: E402
from loop import job as J  # noqa: E402
from loop import integration as IG  # noqa: E402
from loop import pulled as P  # noqa: E402
from loop import watch as WT  # noqa: E402
from loop import write_cycle as WC  # noqa: E402
from status import block as SB  # noqa: E402
from target import branches as B  # noqa: E402
from target import land as LN  # noqa: E402
from target import write as W  # noqa: E402
from fake_docker import FakeDocker  # noqa: E402
from profile_tree import write_tree  # noqa: E402
from test_kos import BREAKS_TEST, FINDING, GOOD, diff, recipe  # noqa: E402
from test_loop_kos import A_JS, HEADS, TARGET, RedAs, candidate  # noqa: E402
from test_loop_yaz import OPEN, YazBase  # noqa: E402
from test_pass_row import RD_BUILD, RD_LINT, RD_TEST  # noqa: E402
from test_rekor import REAL  # noqa: E402
from test_sign import Rooted, rooted_program  # noqa: E402
from loop import program as PG  # noqa: E402
import activation_world as AW  # noqa: E402
import test_findings_write as TFW  # noqa: E402
import yaz_world as YW  # noqa: E402
import listed_world as LW  # noqa: E402

GENESIS_TS = "2026-10-30T12:00:00Z"
CYCLE = "9-1"


def genesis_state(then: tuple = ()) -> dict[str, bytes]:
    """``brain/state``'s files as an activation leaves them: a ``cycle_start`` row, the status block, a signed root;
    the rows of ``then`` after the first (test_gozcu_watch's states with a freeze already written)."""
    rows = [EV.start({"cycle_id": "g", "ts": GENESIS_TS, "snapshot_id": HEADS[B.INTEGRATION]})] + list(then)
    facts = {"ts": GENESIS_TS, "snapshot_id": HEADS[B.INTEGRATION], "row_id": "g:status",
             "canary_cap_usd_micros": 1_000_000}
    return CY.plan(b"", b"", b"", b"", None, rows, YW.chained(YW.IMPORTS_ROWS), facts,
                   AN.FakeSigner(True, YW.IDENTITY, "rekor-g"), "g:root")["files"]


def cut_row() -> dict:
    """The cut row an activation writes (``activate``): the row that names ``brain/integration``'s head at
    ``HEADS``, which ``genesis_state`` alone does not hold."""
    cycle = {"cycle_id": "g", "ts": GENESIS_TS, "snapshot_id": HEADS[B.INTEGRATION]}
    return EV.row(cycle, "cut", "integration_cut", {"branch": B.INTEGRATION, "base_sha": HEADS[B.INTEGRATION]})


def rows_of(data: bytes) -> list[dict]:
    return [json.loads(line) for line in data.splitlines()]


class StateBase(YazBase):
    """``yaz`` on a target whose ``brain/state`` is ``genesis_state``'s, as D1 hands it over."""

    def setUp(self) -> None:
        super().setUp()
        self.state = self.genesis()

    def genesis(self, then: tuple = ()) -> dict[str, bytes]:
        """``genesis_state`` with the rows of ``then``, after the listed organ's accept row in a ``listed`` class
        (written by the genesis cycle, under the state's signed root)."""
        cycle = {"cycle_id": "g", "ts": GENESIS_TS, "snapshot_id": HEADS[B.INTEGRATION]}
        return genesis_state((tuple(LW.accept_rows(cycle)) if self.listed else ()) + tuple(then))

    def write_pulled(self, cands=None, **kw) -> dict:
        kw.setdefault("state", {p: self.state[p] for p in B.STATE_CHAINS})
        kw.setdefault("status", self.state[B.STATE_STATUS])
        return super().write_pulled(cands, **kw)

    def github(self) -> None:
        super().github()
        art = P.read(self.pulled)
        self.gh = YW.github_at(art.heads, YW.files_of(self.src), self.state)

    def cycle(self, cands: dict, control=None) -> dict:
        self.kos(cands)
        self.control(OPEN if control is None else control)
        self.github()
        return self.run_yaz()

    def control(self, doc) -> None:
        write_tree(os.path.join(self.temp, "control"), {"control.json": doc})

    def next_cycle(self, cands: dict, run_id: str, units=None) -> dict:
        """Cycle ``<run_id>-1`` on what the previous cycle wrote, as D1 would pull it: ``brain/state``'s files, both
        heads and ``brain/integration``'s tree read back from the fake GitHub (the same GitHub stays the target),
        the previous ``pulled`` and results cleared, ``kos`` run, the cycle's response written. Returns t1's line
        of ``kos``'s line; ``self.state`` is the state the cycle reads."""
        self.state = {p: self.state_file(p) for p in B.STATE_CHAINS + (B.STATE_STATUS,)}
        heads = {b: self.gh.refs[b] for b in P.HEAD_BRANCHES}
        tree = self.gh.trees[self.gh.commits[heads[B.INTEGRATION]]["tree"]]
        shutil.rmtree(self.src)
        for path, blob in tree.items():
            os.makedirs(os.path.dirname(os.path.join(self.src, path)), exist_ok=True)
            with open(os.path.join(self.src, path), "wb") as fh:
                fh.write(self.gh.blobs[blob])
        shutil.rmtree(self.pulled)
        shutil.rmtree(self.results())
        out = self.kos(cands, heads=heads, units=units)
        art = P.read(self.pulled)
        YW.write_response(self.temp, "t1", art.heads, [YW.cost_row("cagir-%s-1" % run_id, art.heads[B.INTEGRATION])])
        return out

    def run_yaz(self, act=None, **env) -> dict:
        """The job's line's one target line (``Cycle.line``: t1's, the job's ``ok`` and refusal its); with ``act``
        the job's API is the fake GitHub behind ``Through``."""
        gh = self.gh
        self.gh = gh if act is None else Through(gh, act)
        try:
            return self.line(super().run_yaz(**env))
        finally:
            self.gh = gh

    def writes(self) -> list[tuple]:
        return [(m, p) for m, p, _ in self.gh.requests if m != "GET"]

    def unnamed_head(self, out: dict, base: str, merged: str, **env) -> None:
        """tohum/28:62-71: ``out`` is the line of a ``yaz`` whose merge landed on ``base`` and whose ``brain/state``
        commit failed. The head is that merge (first parent ``base``, second ``merged``), ``brain/state`` is where
        it was and its ledger names ``base``, so ``loop.integration``'s reading, the one ``cek`` makes, is
        ``head_not_named``; and ``yaz`` run again with ``env`` once the outage is over refuses the moved head
        with nothing sent that is no ``GET``."""
        self.assertEqual((out["ok"], out["reason"]), (False, "write_failed"), out)
        state, head = self.gh.refs[B.STATE], self.gh.refs[B.INTEGRATION]
        self.assertEqual(self.gh.commits[head]["parents"], [base, merged])
        ledger = self.state_file(B.STATE_LEDGER)
        self.assertEqual(ledger, self.state[B.STATE_LEDGER])
        tip = IG.named(ledger)
        self.assertEqual((tip["sha"], IG.reasons(tip, base), IG.reasons(tip, head)), (base, [], ["head_not_named"]))
        sent = self.writes()
        again = self.run_yaz(**env)
        self.assertEqual((again["ok"], again["reason"], again["reasons"]),
                         (False, "write_refused", ["head_moved:" + B.INTEGRATION]), again)
        self.assertEqual((self.writes(), self.gh.refs[B.STATE], self.gh.refs[B.INTEGRATION]), (sent, state, head))

    def state_file(self, path: str) -> bytes:
        return self.gh.read_file(B.STATE, path)

    def two_targets(self, cands: dict) -> dict[str, "Router"]:
        """``in/pulled`` serving t1 then t2 (``served.json``), each a toy on its own repository at ``HEADS`` with
        ``cands``; ``kos`` run on both and its ``out/results/<id>`` handed over; ``control.json``. Returns each target's
        fake GitHub by id (``acme/t1``, ``acme/t2``), the cycle's responses not written yet."""
        served = os.path.dirname(self.pulled)
        os.makedirs(served)
        P.write_served(served, ["t1", "t2"])
        for tid in ("t1", "t2"):
            self.pulled = os.path.join(served, tid)
            self.write_pulled(cands, target=dict(TARGET, id=tid, repo="acme/" + tid))
        kos = J.run("kos", {"RUNNER_TEMP": self.temp}, runner=RedAs())
        self.assertEqual((kos["ok"], [t["target"] for t in kos["targets"]]), (True, ["t1", "t2"]), kos)
        shutil.move(os.path.join(self.temp, "out", "results"), os.path.join(self.temp, "in", "results"))
        self.control(OPEN)
        YW.write_summary(self.workspace, [YW.entry("t1"), YW.entry("t2")])
        return {tid: YW.github_at(HEADS, YW.files_of(self.src), self.state, repo="acme/" + tid) for tid in ("t1", "t2")}

    def check_calls(self, ghs: dict) -> list[tuple[str, str]]:
        """``Router.calls`` of ``drift.check`` for each of ``two_targets``' targets in order: what the job's first
        step (stage 1 MF6) sends before it serves t1. The fakes' own request lists are left as they were."""
        probe, before = Router(ghs), {tid: gh.requests[:] for tid, gh in ghs.items()}
        with open(os.path.join(self.workspace, *J.SUMMARY.split("/")), "rb") as fh:
            summary = fh.read()
        for tid in ghs:
            self.assertEqual(DC.check(probe, summary, AW.checkout_hashes(), tid, YW.TS, None, "acme/" + tid)["reasons"], [])
            ghs[tid].requests[:] = before[tid]
        return probe.calls


class Through:
    """A fake GitHub behind ``act(n, method, path)``, asked before each request that is no ``GET`` (``n`` counts them
    from 0): an answer it returns is the request's and the fake does not receive it, but one that begins with
    ``LANDED`` is given after the fake received the request (it took effect, its answer was lost); ``None`` sends
    the request on."""

    def __init__(self, gh, act):
        self.gh, self.act, self.asked = gh, act, 0

    def __call__(self, method: str, path: str, body):
        if method != "GET":
            answer = self.act(self.asked, method, path)
            self.asked += 1
            if answer is not None:
                if answer[0] is LANDED:
                    self.gh(method, path, body)
                    return answer[1:]
                return answer
        return self.gh(method, path, body)


LANDED = object()  # first in an ``act``'s answer: the fake receives the request, and the rest is the answer given
DOWN = (503, {"message": "Service Unavailable"})


def outage(at: int):
    """``Through``'s ``act``: every request that is no ``GET`` from the ``at``-th on is answered 503."""
    return lambda n, method, path: DOWN if n >= at else None


def outage_after_merge(lost: bool = False):
    """``Through``'s ``act``: the first ``PUT pulls/<n>/merge`` reaches the fake, and every request that is no
    ``GET`` after it is answered 503; with ``lost`` the merge's own answer is a 503 too (it landed all the same)."""
    merged = []

    def act(n, method, path):
        if merged:
            return DOWN
        if method == "PUT" and path.endswith("/merge"):
            merged.append(n)
            return (LANDED,) + DOWN if lost else None
        return None
    return act


class D6(StateBase):
    listed = True

    def test_a_cycle_merges_and_writes_one_state_commit(self):
        write_tree(self.src, {"pkg/b.js": "var b = 1;\n"})  # the next cycle's candidate's finding
        out = self.cycle({"good": candidate(GOOD), "breaks": candidate(BREAKS_TEST)})
        self.assertEqual((out["ok"], "reason" in out, out["done"], out["merge"], out["drill"]),
                         (True, False, ["D5", "D6"], "good", {"action": "off"}))  # no DRILL_SEED: D8 is off
        written = out["written"]
        merge = written["merge"]
        self.assertEqual({k: merge[k] for k in ("candidate", "path", "pull")}, {"candidate": "good", "path": "pkg/a.js",
                                                                              "pull": 1})
        self.assertEqual(out["merge_sends"], [{"pull": 1, "sends": 1}])  # the line: the merge was sent once
        # the merge: on brain/integration, the candidate's file changed as its diff says, the gate's check on its head
        self.assertEqual(self.gh.refs[B.INTEGRATION], merge["merge_sha"])
        self.assertEqual(self.gh.commits[merge["merge_sha"]]["parents"], [HEADS[B.INTEGRATION], merge["head_sha"]])
        self.assertEqual(self.gh.read_file(B.INTEGRATION, "pkg/a.js"), A_JS.replace("var a = 1;", "let a = 1;").encode())
        self.assertEqual([(c["name"], c["head_sha"], c["conclusion"]) for c in self.gh.checks],
                         [(B.CHECK, merge["head_sha"], "success")])
        # one brain/state commit, on the head D1 read
        head = self.gh.refs[B.STATE]
        self.assertEqual((written["state_sha"], self.gh.commits[head]["parents"]), (head, [HEADS[B.STATE]]))
        self.assertEqual([p for m, p in self.writes() if p.endswith("git/refs/heads/brain/state")],
                         ["/repos/acme/t1/git/refs/heads/brain/state"])
        old, new = self.state[B.STATE_LEDGER], self.state_file(B.STATE_LEDGER)
        self.assertTrue(CH.verify_bytes(new, old)["valid"])
        self.assertEqual(SC.ledger_reasons(new), [])
        added = rows_of(new)[len(rows_of(old)):]
        self.assertEqual([(r["row_id"], r["kind"]) for r in added],
                         [("9-1:start", "cycle_start"), ("9-1:ratchet", "ratchet_base"),
                          ("9-1:observation", "observation"), ("9-1:c:breaks", "decision"),
                          ("9-1:c:good", "decision"), ("9-1:m:good", "merge"), ("cagir-9-1", "cost"),
                          ("9-1:status", "status")])
        # the merge's lint before: the base kos ran, its sha256 and its first record's violations per tool
        with open(self.results("base.jsonl"), "rb") as fh:
            base_run = fh.read()
        first = json.loads(base_run.splitlines()[0])
        counts = {first["tool"]: len(first["violations"])}
        self.assertEqual(added[1]["payload"], {"base_run_sha256": hashlib.sha256(base_run).hexdigest(), "counts": counts})
        self.assertEqual(counts, {first["tool"]: 2})  # pkg/a.js's var and pkg/b.js's
        self.assertEqual(SE.lint_before(new, merge["merge_sha"]), counts)
        # the base's published tool output: the first record's findings with their fix ranges (gate.check.fixable)
        self.assertEqual(added[2]["payload"], {"base_run_sha256": hashlib.sha256(base_run).hexdigest(), "fixable": [
            {"rule_id": v["rule_id"], "path": v["path"], "line": v["line"], "fix_range": v["fix"]}
            for v in first["violations"] if v["fix"] is not None]})
        self.assertEqual([v["path"] for v in added[2]["payload"]["fixable"]], ["pkg/a.js", "pkg/b.js"])
        self.assertEqual(SE.observed(new), added[2]["payload"]["base_run_sha256"])
        del added[2]  # the decisions and the merge follow it
        self.assertEqual(added[2]["payload"], {"decision": "reject", "candidate": "breaks", "reasons": ["tests_red"]})
        self.assertEqual(added[2]["cause"], "test_regression")
        # the merge: its decision row, then tohum/26d's merge row carrying target.land's answer (ledger.events.decided)
        self.assertEqual(added[3]["payload"], {"decision": "merge", "candidate": "good"})
        # and asama-0/08's coverage record of GOOD's one hunk, @@ -1,1 +1,1 @@ (ledger.events.hunk_covered)
        self.assertEqual((added[4]["part"], added[4]["payload"]), ("events", dict(merge, hunk_covered=[
            {"path": "pkg/a.js", "old_start": 1, "old_count": 1, "new_start": 1, "new_count": 1,
             "covered": "unmeasured", "reason": "no_coverage_tool"}])))
        self.assertNotIn("cause", added[3])
        self.assertNotIn("cause", added[4])
        self.assertEqual({(r["ts"], r["snapshot_id"]) for r in added if r["part"] == "events"},
                         {(YW.TS, HEADS[B.INTEGRATION])})
        self.assertEqual((written["rows"], written["revert"]), (8, None))
        # the root of the new ledger, signed once, its row appended; status.md's block is the last status row's
        root = AN.root_of(AN.tips(new))
        self.assertEqual([hashlib.sha256(p).hexdigest() for p in self.signer.payloads], [root])
        # its bundle as the signer gave it, beside the root row (tohum/26d "Yer")
        self.assertEqual(json.loads(self.state_file(".brain/chain/%s.sigstore.json" % root)),
                         dict(self.signer.answer(), fake_signed_sha256=root))
        roots = rows_of(self.state_file(B.STATE_ROOTS))
        self.assertEqual((roots[-1]["row_id"], roots[-1]["root"], roots[-1]["rekor_uuid"]), ("9-1:root", root, "rekor-yaz"))
        self.assertTrue(CH.verify_bytes(self.state_file(B.STATE_ROOTS), self.state[B.STATE_ROOTS])["valid"])
        self.assertEqual((written["root"], written["rekor_uuid"], written["edited"]), (root, "rekor-yaz", False))
        self.assertEqual(SC.status_reasons(self.state_file(B.STATE_STATUS), new), [])
        # every ref written is under brain/: created (POST git/refs) or moved (PATCH git/refs/heads/...)
        refs = [b["ref"] for m, p, b in self.gh.requests if m == "POST" and p.endswith("/git/refs")]
        refs += [p.split("/git/", 1)[1] for m, p, _ in self.gh.requests if m == "PATCH"]
        self.assertEqual(sorted(refs), ["refs/heads/brain/c/good", "refs/heads/brain/c/good", "refs/heads/brain/state"])
        self.assertEqual(sorted(self.gh.refs), ["brain/c/good", B.INTEGRATION, B.STATE])
        # the next cycle: the merge is unfinished (its sentinel is D7's), so nothing merges; its own commit is written
        self.assertEqual(SE.unfinished(new), [merge["merge_sha"]])
        heads = dict(self.gh.refs)
        # GOOD is on the head now; the next candidate is another file's, under its own id (tohum/26p:76-80)
        other = dict(candidate(diff("pkg/b.js", ["var b = 1;"], ["let b = 1;"])),
                     **{"finding.json": json.dumps(dict(FINDING, path="pkg/b.js")).encode()})
        self.next_cycle({"next": other}, "10")
        out = self.run_yaz(GITHUB_RUN_ID="10")  # D7 ends the merge's green sentinel; D5 merges nothing beside it
        self.assertEqual((out["done"], out["written"]["merge"], out["sentinel"]["verdict"]),
                         (["D5", "D6", "D7"], None, "green"))
        added = rows_of(self.state_file(B.STATE_LEDGER))[len(rows_of(self.state[B.STATE_LEDGER])):]
        self.assertEqual([(r["row_id"], r["payload"].get("reasons")) for r in added if r["kind"] == "decision"],
                         [("10-1:c:next", ["sentinel_pending"])])
        self.assertEqual(self.gh.commits[self.gh.refs[B.STATE]]["parents"], [heads[B.STATE]])

    def test_without_a_merge_only_brain_state_is_written(self):
        out = self.cycle({"good": candidate(GOOD)}, control={"merge_paused": True})
        self.assertEqual((out["done"], out["written"]["merge"], out["merge_sends"]), (["D5", "D6"], None, []))
        self.assertEqual([p for m, p in self.writes() if "/git/refs" in p], ["/repos/acme/t1/git/refs/heads/brain/state"])
        self.assertEqual(self.gh.refs[B.INTEGRATION], HEADS[B.INTEGRATION])
        [decision] = [r for r in rows_of(self.state_file(B.STATE_LEDGER)) if r["kind"] == "decision"]
        # a closed gate's reject carries no cause (tohum/26j "Kapalı kapının reddi")
        self.assertEqual((decision["payload"]["reasons"], "cause" in decision), (["merge_paused"], False))

    def test_a_moved_head_writes_nothing(self):
        self.kos({"good": candidate(GOOD)})
        self.control(OPEN)
        for branch in P.HEAD_BRANCHES:
            with self.subTest(branch=branch):
                self.github()
                self.gh.commits["c" * 40] = {"tree": self.gh.commits[HEADS[branch]]["tree"], "parents": [HEADS[branch]],
                                             "message": "pushed by someone else"}
                self.gh.refs[branch] = "c" * 40
                out = self.run_yaz()
                self.assertEqual((out["reason"], out["reasons"], out["done"]),
                                 ("write_refused", ["head_moved:%s" % branch], ["D5"]))
                self.assertEqual(self.writes(), [])

    def test_a_rerun_of_the_same_cycle_writes_nothing(self):
        self.cycle({"good": candidate(GOOD)})
        before = len(self.writes())
        out = self.run_yaz(GITHUB_RUN_ATTEMPT="2")
        self.assertEqual((out["reason"], out["reasons"]),
                         ("write_refused", ["head_moved:brain/state", "head_moved:brain/integration"]))
        self.assertEqual(len(self.writes()), before)

    def test_a_response_that_is_not_this_cycles_writes_nothing(self):
        self.kos({"good": candidate(GOOD)})
        self.control(OPEN)
        self.github()
        art = P.read(self.pulled)
        response = os.path.join(self.temp, "in", "response", "t1")
        other = dict(art.heads, **{B.STATE: "d" * 40})
        cases = (
            (lambda: None, ["response_missing"]),
            (lambda: YW.write_response(self.temp, "t1", other, []), ["heads_mismatch"]),
            (lambda: YW.write_response(self.temp, "t2", art.heads, []), ["target_mismatch"]),
            (lambda: YW.write_response(self.temp, "t1", art.heads, {}), ["rows_invalid"]),
            (lambda: YW.write_response(self.temp, "t1", art.heads, [], schema="snowball-response/2"), ["schema_unknown"]),
            (lambda: YW.write_response(self.temp, "t1", art.heads, [], extra=1), ["response_unreadable"]),
            (lambda: write_tree(response, {"response.json": "{"}), ["response_unreadable"]),
            (lambda: write_tree(response, {"response.json": {"schema": 1}, "other.json": "x"}),
             ["unlisted:other.json", "response_unreadable"]),
        )
        # the job's first step has read the setup facts (stage 1 MF6); the refused target adds no request to them
        with open(os.path.join(self.workspace, *J.SUMMARY.split("/")), "rb") as fh:
            DC.check(self.gh, fh.read(), AW.checkout_hashes(), "t1", YW.TS, None, YW.REPO)
        reads = self.gh.requests[:]
        for make, want in cases:
            with self.subTest(want=want):
                shutil.rmtree(response, ignore_errors=True)
                make()
                del self.gh.requests[:]
                out = self.run_yaz()
                self.assertEqual((out["reason"], out["reasons"]), ("response_invalid", want))
                self.assertEqual(self.gh.requests, reads)

    def test_a_secret_in_a_row_is_refused_before_any_write(self):
        self.kos({"good": candidate(GOOD)})
        self.control(OPEN)
        self.github()
        art = P.read(self.pulled)
        token = "ghp_" + "Q7x" * 12  # a GitHub token shape, not a real token
        YW.write_response(self.temp, "t1", art.heads, [YW.cost_row(reason="leak " + token)])
        out = self.run_yaz()
        self.assertEqual(out["reason"], "write_refused")
        [reason] = out["reasons"]
        self.assertTrue(reason.startswith("state_unwritable: "), reason)
        self.assertEqual(self.writes(), [])

    def test_a_row_id_already_in_the_ledger_is_refused_before_any_write(self):
        self.kos({"good": candidate(GOOD)})
        self.control(OPEN)
        self.github()
        art = P.read(self.pulled)
        YW.write_response(self.temp, "t1", art.heads, [YW.cost_row("g:start")])  # the genesis cycle's start row
        out = self.run_yaz()
        self.assertEqual(out["reason"], "write_refused")
        self.assertIn("repeats row_id", out["reasons"][0])
        self.assertEqual(self.writes(), [])

    def test_a_roots_file_that_is_no_chain_is_a_hard_stop_before_any_write(self):
        self.state = dict(self.state, **{B.STATE_ROOTS: self.state[B.STATE_ROOTS].replace(b'"g:root"', b'"g:r00t"')})
        out = self.cycle({"good": candidate(GOOD)})
        self.assertEqual((out["reason"], out["written"]), ("hard_stop", []))
        self.assertEqual(self.writes(), [])

    def test_a_root_that_cannot_be_signed_after_the_merge_is_a_hard_stop_naming_the_writes(self):
        self.signer = YW.signer(available=False)
        out = self.cycle({"good": candidate(GOOD)})
        self.assertEqual((out["reason"], out["done"]), ("hard_stop", ["D5"]))
        self.assertEqual(out["written"], ["refs/heads/brain/c/good", "refs/heads/brain/integration"])  # the merge
        self.assertEqual(out["merge_sends"], [{"pull": 1, "sends": 1}])
        self.assertIn("Unsignable", out["reasons"][0])
        self.assertEqual(self.gh.refs[B.STATE], HEADS[B.STATE])  # brain/state untouched

    def test_the_line_names_every_run_of_the_signing_program(self):
        # tohum/13 "Rekor'a yazılamama": a failed run, then the run that signs; both are in the written cycle's line
        self.signer = Rooted(REAL["published"], sign_exit=[PG.Exit(1, ("network",)), 0]).signer(pin=YW.IDENTITY)
        out = self.cycle({"good": candidate(GOOD)})
        self.assertEqual((out["ok"], out["done"]), (True, ["D5", "D6"]), out)
        self.assertEqual(out["sign_calls"], [{"exit": 1, "signs": ["network"], "result": "exit"},
                                             {"exit": 0, "signs": [], "result": "signed"}])
        self.assertEqual(out["sign_calls"], self.signer.calls)
        self.assertEqual(rows_of(self.state_file(B.STATE_ROOTS))[-1]["rekor_uuid"], out["written"]["rekor_uuid"])

    def test_a_hard_stop_s_line_names_the_three_runs_that_failed(self):
        self.signer = Rooted(None, sign_exit=[1, PG.Exit(1, ("tuf_refresh",)), 1, 0]).signer(pin=YW.IDENTITY)
        out = self.cycle({"good": candidate(GOOD)})
        self.assertEqual((out["ok"], out["reason"], out["done"]), (False, "hard_stop", ["D5"]))
        self.assertEqual(out["written"], ["refs/heads/brain/c/good", "refs/heads/brain/integration"])
        [reason] = out["reasons"]
        self.assertTrue(reason.startswith("Unsignable: sigstore sign failed (runs 3; exit 1; no sign)"), reason)
        self.assertEqual(out["sign_calls"], [{"exit": 1, "signs": [], "result": "exit"},
                                             {"exit": 1, "signs": ["tuf_refresh"], "result": "exit"},
                                             {"exit": 1, "signs": [], "result": "exit"}])
        self.assertEqual(self.gh.refs[B.STATE], HEADS[B.STATE])

    def test_a_signer_that_keeps_no_calls_and_a_refusal_before_signing(self):
        out = self.cycle({"good": candidate(GOOD)})  # the stand-in signer: it runs no program
        self.assertEqual((out["ok"], out["sign_calls"]), (True, []))
        self.signer = Rooted(REAL["published"]).signer(pin=YW.IDENTITY)
        out = self.run_yaz()  # the same cycle again: the heads moved, nothing is signed
        self.assertEqual((out["reason"], "sign_calls" in out, "merge_sends" in out, self.signer.calls),
                         ("write_refused", False, False, []))

    def test_one_signer_serving_two_targets_names_each_target_s_runs_in_its_line(self):
        ghs = self.two_targets({"good": candidate(GOOD)})
        for tid in ("t1", "t2"):
            YW.write_response(self.temp, tid, HEADS, [YW.cost_row(snapshot=HEADS[B.INTEGRATION])], at=tid)
        signer = Rooted(REAL["published"], sign_exit=[1, 0, 0]).signer(pin=YW.IDENTITY)
        out = J.run("yaz", YW.env(self.temp, self.workspace), transport=Router(ghs), signer=signer,
                    now=lambda: YW.NOW)
        self.assertTrue(out["ok"], out)
        self.assertEqual([[c["result"] for c in t["sign_calls"]] for t in out["targets"]],
                         [["exit", "signed"], ["signed"]])
        self.assertEqual(len(signer.calls), 3)

    def signed_job(self, exits: list, own: bool = False) -> tuple[dict, dict, int, list]:
        """A ``yaz`` job of two targets whose signing program's n-th ``sign`` exits ``exits[n]``: with ``own`` the
        job's own signers (``_signer``, one per target) over that program on disk, else one signer passed in.
        Returns the job's line, the targets' GitHubs, the ``sign`` runs made and the pauses of the job's own."""
        ghs = self.two_targets({"good": candidate(GOOD)})
        for tid in ("t1", "t2"):
            YW.write_response(self.temp, tid, HEADS, [YW.cost_row(snapshot=HEADS[B.INTEGRATION])], at=tid)
        environ, pauses = YW.env(self.temp, self.workspace), []
        if own:
            count = rooted_program(os.path.join(self.temp, "sig", "bin", "python"), exits)
            made = J._signer

            def unpaused(*args):  # the job's own signer, as the job makes it, told not to wait
                signer = made(*args)
                signer.sleep = pauses.append
                return signer
            with mock.patch.object(J, "_signer", unpaused):
                out = J.run("yaz", environ, transport=Router(ghs), now=lambda: YW.NOW)
            return out, ghs, os.path.getsize(count), pauses
        program = Rooted(REAL["published"], sign_exit=list(exits))
        out = J.run("yaz", environ, transport=Router(ghs), signer=program.signer(pin=YW.IDENTITY), now=lambda: YW.NOW)
        return out, ghs, sum(1 for argv in program.argvs if "sign" in argv), pauses

    def second_stopped(self, got: tuple, second: list, message: str) -> None:
        out, ghs, runs, _ = got
        t1, t2 = out["targets"]
        self.assertEqual((out["ok"], out["target"], out["reason"], t1["ok"]), (False, "t2", "hard_stop", True), out)
        self.assertEqual([c["result"] for c in t2["sign_calls"]], second)
        self.assertTrue(t2["reasons"][0].startswith("Unsignable: " + message), t2["reasons"])
        self.assertEqual((len(t1["sign_calls"]) + len(t2["sign_calls"]), runs), (3, 3))
        self.assertEqual(ghs["t2"].refs[B.STATE], HEADS[B.STATE])  # no state commit for the unsigned root
        self.assertNotEqual(ghs["t1"].refs[B.STATE], HEADS[B.STATE])

    # tohum/13:60-61: at most 3 calls of the signing program in one yaz job, whatever the number of targets
    def test_a_job_s_second_target_is_not_signed_after_three_runs_for_the_first(self):
        self.second_stopped(self.signed_job([1, 1, 0, 0]), [], "sigstore sign not run (the job's 3 runs are made)")

    def test_a_job_s_second_target_has_the_one_run_its_first_left(self):
        self.second_stopped(self.signed_job([1, 0, 1, 0]), ["exit"], "sigstore sign failed (runs 1; exit 1; no sign)")

    # no signer passed: loop.job makes one per target (_signer) with the sigstore step's program, a real process
    def test_the_job_s_own_signers_sign_two_targets_in_three_runs(self):
        out, _, runs, pauses = self.signed_job([1, 0, 0], own=True)
        self.assertTrue(out["ok"], out)
        self.assertEqual([[c["result"] for c in t["sign_calls"]] for t in out["targets"]],
                         [["exit", "signed"], ["signed"]])
        self.assertEqual((runs, pauses), (3, [2]))

    def test_the_job_s_own_signers_count_in_one_list(self):
        got = self.signed_job([1, 1, 0, 0], own=True)
        self.second_stopped(got, [], "sigstore sign not run (the job's 3 runs are made)")
        self.assertEqual(got[3], [2, 4])

    def test_the_job_s_own_second_signer_has_the_runs_the_first_left(self):
        got = self.signed_job([0, 1, 1, 0], own=True)
        self.second_stopped(got, ["exit", "exit"], "sigstore sign failed (runs 2; exit 1; no sign)")
        self.assertEqual(got[3], [2])

    def test_a_block_edited_by_hand_is_regenerated_and_recorded(self):
        status = self.state[B.STATE_STATUS]
        start = status.index(SB.OPEN) + len(SB.OPEN)
        self.state = dict(self.state, **{B.STATE_STATUS: status[:start] + b"\nEDITED-BY-HAND\n" + status[start:]})
        out = self.cycle({"good": candidate(GOOD)}, control={"merge_paused": True})
        self.assertTrue(out["written"]["edited"])
        new = self.state_file(B.STATE_LEDGER)
        self.assertEqual([r["kind"] for r in rows_of(new)][-2:], ["status_edited", "status"])
        self.assertEqual(SC.status_reasons(self.state_file(B.STATE_STATUS), new), [])
        self.assertNotIn(b"EDITED-BY-HAND", self.state_file(B.STATE_STATUS))

    def test_two_served_targets_are_written_in_order_with_one_cycle_id(self):
        ghs = self.two_targets({"good": candidate(GOOD)})
        for tid in ("t1", "t2"):
            YW.write_response(self.temp, tid, HEADS, [YW.cost_row(snapshot=HEADS[B.INTEGRATION])], at=tid)
        router, checks = Router(ghs), self.check_calls(ghs)
        out = J.run("yaz", YW.env(self.temp, self.workspace), transport=router, signer=self.signer,
                    now=lambda: YW.NOW)
        self.assertEqual((out["ok"], "reason" in out, "target" in out), (True, False, False), out)
        self.assertEqual([t["target"] for t in out["targets"]], ["t1", "t2"])
        roots = []
        for line, (tid, gh) in zip(out["targets"], ghs.items()):
            with self.subTest(target=tid):
                self.assertEqual((line["ok"], line["done"], line["merge"]), (True, ["D5", "D6"], "good"))
                self.assertEqual(line["written"]["state_sha"], gh.refs[B.STATE])
                self.assertEqual(gh.refs[B.INTEGRATION], line["written"]["merge"]["merge_sha"])
                # the rows of one cycle: the run's id on each target, each its own ledger's extension
                old, new = self.state[B.STATE_LEDGER], gh.read_file(B.STATE, B.STATE_LEDGER)
                self.assertTrue(CH.verify_bytes(new, old)["valid"])
                added = rows_of(new)[len(rows_of(old)):]
                self.assertEqual([r["row_id"] for r in added if r["part"] == "events"][0], "9-1:start")
                self.assertEqual(added[0]["payload"]["cycle_id"], CYCLE)
                self.assertEqual(rows_of(gh.read_file(B.STATE, B.STATE_ROOTS))[-1]["row_id"], "9-1:root")
                roots.append(AN.root_of(AN.tips(new)))
        # the setup facts of both first, then served.json's order: every request to t1 before the first to t2,
        # each root signed in that order
        self.assertEqual(router.calls[:len(checks)], checks)
        repos = [repo for repo, _ in router.calls[len(checks):]]
        self.assertEqual(repos, sorted(repos))
        self.assertEqual(set(repos), {"acme/t1", "acme/t2"})
        self.assertEqual([hashlib.sha256(p).hexdigest() for p in self.signer.payloads], roots)

    def test_a_refused_first_target_stops_the_job_before_the_second(self):
        ghs = self.two_targets({"good": candidate(GOOD)})
        # t1's response is missing (cagir's artifact without its directory), t2's is right
        YW.write_response(self.temp, "t2", HEADS, [YW.cost_row(snapshot=HEADS[B.INTEGRATION])], at="t2")
        router, checks = Router(ghs), self.check_calls(ghs)
        out = J.run("yaz", YW.env(self.temp, self.workspace), transport=router, signer=self.signer,
                    now=lambda: YW.NOW)
        [line] = out["targets"]  # t2 is not served
        self.assertEqual((line["target"], line["ok"], line["reason"], line["reasons"], line["done"]),
                         ("t1", False, "response_invalid", ["response_missing"], ["D5"]))
        self.assertEqual((out["ok"], out["target"], out["reason"], out["reasons"]),
                         (False, "t1", "response_invalid", ["response_missing"]))
        # the setup facts of both were read (the job's first step) and nothing else is sent to either
        self.assertEqual((router.calls, self.signer.payloads), (checks, []))
        self.assertEqual([r for gh in ghs.values() for r in gh.requests if r[0] != "GET"], [])

    def test_the_environment_and_the_target_repository(self):
        self.kos({"good": candidate(GOOD)})
        self.control(OPEN)
        self.github()
        for name in J.YAZ_ENV:
            with self.subTest(unset=name):
                with self.assertRaisesRegex(J.Unusable, name):
                    self.run_yaz(**{name: ""})
        shutil.rmtree(self.pulled)
        self.write_pulled({"good": candidate(GOOD)}, target={"id": "t1", "kind": "toy", "excluded_paths": [],
                                                             "unit_candidates": [], "repo": "../x"})
        self.github()
        self.assertEqual(self.run_yaz()["reason"], "target_repo_unsafe")
        self.assertEqual(self.gh.requests, [])


# D7: the affected tests at the head; "SENTINEL_RED" in pkg/a.js fails one, which the candidate's own test command
# (pkg/run_tests.py) does not read, so a candidate carrying it merges and its sentinel is red in the next cycle.
SENTINEL_PY = r'''import sys
red = "SENTINEL_RED" in open("pkg/a.js").read()
print("ok 1 - a loads")
print(("not ok" if red else "ok") + " 2 - a holds at the head")
sys.exit(1 if red else 0)
'''
SENTINEL_UNITS = {"units": [recipe(affected_test_cmd=["python", "pkg/sentinel.py"])]}
RED_AT_HEAD = diff("pkg/a.js", ["var a = 1;"], ["let a = 1; // SENTINEL_RED"])


def marked_sentinel(mark: str) -> str:
    """``SENTINEL_PY`` whose red a file outside the tree can take back, as a flaky test's cause is outside it:
    without the file ``mark`` it is ``SENTINEL_PY``; with it, a run fails on ``SENTINEL_RED`` only while the file
    holds a number that is not 0 (``D7.failing`` lowers it after each run: the fake sandbox writes nothing there)."""
    return r'''import os, sys
mark = %r
left = int(open(mark).read()) if os.path.exists(mark) else None
red = "SENTINEL_RED" in open("pkg/a.js").read() and left != 0
print("ok 1 - a loads")
print(("not ok" if red else "ok") + " 2 - a holds at the head")
sys.exit(1 if red else 0)
''' % mark


class D6Standing(StateBase):
    listed = True

    def test_a_merge_that_ended_before_its_merge_is_finished_by_the_next_cycle(self):
        """The class of loop runs 45268983995 and 45280652647 (a revert's) at a candidate's merge, as the fake
        models it: cycle 9-1's merge is answered 405 to every send (a failed write, tohum/28:51-60, that leaves
        ``brain/c/good``, its commit, pull request and check standing and no ``brain/state`` commit); cycle 11-1 decides the same merge
        on the same base, takes them up (``target.write``, "Standing branch") and ends as any D6."""
        cands = {"good": candidate(GOOD)}
        self.kos(cands)
        self.control(OPEN)
        self.github()
        self.gh.merge_lag[1] = W.MERGE_SENDS
        with mock.patch.object(W.Writer.__init__, "__defaults__", ([].append,)):
            out = self.run_yaz()
        self.assertEqual((out["ok"], out["reason"], out["written"]),
                         (False, "write_failed", ["refs/heads/brain/c/good"]), out)
        branch = "brain/c/good"
        standing = self.gh.refs[branch]
        self.assertEqual((self.gh.pulls[1]["head"], self.gh.pulls[1]["state"]), (branch, "open"))
        self.assertEqual((self.gh.refs[B.INTEGRATION], self.gh.refs[B.STATE]), (HEADS[B.INTEGRATION], HEADS[B.STATE]))
        self.next_cycle(cands, "11")
        sent = len(self.writes())
        out = self.run_yaz(GITHUB_RUN_ID="11")
        self.assertEqual((out["ok"], "reason" in out, out["done"], out["merge"]), (True, False, ["D5", "D6"], "good"),
                         out)
        merge = out["written"]["merge"]
        self.assertEqual((merge["candidate"], merge["pull"], merge["head_sha"]), ("good", 1, standing))
        self.assertEqual(self.gh.refs[B.INTEGRATION], merge["merge_sha"])
        self.assertEqual(self.gh.commits[merge["merge_sha"]]["parents"], [HEADS[B.INTEGRATION], standing])
        self.assertEqual((self.gh.refs[branch], len(self.gh.pulls)), (standing, 1))
        repo = "/repos/%s/" % YW.REPO
        new = self.writes()[sent:]
        self.assertEqual([w for w in new if w in (("POST", repo + "git/refs"), ("POST", repo + "pulls"),
                                                  ("PATCH", repo + "git/refs/heads/" + branch))], [])
        self.assertEqual(new.count(("PUT", repo + "pulls/1/merge")), 1)
        row = [r for r in rows_of(self.state_file(B.STATE_LEDGER)) if r["row_id"] == "11-1:m:good"]
        self.assertEqual([(r["payload"]["pull"], r["payload"]["head_sha"], r["payload"]["merge_sha"]) for r in row],
                         [(1, standing, merge["merge_sha"])])


class WriteOutage(StateBase):
    """tohum/28:51-60: a GitHub write to the target that fails in ``yaz``, the first or a later one, is no hard stop.
    The line names it ``write_failed``; nothing is held (no ``brain/state`` commit, so no row and no ``status.md``);
    the next cycle decides anew and takes up what stands, when the merge did not land. A failure after the merge
    landed leaves a head no row names, tohum/13:50-52's chain break, which the next ``cek`` refuses and no cycle
    takes up (tohum/28:62-71; ``unnamed_head``): the candidate's merge here, also when its answer was lost, a
    revert's in ``D7`` and a planted merge's in ``D8``."""

    listed = True

    def genesis(self, then: tuple = ()) -> dict[str, bytes]:
        return super().genesis((cut_row(),) + tuple(then))

    def signs_second(self) -> None:
        """A signer whose first run fails and whose second signs (two runs for one root)."""
        self.signer = Rooted(REAL["published"], sign_exit=[PG.Exit(1, ("network",)), 0]).signer(pin=YW.IDENTITY)

    def refs_changed(self, before: dict) -> list[str]:
        return sorted("refs/heads/" + name for name, sha in self.gh.refs.items() if before.get(name) != sha)

    def failed(self, out: dict, before: dict) -> None:
        """``out`` is a failed write's line naming the refs the fake holds changed since ``before``, with every run
        of the signer, and ``brain/state`` is where it was."""
        self.assertEqual((out["ok"], out["reason"], out["done"]), (False, "write_failed", ["D5"]), out)
        self.assertEqual(out["written"], self.refs_changed(before), out)
        self.assertEqual(out["sign_calls"], self.signer.calls, out)
        self.assertEqual(self.gh.refs[B.STATE], HEADS[B.STATE])
        [reason] = out["reasons"]
        self.assertTrue(reason.startswith("ApiError: 503: "), reason)

    def test_a_write_that_fails_at_any_request_of_a_merging_cycle_is_no_hard_stop(self):
        cands = {"good": candidate(GOOD)}
        self.kos(cands)
        self.control(OPEN)
        self.github()
        self.assertEqual(self.run_yaz()["ok"], True)
        sends, merge_at = self.writes(), [p for _, p in self.writes()].index("/repos/%s/pulls/1/merge" % YW.REPO)
        self.assertGreater(len(sends), merge_at + 1)  # the state commit's requests follow the merge
        for at in range(len(sends)):
            with self.subTest(at=at, request=sends[at]):
                self.signs_second()
                self.github()
                before = dict(self.gh.refs)
                out = self.run_yaz(outage(at))
                self.failed(out, before)
                self.assertEqual(self.writes(), sends[:at])
                self.assertEqual(len(out["sign_calls"]), 2 if at > merge_at else 0)
                self.assertEqual(out["written"] == [], "refs/heads/brain/c/good" not in out["written"])
                self.assertFalse(at == 0 and out["written"], out)
                if at > merge_at:  # what is left: the merge stands and no row names it (nothing was held)
                    self.assertEqual(out["written"], ["refs/heads/brain/c/good", "refs/heads/" + B.INTEGRATION])
                    head = self.gh.refs[B.INTEGRATION]
                    self.assertNotEqual(head, before[B.INTEGRATION])
                    self.assertNotIn(head.encode(), self.state_file(B.STATE_LEDGER))
                    self.signs_second()
                    self.unnamed_head(out, HEADS[B.INTEGRATION], self.gh.refs["brain/c/good"])
                else:
                    self.assertEqual(self.gh.refs[B.INTEGRATION], HEADS[B.INTEGRATION])
                    self.signs_second()
                    out = self.run_yaz()  # the outage over: the same decision takes up what stands
                    self.assertEqual((out["ok"], out["done"], out["merge"]), (True, ["D5", "D6"], "good"), out)
                    merge = out["written"]["merge"]
                    self.assertEqual((merge["pull"], len(self.gh.pulls)), (1, 1))
                    self.assertEqual(self.gh.commits[merge["merge_sha"]]["parents"],
                                     [HEADS[B.INTEGRATION], merge["head_sha"]])
                    self.assertEqual(SE.unfinished(self.state_file(B.STATE_LEDGER)), [merge["merge_sha"]])
                    self.assertEqual(self.gh.commits[self.gh.refs[B.STATE]]["parents"], [HEADS[B.STATE]])

    def test_a_merge_that_landed_and_whose_answer_was_lost_leaves_a_head_no_row_names(self):
        """tohum/28:62-71 "GitHub'ın cevabı alınamamış ama inmiş bir merge": the merge reaches GitHub and its answer
        is a 503, so the writer does not know it landed (``written`` names the candidate's branch alone)."""
        self.kos({"good": candidate(GOOD)})
        self.control(OPEN)
        self.github()
        out = self.run_yaz(outage_after_merge(lost=True))
        self.assertEqual((out["done"], out["written"], out["sign_calls"]), (["D5"], ["refs/heads/brain/c/good"], []))
        self.assertEqual([p for m, p in self.writes() if m == "PUT"], ["/repos/%s/pulls/1/merge" % YW.REPO])
        self.unnamed_head(out, HEADS[B.INTEGRATION], self.gh.refs["brain/c/good"])

    def test_the_first_write_of_a_cycle_that_merges_nothing_fails_and_the_next_cycle_writes(self):
        self.kos({"breaks": candidate(BREAKS_TEST)})
        self.control(OPEN)
        self.github()
        self.signs_second()
        before = dict(self.gh.refs)
        out = self.run_yaz(outage(0))
        self.failed(out, before)
        self.assertEqual((out["written"], self.writes()), ([], []))
        self.assertEqual(len(out["sign_calls"]), 2)  # the root was signed before the state commit's first request
        self.signs_second()
        out = self.run_yaz()
        self.assertEqual((out["ok"], out["done"], out["merge"]), (True, ["D5", "D6"], None), out)
        self.assertEqual(self.gh.commits[self.gh.refs[B.STATE]]["parents"], [HEADS[B.STATE]])

    def test_the_writer_s_refusal_after_a_write_is_a_failed_write(self):
        self.kos({"good": candidate(GOOD)})
        self.control(OPEN)
        self.github()
        gh, before = self.gh, dict(self.gh.refs)

        def moved(n, method, path):  # brain/state moves while the merge is sent: the state commit finds another head
            if path.endswith("/pulls/1/merge"):
                gh.refs[B.STATE] = HEADS[B.INTEGRATION]

        out = self.run_yaz(moved)
        self.assertEqual((out["ok"], out["reason"], out["done"]), (False, "write_failed", ["D5"]), out)
        self.assertEqual(out["written"], ["refs/heads/brain/c/good", "refs/heads/" + B.INTEGRATION])
        self.assertEqual(out["reasons"], ["Refused: state_head_moved (written: %s)" % ", ".join(out["written"])])
        self.assertEqual(self.refs_changed(dict(before, **{B.STATE: HEADS[B.INTEGRATION]})), out["written"])

    def test_the_writer_s_refusal_before_the_merge_after_a_ref_is_a_failed_write(self):
        """The candidate's branch is written and moves before its pull is read: the writer refuses the merge. The
        refusal is step 4's, and a ref is written: a failed write naming it, no refusal."""
        self.kos({"good": candidate(GOOD)})
        self.control(OPEN)
        self.github()
        gh, before = self.gh, dict(self.gh.refs)

        def moved(n, method, path):
            if (method, path.rsplit("/", 1)[-1]) == ("POST", "pulls"):
                gh.refs["brain/c/good"] = HEADS[B.INTEGRATION]

        out = self.run_yaz(moved)
        self.assertEqual((out["ok"], out["reason"], out["done"]), (False, "write_failed", ["D5"]), out)
        self.assertEqual(out["written"], ["refs/heads/brain/c/good"])
        self.assertEqual(out["reasons"], ["Refused: merge_head_moved (written: refs/heads/brain/c/good)"])
        self.assertEqual((self.refs_changed(before), out["sign_calls"]), (out["written"], []))

    def test_the_writer_s_refusal_of_the_state_commit_names_the_signing_runs(self):
        """A cycle that merges nothing: ``brain/state`` moves while the root is signed. Nothing is written, and the
        line is a failed write's, which names every run of the signing program (tohum/13:60)."""
        self.kos({"breaks": candidate(BREAKS_TEST)})
        self.control(OPEN)
        self.github()
        self.signs_second()
        gh, sign = self.gh, self.signer.sign

        def moving(payload):
            gh.refs[B.STATE] = HEADS[B.INTEGRATION]
            return sign(payload)

        self.signer.sign = moving
        out = self.run_yaz()
        self.assertEqual((out["ok"], out["reason"], out["written"]), (False, "write_failed", []), out)
        self.assertEqual(out["reasons"], ["Refused: state_head_moved (written: nothing)"])
        self.assertEqual((len(out["sign_calls"]), out["sign_calls"]), (2, self.signer.calls))
        self.assertEqual(self.writes(), [])

    def test_a_write_that_gets_no_answer_is_a_failed_write(self):
        self.kos({"good": candidate(GOOD)})
        self.control(OPEN)
        self.github()
        before = dict(self.gh.refs)

        def silent(n, method, path):  # the merge's request times out; GitHub did not carry it out
            if path.endswith("/pulls/1/merge"):
                raise TimeoutError("timed out")

        out = self.run_yaz(silent)
        self.assertEqual((out["ok"], out["reason"], out["done"]), (False, "write_failed", ["D5"]), out)
        self.assertEqual(out["written"], self.refs_changed(before))
        self.assertEqual(out["reasons"], ["ApiError: None: PUT /repos/%s/pulls/1/merge: TimeoutError (written: "
                                          "refs/heads/brain/c/good)" % YW.REPO])
        out = self.run_yaz()
        self.assertEqual((out["ok"], out["done"], out["merge"]), (True, ["D5", "D6"], "good"), out)


B_JS = "var b = 1;\n"
SECOND = dict(candidate(diff("pkg/b.js", ["var b = 1;"], ["let b = 1;"])),
              **{"finding.json": json.dumps(dict(FINDING, path="pkg/b.js")).encode()})


class StandingDiffers(StateBase):
    listed = True

    """tohum/26p "Yarım kalmış merge": ``brain/c/<id>`` stands and is not the candidate's commit. The candidate is
    rejected ``branch_differs`` with no pull request and no check, and the cycle goes on."""

    def stands(self, branch: str) -> str:
        """``branch`` standing on a commit that is not this cycle's (another change of ``pkg/a.js`` on the head)."""
        other = self.gh.seed_commit("another", parents=[HEADS[B.INTEGRATION]], files={"pkg/a.js": b"let a = 2;\n"})
        self.gh.refs[branch] = other
        return other

    def decisions(self) -> list[dict]:
        new = self.state_file(B.STATE_LEDGER)
        self.assertEqual(SC.ledger_reasons(new), [])
        return [r for r in rows_of(new)[len(rows_of(self.state[B.STATE_LEDGER])):] if r["kind"] in ("decision", "merge")]

    def test_the_candidate_is_rejected_and_the_cycle_is_written(self):
        reads = []
        for differs in (False, True):
            self.setUp()
            self.kos({"good": candidate(GOOD)})
            self.control(OPEN)
            self.github()
            other = self.stands("brain/c/good") if differs else None
            with mock.patch.object(J, "_pulled_unit", wraps=J._pulled_unit) as unit, \
                    mock.patch.object(J, "_pulled_tree", wraps=J._pulled_tree) as extracted:
                out = self.run_yaz()
            reads.append((unit.call_count, extracted.call_count))
        # the second decision is made on the pulled and the tree the first one read: as many reads as a cycle
        # that merges makes
        self.assertEqual((reads[0], reads[0][1]), (reads[1], 1))
        self.assertEqual((out["ok"], "reason" in out, out["done"], out["merge"]), (True, False, ["D5", "D6"], None), out)
        self.assertEqual(out["decisions"], {"good": {"decision": "reject", "reasons": ["branch_differs"]}})
        self.assertEqual((out["written"]["merge"], out["written"]["revert"]), (None, None))
        # the branch as it stood, brain/integration where it was, no pull request, no check: one brain/state commit
        head = self.gh.refs[B.STATE]
        self.assertEqual(self.gh.refs, dict(HEADS, **{"brain/c/good": other, B.STATE: head}))
        self.assertEqual((self.gh.pulls, self.gh.checks), ({}, []))
        self.assertEqual([p for m, p in self.writes() if "/git/refs" in p], ["/repos/acme/t1/git/refs/heads/brain/state"])
        self.assertEqual((out["written"]["state_sha"], self.gh.commits[head]["parents"]), (head, [HEADS[B.STATE]]))
        # the reject is a decision row like any other: its cause from its reasons (tohum/26j), no merge row
        [row] = self.decisions()
        self.assertEqual((row["row_id"], row["payload"], row["cause"]),
                         ("9-1:c:good", {"decision": "reject", "candidate": "good", "reasons": ["branch_differs"]},
                          "unknown"))
        self.assertEqual(SE.unfinished(self.state_file(B.STATE_LEDGER)), [])
        self.assertEqual(len(self.signer.payloads), 1)  # the cycle written is signed once; the refused try signed none

    def test_the_next_candidate_with_no_reason_merges_in_the_same_cycle(self):
        write_tree(self.src, {"pkg/b.js": B_JS})
        cands = {"good": candidate(GOOD), "second": SECOND}
        # without the standing branch: ``good`` merges and ``second`` waits for its sentinel
        out = self.cycle(cands)
        self.assertEqual((out["merge"], out["decisions"]["second"]),
                         ("good", {"decision": "reject", "reasons": ["sentinel_pending"]}), out)
        self.setUp()
        write_tree(self.src, {"pkg/b.js": B_JS})
        self.kos(cands)
        self.control(OPEN)
        self.github()
        other = self.stands("brain/c/good")
        out = self.run_yaz()
        self.assertEqual((out["ok"], out["done"], out["merge"]), (True, ["D5", "D6"], "second"), out)
        self.assertEqual({c: (d["decision"], d["reasons"]) for c, d in out["decisions"].items()},
                         {"good": ("reject", ["branch_differs"]), "second": ("merge", [])})
        merge = out["written"]["merge"]
        self.assertEqual((merge["candidate"], merge["path"], self.gh.refs[B.INTEGRATION]),
                         ("second", "pkg/b.js", merge["merge_sha"]))
        self.assertEqual(self.gh.commits[merge["merge_sha"]]["parents"], [HEADS[B.INTEGRATION], merge["head_sha"]])
        self.assertEqual((self.gh.read_file(B.INTEGRATION, "pkg/a.js"), self.gh.read_file(B.INTEGRATION, "pkg/b.js")),
                         (A_JS.encode(), b"let b = 1;\n"))
        self.assertEqual((self.gh.refs["brain/c/good"], self.gh.refs["brain/c/second"]), (other, merge["head_sha"]))
        self.assertEqual([p["head"] for p in self.gh.pulls.values()], ["brain/c/second"])
        self.assertEqual([c["head_sha"] for c in self.gh.checks], [merge["head_sha"]])
        self.assertEqual([(r["row_id"], r["payload"].get("reasons"), r.get("cause")) for r in self.decisions()],
                         [("9-1:c:good", ["branch_differs"], "unknown"), ("9-1:c:second", None, None),
                          ("9-1:m:second", None, None)])
        self.assertEqual(len(self.signer.payloads), 1)

    def test_every_candidate_s_branch_differing_writes_the_cycle_with_no_merge(self):
        write_tree(self.src, {"pkg/b.js": B_JS})
        self.kos({"good": candidate(GOOD), "second": SECOND})
        self.control(OPEN)
        self.github()
        other = self.stands("brain/c/good")
        self.gh.refs["brain/c/second"] = other
        out = self.run_yaz()
        self.assertEqual((out["ok"], out["done"], out["merge"], out["written"]["merge"]), (True, ["D5", "D6"], None, None))
        self.assertEqual([d["reasons"] for d in out["decisions"].values()], [["branch_differs"], ["branch_differs"]])
        self.assertEqual((self.gh.refs[B.INTEGRATION], self.gh.pulls, self.gh.checks), (HEADS[B.INTEGRATION], {}, []))

    def closed(self, branch: str) -> None:
        """A pull request from ``branch`` into ``brain/integration`` that a person closed; the branch is gone."""
        n = len(self.gh.pulls) + 1
        self.gh.pulls[n] = {"base": B.INTEGRATION, "head": branch, "state": "closed", "merged": False, "sha": "0" * 40}

    def test_a_closed_pull_request_rejects_its_candidate_and_the_cycle_is_written(self):
        """tohum/01b:75-80 on the live path: ``pull_closed`` for that id, nothing of the candidate written (no
        branch, no blob of its file, no pull request, no check), the cycle's one ``brain/state`` commit."""
        self.kos({"good": candidate(GOOD)})
        self.control(OPEN)
        self.github()
        self.closed("brain/c/good")
        pulls = copy.deepcopy(self.gh.pulls)
        out = self.run_yaz()
        self.assertEqual((out["ok"], "reason" in out, out["done"], out["merge"]), (True, False, ["D5", "D6"], None), out)
        self.assertEqual(out["decisions"], {"good": {"decision": "reject", "reasons": ["pull_closed"]}})
        self.assertEqual((out["written"]["merge"], out["written"]["revert"]), (None, None))
        head = self.gh.refs[B.STATE]
        self.assertEqual(self.gh.refs, dict(HEADS, **{B.STATE: head}))
        self.assertEqual((self.gh.pulls, self.gh.checks), (pulls, []))
        self.assertNotIn(LandStanding.NEW, self.gh.blobs.values())
        self.assertEqual([p for m, p in self.writes() if "/git/refs" in p], ["/repos/acme/t1/git/refs/heads/brain/state"])
        self.assertEqual([p for _, p, _ in self.gh.requests if "/pulls?" in p],
                         ["/repos/acme/t1/pulls?state=closed&head=acme:brain/c/good&base=brain/integration&per_page=100"])
        [row] = self.decisions()
        self.assertEqual((row["row_id"], row["payload"], row["cause"]),
                         ("9-1:c:good", {"decision": "reject", "candidate": "good", "reasons": ["pull_closed"]},
                          "unknown"))
        self.assertEqual(len(self.signer.payloads), 1)

    def test_after_a_closed_pull_request_the_next_candidate_merges_in_the_same_cycle(self):
        write_tree(self.src, {"pkg/b.js": B_JS})
        self.kos({"good": candidate(GOOD), "second": SECOND})
        self.control(OPEN)
        self.github()
        self.closed("brain/c/good")
        out = self.run_yaz()
        self.assertEqual((out["ok"], out["done"], out["merge"]), (True, ["D5", "D6"], "second"), out)
        self.assertEqual({c: (d["decision"], d["reasons"]) for c, d in out["decisions"].items()},
                         {"good": ("reject", ["pull_closed"]), "second": ("merge", [])})
        merge = out["written"]["merge"]
        self.assertEqual((merge["candidate"], self.gh.refs[B.INTEGRATION]), ("second", merge["merge_sha"]))
        self.assertNotIn("brain/c/good", self.gh.refs)
        self.assertEqual([(n, p["head"], p["merged"]) for n, p in sorted(self.gh.pulls.items())],
                         [(1, "brain/c/good", False), (2, "brain/c/second", True)])
        self.assertEqual([(r["row_id"], r["payload"].get("reasons"), r.get("cause")) for r in self.decisions()],
                         [("9-1:c:good", ["pull_closed"], "unknown"), ("9-1:c:second", None, None),
                          ("9-1:m:second", None, None)])

    def test_a_closed_pull_request_and_a_standing_branch_each_reject_their_own_candidate(self):
        write_tree(self.src, {"pkg/b.js": B_JS})
        self.kos({"good": candidate(GOOD), "second": SECOND})
        self.control(OPEN)
        self.github()
        self.closed("brain/c/good")
        self.gh.refs["brain/c/second"] = self.stands("brain/c/other")
        out = self.run_yaz()
        self.assertEqual((out["ok"], out["merge"], out["written"]["merge"]), (True, None, None), out)
        self.assertEqual({c: d["reasons"] for c, d in out["decisions"].items()},
                         {"good": ["pull_closed"], "second": ["branch_differs"]})
        self.assertEqual((self.gh.refs[B.INTEGRATION], self.gh.checks), (HEADS[B.INTEGRATION], []))

    def test_a_refusal_the_job_cannot_place_stops_it(self):
        """The loop's two bounds: a candidate D5 rejected for its branch and the writer refuses again, and a plant
        refused in a cycle that makes none. Neither happens with this writer and this D5; each is made here."""
        self.kos({"good": candidate(GOOD)})
        self.control(OPEN)
        self.github()
        self.stands("brain/c/good")
        decide = E.decide
        with mock.patch.object(E, "decide", lambda *args: decide(*args[:7])):  # a D5 that drops the refusal
            with self.assertRaisesRegex(J.Unusable, "^yaz: the writer refused good, which D5 had rejected$"):
                self.run_yaz()

        calls = []

        def no_plant(*args, **kw):
            calls.append(1)
            raise WC.LandingRefused([W.BRANCH_DIFFERS])

        with mock.patch.object(WC, "write", no_plant):
            with self.assertRaisesRegex(J.Unusable, "^yaz: the writer refused a plant the cycle does not make$"):
                self.run_yaz()
        # the first for ``good``'s branch; the second, with no merge and D8's step no plant, is the one that stops
        self.assertEqual(len(calls), 2)
        self.assertEqual([p for m, p in self.writes() if "/git/refs" in p], [])

    def test_a_branch_that_stands_with_exactly_the_commit_is_no_refusal(self):
        """The other side of the rule: the branch stands with this candidate's commit (an earlier try's), and the
        candidate merges."""
        self.kos({"good": candidate(GOOD)})
        self.control(OPEN)
        self.github()
        gh = self.gh
        self.run_yaz(lambda n, method, path: (503, {}) if path.endswith("/pulls") else None)  # the branch, no pull
        stood = gh.refs["brain/c/good"]
        out = self.run_yaz()
        self.assertEqual((out["ok"], out["merge"], out["decisions"]["good"]["reasons"]), (True, "good", []), out)
        self.assertEqual(out["written"]["merge"]["head_sha"], stood)


class Watching(StateBase):
    listed = True

    """A target with a sentinel command, and the two steps that bring a merge to its watching cycle (no tests here:
    test_gozcu_watch's regression tests share it)."""

    def setUp(self) -> None:
        super().setUp()
        write_tree(self.src, {"pkg/sentinel.py": SENTINEL_PY})

    def merged_then_watched(self, cand: bytes) -> tuple[dict, dict]:
        """Cycle 9-1 merges ``cand``; then cycle 10-1's ``kos`` on the merged tree at the new heads. Returns
        ``(cycle 9-1's written, the new heads)``; ``self.state`` is cycle 9-1's state."""
        self.kos({"c": candidate(cand)}, units=SENTINEL_UNITS)
        self.control(OPEN)
        self.github()
        first = self.run_yaz()
        self.assertEqual((first["merge"], first["sentinel"]), ("c", None), first)
        watched = self.next_cycle({}, "10", units=SENTINEL_UNITS)
        heads = P.read(self.pulled).heads
        self.assertEqual((watched["done"], watched["index"]["sentinel"]["merge_sha"]),
                         (["D3", "D7"], heads[B.INTEGRATION]))  # kos ends ok after D7 whatever the verdict
        return first["written"], heads


class UsedId(Watching):
    """tohum/26p:76-80: the id of a merge the ledger wrote is refused ``candidate_id_used`` on the target's line, in
    the cycle that ends the merge and in the one after it; another id's candidate is judged as if alone."""

    def test_a_merged_id_offered_again_is_named_on_the_line_and_written_nowhere(self):
        write_tree(self.src, {"pkg/b.js": "var b = 1;\n"})  # the later candidates' finding
        nxt = dict(candidate(diff("pkg/b.js", ["var b = 1;"], ["let b = 1;"])),
                   **{"finding.json": json.dumps(dict(FINDING, path="pkg/b.js")).encode()})
        self.kos({"c": candidate(GOOD)}, units=SENTINEL_UNITS)
        self.control(OPEN)
        self.github()
        first = self.run_yaz()
        self.assertEqual((first["merge"], first["candidate_id_used"]), ("c", []), first)
        branch, pulls = self.gh.refs["brain/c/c"], dict(self.gh.pulls)
        for run_id, merge, decisions in (("10", None, {"d": {"decision": "reject", "reasons": ["sentinel_pending"]}}),
                                         ("11", "d", {"d": {"decision": "merge", "reasons": []}})):
            with self.subTest(cycle=run_id):
                self.next_cycle({"c": nxt, "d": nxt}, run_id, units=SENTINEL_UNITS)
                del self.gh.requests[:]
                out = self.run_yaz(GITHUB_RUN_ID=run_id)
                self.assertEqual((out["ok"], "reason" in out, out["merge"], out["decisions"], out["candidate_id_used"]),
                                 (True, False, merge, decisions, ["c"]), out)
                new = self.state_file(B.STATE_LEDGER)
                self.assertEqual(SC.ledger_reasons(new), [])
                added = rows_of(new)[len(rows_of(self.state[B.STATE_LEDGER])):]
                # no row of the cycle names the used id; d's rows are the cycle's decisions
                self.assertEqual([(r["kind"], r["payload"]["candidate"]) for r in added
                                  if "candidate" in r["payload"]],
                                 [("decision", "d")] + [("merge", "d")] * (merge == "d"))
                self.assertNotIn(b'"c"', b"".join(json.dumps(r["payload"]).encode() for r in added))
                # the merged candidate's branch stands where its merge left it; no pull request is opened for c
                self.assertEqual(self.gh.refs["brain/c/c"], branch)
                self.assertEqual([m for m, p in self.writes() if m == "DELETE"], [])
                self.assertEqual({n: p for n, p in self.gh.pulls.items() if n in pulls}, pulls)
                self.assertEqual(len(self.gh.pulls), len(pulls) + (merge == "d"))


class D7(Watching):
    """Cycle 9-1 merges a candidate; cycle 10-1's ``kos`` runs the sentinel at the merge (the head) and ``yaz``
    reads it: red is reverted with its cause in the cycle's one ``brain/state`` commit."""

    def test_a_revert_s_closed_pull_request_does_not_end_the_revert(self):
        """tohum/01b:78-79, tohum/07: a pull request from the revert's branch that was closed unmerged is not read
        and the red merge is reverted by a new one."""
        first, heads = self.merged_then_watched(RED_AT_HEAD)
        merge_sha = first["merge"]["merge_sha"]
        closed = len(self.gh.pulls) + 1
        self.gh.pulls[closed] = {"base": B.INTEGRATION, "head": "brain/revert/" + merge_sha, "state": "closed",
                                 "merged": False, "sha": "0" * 40}
        sent = len(self.gh.requests)
        out = self.run_yaz(GITHUB_RUN_ID="10")
        revert = out["written"]["revert"]
        self.assertEqual((out["ok"], revert["reverted"], revert["pull"]), (True, merge_sha, closed + 1), out)
        self.assertEqual((self.gh.refs[B.INTEGRATION], self.gh.pulls[closed]["merged"]), (revert["merge_sha"], False))
        self.assertEqual([p for _, p, _ in self.gh.requests[sent:] if "/pulls?" in p], [])

    def test_a_failed_write_after_the_revert_s_merge_leaves_a_head_no_row_names(self):
        """tohum/28:62-71: the revert's merge landed and the ``brain/state`` commit failed. The red merge is undone
        on ``brain/integration`` and no revert row says so: the head is the revert's merge, which no row names."""
        first, heads = self.merged_then_watched(RED_AT_HEAD)
        merge_sha = first["merge"]["merge_sha"]
        out = self.run_yaz(outage_after_merge(), GITHUB_RUN_ID="10")
        branch = "brain/revert/" + merge_sha
        self.assertEqual(out["written"], ["refs/heads/" + B.INTEGRATION, "refs/heads/" + branch], out)
        self.assertEqual(self.gh.read_file(B.INTEGRATION, "pkg/a.js"), A_JS.encode())
        self.assertEqual([r["kind"] for r in rows_of(self.state_file(B.STATE_LEDGER)) if r["kind"] == "revert"], [])
        self.unnamed_head(out, merge_sha, self.gh.refs[branch], GITHUB_RUN_ID="10")

    def test_a_red_merge_is_reverted_with_its_cause(self):
        first, heads = self.merged_then_watched(RED_AT_HEAD)
        merge_sha = first["merge"]["merge_sha"]
        self.assertEqual(heads[B.INTEGRATION], merge_sha)
        with open(self.results("sentinel.json")) as fh:
            self.assertEqual(json.load(fh)["verdict"], "red")
        old_ledger = self.state[B.STATE_LEDGER]
        out = self.run_yaz(GITHUB_RUN_ID="10")
        self.assertEqual((out["ok"], "reason" in out, out["done"], out["merge"], out["drill"]),
                         (True, False, ["D5", "D6", "D7"], None, {"action": "off"}))
        [ratchet] = [r for r in rows_of(old_ledger) if r["kind"] == "ratchet_base"]
        (name, before), = ratchet["payload"]["counts"].items()
        self.assertEqual(out["sentinel"], {
            "merge_sha": merge_sha, "verdict": "red", "red": ["a holds at the head"], "flaky": [],
            "sha256": out["sentinel"]["sha256"], "cause": "test_regression",
            "facts": {"impact": ["a holds at the head", "a loads"], "build_ok": True,
                      "lint": {name: {"before": before, "after": 0}}}})
        self.assertEqual(before, 1)  # the base's var; the merged a.js has none
        revert = out["written"]["revert"]
        self.assertEqual((revert["reverted"], revert["cause"]), (merge_sha, "test_regression"))
        # brain/integration: the revert commit (the merge's first parent's tree) merged by pull request after the check
        self.assertEqual(self.gh.refs[B.INTEGRATION], revert["merge_sha"])
        self.assertEqual(self.gh.commits[revert["commit"]]["parents"], [merge_sha])
        self.assertEqual(self.gh.commits[revert["commit"]]["tree"], self.gh.commits[HEADS[B.INTEGRATION]]["tree"])
        self.assertEqual(self.gh.read_file(B.INTEGRATION, "pkg/a.js"), A_JS.encode())
        self.assertEqual(self.gh.refs["brain/revert/" + merge_sha], revert["commit"])
        self.assertEqual(self.gh.pulls[revert["pull"]]["head"], "brain/revert/" + merge_sha)
        self.assertEqual([(c["name"], c["head_sha"], c["conclusion"]) for c in self.gh.checks][-1],
                         (B.CHECK, revert["commit"], "success"))
        # brain/state: one commit; the revert row with its cause finishes the merge, so the next cycle may merge
        new = self.state_file(B.STATE_LEDGER)
        self.assertTrue(CH.verify_bytes(new, old_ledger)["valid"])
        self.assertEqual(SC.ledger_reasons(new), [])
        added = rows_of(new)[len(rows_of(old_ledger)):]
        self.assertEqual([(r["row_id"], r["kind"]) for r in added],
                         [("10-1:start", "cycle_start"), ("10-1:observation", "observation"),
                          ("10-1:revert", "revert"), ("cagir-10-1", "cost"), ("10-1:status", "status")])
        # the merged head is a new base run, published in the cycle that watched it though it merges nothing
        self.assertNotEqual(added[1]["payload"]["base_run_sha256"], SE.observed(old_ledger))
        del added[1]
        # tohum/26f:17-18, 78-80: the merge that was reverted and the head the revert's merge left
        self.assertEqual((added[1]["payload"], added[1]["cause"]),
                         ({"merge_sha": merge_sha, "head_sha": revert["merge_sha"]}, "test_regression"))
        self.assertEqual(SE.integration_tip(new),
                         {"row_id": "10-1:revert", "kind": "revert", "sha": self.gh.refs[B.INTEGRATION]})
        self.assertEqual(SE.unfinished(new), [])
        self.assertEqual(self.gh.commits[self.gh.refs[B.STATE]]["parents"], [heads[B.STATE]])

    def test_a_standing_revert_branch_that_differs_stays_a_refusal_of_the_cycle(self):
        """tohum/26p's rule names the candidate's and the drill's branch; the revert's is not under it: the writer's
        ``revert_branch_differs`` with nothing written ends the cycle ``write_refused``, as before."""
        first, heads = self.merged_then_watched(RED_AT_HEAD)
        merge_sha = first["merge"]["merge_sha"]
        other = self.gh.seed_commit("another", parents=[merge_sha], files={"pkg/a.js": b"let a = 2;\n"})
        self.gh.refs["brain/revert/" + merge_sha] = other
        before = dict(self.gh.refs)
        out = self.run_yaz(GITHUB_RUN_ID="10")
        self.assertEqual((out["ok"], out["reason"], out["reasons"], out["done"]),
                         (False, "write_refused", ["revert_branch_differs"], ["D5"]), out)
        self.assertEqual((self.gh.refs, len(self.gh.pulls)), (before, 1))

    def test_a_revert_whose_merge_is_answered_405_once_is_still_merged(self):
        """Loop run 45268983995 as the fake models it: the revert's merge, sent right after its check, is answered
        405 once (``FakeGitHub.merge_lag``); the job's own writer sends it again and the cycle ends as any D7."""
        first, heads = self.merged_then_watched(RED_AT_HEAD)
        merge_sha = first["merge"]["merge_sha"]
        pull = len(self.gh.pulls) + 1  # the number the revert's pull request gets
        self.gh.merge_lag[pull] = 1
        pauses = []
        with mock.patch.object(W.Writer.__init__, "__defaults__", (pauses.append,)):  # the job's writer, not slept
            out = self.run_yaz(GITHUB_RUN_ID="10")
        self.assertEqual((out["ok"], "reason" in out, out["done"]), (True, False, ["D5", "D6", "D7"]), out)
        revert = out["written"]["revert"]
        self.assertEqual((revert["reverted"], revert["pull"]), (merge_sha, pull))
        self.assertEqual(self.gh.refs[B.INTEGRATION], revert["merge_sha"])
        self.assertEqual(self.gh.read_file(B.INTEGRATION, "pkg/a.js"), A_JS.encode())
        merge = ("PUT", "/repos/%s/pulls/%d/merge" % (YW.REPO, pull))
        self.assertEqual(self.writes().count(merge), 2)
        self.assertEqual(pauses, [W.MERGE_RESEND_PAUSE_S])
        # the line names the two sends (tohum/07:76-77) and that nothing stood
        self.assertEqual((out["merge_sends"], revert["taken_up"]),
                         ([{"pull": pull, "sends": 2}], {"commit": False, "pull": False}))
        self.assertEqual(SE.unfinished(self.state_file(B.STATE_LEDGER)), [])

    def test_a_revert_that_ended_before_its_merge_is_finished_by_the_next_cycle(self):
        """Loop runs 45268983995 and 45280652647 as the fake models them: cycle 10-1's revert ends on its merge
        (405 to every send: a failed write, tohum/28:51-60, that leaves the revert's branch, pull request and check
        standing and no ``brain/state`` commit); cycle 11-1 watches the same merge, takes the standing branch and pull up
        (``target.write``, "Standing revert") and ends as any D7."""
        first, heads = self.merged_then_watched(RED_AT_HEAD)
        merge_sha = first["merge"]["merge_sha"]
        pull = len(self.gh.pulls) + 1
        self.gh.merge_lag[pull] = W.MERGE_SENDS
        with mock.patch.object(W.Writer.__init__, "__defaults__", ([].append,)):
            out = self.run_yaz(GITHUB_RUN_ID="10")
        branch = "brain/revert/" + merge_sha
        self.assertEqual((out["ok"], out["reason"], out["written"]),
                         (False, "write_failed", ["refs/heads/" + branch]), out)
        standing = self.gh.refs[branch]
        self.assertEqual((self.gh.pulls[pull]["head"], self.gh.pulls[pull]["state"]), (branch, "open"))
        self.assertEqual((self.gh.refs[B.INTEGRATION], self.gh.refs[B.STATE]), (merge_sha, heads[B.STATE]))
        watched = self.next_cycle({}, "11", units=SENTINEL_UNITS)
        self.assertEqual(watched["index"]["sentinel"]["merge_sha"], merge_sha)
        sent = len(self.writes())
        out = self.run_yaz(GITHUB_RUN_ID="11")
        self.assertEqual((out["ok"], "reason" in out, out["done"]), (True, False, ["D5", "D6", "D7"]), out)
        revert = out["written"]["revert"]
        self.assertEqual((revert["reverted"], revert["commit"], revert["pull"]), (merge_sha, standing, pull))
        self.assertEqual(self.gh.refs[B.INTEGRATION], revert["merge_sha"])
        self.assertEqual(self.gh.read_file(B.INTEGRATION, "pkg/a.js"), A_JS.encode())
        self.assertEqual((self.gh.refs[branch], len(self.gh.pulls)), (standing, pull))
        repo = "/repos/%s/" % YW.REPO
        new = self.writes()[sent:]
        self.assertEqual([w for w in new if w in (("POST", repo + "git/refs"), ("POST", repo + "pulls"))], [])
        self.assertEqual(new.count(("PUT", repo + "pulls/%d/merge" % pull)), 1)
        added = [(r["row_id"], r["kind"]) for r in rows_of(self.state_file(B.STATE_LEDGER))
                 if r["row_id"].startswith(("10-1:", "11-1:"))]
        self.assertEqual(added, [("11-1:start", "cycle_start"), ("11-1:observation", "observation"),
                                 ("11-1:revert", "revert"), ("11-1:status", "status")])
        # written once, when the merge lands, by the cycle that landed it (tohum/07:66-80)
        [row] = [r for r in rows_of(self.state_file(B.STATE_LEDGER)) if r["kind"] == "revert"]
        self.assertEqual(row["payload"], {"merge_sha": merge_sha, "head_sha": self.gh.refs[B.INTEGRATION]})
        self.assertEqual(SE.unfinished(self.state_file(B.STATE_LEDGER)), [])

    def failing(self, runs: int):
        """A patch of the fake sandbox under which the next ``runs`` runs of ``marked_sentinel`` fail on
        ``SENTINEL_RED`` and the ones after them pass: the mark file holds ``runs`` and is lowered after each run."""
        real = FakeDocker.__call__
        with open(self.mark, "w") as fh:
            fh.write(str(runs))

        def counted(docker, argv, env, timeout):
            got = real(docker, argv, env, timeout)
            if argv[-2:] == ["python", "pkg/sentinel.py"]:
                with open(self.mark) as fh:
                    left = int(fh.read())
                with open(self.mark, "w") as fh:
                    fh.write(str(max(left - 1, 0)))
            return got
        return mock.patch.object(FakeDocker, "__call__", counted)

    def standing_revert(self, cause: str = "test_regression") -> tuple[str, int, dict]:
        """Cycle 10-1's revert of a red merge ends on its merge, 405 to every send (a failed write): its branch,
        commit and open pull request stand and no ``brain/state`` commit is made. The sentinel is
        ``marked_sentinel``; with ``cause`` ``build_break`` cycle 10-1's ``yaz`` reads the head as one that did not
        build (``loop.watch.base_build`` replaced there to answer ``False``). Returns ``(the merge, the standing
        pull's number, cycle 10-1's line)``."""
        self.mark = os.path.join(self.base, "sentinel-fails")
        write_tree(self.src, {"pkg/sentinel.py": marked_sentinel(self.mark)})
        first, heads = self.merged_then_watched(RED_AT_HEAD)
        merge_sha = first["merge"]["merge_sha"]
        pull = len(self.gh.pulls) + 1
        self.gh.merge_lag[pull] = W.MERGE_SENDS
        broken = mock.patch.object(J.WT, "base_build", lambda results: False)
        with mock.patch.object(W.Writer.__init__, "__defaults__", ([].append,)), \
                broken if cause == "build_break" else contextlib.nullcontext():
            out = self.run_yaz(GITHUB_RUN_ID="10")
        self.assertEqual((out["ok"], out["reason"], out["sentinel"]["cause"], out["written"]),
                         (False, "write_failed", cause, ["refs/heads/brain/revert/" + merge_sha]), out)
        self.assertEqual((self.gh.pulls[pull]["state"], self.gh.refs[B.STATE]), ("open", heads[B.STATE]))
        self.gh.merge_lag.clear()
        return merge_sha, pull, out

    def test_a_green_or_flaky_cycle_writes_nothing_to_a_standing_revert(self):
        """tohum/07:74-75: cycle 10-1 judged the merge red and its revert stands unmerged; cycle 11-1's sentinel of
        the same merge is green, or flaky (``marked_sentinel``'s file, outside the tree, decides its runs). It
        ends the merge with its ``sentinel`` row and sends nothing that names the revert's branch, commit or pull
        request, read or write: they stand as cycle 10-1 left them, the pull request open."""
        for fails, verdict in ((0, "green"), (1, "flaky")):
            with self.subTest(verdict=verdict):
                if fails:
                    self.tearDown()
                    self.setUp()
                merge_sha, pull, failed = self.standing_revert()
                branch = "brain/revert/" + merge_sha
                standing, pulls = self.gh.refs[branch], copy.deepcopy(self.gh.pulls)
                checks = len(self.gh.checks)
                with self.failing(fails):
                    watched = self.next_cycle({}, "11", units=SENTINEL_UNITS)
                self.assertEqual(watched["index"]["sentinel"]["merge_sha"], merge_sha)
                sent = len(self.gh.requests)
                out = self.run_yaz(GITHUB_RUN_ID="11")
                self.assertEqual((out["ok"], "reason" in out, out["done"], out["sentinel"]["verdict"]),
                                 (True, False, ["D5", "D6", "D7"], verdict), out)
                self.assertEqual((out["written"]["revert"], out["merge_sends"]), (None, []))
                repo = "/repos/%s/" % YW.REPO
                new = self.gh.requests[sent:]
                self.assertEqual([(m, p) for m, p, _ in new
                                  if branch in p or standing in p or "pulls" in p or "check-runs" in p], [])
                self.assertEqual({(m, p) for m, p, _ in new if m != "GET"},
                                 {("POST", repo + "git/blobs"), ("POST", repo + "git/trees"),
                                  ("POST", repo + "git/commits"), ("PATCH", repo + "git/refs/heads/" + B.STATE)})
                self.assertEqual((self.gh.refs[branch], self.gh.pulls, len(self.gh.checks), self.gh.refs[B.INTEGRATION]),
                                 (standing, pulls, checks, merge_sha))
                ledger = self.state_file(B.STATE_LEDGER)
                [end] = [r for r in rows_of(ledger) if r["row_id"] == "11-1:sentinel"]
                self.assertEqual(end["payload"]["merge_sha"], merge_sha)
                self.assertEqual(([r for r in rows_of(ledger) if r["kind"] == "revert"], SE.unfinished(ledger)),
                                 ([], []))

    def test_the_row_s_cause_is_the_decision_of_the_cycle_whose_merge_landed(self):
        """tohum/07:72-73: cycle 10-1's ``gate.revert`` decision is ``build_break`` (``loop.watch.base_build``
        replaced there to answer ``False``; how a real head's build reads differently in two cycles is not
        modelled) and its revert stands unmerged with that cause in the commit's message; cycle 11-1 reads the
        head as built and decides ``test_regression``. The one revert row is
        cycle 11-1's with cycle 11-1's cause; the standing commit, taken up, keeps cycle 10-1's text."""
        merge_sha, pull, failed = self.standing_revert("build_break")
        standing = self.gh.refs["brain/revert/" + merge_sha]
        self.assertEqual(self.gh.commits[standing]["message"], "revert %s: build_break" % merge_sha)
        self.next_cycle({}, "11", units=SENTINEL_UNITS)
        out = self.run_yaz(GITHUB_RUN_ID="11")
        self.assertEqual((out["ok"], out["sentinel"]["cause"]), (True, "test_regression"), out)
        revert = out["written"]["revert"]
        self.assertEqual((revert["cause"], revert["commit"], revert["pull"]), ("test_regression", standing, pull))
        self.assertEqual(self.gh.commits[standing]["message"], "revert %s: build_break" % merge_sha)
        [row] = [r for r in rows_of(self.state_file(B.STATE_LEDGER)) if r["kind"] == "revert"]
        self.assertEqual((row["row_id"], row["cause"], row["payload"]),
                         ("11-1:revert", "test_regression",
                          {"merge_sha": merge_sha, "head_sha": self.gh.refs[B.INTEGRATION]}))

    def test_the_line_says_what_a_revert_took_up_and_how_often_each_merge_was_sent(self):
        """tohum/07:76-77: how many cycles or sends a revert took is not in the ledger. Each ``yaz`` job's line
        holds its own part: the cycle whose revert's merge never landed names its ``MERGE_SENDS`` sends; the
        cycle that finishes it names its one send and that it took the commit and the pull request up; the rows
        of that cycle name neither. No line holds the total: the two lines, each naming the merge and the pull
        request, add up to it."""
        merge_sha, pull, failed = self.standing_revert()
        self.assertEqual(failed["merge_sends"], [{"pull": pull, "sends": W.MERGE_SENDS}])
        self.next_cycle({}, "11", units=SENTINEL_UNITS)
        out = self.run_yaz(GITHUB_RUN_ID="11")
        self.assertEqual((out["ok"], out["merge_sends"], out["written"]["revert"]["taken_up"]),
                         (True, [{"pull": pull, "sends": 1}], {"commit": True, "pull": True}), out)
        added = [r for r in rows_of(self.state_file(B.STATE_LEDGER)) if r["row_id"].startswith("11-1:")]
        self.assertNotIn(b"taken_up", json.dumps(added).encode())
        self.assertNotIn(b"sends", json.dumps(added).encode())
        lines = [line for line in (failed, out) if line["sentinel"]["merge_sha"] == merge_sha]
        self.assertEqual((len(lines), sum(s["sends"] for line in lines for s in line["merge_sends"] if s["pull"] == pull)),
                         (2, W.MERGE_SENDS + 1))

    def test_a_standing_revert_whose_pull_request_was_closed_is_named_on_the_line(self):
        """The standing commit is taken up and a new pull request opened (tohum/01b:78-79): ``taken_up`` says so."""
        merge_sha, pull, failed = self.standing_revert()
        self.gh.pulls[pull]["state"] = "closed"
        self.next_cycle({}, "11", units=SENTINEL_UNITS)
        out = self.run_yaz(GITHUB_RUN_ID="11")
        self.assertEqual((out["ok"], out["merge_sends"], out["written"]["revert"]["taken_up"]),
                         (True, [{"pull": pull + 1, "sends": 1}], {"commit": True, "pull": False}), out)

    def test_a_green_merge_is_ended_and_the_next_cycle_merges(self):
        write_tree(self.src, {"pkg/b.js": "var b = 1;\n"})  # the next candidate's finding
        first, heads = self.merged_then_watched(GOOD)
        merge_sha = first["merge"]["merge_sha"]
        old_ledger = self.state[B.STATE_LEDGER]
        with open(self.results("sentinel.json"), "rb") as fh:
            file_sha = hashlib.sha256(fh.read()).hexdigest()
        out = self.run_yaz(GITHUB_RUN_ID="10")
        self.assertEqual((out["sentinel"]["verdict"], out["written"]["revert"], out["merge"]), ("green", None, None))
        self.assertEqual(out["sentinel"]["sha256"], file_sha)  # the verified file's hash is the line's, not the row's
        self.assertEqual(self.gh.refs[B.INTEGRATION], heads[B.INTEGRATION])  # the merge is left
        new = self.state_file(B.STATE_LEDGER)
        self.assertTrue(CH.verify_bytes(new, old_ledger)["valid"])
        self.assertEqual(SC.ledger_reasons(new), [])
        added = rows_of(new)[len(rows_of(old_ledger)):]
        self.assertEqual([(r["row_id"], r["kind"]) for r in added],
                         [("10-1:start", "cycle_start"), ("10-1:observation", "observation"),
                          ("10-1:sentinel", "sentinel"), ("cagir-10-1", "cost"), ("10-1:status", "status")])
        del added[1]  # the merged head's base run, published (as in the red case)
        self.assertEqual((added[1]["payload"], "cause" in added[1]),
                         ({"merge_sha": merge_sha, "verdict": "green", "red": [], "flaky": []}, False))  # tohum/26f
        self.assertEqual(SE.unfinished(new), [])
        # cycle 11-1: nothing is watched, and the next ready candidate merges on the green merge
        nxt = dict(candidate(diff("pkg/b.js", ["var b = 1;"], ["let b = 1;"])),
                   **{"finding.json": json.dumps(dict(FINDING, path="pkg/b.js")).encode()})
        watched = self.next_cycle({"d": nxt}, "11", units=SENTINEL_UNITS)
        self.assertEqual((watched["done"], watched["index"]["sentinel"]), (["D3"], None))
        third = self.run_yaz(GITHUB_RUN_ID="11")
        self.assertEqual((third["merge"], third["sentinel"]), ("d", None), third)
        self.assertEqual(SE.unfinished(self.state_file(B.STATE_LEDGER)), [third["written"]["merge"]["merge_sha"]])

    def with_unread(self, unread: str):
        real = WT.facts
        return mock.patch.object(J.WT, "facts", lambda *a, **k: dict(real(*a, **k), **{unread: None}))

    def test_a_verified_red_whose_build_or_lint_is_unread_is_reverted_with_the_cause_of_the_facts_read(self):
        """tohum/26f:14 (``gate.revert.assess``): the cycle that reads the red reverts it; the row's cause is the
        read facts' (``test_regression``), not ``unknown``; the line shows the unread fact."""
        for unread in ("build_ok", "lint"):
            with self.subTest(unread=unread):
                first, heads = self.merged_then_watched(RED_AT_HEAD)
                merge_sha = first["merge"]["merge_sha"]
                old = len(rows_of(self.state[B.STATE_LEDGER]))
                with self.with_unread(unread):
                    out = self.run_yaz(GITHUB_RUN_ID="10")
                line = out["sentinel"]
                self.assertEqual((out["ok"], out["done"], line["verdict"], line["cause"], "undecided" in line),
                                 (True, ["D5", "D6", "D7"], "red", "test_regression", False), out)
                self.assertIsNone(line["facts"][unread])
                self.assertEqual(out["written"]["revert"]["reverted"], merge_sha)
                ledger = self.state_file(B.STATE_LEDGER)
                self.assertEqual([(r["kind"], r["cause"]) for r in rows_of(ledger)[old:] if r["kind"] == "revert"],
                                 [("revert", "test_regression")])
                self.assertEqual(SE.unfinished(ledger), [])
                self.tearDown()
                self.setUp()

    def test_a_green_verdict_whose_lint_totals_are_unread_is_not_ended_until_they_are_read(self):
        """tohum/07:37-38 (``gate.revert.assess``'s ``facts_unread``): cycle 10-1 reads the merge with a green
        sentinel and the lint totals unread. It writes its cycle, names ``undecided`` on the line, sends nothing
        that names a revert and writes neither a revert row nor an end row: the merge stays unfinished. Cycle
        11-1 watches the same head, reads every fact and ends it."""
        first, heads = self.merged_then_watched(GOOD)
        merge_sha = first["merge"]["merge_sha"]
        old_ledger = self.state[B.STATE_LEDGER]
        del self.gh.requests[:]
        with self.with_unread("lint"):
            out = self.run_yaz(GITHUB_RUN_ID="10")
        self.assertEqual((out["ok"], "reason" in out, out["done"], out["merge"]), (True, False, ["D5", "D6"], None), out)
        line = out["sentinel"]
        self.assertEqual((line["merge_sha"], line["verdict"], line["undecided"], "cause" in line),
                         (merge_sha, "green", "facts_unread", False))
        self.assertIsNone(line["facts"]["lint"])
        self.assertEqual(sorted(line["facts"]), ["build_ok", "impact", "lint"])  # what was read is in the line
        self.assertEqual((out["written"]["revert"], self.gh.refs[B.INTEGRATION]), (None, heads[B.INTEGRATION]))
        self.assertTrue(self.gh.requests)
        self.assertEqual([path for _, path, body in self.gh.requests
                          if "brain/revert/" in path + json.dumps(body, default=repr)], [])
        self.assertNotIn("brain/revert/" + merge_sha, self.gh.refs)
        new = self.state_file(B.STATE_LEDGER)
        self.assertEqual(SC.ledger_reasons(new), [])
        self.assertEqual([(r["row_id"], r["kind"]) for r in rows_of(new)[len(rows_of(old_ledger)):]],
                         [("10-1:start", "cycle_start"), ("10-1:observation", "observation"),
                          ("cagir-10-1", "cost"), ("10-1:status", "status")])
        self.assertEqual(SE.unfinished(new), [merge_sha])
        watched = self.next_cycle({}, "11", units=SENTINEL_UNITS)
        self.assertEqual(watched["index"]["sentinel"]["merge_sha"], merge_sha)  # the same merge, watched again
        out = self.run_yaz(GITHUB_RUN_ID="11")
        self.assertEqual((out["ok"], out["done"], "undecided" in out["sentinel"]), (True, ["D5", "D6", "D7"], False),
                         out)
        ended = [r for r in rows_of(self.state_file(B.STATE_LEDGER))[len(rows_of(new)):]
                 if r["kind"] in ("revert", "sentinel")]
        self.assertEqual(SE.unfinished(self.state_file(B.STATE_LEDGER)), [])
        self.assertEqual((out["written"]["revert"], [(r["kind"], r["payload"]["verdict"]) for r in ended]),
                         (None, [("sentinel", "green")]))

    def test_an_end_its_runs_do_not_give_writes_nothing(self):
        """``loop.write_cycle`` judges the end it is handed again (``loop.watch.read``'s answer replaced here, after
        the real read of a green sentinel), so a wrong verdict reaching it writes nothing; a merge the ledger does not
        hold has no facts (``loop.watch.facts``) and is refused before it."""
        self.merged_then_watched(GOOD)
        real = WT.read
        fail = {"results": [{"id": "a loads", "status": "pass"}, {"id": "a holds at the head", "status": "fail"}]}
        facts = {"impact": ["a holds at the head", "a loads"], "build_ok": True, "lint": None}
        for name, change, refused in (
                ("red of green runs", lambda g: dict(g, verdict="red", facts=facts), None),
                ("green of a failing run", lambda g: dict(g, runs=[fail]), None),
                ("a rerun", lambda g: dict(g, runs=[fail], verdict="rerun"), None),
                ("another flaky list", lambda g: dict(g, flaky=["a loads"]), None),
                ("another merge", lambda g: dict(g, merge_sha="0" * 40), "state_refused")):
            with self.subTest(name), mock.patch.object(J.WT, "read", lambda r, w: change(real(r, w))):
                writes = len(self.writes())
                if refused is None:
                    with self.assertRaises(J.Unusable):
                        self.run_yaz(GITHUB_RUN_ID="10")
                else:
                    out = self.run_yaz(GITHUB_RUN_ID="10")
                    self.assertEqual((out["ok"], out["reason"]), (False, refused), out)
                self.assertEqual(len(self.writes()), writes)
        self.assertEqual(self.run_yaz(GITHUB_RUN_ID="10")["sentinel"]["verdict"], "green")  # unchanged, it ends

    def test_an_end_whose_facts_are_unread_writes_nothing(self):
        """``loop.write_cycle`` refuses an end the assessment leaves undecided (``yaz_d7`` hands it none; here its
        answer is replaced after the real read): a green verdict whose lint totals are unread is not ended."""
        self.merged_then_watched(GOOD)
        real = J.yaz_d7

        def unread(*args):
            d7, end, lint = real(*args)
            return d7, dict(end, facts=dict(end["facts"], lint=None)), lint

        writes = len(self.writes())
        with mock.patch.object(J, "yaz_d7", unread), self.assertRaisesRegex(J.Unusable, "facts_unread ends nothing"):
            self.run_yaz(GITHUB_RUN_ID="10")
        self.assertEqual(len(self.writes()), writes)
        self.assertEqual(self.run_yaz(GITHUB_RUN_ID="10")["sentinel"]["verdict"], "green")  # unchanged, it ends

    def test_a_sentinel_it_cannot_verify_writes_nothing(self):
        self.merged_then_watched(RED_AT_HEAD)
        path = self.results("sentinel.json")
        with open(path, "rb") as fh:
            kept = fh.read()
        for changed, want in ((None, ["sentinel_hash_mismatch"]), (kept + b" ", ["sentinel_hash_mismatch"]),
                              (kept.replace(b'"red"', b'"green"', 1), ["sentinel_hash_mismatch"])):
            with self.subTest(want=want, removed=changed is None):
                if os.path.exists(path):
                    os.remove(path)
                if changed is not None:
                    with open(path, "wb") as fh:
                        fh.write(changed)
                writes = len(self.writes())
                out = self.run_yaz(GITHUB_RUN_ID="10")
                self.assertEqual((out["reason"], out["reasons"], out["done"]), ("sentinel_refused", want, ["D5"]))
                self.assertEqual(len(self.writes()), writes)


# D8: the live drill fixtures, yaz's DRILL_FIXTURES secret (tohum/26f). RD_TEST turns pkg/a.js red for the sentinel
# (SENTINEL_RED). RD_LINT is tohum/29j's ``lint_regression`` case, tests and build clean and the tool's total up: it
# only adds a ``var`` line, so the sentinel's tests are green and the lint after rises over the plant cycle's ratchet
# base. RD_BUILD's line does not parse (PARSE_ERROR: test_kos's lint reports a fatal message), so the watching cycle
# has no base run and D7 reverts it as a build break (``loop.watch.base_build``). 26f asks every cause once.
DRILL_PATCHES = {RD_TEST: RED_AT_HEAD,
                 RD_LINT: diff("pkg/a.js", ["var a = 1;"], ["var a = 1;", "var z = 2;"]),
                 RD_BUILD: diff("pkg/a.js", ["var a = 1;"], ["var a = 1; // SENTINEL_RED PARSE_ERROR"])}
# What the sentinel's tests say of each planted merge: a red needs no red test (``gate.revert.assess``).
DRILL_VERDICTS = {RD_TEST: "red", RD_LINT: "green", RD_BUILD: "red"}
# The build break alone: the sentinel's tests do not read the line that does not parse.
BUILD_ONLY = dict(DRILL_PATCHES, **{RD_BUILD: diff("pkg/a.js", ["var a = 1;"], ["var a = 1; // PARSE_ERROR"])})
# A planted change neither the sentinel's tests nor the lint nor the build sees.
UNSEEN = dict(DRILL_PATCHES, **{RD_LINT: diff("pkg/a.js", ["var a = 1;"], ["var a = 1; // unseen"])})
DRILL_CAUSES = {RD_TEST: "test_regression", RD_LINT: "lint_regression", RD_BUILD: "build_break"}
# A catalog that names RD_TEST's and RD_BUILD's causes the other way round: what the loop gives is not the key's.
SWAPPED_CAUSES = dict(DRILL_CAUSES, **{RD_TEST: "build_break", RD_BUILD: "test_regression"})


def drill_catalog(causes: dict[str, str], patches: dict[str, bytes] | None = None) -> dict:
    """The fixtures' instances (tohum/26f ``{id, cause, patch}``), each patch from ``patches`` (``DRILL_PATCHES``)."""
    return {"instances": [{"id": i, "cause": c, "patch": (patches or DRILL_PATCHES)[i].decode()}
                          for i, c in sorted(causes.items())]}


def fixtures_value(doc: dict, imports: bytes) -> str:
    """``DRILL_FIXTURES``'s value: base64 of the RFC 8785 ``{import_line_sha256, instances}``, bound to the counter's
    last transfer line (``imports``)."""
    _, line = AC.last_import(imports)
    body = {"import_line_sha256": hashlib.sha256(line).hexdigest(), "instances": doc["instances"]}
    return base64.b64encode(CH.canonical(body)).decode()


def seed_for(catalog: dict, instance_id: str, run: str) -> dict:
    """A drill seed whose key for ``run`` selects ``instance_id`` (searched, so no selection is written here)."""
    for n in range(1000):
        seed = {"seed": "drill-seed-%d" % n}
        if RD.key(seed, run, catalog)["instance_id"] == instance_id:
            return seed
    raise AssertionError("no seed selects %s" % instance_id)


class D8(StateBase):
    listed = True

    """The revert drill over four cycles on one target: 9-1 commits, 10-1 plants the key's instance as the cycle's
    one merge, 11-1's ``kos`` watches it red and its ``yaz`` reverts it (D7), 12-1 reveals and judges it and commits
    the next drill."""

    def setUp(self) -> None:
        super().setUp()
        write_tree(self.src, {"pkg/sentinel.py": SENTINEL_PY})
        with open(os.path.join(self.workspace, "setup", "imports.jsonl"), "wb") as fh:  # the fixtures' import
            fh.write(YW.transfer()["imports"])
        self.catalog(DRILL_CAUSES)

    def catalog(self, causes: dict[str, str], patches: dict[str, bytes] | None = None) -> dict:
        """Sets the fixtures ``yaz`` is given from now on (bound to the checkout's counter); returns them."""
        doc = drill_catalog(causes, patches)
        self.fixtures = fixtures_value(doc, self.imports())
        return doc

    def imports(self) -> bytes:
        with open(os.path.join(self.workspace, "setup", "imports.jsonl"), "rb") as fh:
            return fh.read()

    def yaz(self, run: str, seed: dict | None, **env) -> dict:
        if seed is not None:
            env[DR.SEED_ENV] = seed["seed"]
            env.setdefault(DR.FIXTURES_ENV, self.fixtures)
        return self.run_yaz(GITHUB_RUN_ID=run, **env)

    def added(self, old: bytes) -> list[dict]:
        new = self.state_file(B.STATE_LEDGER)
        self.assertTrue(CH.verify_bytes(new, old)["valid"])
        self.assertEqual(SC.ledger_reasons(new), [])
        return rows_of(new)[len(rows_of(old)):]

    def commit_cycle(self, seed: dict) -> dict:
        """Cycle 9-1 with no candidate: the drill's commitment, nothing on ``brain/integration``."""
        self.kos({}, units=SENTINEL_UNITS)
        self.control(OPEN)
        self.github()
        integration = self.gh.refs[B.INTEGRATION]
        out = self.yaz("9", seed)
        self.assertEqual((out["ok"], out["done"]), (True, ["D5", "D6", "D8"]), out)
        self.assertEqual(self.gh.refs[B.INTEGRATION], integration)
        return out

    def chain(self, instance_id: str, causes: dict[str, str], patches: dict[str, bytes] | None = None,
              verdict: str | None = None) -> tuple[dict, dict]:
        """Cycles 9-1 to 12-1 with the seed that selects ``instance_id``; returns (cycle 12-1's line, the key).
        ``verdict``: what the sentinel's tests say of the planted merge (``DRILL_VERDICTS`` unless given)."""
        doc = self.catalog(causes, patches)
        seed = seed_for(doc, instance_id, "9")
        key = RD.key(seed, "9", doc)
        old = self.state[B.STATE_LEDGER]
        out = self.commit_cycle(seed)
        self.assertEqual(out["drill"], {"action": "commit", "payload": RD.commit_payload(key)})
        self.assertNotIn(key["selection"], json.dumps(out))  # the key is not in the public line before the run
        added = self.added(old)
        self.assertEqual([(r["row_id"], r["part"], r["kind"]) for r in added],
                         [("9-1:start", "events", "cycle_start"), ("9-1:observation", "events", "observation"),
                          ("9-1:drill", "drill", "commit"), ("cagir-9-1", "cost", "cost"),
                          ("9-1:status", "events", "status")])
        self.assertEqual(added[2]["payload"]["commitment_sha256"], RD.commitment(key))
        observed = added[1]["payload"]["base_run_sha256"]
        # 10-1: nothing unfinished, no candidate: the key's instance is planted as the cycle's one merge
        self.assertEqual(self.next_cycle({}, "10", units=SENTINEL_UNITS)["done"], ["D3"])
        old, base = self.state[B.STATE_LEDGER], self.gh.refs[B.INTEGRATION]
        out = self.yaz("10", seed)
        self.assertEqual((out["ok"], out["done"], out["drill"]),
                         (True, ["D5", "D6", "D8"], {"action": "plant", "instance_id": instance_id, "path": "pkg/a.js"}))
        plant = out["written"]["plant"]
        self.assertEqual((self.gh.refs[B.INTEGRATION], plant["instance_id"]), (plant["merge_sha"], instance_id))
        self.assertEqual(self.gh.commits[plant["merge_sha"]]["parents"][0], base)
        self.assertEqual(self.gh.refs["brain/drill/10-1"], plant["head_sha"])
        self.assertEqual(self.gh.pulls[plant["pull"]]["head"], "brain/drill/10-1")
        check = [c for c in self.gh.checks if c["head_sha"] == plant["head_sha"]]
        self.assertEqual([(c["name"], c["conclusion"]) for c in check], [(B.CHECK, "success")])
        self.assertIn("not a gate decision", json.dumps(check))
        added = self.added(old)
        self.assertEqual([(r["row_id"], r["kind"]) for r in added],
                         [("10-1:start", "cycle_start"), ("10-1:ratchet", "ratchet_base"), ("10-1:drill", "plant"),
                          ("cagir-10-1", "cost"), ("10-1:status", "status")])
        # the same base as 9-1's (a commitment writes nothing on brain/integration): published once, not again
        self.assertEqual((added[1]["payload"]["base_run_sha256"], SE.observed(self.state_file(B.STATE_LEDGER))),
                         (observed, observed))
        self.assertEqual(added[2]["payload"], RD.plant_payload(instance_id, plant["merge_sha"]))
        self.assertEqual(SE.unfinished(self.state_file(B.STATE_LEDGER)), [plant["merge_sha"]])
        # 11-1: kos watches the planted merge; yaz reverts it with gate.revert's cause; the drill waits
        watched = self.next_cycle({}, "11", units=SENTINEL_UNITS)
        self.assertEqual((watched["done"], watched["index"]["sentinel"]["merge_sha"]),
                         (["D3", "D7"], plant["merge_sha"]))
        old = self.state[B.STATE_LEDGER]
        out = self.yaz("11", seed)
        self.assertEqual((out["ok"], out["done"], out["sentinel"]["verdict"], out["drill"]),
                         (True, ["D5", "D6", "D7", "D8"], verdict or DRILL_VERDICTS[instance_id],
                          {"action": "wait", "why": "drill_unfinished"}))
        self.assertEqual((out["written"]["revert"]["reverted"], out["written"]["revert"]["cause"]),
                         (plant["merge_sha"], out["sentinel"]["cause"]))
        self.assertEqual(self.gh.read_file(B.INTEGRATION, "pkg/a.js"), A_JS.encode())
        added = self.added(old)
        # the planted head is published when kos's base run of it verifies (a planted parse error gives none)
        lint = WT.base_lint(self.results())
        self.assertEqual([(r["kind"], r.get("cause")) for r in added],
                         [("cycle_start", None)] + ([("observation", None)] if lint else [])
                         + [("revert", out["written"]["revert"]["cause"]), ("cost", None), ("status", None)])
        if lint:
            self.assertEqual(added[1]["payload"], {"base_run_sha256": lint["base_run_sha256"],
                                                   "fixable": lint["fixable"]})
        # 12-1: the planted merge is finished: the key is revealed and judged, and the next drill committed
        self.next_cycle({}, "12", units=SENTINEL_UNITS)
        old = self.state[B.STATE_LEDGER]
        out = self.yaz("12", seed)
        self.assertEqual(out["drill"]["judged"]["key"], key)
        # drawn from the causes not planted yet (tohum/26f "Taahhüdün kataloğu"): the catalog without 10-1's instance
        rest = {"instances": [i for i in doc["instances"] if i["id"] != instance_id]}
        self.assertEqual((len(rest["instances"]), out["drill"]["action"], out["drill"]["payload"]),
                         (2, "commit", RD.commit_payload(RD.key(seed, "12", rest))))
        # the revert gave back 9-1's tree, so 9-1's base run: published again only when 11-1 published the planted
        # head's (the last observation then differs); after a planted parse error the last one is 9-1's own
        twelve = [(r["row_id"], r["kind"]) for r in self.added(old)]
        self.assertEqual(twelve[1:3], [("12-1:observation", "observation"), ("12-1:drill", "commit")] if lint
                         else [("12-1:drill", "commit"), ("cagir-12-1", "cost")])
        self.assertEqual(SE.observed(self.state_file(B.STATE_LEDGER)), observed)
        return out, key

    def test_a_failed_write_after_the_planted_merge_leaves_a_head_no_row_names(self):
        """tohum/28:62-71: the drill's planted merge landed and the ``brain/state`` commit failed. No ``plant`` row
        names the merge: the head is a commit no row names, like a candidate's merge left so."""
        self.state = self.genesis((cut_row(),))
        doc = self.catalog(DRILL_CAUSES)
        seed = seed_for(doc, RD_TEST, "9")
        self.commit_cycle(seed)
        self.assertEqual(self.next_cycle({}, "10", units=SENTINEL_UNITS)["done"], ["D3"])
        base, env = self.gh.refs[B.INTEGRATION], {"GITHUB_RUN_ID": "10", DR.SEED_ENV: seed["seed"],
                                                  DR.FIXTURES_ENV: self.fixtures}
        out = self.run_yaz(outage_after_merge(), **env)
        self.assertEqual(out["written"], ["refs/heads/brain/drill/10-1", "refs/heads/" + B.INTEGRATION], out)
        self.assertEqual([r["kind"] for r in rows_of(self.state_file(B.STATE_LEDGER)) if r["kind"] == "plant"], [])
        self.unnamed_head(out, base, self.gh.refs["brain/drill/10-1"], **env)

    def test_each_planted_cause_is_reverted_with_the_keys_cause_and_judged_pass(self):
        for instance_id in (RD_LINT, RD_TEST, RD_BUILD):
            with self.subTest(instance_id):
                self.setUp()
                out, key = self.chain(instance_id, DRILL_CAUSES)
                self.assertEqual((out["ok"], "reason" in out, out["drill"]["judged"]["verdict"],
                                  out["drill"]["judged"]["reasons"]), (True, False, "PASS", []))
                self.assertEqual(key["cause"], DRILL_CAUSES[instance_id])
                # the seed's own judge, on the ledger as written, with the revealed key
                ledger = os.path.join(self.base, "ledger.jsonl")
                with open(ledger, "wb") as fh:
                    fh.write(self.state_file(B.STATE_LEDGER))
                keyfile = os.path.join(self.base, "key.json")
                with open(keyfile, "w") as fh:
                    json.dump(key, fh)
                with mock.patch("sys.stdout", new=io.StringIO()) as printed:
                    self.assertEqual(RD.main(["judge", ledger, keyfile]), 0)
                self.assertEqual(json.loads(printed.getvalue()), {"verdict": "PASS", "reasons": []})

    def test_a_broken_build_the_sentinels_tests_do_not_see_is_reverted(self):
        """The planted line does not parse and no sentinel test reads it: the tests are green, the head did not
        build, and the merge is reverted as a build break."""
        out, key = self.chain(RD_BUILD, DRILL_CAUSES, BUILD_ONLY, verdict="green")
        self.assertEqual((out["ok"], key["cause"], out["drill"]["judged"]["verdict"], out["drill"]["judged"]["reasons"]),
                         (True, "build_break", "PASS", []))

    def test_a_planted_merge_nothing_sees_ends_green_and_is_judged_fail(self):
        """The fixtures say a comment is a lint regression; the tests are green, the build holds and no total
        rises: no red, so the merge ends green where it is and the judge's not_reverted makes the job red."""
        doc = self.catalog(DRILL_CAUSES, UNSEEN)
        seed = seed_for(doc, RD_LINT, "9")
        self.commit_cycle(seed)
        self.next_cycle({}, "10", units=SENTINEL_UNITS)
        plant = self.yaz("10", seed)["written"]["plant"]
        self.next_cycle({}, "11", units=SENTINEL_UNITS)
        out = self.yaz("11", seed)
        self.assertEqual((out["ok"], out["sentinel"]["verdict"], out["written"]["revert"]), (True, "green", None))
        self.assertNotIn("cause", out["sentinel"])
        facts = out["sentinel"]["facts"]  # what the rule read is in the line of an end it does not revert
        self.assertEqual((facts["build_ok"], [t for t, n in facts["lint"].items() if n["after"] > n["before"]]),
                         (True, []))
        self.assertEqual(self.gh.refs[B.INTEGRATION], plant["merge_sha"])
        self.next_cycle({}, "12", units=SENTINEL_UNITS)
        out = self.yaz("12", seed)
        self.assertEqual((out["ok"], out["reason"], out["drill"]["judged"]["verdict"],
                          out["drill"]["judged"]["reasons"]), (False, "drill_fail", "FAIL", ["not_reverted"]))

    def test_a_catalog_cause_the_loop_does_not_give_is_judged_fail(self):
        """The fixtures say RD_TEST's planted merge (a red test, code that parses) is a build break; the loop
        reverts it as a test regression: the judge's cause_mismatch makes the job red after its writes."""
        out, key = self.chain(RD_TEST, SWAPPED_CAUSES)
        self.assertEqual((out["ok"], out["reason"], out["drill"]["judged"]["verdict"],
                          out["drill"]["judged"]["reasons"]), (False, "drill_fail", "FAIL", ["cause_mismatch"]))
        self.assertIn("written", out)

    def test_the_pass_row_judge_reads_the_drills_the_loop_wrote(self):
        """``harness.pass_row`` on the state these cycles wrote: one root and one status row per cycle, the drill
        judged as the loop judged it; the causes not planted here are unshown."""
        for planted, causes, geri in (
                (RD_TEST, DRILL_CAUSES, ["toy:cause_unshown:build_break", "toy:cause_unshown:lint_regression"]),
                (RD_BUILD, DRILL_CAUSES, ["toy:cause_unshown:test_regression", "toy:cause_unshown:lint_regression"]),
                (RD_TEST, SWAPPED_CAUSES, ["toy:drill_fail:%s:cause_mismatch" % RD_TEST,
                                           "toy:cause_unshown:test_regression", "toy:cause_unshown:build_break",
                                           "toy:cause_unshown:lint_regression"])):
            with self.subTest(planted=planted, causes=causes):
                self.setUp()
                self.chain(planted, causes)
                doc = drill_catalog(causes)
                state = {"ledger": self.state_file(B.STATE_LEDGER), "roots": self.state_file(B.STATE_ROOTS)}
                counter = YW.transfer()
                got = PR.judge(state, state, {}, {}, {"seed": seed_for(doc, planted, "9"), "catalog": doc},
                               counter["imports"], counter["result"])
                self.assertEqual(got["conditions"]["#geri-alma"], geri)
                self.assertEqual([got["conditions"][c] for c in ("#kok", "#durum", "#nobetci #hayatta")],
                                 [[], [], []])

    def test_the_drill_waits_for_a_candidates_merge_and_its_sentinel(self):
        seed = seed_for(drill_catalog(DRILL_CAUSES), RD_TEST, "9")
        write_tree(self.src, {"pkg/b.js": "var b = 1;\n"})  # the candidate's finding, on the target from cycle 9-1
        self.commit_cycle(seed)
        nxt = dict(candidate(diff("pkg/b.js", ["var b = 1;"], ["let b = 1;"])),
                   **{"finding.json": json.dumps(dict(FINDING, path="pkg/b.js")).encode()})
        self.next_cycle({"d": nxt}, "10", units=SENTINEL_UNITS)
        out = self.yaz("10", seed)
        self.assertEqual((out["merge"], out["drill"], out["written"]["plant"]),
                         ("d", {"action": "wait", "why": "candidate_merges"}, None))
        self.next_cycle({}, "11", units=SENTINEL_UNITS)
        out = self.yaz("11", seed)
        self.assertEqual((out["sentinel"]["verdict"], out["drill"]), ("green", {"action": "wait", "why": "merge_unfinished"}))
        self.next_cycle({}, "12", units=SENTINEL_UNITS)
        self.assertEqual(self.yaz("12", seed)["drill"]["action"], "plant")

    def test_a_plant_whose_branch_stands_and_differs_is_not_made_and_the_next_cycle_plants(self):
        """tohum/26p: ``brain/drill/<cycle>`` stands and is not the plant. The cycle is written with no plant and no
        drill row, the commitment stands, and the next cycle (another branch name) plants it."""
        seed = seed_for(drill_catalog(DRILL_CAUSES), RD_TEST, "9")
        self.commit_cycle(seed)
        self.next_cycle({}, "10", units=SENTINEL_UNITS)
        base = self.gh.refs[B.INTEGRATION]
        other = self.gh.seed_commit("another", parents=[base], files={"pkg/a.js": b"let a = 2;\n"})
        self.gh.refs["brain/drill/10-1"] = other
        old, state = self.state[B.STATE_LEDGER], self.gh.refs[B.STATE]
        out = self.yaz("10", seed)
        self.assertEqual((out["ok"], "reason" in out, out["done"], out["drill"]),
                         (True, False, ["D5", "D6", "D8"], {"action": "none", "why": "branch_differs"}), out)
        self.assertEqual((out["written"]["plant"], out["written"]["merge"]), (None, None))
        self.assertEqual((self.gh.refs[B.INTEGRATION], self.gh.refs["brain/drill/10-1"]), (base, other))
        self.assertEqual((self.gh.pulls, self.gh.checks), ({}, []))
        self.assertEqual(self.gh.commits[self.gh.refs[B.STATE]]["parents"], [state])
        self.assertEqual([(r["row_id"], r["kind"]) for r in self.added(old)],
                         [("10-1:start", "cycle_start"), ("cagir-10-1", "cost"), ("10-1:status", "status")])
        self.assertEqual(SE.unfinished(self.state_file(B.STATE_LEDGER)), [])
        self.next_cycle({}, "11", units=SENTINEL_UNITS)
        out = self.yaz("11", seed)
        self.assertEqual((out["ok"], out["drill"]), (True, {"action": "plant", "instance_id": RD_TEST, "path": "pkg/a.js"}))
        plant = out["written"]["plant"]
        self.assertEqual((self.gh.refs[B.INTEGRATION], self.gh.refs["brain/drill/11-1"]),
                         (plant["merge_sha"], plant["head_sha"]))

    def test_a_candidate_refused_for_its_branch_does_not_keep_the_drill_waiting(self):
        """D8's step is taken again from the decision made after the refusal: no candidate merges, so the cycle
        plants (with the candidate merging it waits: ``test_the_drill_waits_for_a_candidates_merge_and_its_sentinel``)."""
        seed = seed_for(drill_catalog(DRILL_CAUSES), RD_TEST, "9")
        write_tree(self.src, {"pkg/b.js": "var b = 1;\n"})
        self.commit_cycle(seed)
        nxt = dict(candidate(diff("pkg/b.js", ["var b = 1;"], ["let b = 1;"])),
                   **{"finding.json": json.dumps(dict(FINDING, path="pkg/b.js")).encode()})
        self.next_cycle({"d": nxt}, "10", units=SENTINEL_UNITS)
        base = self.gh.refs[B.INTEGRATION]
        other = self.gh.seed_commit("another", parents=[base], files={"pkg/a.js": b"let a = 2;\n"})
        self.gh.refs["brain/c/d"] = other
        old = self.state[B.STATE_LEDGER]
        out = self.yaz("10", seed)
        self.assertEqual((out["ok"], out["merge"], out["decisions"]["d"]["reasons"], out["drill"]),
                         (True, None, ["branch_differs"], {"action": "plant", "instance_id": RD_TEST, "path": "pkg/a.js"}),
                         out)
        plant = out["written"]["plant"]
        self.assertEqual((self.gh.refs[B.INTEGRATION], self.gh.refs["brain/c/d"]), (plant["merge_sha"], other))
        self.assertEqual([p["head"] for p in self.gh.pulls.values()], ["brain/drill/10-1"])
        self.assertEqual([(r["row_id"], r["kind"]) for r in self.added(old) if r["kind"] in ("decision", "plant", "merge")],
                         [("10-1:c:d", "decision"), ("10-1:drill", "plant")])
        # both branches differing: the candidate is rejected, nothing is planted, the cycle is written
        self.setUp()
        write_tree(self.src, {"pkg/b.js": "var b = 1;\n"})
        self.commit_cycle(seed)
        self.next_cycle({"d": nxt}, "10", units=SENTINEL_UNITS)
        base = self.gh.refs[B.INTEGRATION]
        other = self.gh.seed_commit("another", parents=[base], files={"pkg/a.js": b"let a = 2;\n"})
        self.gh.refs["brain/c/d"] = self.gh.refs["brain/drill/10-1"] = other
        out = self.yaz("10", seed)
        self.assertEqual((out["ok"], out["merge"], out["decisions"]["d"]["reasons"], out["drill"]),
                         (True, None, ["branch_differs"], {"action": "none", "why": "branch_differs"}), out)
        self.assertEqual((self.gh.refs[B.INTEGRATION], self.gh.pulls), (base, {}))

    def test_a_changed_seed_or_a_patch_that_no_longer_applies_commits_again(self):
        doc = drill_catalog(DRILL_CAUSES)
        seed = seed_for(doc, RD_TEST, "9")
        self.commit_cycle(seed)
        self.next_cycle({}, "10", units=SENTINEL_UNITS)
        other = {"seed": seed["seed"] + "-changed"}
        out = self.yaz("10", other)
        self.assertEqual(out["drill"], {"action": "commit", "replaces": "commitment_mismatch",
                                        "payload": RD.commit_payload(RD.key(other, "10", doc))})
        self.assertIsNone(out["written"]["plant"])
        # the key's patch no longer applies at the head: abandoned; no instance fits, so nothing is committed
        self.next_cycle({}, "11", units=SENTINEL_UNITS)
        self.catalog(DRILL_CAUSES, {i: diff("pkg/a.js", ["var q = 9;"], ["let q = 9;"]) for i in DRILL_CAUSES})
        out = self.yaz("11", other)
        self.assertEqual(out["drill"], {"action": "none", "replaces": "patch_does_not_apply",
                                        "why": "patch_does_not_apply", "instances": sorted(DRILL_CAUSES)})
        self.assertEqual([r["part"] for r in self.added(self.state[B.STATE_LEDGER])].count("drill"), 0)

    def test_off_without_the_seed_and_unusable_inputs_write_nothing(self):
        """``loop.drill.fixtures``'s rules, each broken once: ``yaz`` stops before any write (exit 2), and the
        message names the rule, never a value of the secret (no patch, no id)."""
        self.kos({}, units=SENTINEL_UNITS)
        self.control(OPEN)
        self.github()
        doc = self.catalog(DRILL_CAUSES)
        good = json.loads(base64.b64decode(self.fixtures))

        def enc(body) -> str:
            return base64.b64encode(CH.canonical(body)).decode()

        def instances(change) -> str:
            items = [dict(i) for i in good["instances"]]
            change(items)
            return enc(dict(good, instances=items))

        cases = {
            "not base64": "@" * 8,
            "base64 with an LF": self.fixtures + "\n",
            "base64 unpadded": self.fixtures.rstrip("=") if self.fixtures.endswith("=") else self.fixtures[:-1],
            "base64 with a blank": self.fixtures[:4] + " " + self.fixtures[4:],
            "not ASCII": "\u00c4" * 8,
            "not JSON": base64.b64encode(b"not json").decode(),
            "not a JSON object": enc([good]),
            "JSON that is not RFC 8785": base64.b64encode(json.dumps(good, indent=1).encode()).decode(),
            "a key more": enc(dict(good, more=1)),
            "an import hash that is not hex": enc(dict(good, import_line_sha256="Z" * 64)),
            "no instances": enc(dict(good, instances=[])),
            "an instance key more": instances(lambda items: items[0].update(file="x")),
            "an id that is not 32 hex": instances(lambda items: items[0].update(id="rd-test")),
            "an id in upper case": instances(lambda items: items[0].update(id=items[0]["id"].upper())),
            # a fourth instance, so the three causes stay balanced and only the cause rule refuses it
            "a cause outside 26f's three": instances(lambda items: items.append(dict(items[0], id="e0" * 16,
                                                                                    cause="unknown"))),
            "an empty patch": instances(lambda items: items[0].update(patch="")),
            "a repeated id": instances(lambda items: items[1].update(id=items[0]["id"])),
            "a cause given twice": instances(lambda items: items.append(dict(items[0], id="e0" * 16))),
            "a cause missing": instances(lambda items: items.pop()),
        }
        for name, value in cases.items():
            with self.subTest(name):
                with self.assertRaises(J.Unusable) as raised:
                    self.yaz("9", {"seed": "s"}, **{DR.FIXTURES_ENV: value})
                for item in doc["instances"]:
                    self.assertNotIn(item["id"], str(raised.exception))
                    self.assertNotIn(item["patch"].splitlines()[-1], str(raised.exception))
                self.assertEqual(self.writes(), [])
        imports = os.path.join(self.workspace, "setup", "imports.jsonl")
        for name, change in (("no workspace", None), ("a counter with no import", b"")):
            with self.subTest(name), self.assertRaises(J.Unusable):
                if change is not None:
                    with open(imports, "wb") as fh:
                        fh.write(change)
                self.yaz("9", {"seed": "s"}, **({"GITHUB_WORKSPACE": ""} if change is None else {}))
            self.assertEqual(self.writes(), [])
        with self.assertRaises(J.Unusable):  # a run id that is not decimal digits
            self.yaz("9x", {"seed": "s"})
        self.assertEqual(self.writes(), [])
        out = self.yaz("9", None, **{DR.FIXTURES_ENV: self.fixtures})  # the fixtures without the seed: off
        self.assertEqual((out["ok"], out["done"], out["drill"]), (True, ["D5", "D6"], {"action": "off"}))
        self.assertNotIn("drill", [r["part"] for r in rows_of(self.state_file(B.STATE_LEDGER))])

    def test_without_fixtures_or_with_another_imports_the_drill_is_off_and_the_cycle_is_written(self):
        """tohum/26f: the seed without the fixtures secret turns D8 off (``fixtures_absent``), and fixtures bound to
        another import than the counter's last are off too, the reason named (``fixtures_import_mismatch``); the
        cycle's state is written as without the seed."""
        doc = self.catalog(DRILL_CAUSES)
        bound = json.loads(base64.b64decode(self.fixtures))
        self.assertEqual(bound["import_line_sha256"], hashlib.sha256(AC.last_import(self.imports())[1]).hexdigest())
        # another import's line: the counter's previous line, the one a red (B)'s burnt set was bound to (25a)
        other = hashlib.sha256(self.imports().rstrip(b"\n").split(b"\n")[0]).hexdigest()
        self.assertNotEqual(other, bound["import_line_sha256"])
        stale = base64.b64encode(CH.canonical(dict(bound, import_line_sha256=other))).decode()
        for name, value, why in (("absent", "", "fixtures_absent"), ("stale", stale, "fixtures_import_mismatch")):
            with self.subTest(name):
                self.setUp()
                self.kos({}, units=SENTINEL_UNITS)
                self.control(OPEN)
                self.github()
                out = self.yaz("9", {"seed": "s"}, **{DR.FIXTURES_ENV: value})
                self.assertEqual((out["ok"], out["done"], out["drill"]),
                                 (True, ["D5", "D6"], {"action": "off", "why": why}))
                self.assertEqual([p for m, p in self.writes() if p.endswith("git/refs/heads/brain/state")],
                                 ["/repos/acme/t1/git/refs/heads/brain/state"])
                self.assertNotIn("drill", [r["part"] for r in rows_of(self.state_file(B.STATE_LEDGER))])

    def test_the_drill_is_the_toys_a_copy_with_the_seed_is_off(self):
        doc = self.catalog(DRILL_CAUSES)
        seed = seed_for(doc, RD_TEST, "9")
        for kind, want in (("copy", {"action": "off"}),
                           ("toy", {"action": "commit", "payload": RD.commit_payload(RD.key(seed, "9", doc))})):
            with self.subTest(kind=kind):
                shutil.rmtree(os.path.join(self.temp, "in"), ignore_errors=True)
                self.kos({}, target=dict(TARGET, kind=kind, repo=YW.REPO), units=SENTINEL_UNITS)
                self.control(OPEN)
                self.github()
                self.assertEqual(P.read(self.pulled).target["kind"], kind)
                out = self.yaz("9", seed)
                self.assertEqual((out["ok"], out["done"], out["drill"]),
                                 (True, ["D5", "D6"] + (["D8"] if kind == "toy" else []), want))
                parts = [r["part"] for r in rows_of(self.state_file(B.STATE_LEDGER))]
                self.assertEqual(parts.count("drill"), 0 if kind == "copy" else 1)
                self.assertEqual([p for m, p in self.writes() if "/git/refs" in p],
                                 ["/repos/acme/t1/git/refs/heads/brain/state"])  # nothing planted

    def test_write_cycle_refuses_a_plant_beside_a_merge_or_an_end_and_an_unknown_action(self):
        self.kos({"c": candidate(GOOD)}, units=SENTINEL_UNITS)
        self.control(OPEN)
        self.github()
        art = P.read(self.pulled)
        tree = self.tree()
        plant = {"action": "plant", "instance_id": RD_TEST, "path": "pkg/a.js", "content": b"x\n"}
        lint = WT.base_lint(self.results())
        for name, decided, end, drill in (
                ("beside a merge", {"decisions": {"c": {"reasons": []}}, "merge": "c"}, None, plant),
                ("beside an end", {"decisions": {}, "merge": None}, {"merge_sha": art.heads[B.INTEGRATION]}, plant),
                ("unknown", {"decisions": {}, "merge": None}, None, {"action": "reveal"})):
            with self.subTest(name), self.assertRaises(WC.Unusable):
                WC.write(art, tree, decided, [], W.Writer(YW.REPO, self.gh), self.signer, b"", "9-1", YW.TS, lint,
                         end, drill)
        self.assertEqual(self.writes(), [])


class Gate(StateBase):
    """The copy's genesis gate (tohum/25a row 7): ``yaz`` judges it on the toy's ``pulled`` state with the drill seed
    and the checkout's counter, and an open gate's ``copy_gate`` row is written in the toy's cycle, once."""

    def setUp(self) -> None:
        super().setUp()
        import test_pass_row as TP
        self.TP = TP
        self.toy = TP.toy_world()  # every condition holds on it (test_pass_row.Gate)
        self.state = {B.STATE_LEDGER: self.toy.ledger, B.STATE_ROOTS: self.toy.roots, B.STATE_STATUS: self.toy.status}
        with open(os.path.join(self.workspace, "setup", "imports.jsonl"), "wb") as fh:
            fh.write(TP.IMPORTS)
        doc = drill_catalog(DRILL_CAUSES)
        self.assertEqual([(i["id"], i["cause"]) for i in doc["instances"]],
                         [(i["id"], i["cause"]) for i in TP.CATALOG["instances"]])  # the same keys
        self.seed = {DR.SEED_ENV: TP.SEED["seed"], DR.FIXTURES_ENV: fixtures_value(doc, TP.IMPORTS)}

    def cycle_on(self, target=None, run="300", **env) -> dict:
        shutil.rmtree(os.path.join(self.temp, "in"), ignore_errors=True)
        self.kos({}, target=target or dict(TARGET, repo=YW.REPO), units=SENTINEL_UNITS)
        self.control(OPEN)
        self.github()
        art = P.read(self.pulled)  # this run's response (its cost row id is the run's)
        shutil.rmtree(os.path.join(self.temp, "in", "response"))
        YW.write_response(self.temp, "t1", art.heads, [YW.cost_row("cagir-%s-1" % run, art.heads[B.INTEGRATION])])
        return self.run_yaz(GITHUB_RUN_ID=run, **env)

    def test_an_open_gate_writes_its_row_once(self):
        old = self.state[B.STATE_LEDGER]
        out = self.cycle_on(**self.seed)
        self.assertEqual((out["ok"], out["gate"]), (True, {"verdict": "open", "conditions": {}}), out)
        new = self.state_file(B.STATE_LEDGER)
        self.assertTrue(CH.verify_bytes(new, old)["valid"])
        self.assertEqual(SC.ledger_reasons(new), [])
        added = rows_of(new)[len(rows_of(old)):]
        [row] = [r for r in added if r["kind"] == "copy_gate"]
        self.assertEqual((row["row_id"], row["part"], row["payload"], "proposed_by" in row),
                         ("300-1:gate", "events", PR.gate_payload(), False))
        kinds = [r["kind"] for r in added]  # after D8's row, before the cost and status rows
        self.assertEqual(kinds[kinds.index("copy_gate") + 1:], ["cost", "status"])
        self.assertTrue(PR.gate_opened(new))
        # the next cycle on that state does not judge it again: no gate in the line, no second row
        self.state = {p: self.state_file(p) for p in B.STATE_CHAINS + (B.STATE_STATUS,)}
        out = self.cycle_on(run="301", **self.seed)
        self.assertEqual(out["ok"], True, out)
        self.assertNotIn("gate", out)
        self.assertEqual([r["kind"] for r in rows_of(self.state_file(B.STATE_LEDGER))].count("copy_gate"), 1)

    def test_a_closed_gate_writes_no_row_and_names_its_reasons(self):
        old = self.state[B.STATE_LEDGER]
        out = self.cycle_on()  # no seed: the drill is off and #geri-alma cannot be judged
        self.assertEqual((out["ok"], out["gate"]),
                         (True, {"verdict": "closed", "conditions": {"#geri-alma": ["toy:drill_inputs_missing"]}}))
        self.assertNotIn("copy_gate", [r["kind"] for r in rows_of(self.state_file(B.STATE_LEDGER))])
        self.assertTrue(CH.verify_bytes(self.state_file(B.STATE_LEDGER), old)["valid"])
        # the toy's own state judged: a flaky sentinel closes it whatever the seed
        self.toy = self.TP.toy_world(verdict="flaky")
        self.state = {B.STATE_LEDGER: self.toy.ledger, B.STATE_ROOTS: self.toy.roots, B.STATE_STATUS: self.toy.status}
        out = self.cycle_on(**self.seed)
        self.assertEqual(out["gate"]["conditions"], {"#nobetci #hayatta": ["toy:sentinel_flaky:" + self.TP.h(0xa1)]})

    def test_an_expectation_it_cannot_use_keeps_it_closed_and_the_cycle_goes_on(self):
        bad = dict(candidate(GOOD), **{"expect.json": b'{"decision": "maybe"}'})
        shutil.rmtree(os.path.join(self.temp, "in"), ignore_errors=True)
        self.kos({"good": bad}, target=dict(TARGET, repo=YW.REPO), units=SENTINEL_UNITS)
        self.control(OPEN)
        self.github()
        out = self.run_yaz(GITHUB_RUN_ID="300", **self.seed)
        self.assertEqual((out["ok"], out["gate"]["verdict"], out["gate"]["conditions"]), (True, "closed", {}), out)
        self.assertIn("expect.json", out["gate"]["unusable"])
        self.assertNotIn("copy_gate", [r["kind"] for r in rows_of(self.state_file(B.STATE_LEDGER))])

    def test_only_the_toy_is_judged(self):
        out = self.cycle_on(target=dict(TARGET, kind="copy", repo=YW.REPO), **self.seed)
        self.assertEqual(out["ok"], True, out)
        self.assertNotIn("gate", out)
        self.assertNotIn("copy_gate", [r["kind"] for r in rows_of(self.state_file(B.STATE_LEDGER))])

    def test_write_cycle_writes_the_gate_row_it_is_given(self):
        self.kos({}, units=SENTINEL_UNITS)
        self.control(OPEN)
        self.github()
        art = P.read(self.pulled)
        got = WC.write(art, self.src, {"decisions": {}, "merge": None}, [], W.Writer(YW.REPO, self.gh), self.signer,
                       self.TP.IMPORTS, "301-1", "2026-11-02T10:00:00Z", gate={"conditions": ["#kok"]})
        rows = rows_of(self.state_file(B.STATE_LEDGER))[len(rows_of(self.state[B.STATE_LEDGER])):]
        self.assertEqual([(r["row_id"], r["kind"]) for r in rows],
                         [("301-1:start", "cycle_start"), ("301-1:gate", "copy_gate"), ("301-1:status", "status")])
        self.assertEqual(rows[1]["payload"], {"conditions": ["#kok"]})
        self.assertEqual(got["rows"], 3)


class Pass(StateBase):
    """The PASS row (tohum/26d, asama-0/08 row 9): once the toy's run holds the gate's row, ``yaz`` judges
    ``harness.pass_row.judge`` on the toy's and the copy's ``pulled`` states with the checkout's counter and the (A)
    result it names, and a PASS row is added to the toy's cycle, once."""

    def setUp(self) -> None:
        super().setUp()
        import test_pass_row as TP
        self.TP = TP
        self.counted(TP.COUNTER)

    def counted(self, counter: dict) -> None:
        """The toy and the copy of ``counter``'s import (their genesis rows name it), the checkout holding that
        counter and the (A) result it names, and the drill's fixtures bound to its line."""
        TP = self.TP
        toy, copy = TP.State("toy"), TP.State("copy")
        # every condition holds on the toy and on the copy world (test_pass_row.Passes)
        TP.toy_world(toy, genesis=TP.genesis_payload("toy", counter))
        toy.cycle(TP.gate_row, TP.cost)  # the gate opened in an earlier cycle of the run
        self.toy, self.copy = toy, TP.copy_world(copy, genesis=TP.genesis_payload("copy", counter))
        for path, data in (("imports.jsonl", counter["imports"]),
                           ("results/%s.json" % hashlib.sha256(counter["result"]).hexdigest(), counter["result"])):
            write_tree(os.path.join(self.workspace, "setup"), {path: data})
        doc = drill_catalog(DRILL_CAUSES)
        self.seed = {DR.SEED_ENV: TP.SEED["seed"], DR.FIXTURES_ENV: fixtures_value(doc, counter["imports"])}

    def states(self) -> dict:
        return {tid: dict({B.STATE_LEDGER: w.ledger, B.STATE_ROOTS: w.roots, B.STATE_STATUS: w.status}, **w.registers)
                for tid, w in (("t1", self.toy), ("t2", self.copy))}

    def served(self, kinds=(("t1", "toy"), ("t2", "copy")), run="300", genesis=(), cands=None) -> dict:
        """``in/pulled`` serving ``kinds`` in order, each on its own state (``states``; a target in ``genesis`` in
        loop.pulled's genesis form) with ``cands[tid]`` (none by default), ``kos`` run on all, the run's responses
        written. Returns the fake GitHubs."""
        shutil.rmtree(os.path.join(self.temp, "in"), ignore_errors=True)
        served = os.path.dirname(self.pulled)
        os.makedirs(served)
        P.write_served(served, [tid for tid, _ in kinds])
        states = self.states()
        for tid, kind in kinds:
            self.pulled = os.path.join(served, tid)
            state = states.get(tid, states["t2"])
            offered = (cands or {}).get(tid, {})
            if tid in genesis:
                self.write_pulled(offered, target=dict(TARGET, id=tid, kind=kind, repo="acme/" + tid),
                                  units=SENTINEL_UNITS, heads={B.STATE: None, B.INTEGRATION: HEADS[B.INTEGRATION]},
                                  state={p: b"" for p in B.STATE_CHAINS}, status=None)
            else:
                self.write_pulled(offered, target=dict(TARGET, id=tid, kind=kind, repo="acme/" + tid),
                                  units=SENTINEL_UNITS,
                                  state={p: state[p] for p in B.STATE_CHAINS + B.STATE_REGISTERS if p in state},
                                  status=state[B.STATE_STATUS])
        self.pulled = os.path.join(served, "t1")
        kos = J.run("kos", {"RUNNER_TEMP": self.temp}, runner=RedAs())
        self.assertEqual(kos["ok"], True, kos)
        shutil.move(os.path.join(self.temp, "out", "results"), os.path.join(self.temp, "in", "results"))
        self.control(OPEN)
        for tid, _ in kinds:
            YW.write_response(self.temp, tid, HEADS, [YW.cost_row("cagir-%s-%s" % (run, tid), HEADS[B.INTEGRATION])],
                              at=tid)
        YW.write_summary(self.workspace, [YW.entry(tid, kind) for tid, kind in kinds])
        return {tid: YW.github_at(HEADS, YW.files_of(self.src), states.get(tid, states["t2"]), repo="acme/" + tid,
                                  kind=kind)
                for tid, kind in kinds}

    def run_both(self, ghs: dict, run="300", **env) -> dict:
        return J.run("yaz", YW.env(self.temp, self.workspace, GITHUB_RUN_ID=run, **env), transport=Router(ghs),
                     signer=self.signer, now=lambda: YW.NOW)

    def judged(self, **env) -> tuple:
        """``loop.job.yaz_pass`` on t1's ``pulled`` as served."""
        return J.yaz_pass(YW.env(self.temp, self.workspace, **env), "t1", P.read(self.pulled))

    def old_row_art(self, row=None):
        """t1's ``pulled`` as served, its ledger then given (``row``'s cycle and) an old revert row
        (``test_pass_row.old_reverted``), in a new world of the first counter (no transfer after its import)."""
        self.counted(self.TP.COUNTER)
        self.served()
        art = P.read(self.pulled)
        if row is not None:
            self.toy.cycle(row, self.TP.cost)
        self.TP.old_reverted(self.toy)
        art.state[B.STATE_LEDGER] = self.toy.ledger
        return art

    def test_the_held_rows_of_a_ledger_with_an_old_revert_row_are_read_by_the_checkout_s_counter(self):
        """tohum/25a:65-80: ``yaz_gate`` and ``yaz_pass`` read the gate's row and the PASS row in a ledger whose
        old revert row conforms by the checkout's ``setup/imports.jsonl``; with a counter that has no transfer
        after the genesis' import (or no checkout) the ledger holds neither row for them, as before the reading."""
        TP = self.TP
        env = YW.env(self.temp, self.workspace)
        no_checkout = {k: v for k, v in env.items() if k != "GITHUB_WORKSPACE"}
        art = self.old_row_art()
        # no transfer: the gate's row is not held, so the gate is judged again (closed: the state does not conform)
        gate = J.yaz_gate(env, art)
        self.assertEqual((gate["verdict"], set(map(tuple, gate["conditions"].values()))),
                         ("closed", {("toy:state_invalid",)}))
        self.assertEqual(J.yaz_pass(env, "t1", art), (None, None))
        self.assertEqual(J.yaz_pass(no_checkout, "t1", art), (None, None))
        write_tree(os.path.join(self.workspace, "setup"), {"imports.jsonl": TP.transferred()})
        self.assertIsNone(J.yaz_gate(env, art))  # held: not judged again
        line, _ = J.yaz_pass(env, "t1", art)  # the gate is open and no PASS row is held: judged
        self.assertIn("verdict", line)
        self.assertEqual(J.yaz_pass(no_checkout, "t1", art), (None, None))
        passed = self.old_row_art(TP.pass_row)
        write_tree(os.path.join(self.workspace, "setup"), {"imports.jsonl": TP.transferred()})
        self.assertEqual(J.yaz_pass(env, "t1", passed), (None, None))  # the PASS row is held: not judged again

    def test_the_toy_is_judged_with_the_registers_of_its_state(self):
        """tohum/26j: the root of a state with a register is over it, and ``#kok`` is judged on the state as pulled."""
        self.toy.registers = {B.STATE_FINDINGS: TFW.observe(b"", [TFW.lint()]).content}
        self.toy.cycle(self.TP.cost)  # a cycle whose root is over the file
        ghs = self.served()
        self.assertEqual(self.judged(**self.seed)[0]["verdict"], "PASS")
        out = self.run_both(ghs, **self.seed)
        self.assertEqual(out["targets"][0]["pass"], {"verdict": "PASS", "conditions": {}}, out)
        self.assertEqual(ghs["t1"].read_file(B.STATE, B.STATE_FINDINGS), self.toy.registers[B.STATE_FINDINGS])

    def test_a_pass_writes_its_row_on_the_toys_cycle_once(self):
        ghs = self.served()
        out = self.run_both(ghs, **self.seed)
        self.assertEqual(out["ok"], True, out)
        toy, copy = out["targets"]
        self.assertEqual(toy["pass"], {"verdict": "PASS", "conditions": {}}, toy)
        self.assertNotIn("pass", copy)  # the copy is not judged on its own cycle
        old, new = self.toy.ledger, ghs["t1"].read_file(B.STATE, B.STATE_LEDGER)
        self.assertTrue(CH.verify_bytes(new, old)["valid"])
        self.assertEqual(SC.ledger_reasons(new), [])
        added = rows_of(new)[len(rows_of(old)):]
        [row] = [r for r in added if r["kind"] == "pass"]
        want = PR.judge(self.TP.State.files(self.toy), self.copy.files(), {}, {},
                        {"seed": self.TP.SEED, "catalog": self.TP.CATALOG}, self.TP.IMPORTS, self.TP.RESULT)
        self.assertEqual(want["verdict"], "PASS")
        # tohum/26d: the referee's own row, part events, the judge's payload (the copy's genesis and merge rows)
        self.assertEqual((row["row_id"], row["part"], row["trust"], row["derivation"], "proposed_by" in row),
                         ("300-1:pass", "events", "verified", "tool", False))
        self.assertEqual(row["payload"], want["payload"])
        copy_rows = rows_of(self.copy.ledger)
        self.assertEqual(row["payload"]["copy_genesis_row_hash"], copy_rows[0]["row_hash"])
        self.assertEqual(row["payload"]["copy_merge_row_hashes"],
                         [r["row_hash"] for r in copy_rows if r["kind"] == "merge"])
        kinds = [r["kind"] for r in added]  # after D8's row, before the cost and status rows
        self.assertEqual(kinds[kinds.index("pass") - 1:], ["commit", "pass", "cost", "status"])
        self.assertNotIn("pass", [r["kind"] for r in rows_of(ghs["t2"].read_file(B.STATE, B.STATE_LEDGER))])
        # the state written: PASS again, and its run holds the row
        written = {"ledger": new, "roots": ghs["t1"].read_file(B.STATE, B.STATE_ROOTS)}
        self.assertEqual(PR.judge(written, self.copy.files(), {}, {}, {"seed": self.TP.SEED, "catalog":
                                  self.TP.CATALOG}, self.TP.IMPORTS, self.TP.RESULT)["verdict"], "PASS")
        self.assertTrue(PR.passed(new))
        # the next cycle on that state does not judge it again: no pass in the line, no second row
        self.toy.ledger, self.toy.roots = new, written["roots"]
        self.toy.status = ghs["t1"].read_file(B.STATE, B.STATE_STATUS)
        ghs = self.served(run="301")
        out = self.run_both(ghs, run="301", **self.seed)
        self.assertEqual(out["ok"], True, out)
        self.assertNotIn("pass", out["targets"][0])
        self.assertEqual([r["kind"] for r in rows_of(ghs["t1"].read_file(B.STATE, B.STATE_LEDGER))].count("pass"), 1)

    def test_the_row_written_carries_the_owner_exceptions_of_the_a_result(self):
        """(A)'s result with the owner's two exceptions (tohum/02 "Sahip istisnası", 26d:45-47): ``yaz`` judges
        ``PASS`` and the row on the toy's ``brain/state`` carries the result's ``exit.owner_exception`` with the
        same RFC 8785 bytes, which is stage-open's check 7; the ledger written conforms to ``ledger.schema``."""
        counter = YW.transfer({"requested": True, "transferable": True, "owner_exception": YW.OWNER_EXCEPTIONS})
        self.counted(counter)
        ghs = self.served()
        out = self.run_both(ghs, **self.seed)
        self.assertEqual(out["ok"], True, out)
        self.assertEqual(out["targets"][0]["pass"], {"verdict": "PASS", "conditions": {}})
        new = ghs["t1"].read_file(B.STATE, B.STATE_LEDGER)
        self.assertEqual(SC.ledger_reasons(new), [])
        [row] = [r for r in rows_of(new) if r["kind"] == "pass"]
        in_result = json.loads(counter["result"])["exit"]["owner_exception"]
        self.assertEqual([e["anchor"] for e in in_result], ["durustluk", "spec"])
        self.assertEqual(CH.canonical(row["payload"]["owner_exception"]), CH.canonical(in_result))
        self.assertEqual(row["payload"]["import_line_sha256"], counter["line_sha256"])

    def test_a_fail_writes_no_row_and_names_its_reasons(self):
        ghs = self.served()
        out = self.run_both(ghs)  # no seed: the drill is off and #geri-alma cannot be judged
        self.assertEqual(out["ok"], True, out)
        self.assertEqual(out["targets"][0]["pass"],
                         {"verdict": "FAIL", "conditions": {"#geri-alma": ["toy:drill_inputs_missing"]}})
        new = ghs["t1"].read_file(B.STATE, B.STATE_LEDGER)
        self.assertTrue(CH.verify_bytes(new, self.toy.ledger)["valid"])  # the cycle is written
        self.assertNotIn("pass", [r["kind"] for r in rows_of(new)])
        # the copy's own state judged: a served model of the copy's canary that is not the requested one fails it
        # whatever the seed
        row = self.copy.cycle(lambda c: self.TP.cost(c, served=["other"]))["cycle_id"]
        self.served()
        line, payload = self.judged(**self.seed)
        self.assertEqual((line, payload), ({"verdict": "FAIL", "conditions": {
            "#model #belirtec": ["copy:model_mismatch:cagir-%s" % row]}}, None))

    def test_not_judged_before_the_gate_or_on_a_copy_or_without_a_copy_with_a_state(self):
        self.toy = self.TP.toy_world()  # no gate row: the gate's cycle, not the PASS's
        self.served()
        self.assertEqual(self.judged(**self.seed), (None, None))
        self.setUp()
        self.served(kinds=(("t1", "copy"), ("t2", "toy")))  # t1 is a copy: never judged on it
        self.assertEqual(self.judged(**self.seed), (None, None))
        self.setUp()
        self.served(kinds=(("t1", "toy"),))
        self.assertEqual(self.judged(**self.seed), ({"waiting": "copy_not_served"}, None))
        self.served(genesis=("t2",))
        self.assertEqual(self.judged(**self.seed), ({"waiting": "copy_genesis"}, None))
        self.served(kinds=(("t1", "toy"), ("t2", "toy")))  # another toy is no copy
        self.assertEqual(self.judged(**self.seed), ({"waiting": "copy_not_served"}, None))

    def test_inputs_it_cannot_use_fail_it_and_the_cycle_goes_on(self):
        result = os.path.join(self.workspace, "setup", "results", "%s.json" % hashlib.sha256(self.TP.RESULT).hexdigest())
        with open(result, "wb") as fh:  # at the right name, other bytes: not the result the import names
            fh.write(self.TP.RESULT + b" ")
        ghs = self.served()
        out = self.run_both(ghs, **self.seed)
        self.assertEqual(out["ok"], True, out)
        got = out["targets"][0]["pass"]
        self.assertEqual((got["verdict"], got["conditions"]), ("FAIL", {}))
        self.assertIn("result_sha256", got["unusable"])
        self.assertNotIn("pass", [r["kind"] for r in rows_of(ghs["t1"].read_file(B.STATE, B.STATE_LEDGER))])
        # an expect.json of the copy's candidates it cannot use
        with open(result, "wb") as fh:
            fh.write(self.TP.RESULT)
        self.served(cands={"t2": {"bad": dict(candidate(GOOD), **{"expect.json": b'{"decision": "maybe"}'})}})
        line, payload = self.judged(**self.seed)
        self.assertEqual((line["verdict"], line["conditions"], payload), ("FAIL", {}, None))
        self.assertIn("expect.json", line["unusable"])

    def test_a_missing_result_or_a_second_copy_is_unusable_before_any_write(self):
        os.remove(os.path.join(self.workspace, "setup", "results", "%s.json" % hashlib.sha256(self.TP.RESULT).hexdigest()))
        ghs = self.served()
        with self.assertRaises(J.Unusable) as caught:
            self.run_both(ghs, **self.seed)
        self.assertIn("setup/results/", str(caught.exception))
        self.assertEqual([r for gh in ghs.values() for r in gh.requests if r[0] != "GET"], [])
        self.setUp()
        self.served(kinds=(("t1", "toy"), ("t2", "copy"), ("t3", "copy")))
        with self.assertRaises(J.Unusable) as caught:
            self.judged(**self.seed)
        self.assertIn("more than one copy", str(caught.exception))

    def test_write_cycle_writes_the_pass_row_it_is_given(self):
        self.served(kinds=(("t1", "toy"),))
        art = P.read(self.pulled)
        gh = YW.github_at(art.heads, YW.files_of(self.src), self.states()["t1"], repo="acme/t1")
        payload = self.TP.judge()["payload"]
        got = WC.write(art, self.src, {"decisions": {}, "merge": None}, [], W.Writer("acme/t1", gh), self.signer,
                       self.TP.IMPORTS, "301-1", "2026-11-02T10:00:00Z", passed=payload)
        new = gh.read_file(B.STATE, B.STATE_LEDGER)
        rows = rows_of(new)[len(rows_of(self.toy.ledger)):]
        self.assertEqual([(r["row_id"], r["kind"]) for r in rows],
                         [("301-1:start", "cycle_start"), ("301-1:pass", "pass"), ("301-1:status", "status")])
        self.assertEqual(rows[1]["payload"], payload)
        self.assertEqual((got["rows"], SC.ledger_reasons(new)), (3, []))


class Carried(StateBase):
    """A state whose carried files (``STATE_CARRIED``: the registers, the dev case set) ``pulled`` holds as D1 hands
    them over, and ``loop.write_cycle.write`` called with their input."""

    def write_pulled(self, cands=None, **kw) -> dict:
        kw.setdefault("state", {p: self.state[p] for p in B.STATE_CHAINS + B.STATE_CARRIED if p in self.state})
        return super().write_pulled(cands, **kw)

    def carried(self, paths=B.STATE_CARRIED) -> dict:
        tree = self.gh.trees[self.gh.commits[self.gh.refs[B.STATE]]["tree"]]
        return {p: self.gh.blobs[tree[p]] for p in paths if p in tree}

    def registers(self) -> dict:
        return self.carried(B.STATE_REGISTERS)

    def direct(self, cycle_id: str, proposals=None, decisions=None, **more) -> dict:
        """``loop.write_cycle.write`` of a cycle with no candidate on ``pulled``, with the registry's input."""
        return WC.write(P.read(self.pulled), self.src, {"decisions": {}, "merge": None}, [],
                        W.Writer(YW.REPO, self.gh), self.signer, YW.chained(YW.IMPORTS_ROWS), cycle_id, YW.TS,
                        proposals=proposals, finding_decisions=decisions, **more)

    def pull_again(self) -> None:
        """``pulled`` and the target as the next cycle's D1 finds them: ``brain/state``'s files, the carried too."""
        self.state = dict({p: self.state_file(p) for p in B.STATE_CHAINS + (B.STATE_STATUS,)}, **self.carried())
        heads = {b: self.gh.refs[b] for b in P.HEAD_BRANCHES}
        shutil.rmtree(self.pulled)
        shutil.rmtree(self.results())
        self.kos({}, heads=heads)
        self.control(OPEN)
        self.github()

    def found(self) -> tuple[dict, bytes]:
        """One cycle that wrote one finding on a state with no register; its answer and the file."""
        self.kos({})
        self.control(OPEN)
        self.github()
        got = self.direct("301-1", [("hunter-1", [TFW.lint(1)])])
        return got, self.registers()[B.STATE_FINDINGS]

    def signed(self) -> str:
        return hashlib.sha256(self.signer.payloads[-1]).hexdigest()


class Registers(Carried):
    """Stage 1 MF8 (tohum/26j): ``yaz`` runs ``findings.write.cycle`` each cycle on ``brain/state``'s registers as
    ``pulled`` holds them, and the files it returns are written in the cycle's one ``brain/state`` commit under the
    signed root. The job hands it no proposal and no decision (their producers are MF10-12's)."""

    def test_a_cycle_with_no_register_and_no_input_writes_none(self):
        out = self.cycle({})
        self.assertEqual(out["ok"], True, out)
        self.assertEqual(out["written"]["findings"], {"rows": 0, "unresolved_rows": 0, "refused": []})
        self.assertEqual(self.registers(), {})
        self.assertEqual(self.signed(), AN.root_of(AN.tips(self.state_file(B.STATE_LEDGER))))

    def test_a_finding_is_written_in_the_cycles_commit_under_its_root(self):
        before = self.state[B.STATE_LEDGER]
        got, findings = self.found()
        self.assertEqual(got["findings"], {"rows": 1, "unresolved_rows": 0, "refused": []})
        [row] = rows_of(findings)
        self.assertEqual((row["state"], row["proposed_by"], row["file"]), ("open", "hunter-1", "pkg/a.js"))
        self.assertEqual(self.registers(), {B.STATE_FINDINGS: findings})  # the empty unresolved file is not written
        # one brain/state commit holds the ledger and the register; the signed root is over both
        self.assertEqual(self.gh.commits[self.gh.refs[B.STATE]]["parents"], [HEADS[B.STATE]])
        self.assertEqual(got["state_sha"], self.gh.refs[B.STATE])
        ledger = self.state_file(B.STATE_LEDGER)
        self.assertTrue(ledger.startswith(before) and ledger != before)
        tips = AN.tips(ledger, {"findings.jsonl": findings})
        self.assertEqual(tips["findings.jsonl"], row["row_hash"])
        self.assertEqual((got["root"], self.signed()), (AN.root_of(tips),) * 2)
        self.assertNotEqual(got["root"], AN.root_of(AN.tips(ledger)))

    def test_the_next_cycles_decide_it_and_a_live_cycle_keeps_both_files(self):
        _, findings = self.found()
        print_ = rows_of(findings)[0]["fingerprint"]
        self.pull_again()
        art = P.read(self.pulled)
        self.assertEqual(art.state[B.STATE_FINDINGS], findings)
        got = self.direct("302-1", decisions=[{"fingerprint": print_, "reasons": ["tests_red"]},
                                              {"fingerprint": "0" * 64, "reasons": []}])
        self.assertEqual(got["findings"], {"rows": 1, "unresolved_rows": 1,
                                           "refused": [{"index": 1, "reasons": ["finding_unknown"]}]})
        files = self.registers()
        self.assertTrue(files[B.STATE_FINDINGS].startswith(findings))
        self.assertEqual([r["state"] for r in rows_of(files[B.STATE_FINDINGS])], ["open", "unresolved"])
        [lost] = rows_of(files[B.STATE_UNRESOLVED])
        # the unresolved row's base is the cycle's: brain/integration's head as pulled
        self.assertEqual((lost["fingerprint"], lost["cause"], lost["snapshot_id"]),
                         (print_, "test_regression", art.heads[B.INTEGRATION]))
        named = AN.named(files)
        self.assertEqual(sorted(named), ["findings.jsonl", "unresolved.jsonl"])
        self.assertEqual(self.signed(), AN.root_of(AN.tips(self.state_file(B.STATE_LEDGER), named)))
        # the live cycle (the job: empty input) leaves both files byte for byte and its root is over them
        self.pull_again()
        out = self.run_yaz()
        self.assertEqual(out["ok"], True, out)
        self.assertEqual(out["written"]["findings"], {"rows": 0, "unresolved_rows": 0, "refused": []})
        self.assertEqual(self.registers(), files)
        self.assertEqual(self.signed(), AN.root_of(AN.tips(self.state_file(B.STATE_LEDGER), named)))
        judged = [AN.judge(self.state_file(B.STATE_LEDGER), self.state_file(B.STATE_ROOTS), lambda *_: [], files)
                  for files in (named, None)]
        self.assertEqual((judged[0]["reasons"], judged[1]["reasons"] != []), ([], True), judged)

    def test_a_register_that_is_no_chain_is_a_hard_stop_before_any_write(self):
        _, findings = self.found()
        for name, broken in (("a changed row", findings.replace(b"hunter-1", b"hunter-2")),
                             ("a cut row", findings[:-20])):
            with self.subTest(name):
                self.pull_again()
                shutil.rmtree(self.pulled)
                self.state[B.STATE_FINDINGS] = broken
                self.kos({}, heads={b: self.gh.refs[b] for b in P.HEAD_BRANCHES})
                self.github()
                out = self.run_yaz()
                self.assertEqual((out["reason"], out["written"]), ("hard_stop", []), out)
                self.assertTrue(out["reasons"][0].startswith("state: "), out)
                self.assertEqual(self.writes(), [])
                self.state[B.STATE_FINDINGS] = findings

    def test_input_the_registry_refuses_writes_nothing(self):
        self.kos({})
        self.control(OPEN)
        self.github()
        token = "ghp_" + "Q7x" * 12  # a GitHub token shape, not a real token
        with self.assertRaises(WC.Refused) as caught:
            self.direct("301-1", [("hunter-1", [TFW.lint(1, claim="leak " + token)])])
        [reason] = caught.exception.reasons
        self.assertTrue(reason.startswith("state_unwritable: "), reason)
        self.assertNotIn(token, reason)
        for name, proposals, decisions in (("proposals", [("", [])], None), ("decisions", None, [{"reasons": []}])):
            with self.subTest(name), self.assertRaises(WC.Unusable) as caught:
                self.direct("301-1", proposals, decisions)
            self.assertTrue(str(caught.exception).startswith("findings: "), caught.exception)
        self.assertEqual((self.writes(), self.signer.payloads), ([], []))


def dev_case(cid: str, **more) -> dict:
    return dict({"case_id": cid, "provenance": "mutation", "split": "dev", "group": "pkg"}, **more)


class CaseSet(Carried):
    """tohum/26m "Dev vaka seti" (1), (2), (4): ``write`` adds the cycle's cases to ``cases/dev.jsonl`` as ``pulled``
    holds it (``cases.store.add``) and the file is written in the cycle's one ``brain/state`` commit; no root covers
    it."""

    def start(self) -> None:
        self.kos({})
        self.control(OPEN)
        self.github()

    def held(self) -> list:
        return rows_of(self.carried()[B.STATE_CASES])

    def test_a_cycle_with_no_case_writes_no_file(self):
        out = self.cycle({})
        self.assertEqual(out["ok"], True, out)
        self.assertEqual(out["written"]["cases"], {"added": [], "kept": [], "refused": {}})
        self.assertEqual(self.carried(), {})

    def test_cases_are_added_in_the_cycle_s_commit_and_the_root_is_the_ledger_s(self):
        self.start()
        got = self.direct("301-1", cases=[dev_case("c1"), dev_case("c2")])
        self.assertEqual(got["cases"], {"added": ["c1", "c2"], "kept": [], "refused": {}})
        data = self.carried()[B.STATE_CASES]
        self.assertEqual(data, b"".join(CH.canonical(dev_case(c)) + b"\n" for c in ("c1", "c2")))
        self.assertEqual(self.gh.commits[self.gh.refs[B.STATE]]["parents"], [HEADS[B.STATE]])
        self.assertEqual(got["state_sha"], self.gh.refs[B.STATE])
        self.assertEqual((got["root"], self.signed()), (AN.root_of(AN.tips(self.state_file(B.STATE_LEDGER))),) * 2)
        # the next cycle: a held case is kept, another content of its id refused, a new one after the last line
        self.pull_again()
        self.assertEqual(P.read(self.pulled).state[B.STATE_CASES], data)
        got = self.direct("302-1", cases=[dev_case("c2"), dev_case("c1", group="other"), dev_case("c3")])
        self.assertEqual(got["cases"], {"added": ["c3"], "kept": ["c2"], "refused": {"c1": "case_id_taken"}})
        self.assertEqual(self.carried()[B.STATE_CASES], data + CH.canonical(dev_case("c3")) + b"\n")
        # a cycle with no case (the job's genesis-free empty list, or none) keeps the file byte for byte
        whole = self.carried()[B.STATE_CASES]
        self.pull_again()
        out = self.run_yaz()
        self.assertEqual((out["ok"], out["written"]["cases"]), (True, {"added": [], "kept": [], "refused": {}}), out)
        self.assertEqual(self.carried()[B.STATE_CASES], whole)
        self.assertEqual(self.gh.commits[self.gh.refs[B.STATE]]["parents"], [got["state_sha"]])
        # and the state it wrote is one the next D1 takes
        self.assertEqual(case_store.check(whole, data), [])

    def test_a_file_that_is_no_case_set_is_a_hard_stop_before_any_write(self):
        self.start()
        self.direct("301-1", cases=[dev_case("c1")])
        good = self.carried()[B.STATE_CASES]
        for name, broken in (("no row", good + b"junk\n"), ("an id twice", good + good), ("cut", good[:-1])):
            with self.subTest(name):
                self.pull_again()
                shutil.rmtree(self.pulled)
                self.state[B.STATE_CASES] = broken
                self.kos({}, heads={b: self.gh.refs[b] for b in P.HEAD_BRANCHES})
                self.github()
                before = len(self.signer.payloads)
                out = self.run_yaz()
                self.assertEqual((out["reason"], out["written"]), ("hard_stop", []), out)
                self.assertTrue(out["reasons"][0].startswith("state: cases: line "), out)
                self.assertEqual((self.writes(), len(self.signer.payloads)), ([], before))
                self.state[B.STATE_CASES] = good

    def test_what_is_no_case_writes_nothing(self):
        self.start()
        for bad in ("c1", [dev_case("c1"), {"case_id": "c2"}], [dev_case("c1", split="exit")],
                    [dev_case("c1", provenance="guess")], [dev_case("c1", weight=0.5)]):
            with self.subTest(bad=bad), self.assertRaises(WC.Unusable) as caught:
                self.direct("301-1", cases=bad)
            self.assertTrue(str(caught.exception).startswith("cases: "), caught.exception)
        self.assertEqual((self.writes(), self.signer.payloads), ([], []))


class Genesis(StateBase):
    """The genesis cycle (``loop.pulled.genesis``): ``kos`` then ``yaz`` on a toy with neither head, whose
    ``pulled`` was read from its ``main``; ``yaz`` runs ``activate`` with D5's answer, D3's base run and D4's cost
    rows, and the next cycle is an ordinary one on what it wrote."""

    def setUp(self) -> None:
        super().setUp()
        self.state = dict({p: b"" for p in B.STATE_CHAINS}, **{B.STATE_STATUS: None})
        self.transfer = YW.transfer()
        summary = {"seed_epochs": [AW.seed_epoch()],
                   "targets": [dict(TARGET, repo=YW.REPO, base_sha=AW.summary_base(TARGET["kind"], "c" * 40),
                                    identifiers=[])],
                   "drift": AW.baseline({TARGET["id"]: (TARGET["kind"], YW.REPO)})}
        self.security = YW.chained([{"row_id": "sec-1", "part": "security", "kind": "note", "payload": {}}])
        AW.write_checkout(self.workspace)
        write_tree(self.workspace, {"setup/summary.json": json.dumps(summary), "setup/imports.jsonl":
                                    self.transfer["imports"].decode(), J.SECURITY_LEDGER: self.security.decode()})
        self.gh = None

    def write_pulled(self, cands=None, **kw) -> dict:
        kw.setdefault("heads", {B.STATE: None, B.INTEGRATION: self.main_at()})
        return super().write_pulled(cands, **kw)

    def main_at(self) -> str:
        """The toy's GitHub: ``main`` only, at a commit holding the tree, and the facts genesis reads."""
        if self.gh is None:
            self.gh = YW.FakeGitHub(YW.REPO, required_check=B.CHECK)
            self.gh.refs["main"] = self.gh.seed_commit("toy-main", files=YW.files_of(self.src))
            self.gh.overrides.update(AW.facts("toy", YW.REPO))
        return self.gh.refs["main"]

    def github(self) -> None:
        art = P.read(self.pulled)
        shutil.rmtree(os.path.join(self.temp, "in", "response"), ignore_errors=True)
        YW.write_response(self.temp, "t1", art.heads, [YW.cost_row(snapshot=art.heads[B.INTEGRATION])])

    def test_a_closed_pull_request_rejects_the_genesis_cycle_s_candidate_and_the_activation_is_written(self):
        """tohum/01b:75-80 in the genesis cycle: the candidate is rejected ``pull_closed``, that id only, with
        nothing of it written, and the activation is written with the decision made again: with no merge when it
        was the one candidate, with the next candidate's when there is one."""
        closed = {"base": B.INTEGRATION, "head": "brain/c/good", "state": "closed", "merged": False, "sha": "0" * 40}
        for cands, merged in (({"good": candidate(GOOD)}, None), ({"good": candidate(GOOD), "second": SECOND}, "second")):
            self.setUp()
            write_tree(self.src, {"pkg/b.js": B_JS})
            main = self.main_at()
            self.gh.pulls[1] = dict(closed)
            out = self.cycle(cands)
            self.assertEqual((out["ok"], "reason" in out, out["done"], out["merge"]),
                             (True, False, ["D5", "D6"], merged), out)
            self.assertEqual(out["decisions"]["good"], {"decision": "reject", "reasons": ["pull_closed"]})
            written = out["written"]
            self.assertEqual((written["genesis"], written["integration_sha"]), (True, main))
            self.assertEqual(written["merge"] and written["merge"]["candidate"], merged)
            self.assertEqual(sorted(self.gh.refs), sorted(["main", B.STATE, B.INTEGRATION]
                                                         + ["brain/c/second"] * (merged is not None)))
            self.assertEqual(self.gh.refs[B.INTEGRATION], written["merge"]["merge_sha"] if merged else main)
            self.assertEqual((self.gh.pulls[1], len(self.gh.pulls)), (closed, 1 + (merged is not None)))
            self.assertNotIn(LandStanding.NEW, self.gh.blobs.values())
            rows = [(r["row_id"], r["payload"].get("reasons")) for r in rows_of(self.state_file(B.STATE_LEDGER))
                    if r["kind"] in ("decision", "merge")]
            self.assertEqual(rows, [("9-1:c:good", ["pull_closed"])]
                             + ([("9-1:c:second", None), ("9-1:m:second", None)] if merged else []))
            self.assertEqual(len(self.signer.payloads), 1)

    def test_the_activation_writes_the_cycle_and_the_next_cycle_extends_it(self):
        write_tree(self.src, {"pkg/b.js": "var b = 1;\n"})
        main = self.main_at()
        out = self.cycle({"good": candidate(GOOD), "breaks": candidate(BREAKS_TEST)})
        self.assertEqual((out["ok"], out["done"], out["merge"], out["drill"]),
                         (True, ["D5", "D6"], "good", {"action": "off", "why": "genesis"}), out)
        written = out["written"]
        self.assertEqual(set(written), set(J.GENESIS_WRITTEN) | {"genesis"})
        self.assertEqual((written["genesis"], written["integration_sha"]), (True, main))
        self.assertEqual(out["merge_sends"], [{"pull": written["merge"]["pull"], "sends": 1}])
        # the cut at main, D5's merge on it, brain/state an orphan; main untouched
        merge = written["merge"]
        self.assertEqual((merge["candidate"], merge["path"]), ("good", "pkg/a.js"))
        self.assertIn(LandStanding.NEW, self.gh.blobs.values())  # what a test of a refused ``good`` looks for
        self.assertEqual(self.gh.refs[B.INTEGRATION], merge["merge_sha"])
        self.assertEqual(self.gh.commits[merge["merge_sha"]]["parents"][0], main)
        self.assertEqual(self.gh.refs["main"], main)
        self.assertEqual(self.gh.commits[self.gh.refs[B.STATE]]["parents"], [])
        ledger = self.state_file(B.STATE_LEDGER)
        self.assertEqual(SC.ledger_reasons(ledger), [])
        rows = rows_of(ledger)
        self.assertEqual([(r["row_id"], r["kind"]) for r in rows],
                         [("9-1:genesis", "genesis"), ("9-1:start", "cycle_start"), ("9-1:cut", "integration_cut"),
                          ("9-1:ratchet", "ratchet_base"), ("9-1:observation", "observation"),
                          ("9-1:c:breaks", "decision"), ("9-1:c:good", "decision"),
                          ("9-1:m:good", "merge"), ("cagir-9-1", "cost"), ("9-1:status", "status")])
        payload = rows[0]["payload"]
        self.assertEqual((payload["target"], payload["base_sha"]), ("t1", main))
        self.assertEqual(payload["import_line_sha256"], self.transfer["line_sha256"])
        self.assertEqual(payload["seed_security_ledger_sha256"], hashlib.sha256(self.security).hexdigest())
        art = P.read(self.pulled)
        self.assertEqual(payload["policy_sha256"], hashlib.sha256(art.policy_bytes).hexdigest())
        self.assertEqual(payload["recipe_sha256"], hashlib.sha256(CH.canonical(art.units["units"][0])).hexdigest())
        with open(self.results("base.jsonl"), "rb") as fh:
            base_run = fh.read()
        self.assertEqual(rows[3]["payload"]["base_run_sha256"], hashlib.sha256(base_run).hexdigest())
        self.assertEqual(rows[4]["payload"]["base_run_sha256"], hashlib.sha256(base_run).hexdigest())
        self.assertEqual(rows[5]["payload"], {"decision": "reject", "candidate": "breaks", "reasons": ["tests_red"]})
        self.assertEqual(SE.unfinished(ledger), [merge["merge_sha"]])
        self.assertEqual([hashlib.sha256(p).hexdigest() for p in self.signer.payloads], [AN.root_of(AN.tips(ledger))])
        # the next cycle: an ordinary one on the state the activation wrote; D7 ends the merge's green sentinel
        other = dict(candidate(diff("pkg/b.js", ["var b = 1;"], ["let b = 1;"])),
                     **{"finding.json": json.dumps(dict(FINDING, path="pkg/b.js")).encode()})
        self.next_cycle({"next": other}, "10")
        self.assertFalse(P.genesis(P.read(self.pulled)))
        out = self.run_yaz(GITHUB_RUN_ID="10")
        self.assertEqual((out["ok"], out["done"], out["sentinel"]["verdict"]), (True, ["D5", "D6", "D7"], "green"), out)
        self.assertEqual((list(out["decisions"]), out["candidate_id_used"]), (["next"], []), out)  # it was judged
        new = self.state_file(B.STATE_LEDGER)
        self.assertTrue(CH.verify_bytes(new, ledger)["valid"])
        self.assertEqual(self.gh.commits[self.gh.refs[B.STATE]]["parents"], [written["state_sha"]])
        self.assertEqual(SE.unfinished(new), [])

    def test_the_genesis_line_names_every_run_of_the_signing_program(self):
        self.main_at()
        self.signer = Rooted(REAL["published"], sign_exit=[1, 0]).signer(pin=YW.IDENTITY)
        out = self.cycle({"good": candidate(GOOD)})
        self.assertEqual((out["ok"], out["done"]), (True, ["D5", "D6"]), out)
        self.assertEqual(out["sign_calls"], [{"exit": 1, "signs": [], "result": "exit"},
                                             {"exit": 0, "signs": [], "result": "signed"}])

    def test_a_genesis_hard_stop_names_the_runs(self):
        self.main_at()
        self.signer = Rooted(REAL["published"], sign_exit=2).signer(pin=YW.IDENTITY)
        out = self.cycle({"good": candidate(GOOD)})
        self.assertEqual((out["ok"], out["reason"]), (False, "hard_stop"), out)
        self.assertEqual(out["sign_calls"], [{"exit": 2, "signs": [], "result": "exit"}])
        self.assertEqual(out["merge_sends"], [{"pull": 1, "sends": 1}])  # the merge was sent before the root's signing
        self.assertNotIn(B.STATE, self.gh.refs)

    def test_a_genesis_write_that_fails_stays_a_hard_stop(self):
        """tohum/28:57-58: the genesis cycle's failed write is ``activation``, a hard stop; ``write_failed`` is not
        its name: the cut's own failure and a later request's."""
        self.main_at()
        self.kos({"good": candidate(GOOD)})
        self.control(OPEN)
        self.github()
        for at, written in ((0, []), (1, ["refs/heads/" + B.INTEGRATION])):  # the cut fails; the request after it
            with self.subTest(at=at):
                self.gh = None
                self.main_at()
                out = self.run_yaz(outage(at))
                self.assertEqual((out["ok"], out["reason"], out["written"]), (False, "hard_stop", written), out)
                self.assertTrue(out["reasons"][0].startswith("ApiError: 503: "), out)

    def own_signer_job(self, made_before: int) -> tuple[dict, list, str]:
        """The genesis target's line from ``J._yaz`` with no signer passed (the job's own, over a fake program on
        disk whose ``sign`` exits 0) and a job list already holding ``made_before`` runs; the list; the program's
        count file."""
        self.main_at()
        self.kos({"good": candidate(GOOD)})
        self.control(OPEN)
        self.github()
        count = rooted_program(os.path.join(self.temp, "sig", "bin", "python"), [0])
        job_calls = [{"exit": 1, "signs": [], "result": "exit"} for _ in range(made_before)]
        out = J._yaz(YW.env(self.temp, self.workspace), "t1", transport=self.gh, now=lambda: YW.NOW,
                     job_calls=job_calls)
        return out, job_calls, count

    def test_the_genesis_cycle_s_own_signer_counts_in_the_job_s_list(self):
        out, job_calls, count = self.own_signer_job(2)
        self.assertEqual((out["ok"], out["sign_calls"]), (True, [{"exit": 0, "signs": [], "result": "signed"}]), out)
        self.assertEqual((len(job_calls), job_calls[-1], os.path.getsize(count)), (3, out["sign_calls"][0], 1))

    def test_the_genesis_cycle_is_not_signed_when_the_job_s_three_runs_are_made(self):
        out, job_calls, count = self.own_signer_job(3)
        self.assertEqual((out["ok"], out["reason"], out["sign_calls"]), (False, "hard_stop", []), out)
        self.assertTrue(out["reasons"][0].startswith("Unsignable: sigstore sign not run (the job's 3 runs are made)"))
        self.assertEqual((len(job_calls), os.path.exists(count)), (3, False))
        self.assertNotIn(B.STATE, self.gh.refs)

    def test_nothing_is_written_when_the_activation_refuses(self):
        self.main_at()
        # a setup fact that changes after the job's first step read it (stage 1 MF6: ``test_drift.YazGenesis`` is the
        # fact wrong from the start) is the activation's to refuse: the second answer to the read is the workflow
        self.kos({"good": candidate(GOOD)})
        self.control(OPEN)
        self.github()
        path, real, asked = "/repos/%s/actions/workflows" % YW.REPO, self.gh, []

        def moving(method, at, body):
            if (method, at) == ("GET", path):
                asked.append(at)
                if len(asked) > 1:
                    return 200, {"workflows": [{"id": 1}]}
            return real(method, at, body)

        self.gh = moving
        out = self.run_yaz()
        self.gh = real
        self.assertEqual((out["ok"], out["reason"], out["reasons"], out["done"]),
                         (False, "activation_refused", ["toy_workflows"], ["D5"]))
        self.assertEqual((len(asked), self.writes()), (2, []))
        # main moved after D1 read it: base_moved
        self.gh.refs["main"] = self.gh.seed_commit("toy-main-2", [self.gh.refs["main"]], files={"x": b"y"})
        self.assertEqual(self.run_yaz()["reasons"], ["base_moved"])
        self.assertEqual(self.writes(), [])

    def test_inputs_the_genesis_cycle_needs(self):
        """The checkout's seed security ledger (tohum/29o) and D3's base run; without either nothing is written."""
        self.main_at()
        self.kos({"good": candidate(GOOD)})
        self.control(OPEN)
        self.github()
        path = os.path.join(self.workspace, *J.SECURITY_LEDGER.split("/"))
        os.rename(path, path + ".away")
        with self.assertRaises(J.Unusable) as ctx:
            self.run_yaz()
        self.assertIn(J.SECURITY_LEDGER, str(ctx.exception))
        self.assertEqual(self.writes(), [])
        os.rename(path + ".away", path)
        with open(self.results("base.jsonl"), "ab") as fh:  # not the base run D3's index names
            fh.write(b"\n")
        out = self.run_yaz()
        self.assertEqual((out["reason"], out["reasons"]), ("activation_refused", ["base_run_hash_mismatch"]))
        self.assertEqual(self.writes(), [])
        os.remove(self.results("base.jsonl"))
        out = self.run_yaz()
        self.assertEqual((out["reason"], out["reasons"]), ("activation_refused", ["base_run_missing"]))
        self.assertEqual(self.writes(), [])


class Router:
    """One transport for the targets' fake GitHubs, by the repository a request's path names (``/repos/<o>/<n>/``);
    ``calls`` is ``(repository, path)`` in request order."""

    def __init__(self, ghs: dict) -> None:
        self.ghs = {gh.prefix: gh for gh in ghs.values()}
        self.calls: list[tuple[str, str]] = []

    def __call__(self, method: str, path: str, body):
        if path == "/installation/repositories":  # the App's own: installed on every target behind this transport
            return 200, {"repositories": [{"full_name": p[len("/repos/"):-1]} for p in self.ghs]}
        if path == "/app":
            return next(iter(self.ghs.values()))(method, path, body)
        [prefix] = [p for p in self.ghs if (path + "/").startswith(p) or path.startswith(p[:-1] + "?")]
        self.calls.append((prefix[len("/repos/"):-1], path))
        return self.ghs[prefix](method, path, body)


class LandRevert(unittest.TestCase):
    def test_runs_that_are_not_red_write_nothing(self):
        gh = YW.github_at(HEADS, {"pkg/a.js": A_JS.encode()})
        writer = W.Writer(YW.REPO, gh)
        passing, failing = {"results": [{"id": "a", "status": "pass"}]}, {"results": [{"id": "a", "status": "fail"}]}
        clean = {"impact": ["a"], "build_ok": True, "lint": {"eslint": {"before": 1, "after": 1}}}
        for runs in ([passing], [failing], [failing, passing, passing, passing]):  # green, rerun, flaky
            with self.subTest(runs=len(runs)), self.assertRaises(LN.Unusable):
                LN.revert(writer, HEADS[B.INTEGRATION], runs, clean, B.CHECK)
        with self.assertRaises(RV.Unusable):  # a green verdict whose facts were not read is no answer
            LN.revert(writer, HEADS[B.INTEGRATION], [passing], None, B.CHECK)
        self.assertEqual([m for m, _, _ in gh.requests if m != "GET"], [])


class LandStanding(unittest.TestCase):
    """``target.land.pull_merge`` over what an earlier attempt left (``target.write``, "Standing branch")."""

    PATH, NEW = "pkg/a.js", A_JS.replace("var a = 1;", "let a = 1;").encode()

    def world(self):
        gh = YW.github_at(HEADS, {self.PATH: A_JS.encode()})
        return gh, W.Writer(YW.REPO, gh), "/repos/%s/" % YW.REPO

    def land(self, gh):
        return LN.land(W.Writer(YW.REPO, gh), "good", self.PATH, self.NEW, HEADS[B.INTEGRATION], B.CHECK)

    def posts(self, gh, sent, route):
        return [(m, p) for m, p, _ in gh.requests[sent:] if m != "GET"].count(("POST", route))

    def test_a_standing_commit_with_no_pull_request_gets_one(self):
        gh, wr, repo = self.world()
        made = wr.commit_on("brain/c/good", HEADS[B.INTEGRATION], {self.PATH: self.NEW}, "candidate good")
        sent = len(gh.requests)
        out = self.land(gh)
        self.assertEqual((out["pull"], out["head_sha"]), (1, made["commit"]))
        self.assertEqual([self.posts(gh, sent, repo + r) for r in ("git/refs", "git/commits", "pulls", "check-runs")],
                         [0, 0, 1, 1])
        self.assertEqual(gh.refs[B.INTEGRATION], out["merge_sha"])
        self.assertEqual(gh.commits[out["merge_sha"]]["parents"], [HEADS[B.INTEGRATION], made["commit"]])
        self.assertEqual(gh.read_file(B.INTEGRATION, self.PATH), self.NEW)

    def test_a_standing_pull_request_that_is_open_is_merged_and_none_is_opened(self):
        gh, wr, repo = self.world()
        made = wr.commit_on("brain/c/good", HEADS[B.INTEGRATION], {self.PATH: self.NEW}, "candidate good")
        pull = wr.open_pull("brain/c/good", B.INTEGRATION, "candidate good")
        sent = len(gh.requests)
        out = self.land(gh)
        self.assertEqual((out["pull"], out["head_sha"], len(gh.pulls)), (pull, made["commit"], 1))
        self.assertEqual([self.posts(gh, sent, repo + r) for r in ("git/refs", "git/commits", "pulls", "check-runs")],
                         [0, 0, 0, 1])
        self.assertEqual(gh.refs[B.INTEGRATION], out["merge_sha"])

    CLOSED = "pulls?state=closed&head=acme:brain/c/good&base=brain/integration&per_page=100"

    def test_a_pull_request_closed_unmerged_ends_the_fix_with_nothing_written(self):
        """tohum/01b:75-80: one read, then ``pull_closed``; no second pull request, no object, no ref. With the
        candidate's commit standing, and with its branch gone."""
        for stands in (True, False):
            gh, wr, repo = self.world()
            wr.commit_on("brain/c/good", HEADS[B.INTEGRATION], {self.PATH: self.NEW}, "candidate good")
            closed = wr.open_pull("brain/c/good", B.INTEGRATION, "candidate good")
            gh.pulls[closed]["state"] = "closed"
            if not stands:
                del gh.refs["brain/c/good"]
            sent, refs, pulls = len(gh.requests), dict(gh.refs), copy.deepcopy(gh.pulls)
            writer = W.Writer(YW.REPO, gh)
            with self.assertRaises(W.Refused) as ctx:
                LN.land(writer, "good", self.PATH, self.NEW, HEADS[B.INTEGRATION], B.CHECK)
            self.assertEqual(ctx.exception.reasons, ["pull_closed"], stands)
            self.assertEqual([(m, p) for m, p, _ in gh.requests[sent:]], [("GET", repo + self.CLOSED)], stands)
            self.assertEqual((gh.refs, gh.pulls, gh.checks, writer.written), (refs, pulls, [], []), stands)

    def test_the_closed_pull_requests_are_read_first_and_only_the_branch_s_own_end_the_fix(self):
        """A closed pull request of another candidate's branch, one into another base and a merged one of this
        branch's name leave the landing as it was."""
        gh, wr, repo = self.world()
        gh.pulls[1] = {"base": B.INTEGRATION, "head": "brain/c/other", "state": "closed", "merged": False, "sha": "0" * 40}
        gh.pulls[2] = {"base": B.STATE, "head": "brain/c/good", "state": "closed", "merged": False, "sha": "0" * 40}
        gh.pulls[3] = {"base": B.INTEGRATION, "head": "brain/c/good", "state": "closed", "merged": True, "sha": "0" * 40}
        sent = len(gh.requests)
        out = self.land(gh)
        self.assertEqual(gh.requests[sent][:2], ("GET", repo + self.CLOSED))
        self.assertEqual([p for m, p, _ in gh.requests[sent:] if "?" in p], [repo + self.CLOSED])
        self.assertEqual((out["pull"], gh.pulls[4]["merged"], gh.refs[B.INTEGRATION]), (4, True, out["merge_sha"]))

    def test_a_plant_s_closed_pull_request_is_not_read(self):
        """A planted merge is no fix: a pull request closed from its branch does not stop it, and no list is read."""
        gh, wr, repo = self.world()
        gh.pulls[1] = {"base": B.INTEGRATION, "head": "brain/drill/9-1", "state": "closed", "merged": False,
                       "sha": "0" * 40}
        out = LN.plant(wr, "9-1", self.PATH, self.NEW, HEADS[B.INTEGRATION], B.CHECK)
        self.assertEqual((out["pull"], gh.refs[B.INTEGRATION]), (2, out["merge_sha"]))
        self.assertEqual([p for m, p, _ in gh.requests if "?" in p], [])

    def test_a_standing_branch_that_is_not_this_commit_ends_before_a_pull_request(self):
        gh, wr, repo = self.world()
        wr.commit_on("brain/c/good", HEADS[B.INTEGRATION], {self.PATH: b"let a = 2;\n"}, "candidate good")
        sent = len(gh.requests)
        with self.assertRaises(W.Refused) as ctx:
            self.land(gh)
        self.assertEqual(ctx.exception.reasons, ["branch_differs"])
        self.assertEqual([self.posts(gh, sent, repo + r) for r in ("git/refs", "git/commits", "pulls", "check-runs")],
                         [0, 0, 0, 0])
        self.assertEqual((gh.refs[B.INTEGRATION], gh.pulls), (HEADS[B.INTEGRATION], {}))

    def test_a_drill_s_plant_goes_the_same_way(self):
        """One sequence (``pull_merge``): a plant over an absent branch reads it, creates it and merges."""
        gh, wr, repo = self.world()
        out = LN.plant(wr, "9-1", self.PATH, self.NEW, HEADS[B.INTEGRATION], B.CHECK)
        self.assertEqual([(m, p) for m, p, _ in gh.requests[:2]],
                         [("GET", repo + "git/ref/heads/brain/drill/9-1"), ("POST", repo + "git/refs")])
        self.assertEqual((gh.refs["brain/drill/9-1"], gh.refs[B.INTEGRATION]), (out["head_sha"], out["merge_sha"]))
        self.assertEqual([p for m, p, _ in gh.requests if m == "GET" and p.endswith("/pulls")], [])  # nothing stood

    def test_a_drill_s_branch_that_stands_with_exactly_the_plant_is_taken_up(self):
        """``harness.revert_drill.run_drill`` names its branch by the commitment's cycle: a second one meets it."""
        gh, wr, repo = self.world()
        made = wr.commit_on("brain/drill/9-1", HEADS[B.INTEGRATION], {self.PATH: self.NEW}, LN.planted_title("9-1"))
        sent = len(gh.requests)
        out = LN.plant(W.Writer(YW.REPO, gh), "9-1", self.PATH, self.NEW, HEADS[B.INTEGRATION], B.CHECK)
        self.assertEqual((out["head_sha"], gh.commits[out["merge_sha"]]["parents"]),
                         (made["commit"], [HEADS[B.INTEGRATION], made["commit"]]))
        self.assertEqual([self.posts(gh, sent, repo + r) for r in ("git/refs", "git/commits", "pulls", "check-runs")],
                         [0, 0, 1, 1])


class Cause(unittest.TestCase):
    def test_each_rule_by_name(self):
        for reasons, want in ((["scope_violation"], "scope_violation"), (["manifest:pkg/package.json"], "scope_violation"),
                              (["tests_red"], "test_regression"), (["zero_tests"], "test_regression"),
                              (["ratchet_increase"], "lint_regression"), (["merge_paused"], "unknown"),
                              (["tests_red", "security_path:a"], "scope_violation"), ([], "unknown")):
            with self.subTest(reasons=reasons):
                self.assertEqual(EV.cause(reasons), want)

    def test_kos_reasons_and_look_alikes_are_unknown(self):
        for reason in ("kos:patch_does_not_apply", "kos:base_file_missing", "kos:tests_red", "manifest", "x:manifest",
                       "scope_violation:x"):
            with self.subTest(reason=reason):
                self.assertEqual(EV.cause([reason]), "unknown")

    def test_every_path_reason_of_diffguard_is_named(self):
        profile = {"security_paths": ["s/"], "excluded_dirs": ["e/"]}
        paths = ["/abs", "../up", "s/x.js", "e/x.js", "CLAUDE.md", ".github/w.yml", "package.json",
                 "yarn.lock", ".gitattributes", "out/x.js"]
        found = set()
        for path in paths:
            found.update(r.split(":", 1)[0] for r in G.path_reasons(path, [G.SYMLINK, G.SUBMODULE], profile,
                                                                     {"inputs": ["s/", "e/", "a/"]}))
        self.assertEqual(found, set(G.PATH_REASONS))


class Applied(unittest.TestCase):
    def setUp(self) -> None:
        self.tree = tempfile.mkdtemp(prefix="t-land-")
        self.addCleanup(shutil.rmtree, self.tree, ignore_errors=True)
        write_tree(self.tree, {"pkg/a.js": "var a = 1;\nvar b = 2;\n", "pkg/b.js": "var c = 3;\n"})

    def applied(self, patch: bytes) -> dict:
        return LN.applied(self.tree, patch.decode())

    def test_one_file(self):
        self.assertEqual(self.applied(diff("pkg/a.js", ["var a = 1;"], ["let a = 1;"])),
                         {"reasons": [], "path": "pkg/a.js", "content": b"let a = 1;\nvar b = 2;\n",
                          "hunks": [{"old_start": 1, "old_count": 1, "new_start": 1, "new_count": 1}]})

    def test_hunks_in_diff_order(self):
        """The ranges of every hunk of the one block, as their ``@@`` headers give them (a missing count is 1; an
        insertion's ``-a,0``), in diff order: the merge row's coverage record lists exactly these."""
        write_tree(self.tree, {"pkg/c.js": "".join("l%d\n" % i for i in range(1, 11))})
        patch = (b"diff --git a/pkg/c.js b/pkg/c.js\nindex 1111111..2222222 100644\n--- a/pkg/c.js\n+++ b/pkg/c.js\n"
                 b"@@ -2 +2 @@\n-l2\n+L2\n@@ -5,0 +6,2 @@\n+n1\n+n2\n@@ -8,2 +10,1 @@\n-l8\n-l9\n+L8\n")
        got = self.applied(patch)
        self.assertEqual((got["reasons"], got["content"]),
                         ([], b"l1\nL2\nl3\nl4\nl5\nn1\nn2\nl6\nl7\nL8\nl10\n"))
        self.assertEqual(got["hunks"], [{"old_start": 2, "old_count": 1, "new_start": 2, "new_count": 1},
                                        {"old_start": 5, "old_count": 0, "new_start": 6, "new_count": 2},
                                        {"old_start": 8, "old_count": 2, "new_start": 10, "new_count": 1}])

    def test_refusals(self):
        two = diff("pkg/a.js", ["var a = 1;"], ["let a = 1;"]) + diff("pkg/b.js", ["var c = 3;"], ["let c = 3;"])
        create = (b"diff --git a/pkg/n.js b/pkg/n.js\nnew file mode 100644\nindex 0000000..1111111\n--- /dev/null\n"
                  b"+++ b/pkg/n.js\n@@ -0,0 +1 @@\n+x\n")
        os.symlink("a.js", os.path.join(self.tree, "pkg", "l.js"))
        for patch, want in ((two, "diff_not_one_file"), (diff("pkg/z.js", ["x"], ["y"]), "base_file_missing"),
                            (diff("pkg/l.js", ["var a = 1;"], ["y"]), "base_file_missing"),
                            (diff("pkg/a.js", ["var zz = 9;"], ["y"]), "patch_does_not_apply"),
                            (create, "base_file_missing"), (b"not a diff\n", "diff_unusable")):
            with self.subTest(want=want):
                got = self.applied(patch)
                self.assertEqual((got["reasons"], got["content"], got["hunks"]), ([want], None, None))


if __name__ == "__main__":
    unittest.main()
