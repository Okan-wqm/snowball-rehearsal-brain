"""Test 49 (asama-0/09) and group ``refs`` (tohum/29d): ``target.write``, the one way to write to a target.

- the ref rule: every ref written is a valid branch under ``refs/heads/brain/``; ``main``, ``brain/``'s
  look-alikes and other ref spaces are refused, each git name rule with its own case;
- the route rule: only the listed REST and Git Data routes of the configured repository; the contents API,
  the ``merges`` endpoint, ref deletion, repository settings, GraphQL, another repository, a force update,
  a squash or rebase merge and a merge of a pull request the guard has not seen open on ``brain/`` refuse;
- the writer against an in-process GitHub (``fake_github``) with the target's rulesets: branch, commit,
  pull request, check, merge; every attempt on ``main`` is refused before it is sent and ``main`` never moves;
- the state commit (``commit_files``, MF10's writer): blobs and trees only for plain files at safe paths, one
  commit on the head the caller read, a fast-forward update; a moved head or a branch outside ``brain/`` is
  refused before any object is created;
- revert: the revert commit's tree is the merge's first parent's tree (not its own, not the second parent's),
  its parent is the head of the branch it is made onto, it lands on a ``brain/`` branch, and after the pull
  request and merge the branch holds that tree; a merge that is not the head, a commit that is not a merge,
  or a revert branch outside ``brain/`` is refused; with ``take_up`` (not the command line's revert, whose
  calls stay 29i's) a revert branch that already stands is taken up when its head is exactly that commit (tree
  and parents) and refused when it is anything else, and the open pull request
  of a standing branch is found among the pulls GitHub lists for its head (``target.write``, "Standing revert");
- a branch with one commit of files on a base (``commit_on``; ``target.write``, "Standing branch"): made when the
  branch is absent or stands at the base, taken up when its head is exactly that commit, refused when it is
  anything else;
- responses that do not say what was asked are errors; the HTTPS transport sends the token only to the API
  and follows no redirect;
- one way: no other module under ``referee/`` reaches the network or pushes with git;
- the command line (tohum/29i ``refs``): ``replay`` over a recorded API, each 29i case (revert first parent
  tree, refuse main, update never forces, prefix look-alike, ``..``, merge into main read then refused, pull
  request into main); outputs from the requests sent; exit 0 / 1 / 2, one JSON line.
"""

from __future__ import annotations

import ast
import io
import json
import os
import subprocess
import sys
import tempfile
import time
import unittest
import urllib.request
import urllib.response
from email.message import Message

REFEREE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, REFEREE)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from target import branches  # noqa: E402
from target import write as W  # noqa: E402
from fake_github import FakeGitHub  # noqa: E402

REPO = "acme/toy"
P = "/repos/acme/toy/"
A = "a" * 40
B = "b" * 40
GATE = branches.CHECK


def check(method, rest, body=None, pulls=None, prefix=P):
    return W.Guard(REPO, pulls).check(method, prefix + rest, body)


OPEN = {"base": "brain/integration", "head": "brain/c/1", "head_sha": A, "state": "open"}


class RefRule(unittest.TestCase):
    def test_brain_branches_are_writable(self):
        for ref in ("refs/heads/brain/integration", "refs/heads/brain/state", "refs/heads/brain/c/k0-17",
                    "refs/heads/brain/c/a.b_c-D9", "refs/heads/brain/c/x/y"):
            self.assertEqual(W.ref_reasons(ref), [], ref)

    def test_outside_brain(self):
        for ref in ("refs/heads/main", "refs/heads/master", "refs/heads/brain", "refs/heads/brainx/a",
                    "refs/heads/Brain/a", "refs/heads/BRAIN/a", "refs/tags/brain/a", "refs/brain/a",
                    "refs/pull/1/head", "brain/c/1", "heads/brain/c/1", " refs/heads/brain/c/1",
                    "refs/heads//brain/c/1", "refs/heads/x/brain/c/1", "", None, 7, ["refs/heads/brain/a"]):
            self.assertEqual(W.ref_reasons(ref), ["ref_outside_brain"], repr(ref))

    def test_git_name_rules(self):
        cases = {
            "empty component": "brain/", "double slash": "brain//a", "trailing slash": "brain/a/",
            "dot dot": "brain/a..b", "dot dot component": "brain/../main", "leading dot": "brain/.a",
            "lock": "brain/a.lock", "lock inner": "brain/a.lock/b", "trailing dot": "brain/a.",
            "colon": "brain/a:b", "tilde": "brain/a~1", "caret": "brain/a^", "space": "brain/a b",
            "backslash": "brain/a\\b", "at brace": "brain/a@{1}", "star": "brain/a*", "question": "brain/a?",
            "bracket": "brain/a[", "control": "brain/a\x01", "newline": "brain/a\n", "del": "brain/a\x7f",
            "non ascii": "brain/ç", "percent": "brain/a%2f", "plus": "brain/a+b",
        }
        for why, name in cases.items():
            self.assertEqual(W.ref_reasons("refs/heads/" + name), ["ref_invalid"], why)

    def test_cross_repository_head_is_refused(self):
        self.assertEqual(W.branch_reasons("evil:brain/c/1"), ["ref_outside_brain"])
        self.assertEqual(W.branch_reasons("brain:brain/c/1"), ["ref_outside_brain"])
        self.assertEqual(W.branch_reasons("brain/c:x"), ["ref_invalid"])


class RouteRule(unittest.TestCase):
    def test_allowed_routes(self):
        allowed = [
            ("GET", "git/ref/heads/main", None, []), ("GET", "git/ref/heads/brain/integration", None, []),
            ("GET", "git/commits/" + A, None, []), ("GET", "pulls/12", None, []),
            ("GET", "commits/%s/pulls" % A, None, []),
            ("POST", "git/refs", {"ref": "refs/heads/brain/c/1", "sha": A}, ["refs/heads/brain/c/1"]),
            ("PATCH", "git/refs/heads/brain/state", {"sha": A}, ["refs/heads/brain/state"]),
            ("PATCH", "git/refs/heads/brain/state", {"sha": A, "force": False}, ["refs/heads/brain/state"]),
            ("POST", "git/commits", {"message": "m", "tree": A, "parents": [B]}, []),
            ("POST", "git/commits", {"message": "m", "tree": A, "parents": [A, B]}, []),
            ("POST", "pulls", {"title": "t", "head": "brain/c/1", "base": "brain/integration"}, []),
            ("POST", "pulls", {"title": "t", "head": "brain/c/1", "base": "brain/integration", "body": ""}, []),
            ("POST", "check-runs", {"name": GATE, "head_sha": A, "status": "completed", "conclusion": "success"}, []),
            ("POST", "check-runs", {"name": GATE, "head_sha": A, "status": "completed", "conclusion": "failure",
                                    "output": {"title": "t", "summary": ""}}, []),
        ]
        for method, rest, body, refs in allowed:
            self.assertEqual(check(method, rest, body), ([], refs), (method, rest, body))
        self.assertEqual(check("PUT", "pulls/3/merge", {"sha": A, "merge_method": "merge"}, {3: OPEN}),
                         ([], ["refs/heads/brain/integration"]))

    def test_main_and_outside_brain_refused_on_every_writing_route(self):
        for ref in ("refs/heads/main", "refs/heads/release/1", "refs/tags/v1"):
            self.assertEqual(check("POST", "git/refs", {"ref": ref, "sha": A}), (["ref_outside_brain"], []))
        for name in ("main", "dev", "brainx"):
            self.assertEqual(check("PATCH", "git/refs/heads/" + name, {"sha": A}), (["ref_outside_brain"], []))
        for head, base in (("brain/c/1", "main"), ("main", "brain/integration"), ("feature", "dev")):
            reasons, _ = check("POST", "pulls", {"title": "t", "head": head, "base": base})
            self.assertEqual(reasons, ["ref_outside_brain"], (head, base))
        onto_main = dict(OPEN, base="main")
        self.assertEqual(check("PUT", "pulls/3/merge", {"sha": A, "merge_method": "merge"}, {3: onto_main}),
                         (["ref_outside_brain"], []))
        from_main = dict(OPEN, head="main")
        self.assertEqual(check("PUT", "pulls/3/merge", {"sha": A, "merge_method": "merge"}, {3: from_main}),
                         (["ref_outside_brain"], []))

    def test_routes_outside_the_list(self):
        refused = [
            ("PUT", "contents/src/a.js", {"message": "m", "content": "", "branch": "brain/c/1"}),
            ("POST", "merges", {"base": "brain/integration", "head": "brain/c/1"}),
            ("DELETE", "git/refs/heads/brain/c/1", None), ("DELETE", "git/refs/heads/brain/integration", None),
            ("PATCH", "pulls/3", {"base": "main"}), ("POST", "pulls/3/update-branch", {}),
            ("POST", "git/tags", {}), ("PUT", "branches/main/protection", {}), ("POST", "rulesets", {}),
            ("POST", "forks", {}), ("POST", "dispatches", {}), ("POST", "actions/workflows/x/dispatches", {}),
            ("GET", "contents/a", None), ("GET", "git/refs", None), ("HEAD", "pulls/3", None),
            ("POST", "git/ref/heads/brain/c/1", {"sha": A}), ("PATCH", "git/refs/brain/c/1", {"sha": A}),
            ("PUT", "pulls/0/merge", {"sha": A, "merge_method": "merge"}),
            ("PUT", "pulls/03/merge", {"sha": A, "merge_method": "merge"}),
        ]
        for method, rest, body in refused:
            self.assertEqual(check(method, rest, body, {3: OPEN}), (["route_not_allowed"], []), (method, rest))
        self.assertEqual(W.Guard(REPO).check("PATCH", "/repos/acme/toy", {"default_branch": "brain/x"}),
                         (["route_not_allowed"], []))
        self.assertEqual(W.Guard(REPO).check("POST", "/graphql", {"query": "mutation"}), (["route_not_allowed"], []))
        for other in ("/repos/acme/other/", "/repos/acme/toy2/", "/repos/acmex/toy/", "/repos/ACME/toy/",
                      "https://api.github.com/repos/acme/toy/", "/repos/acme/toy/../other/"):
            reasons, _ = W.Guard(REPO).check("POST", other + "git/refs", {"ref": "refs/heads/brain/c/1", "sha": A})
            self.assertEqual(reasons, ["route_not_allowed"], other)

    def test_path_shapes(self):
        body = {"ref": "refs/heads/brain/c/1", "sha": A}
        for rest in ("git/refs?x=1", "git/refs#x", "git/refs/", "git//refs", "git/%72efs", "git/refs ",
                     "git\\refs", "", "git/refs\n"):
            self.assertEqual(check("POST", rest, body), (["route_not_allowed"], []), repr(rest))
        self.assertEqual(check("PATCH", "git/refs/heads/brain/c/../../main", {"sha": A}), (["route_not_allowed"], []))
        self.assertEqual(check("GET", "git/ref/heads/brain/a..b"), (["route_not_allowed"], []))
        for name in ("brain/c/1?force=true", "brain/c/1#x", "brain/c/1/", "brain//c/1", "brain/c/%31", "brain/c/1 ",
                     "brain/c\\1"):
            self.assertEqual(check("PATCH", "git/refs/heads/" + name, {"sha": A}), (["route_not_allowed"], []), name)
        self.assertEqual(check("GET", "git/ref/heads/brain/a~1"), (["ref_invalid"], []))
        self.assertEqual(check("GET", "git/ref/heads/main", {"x": 1}), (["body_invalid"], []))
        for sha in (A.upper(), A[:7], A + "0" * 24):
            self.assertEqual(check("GET", "git/commits/" + sha), (["route_not_allowed"], []), sha)
            self.assertEqual(check("GET", "commits/%s/pulls" % sha), (["route_not_allowed"], []), sha)
        for rest in ("commits/%s" % A, "commits/%s/pulls?per_page=100" % A, "commits/%s/pulls/1" % A,
                     "commits/%s/comments" % A, "commits/brain/c/1/pulls", "git/commits/%s/pulls" % A, "pulls"):
            self.assertEqual(check("GET", rest), (["route_not_allowed"], []), rest)
        for method in ("POST", "PUT", "PATCH", "DELETE"):
            self.assertEqual(check(method, "commits/%s/pulls" % A, {}), (["route_not_allowed"], []), method)
        self.assertEqual(check("GET", "commits/%s/pulls" % A, {}), (["body_invalid"], []))

    def test_bodies(self):
        bad = [
            ("POST", "git/refs", {"ref": "refs/heads/brain/c/1"}), ("POST", "git/refs", {"ref": "refs/heads/brain/c/1",
                                                                                         "sha": A, "force": True}),
            ("POST", "git/refs", {"ref": "refs/heads/brain/c/1", "sha": A[:39]}), ("POST", "git/refs", None),
            ("POST", "git/refs", {"ref": "refs/heads/brain/c/1", "sha": A + "0"}),
            ("POST", "git/refs", {"ref": "refs/heads/brain/c/1", "sha": A + "0" * 24}),
            ("POST", "git/refs", [["ref", "refs/heads/brain/c/1"]]),
            ("PATCH", "git/refs/heads/brain/state", {"sha": A.upper()}),
            ("PATCH", "git/refs/heads/brain/state", {"sha": A, "ref": "refs/heads/main"}),
            ("POST", "git/commits", {"message": "m", "tree": A, "parents": [A, B, A]}),
            ("POST", "git/commits", {"message": "", "tree": A, "parents": [A]}),
            ("POST", "git/commits", {"message": "m", "tree": A, "parents": [A], "author": {}}),
            ("POST", "git/commits", {"message": "m", "tree": A, "parents": A}),
            ("POST", "git/commits", {"message": "m", "tree": A, "parents": [A.upper()]}),
            ("POST", "git/commits", {"message": "m", "tree": A, "parents": [B, A[:39]]}),
            ("POST", "pulls", {"title": "", "head": "brain/c/1", "base": "brain/integration"}),
            ("POST", "pulls", {"title": "t", "head": "brain/c/1", "base": "brain/integration", "draft": True}),
            ("POST", "pulls", {"title": "t", "head": "brain/c/1", "base": "brain/integration", "body": None}),
            ("POST", "pulls", {"title": "t", "head": "brain/c/1", "base": "brain/integration",
                               "maintainer_can_modify": True}),
            ("POST", "check-runs", {"name": GATE, "head_sha": A, "status": "in_progress", "conclusion": "success"}),
            ("POST", "check-runs", {"name": GATE, "head_sha": A, "status": "completed", "conclusion": "neutral"}),
            ("POST", "check-runs", {"name": "", "head_sha": A, "status": "completed", "conclusion": "success"}),
            ("POST", "check-runs", {"name": GATE, "head_sha": A[:39], "status": "completed", "conclusion": "success"}),
            ("POST", "check-runs", {"name": GATE, "head_sha": "main", "status": "completed", "conclusion": "success"}),
            ("POST", "check-runs", {"name": GATE, "head_sha": A, "status": "completed", "conclusion": "success",
                                    "output": {"title": "", "summary": ""}}),
            ("POST", "check-runs", {"name": GATE, "head_sha": A, "status": "completed", "conclusion": "success",
                                    "actions": []}),
            ("POST", "check-runs", {"name": GATE, "head_sha": A, "status": "completed", "conclusion": "success",
                                    "output": {"title": "t", "summary": "", "annotations": []}}),
            ("PUT", "pulls/3/merge", {"merge_method": "merge"}),
            ("PUT", "pulls/3/merge", {"sha": A.upper(), "merge_method": "merge"}),
            ("PUT", "pulls/3/merge", {"sha": A, "merge_method": "merge", "commit_message": "x"}),
        ]
        for method, rest, body in bad:
            self.assertEqual(check(method, rest, body, {3: OPEN}), (["body_invalid"], []), (method, rest, body))

    def test_force_update_refused(self):
        for force in (True, 1, "false", None):
            self.assertEqual(check("PATCH", "git/refs/heads/brain/state", {"sha": A, "force": force}),
                             (["force_update"], []), force)

    def test_merge_rules(self):
        body = {"sha": A, "merge_method": "merge"}
        for method in ("squash", "rebase", None):
            self.assertEqual(check("PUT", "pulls/3/merge", dict(body, merge_method=method), {3: OPEN}),
                             (["merge_method"], []))
        self.assertEqual(check("PUT", "pulls/3/merge", body), (["merge_unknown_pull"], []))
        self.assertEqual(check("PUT", "pulls/3/merge", body, {4: OPEN}), (["merge_unknown_pull"], []))
        self.assertEqual(check("PUT", "pulls/3/merge", body, {3: dict(OPEN, state="closed")}),
                         (["merge_not_open"], []))
        self.assertEqual(check("PUT", "pulls/3/merge", dict(body, sha=B), {3: OPEN}), (["merge_head_moved"], []))
        self.assertEqual(check("PUT", "pulls/3/merge", dict(body, commit_title=""), {3: OPEN}), (["body_invalid"], []))

    def test_observe_records_pulls_only_from_pull_responses(self):
        g = W.Guard(REPO)
        resp = {"number": 3, "state": "open", "base": {"ref": "brain/integration"},
                "head": {"ref": "brain/c/1", "sha": A}}
        g.observe("GET", P + "git/commits/" + A, resp)
        g.observe("GET", "/repos/acme/other/pulls/3", resp)
        self.assertEqual(g.pulls, {})
        with self.assertRaises(W.ApiError):
            g.observe("GET", P + "pulls/4", resp)
        g.observe("POST", P + "pulls", resp)  # a created pull is not a record: a merge reads it again
        g.observe("PATCH", P + "pulls/3", resp)  # only a read is
        self.assertEqual(g.pulls, {})
        for broken in ({}, dict(resp, number="3"), dict(resp, number=True), dict(resp, head={"ref": "brain/c/1"}),
                       dict(resp, head={"ref": "brain/c/1", "sha": A.upper()}),
                       dict(resp, head={"ref": "brain/c/1", "sha": None})):
            with self.assertRaises(W.ApiError):
                g.observe("GET", P + "pulls/3", broken)
        with self.assertRaises(W.ApiError):  # True == 1 in Python: a bool is not a number even where it would equal one
            g.observe("GET", P + "pulls/1", dict(resp, number=True))
        g.observe("GET", P + "pulls/3", resp)
        self.assertEqual(g.pulls[3]["base"], "brain/integration")
        g.observe("GET", P + "pulls/3", dict(resp, base={"ref": "main"}))
        self.assertEqual(g.check("PUT", P + "pulls/3/merge", {"sha": A, "merge_method": "merge"}),
                         (["ref_outside_brain"], []))

    def test_repo_must_be_one_name(self):
        for repo in ("acme", "acme/toy/x", "../toy", "acme/..", "", None, "acme/to y"):
            with self.assertRaises(W.Unusable):
                W.Guard(repo)


def world():
    """A target: ``main`` and ``brain/integration`` at the same commit, as activation cuts it."""
    gh = FakeGitHub(REPO)
    root = gh.seed_commit("t0")
    gh.refs["main"] = root
    gh.refs["brain/integration"] = root
    return gh, W.Writer(REPO, gh), root


def writes(gh):
    return [r for r in gh.requests if r[0] != "GET"]


def written_refs(gh):
    refs = []
    for method, path, body in writes(gh):
        if method == "POST" and path.endswith("/git/refs"):
            refs.append(body["ref"])
        elif method == "PATCH":
            refs.append("refs/heads/" + path.split("/git/refs/heads/", 1)[1])
        elif method == "PUT" and path.endswith("/merge"):
            refs.append("refs/heads/" + gh.pulls[int(path.split("/")[-2])]["base"])
    return refs


def candidate(gh, wr, cid="brain/c/1", tree="t1"):
    """A candidate commit on its own branch, the way the gate publishes one; returns (pull, head sha)."""
    base = wr.head("brain/integration")
    tree_sha = gh.commits[gh.seed_commit(tree)]["tree"]
    sha = wr.commit("candidate " + cid, tree_sha, [base])
    wr.create_branch(cid, sha)
    return wr.open_pull(cid, "brain/integration", "candidate " + cid), sha


class WriterLoop(unittest.TestCase):
    def test_branch_pull_check_merge(self):
        gh, wr, root = world()
        n, sha = candidate(gh, wr)
        wr.check(sha, GATE, "success", "criteria 1-8 hold")
        merged = wr.merge(n, sha)
        self.assertEqual(gh.refs["brain/integration"], merged)
        self.assertEqual(gh.commits[merged]["parents"], [root, sha])
        self.assertEqual(gh.commits[merged]["tree"], gh.commits[sha]["tree"])
        self.assertEqual(gh.refs["main"], root)
        self.assertEqual(written_refs(gh), ["refs/heads/brain/c/1", "refs/heads/brain/integration"])
        self.assertTrue(all(r.startswith("refs/heads/brain/") for r in written_refs(gh)))
        self.assertTrue(all(path.startswith(P) for _, path, _ in gh.requests))

    def test_the_ruleset_still_holds_without_the_check(self):
        gh, _, root = world()
        pauses = []
        wr = W.Writer(REPO, gh, pause=pauses.append)
        n, sha = candidate(gh, wr)
        with self.assertRaises(W.ApiError) as ctx:
            wr.merge(n, sha)
        self.assertEqual(ctx.exception.status, 405)
        self.assertIn("Required status check is expected", str(ctx.exception))
        self.assertEqual(self.pull_calls(gh, n), ["GET", "PUT"] * W.MERGE_SENDS)  # every send refused, then it ends
        self.assertEqual(pauses, [W.MERGE_RESEND_PAUSE_S] * (W.MERGE_SENDS - 1))
        self.assertEqual(gh.refs["brain/integration"], root)
        self.assertEqual(wr.written, ["refs/heads/brain/c/1"])

    def test_brain_state_update_is_a_fast_forward(self):
        gh, wr, root = world()
        state = gh.seed_commit("s0")
        wr.create_branch("brain/state", state)
        nxt = wr.commit("cycle 1", gh.commits[state]["tree"], [state])
        wr.update_branch("brain/state", nxt)
        self.assertEqual(gh.refs["brain/state"], nxt)
        self.assertEqual(writes(gh)[-1], ("PATCH", P + "git/refs/heads/brain/state", {"sha": nxt, "force": False}))
        with self.assertRaises(W.ApiError):  # a rewind is not a fast-forward and force is never sent
            wr.update_branch("brain/state", state)
        self.assertEqual(gh.refs["brain/state"], nxt)
        with self.assertRaises(W.ApiError):  # the integration branch takes no direct push
            wr.update_branch("brain/integration", nxt)

    def test_every_attempt_on_main_is_refused_before_it_is_sent(self):
        gh, wr, root = world()
        n, sha = candidate(gh, wr)
        gh.pulls[9] = {"base": "main", "head": "brain/c/1", "state": "open", "merged": False, "sha": sha}
        sent = len(gh.requests)
        attempts = [
            lambda: wr.create_branch("main", sha), lambda: wr.update_branch("main", sha),
            lambda: wr.create_branch("feature/x", sha), lambda: wr.open_pull("brain/c/1", "main", "t"),
            lambda: wr.open_pull("main", "brain/integration", "t"), lambda: wr.create_branch("brain/../main", sha),
        ]
        for attempt in attempts:
            with self.assertRaises(W.Refused):
                attempt()
        self.assertEqual(len(gh.requests), sent)
        wr.check(sha, GATE, "success")
        with self.assertRaises(W.Refused) as ctx:  # a pull onto main made by someone else: read, then refused
            wr.merge(9, sha)
        self.assertEqual(ctx.exception.reasons, ["ref_outside_brain"])
        self.assertEqual(gh.requests[-1][0], "GET")
        self.assertEqual(gh.refs["main"], root)
        self.assertNotIn(("PUT", P + "pulls/9/merge"), [(m, p) for m, p, _ in gh.requests])

    def test_a_pull_whose_base_changed_to_main_is_refused(self):
        gh, wr, root = world()
        n, sha = candidate(gh, wr)
        wr.check(sha, GATE, "success")
        gh.pulls[n]["base"] = "main"  # retargeted after it was opened
        with self.assertRaises(W.Refused):
            wr.merge(n, sha)
        self.assertEqual(gh.refs["main"], root)

    def test_a_head_that_moved_is_refused(self):
        gh, wr, _ = world()
        n, sha = candidate(gh, wr)
        wr.check(sha, GATE, "success")
        newer = gh.seed_commit("t9", [sha])
        gh.refs["brain/c/1"] = newer
        with self.assertRaises(W.Refused) as ctx:
            wr.merge(n, sha)
        self.assertEqual(ctx.exception.reasons, ["merge_head_moved"])

    def waiting(self, pending=None):
        """A candidate with a green check and a writer whose pauses are recorded, not slept."""
        gh, _, root = world()
        pauses = []
        wr = W.Writer(REPO, gh, pause=pauses.append)
        n, sha = candidate(gh, wr)
        wr.check(sha, GATE, "success")
        if pending is not None:
            gh.mergeable_pending[n] = pending
        return gh, wr, n, sha, pauses

    def pull_calls(self, gh, n):
        return [m for m, path, _ in gh.requests if path in (P + "pulls/%d" % n, P + "pulls/%d/merge" % n)]

    def test_a_merge_reads_again_while_mergeable_is_null(self):
        for nulls in (1, 3, W.MERGE_READS - 1):
            with self.subTest(nulls=nulls):
                gh, wr, n, sha, pauses = self.waiting(nulls)
                merged = wr.merge(n, sha)
                self.assertEqual(gh.refs["brain/integration"], merged)
                self.assertEqual(self.pull_calls(gh, n), ["GET"] * (nulls + 1) + ["PUT"])
                self.assertEqual(pauses, [W.MERGE_PAUSE_S] * nulls)

    def test_a_merge_is_sent_after_the_last_read_when_mergeable_stays_null(self):
        gh, wr, n, sha, pauses = self.waiting(W.MERGE_READS + 5)
        merged = wr.merge(n, sha)
        self.assertEqual(gh.refs["brain/integration"], merged)
        self.assertEqual(self.pull_calls(gh, n), ["GET"] * W.MERGE_READS + ["PUT"])
        self.assertEqual(pauses, [W.MERGE_PAUSE_S] * (W.MERGE_READS - 1))
        self.assertGreater(W.MERGE_READS, 1)
        self.assertGreater(W.MERGE_PAUSE_S, 0)

    def test_a_read_that_answers_mergeable_is_read_once(self):
        absent = object()
        for answer in (absent, True, False):
            with self.subTest(answer=answer):
                gh, wr, n, sha, pauses = self.waiting(0 if answer is True else None)

                def transport(method, path, body, gh=gh, answer=answer):
                    status, data = gh(method, path, body)
                    if answer is False and method == "GET" and path == P + "pulls/%d" % n:
                        data = dict(data, mergeable=False)
                    return status, data
                wr.transport = transport
                merged = wr.merge(n, sha)
                self.assertEqual(gh.refs["brain/integration"], merged)
                self.assertEqual(self.pull_calls(gh, n), ["GET", "PUT"])
                self.assertEqual(pauses, [])

    def test_a_merge_is_pinned_to_the_last_read(self):
        for given in (True, False):
            with self.subTest(head_sha_given=given):
                gh, wr, n, sha, pauses = self.waiting(2)
                newer = gh.seed_commit("t9", [sha])
                wr.check(newer, GATE, "success")

                def pause(seconds, gh=gh, newer=newer):  # the head moves while the writer waits
                    gh.refs["brain/c/1"] = newer
                wr.pause = pause
                if given:
                    with self.assertRaises(W.Refused) as ctx:
                        wr.merge(n, sha)
                    self.assertEqual(ctx.exception.reasons, ["merge_head_moved"])
                    self.assertEqual(self.pull_calls(gh, n), ["GET"] * 3)
                else:
                    merged = wr.merge(n)
                    self.assertEqual(gh.commits[merged]["parents"][1], newer)
                    self.assertEqual(gh.requests[-1][2]["sha"], newer)

    def test_a_pull_retargeted_to_main_while_the_merge_waits_is_refused(self):
        gh, wr, n, sha, pauses = self.waiting(2)
        root = gh.refs["main"]

        def pause(seconds):
            gh.pulls[n]["base"] = "main"
        wr.pause = pause
        with self.assertRaises(W.Refused) as ctx:
            wr.merge(n, sha)
        self.assertEqual(ctx.exception.reasons, ["ref_outside_brain"])
        self.assertEqual(self.pull_calls(gh, n), ["GET"] * 3)
        self.assertEqual(gh.refs["main"], root)

    def lagging(self, lag):
        """``waiting`` with a target that answers the next ``lag`` merges 405 although the check is there."""
        gh, wr, n, sha, pauses = self.waiting()
        gh.merge_lag[n] = lag
        return gh, wr, n, sha, pauses

    def merges(self, gh, n):
        return [body for m, path, body in gh.requests if (m, path) == ("PUT", P + "pulls/%d/merge" % n)]

    def test_a_merge_answered_405_is_sent_again_after_a_pause_and_a_read(self):
        for lag in (1, 2, W.MERGE_SENDS - 1):
            with self.subTest(lag=lag):
                gh, wr, n, sha, pauses = self.lagging(lag)
                root = gh.refs["brain/integration"]
                merged = wr.merge(n, sha)
                self.assertEqual(gh.refs["brain/integration"], merged)
                self.assertEqual(gh.commits[merged]["parents"], [root, sha])
                self.assertEqual(self.pull_calls(gh, n), ["GET", "PUT"] * (lag + 1))
                self.assertEqual(pauses, [W.MERGE_RESEND_PAUSE_S] * lag)
                self.assertEqual(self.merges(gh, n), [{"sha": sha, "merge_method": "merge"}] * (lag + 1))
                self.assertEqual(wr.written.count("refs/heads/brain/integration"), 1)

    def test_a_merge_answered_405_every_time_ends_after_the_last_send(self):
        for lag in (W.MERGE_SENDS, W.MERGE_SENDS + 4):
            with self.subTest(lag=lag):
                gh, wr, n, sha, pauses = self.lagging(lag)
                root = gh.refs["brain/integration"]
                with self.assertRaises(W.ApiError) as ctx:
                    wr.merge(n, sha)
                self.assertEqual(ctx.exception.status, 405)
                self.assertEqual(self.pull_calls(gh, n), ["GET", "PUT"] * W.MERGE_SENDS)
                self.assertEqual(pauses, [W.MERGE_RESEND_PAUSE_S] * (W.MERGE_SENDS - 1))
                self.assertEqual(gh.refs["brain/integration"], root)
                self.assertNotIn("refs/heads/brain/integration", wr.written)
        self.assertGreater(W.MERGE_SENDS, 1)
        self.assertGreater(W.MERGE_RESEND_PAUSE_S, 0)

    def test_merge_sends_names_each_pull_s_sends_in_the_order_of_the_first(self):
        """``Writer.merge_sends``: the ``PUT``s of each pull request's merge this writer sent, whatever each was
        answered (405, the merge, no answer), in the order of the first send; no other request counts."""
        gh, wr, n, sha, pauses = self.lagging(W.MERGE_SENDS + 4)
        self.assertEqual(wr.merge_sends(), [])  # a pull request opened, checked and read is no send
        with self.assertRaises(W.ApiError):
            wr.merge(n, sha)
        self.assertEqual(wr.merge_sends(), [{"pull": n, "sends": W.MERGE_SENDS}])
        gh.merge_lag[n] = 0
        second, other = candidate(gh, wr, cid="brain/c/2", tree="t2")
        wr.check(other, GATE, "success")
        gh.merge_lag[second] = 1
        wr.merge(second, other)
        self.assertEqual(wr.merge_sends(), [{"pull": n, "sends": W.MERGE_SENDS}, {"pull": second, "sends": 2}])
        late = W.Writer(REPO, gh, pause=pauses.append)  # a writer whose first send is the higher number's
        third, third_sha = candidate(gh, late, cid="brain/c/3", tree="t3")
        late.check(third_sha, GATE, "success")
        late.merge(third, third_sha)
        with self.assertRaises(W.ApiError):  # the first pull again: no longer mergeable on the moved base or merged
            late.merge(n, sha)
        self.assertGreater(third, n)
        self.assertEqual([s["pull"] for s in late.merge_sends()], [third, n])
        answer = wr.transport

        def silent(method, path, body):
            if method == "PUT":
                raise OSError("timed out")
            return answer(method, path, body)
        wr.transport = silent
        with self.assertRaises(W.ApiError):
            wr.merge(n, sha)
        self.assertEqual(wr.merge_sends(), [{"pull": n, "sends": W.MERGE_SENDS + 1}, {"pull": second, "sends": 2}])
        self.assertEqual(W.Writer(REPO, gh).merge_sends(), [])  # another writer's sends are not this one's

    def test_a_merge_refused_with_another_status_is_not_sent_again(self):
        for status in (403, 404, 409, 422, 500, 502, None):
            with self.subTest(status=status):
                gh, wr, n, sha, pauses = self.waiting()
                gh.overrides[("PUT", P + "pulls/%d/merge" % n)] = (status, {"message": "no"})
                with self.assertRaises(W.ApiError) as ctx:
                    wr.merge(n, sha)
                self.assertEqual(ctx.exception.status, status)
                self.assertEqual(self.pull_calls(gh, n), ["GET", "PUT"])
                self.assertEqual(pauses, [])

    def test_a_merge_is_not_sent_again_to_a_pull_that_closed_or_moved(self):
        def close(gh, n, sha):
            gh.pulls[n]["state"] = "closed"

        def move(gh, n, sha):
            newer = gh.seed_commit("t9", [sha])
            gh.checks.append({"head_sha": newer, "name": GATE, "conclusion": "success"})
            gh.refs["brain/c/1"] = newer

        for change in (close, move):
            with self.subTest(change=change.__name__):
                gh, wr, n, sha, pauses = self.lagging(1)
                root = gh.refs["brain/integration"]
                wr.pause = lambda seconds, gh=gh, n=n, sha=sha, change=change: change(gh, n, sha)
                with self.assertRaises(W.ApiError) as ctx:
                    wr.merge(n, sha)
                self.assertEqual(ctx.exception.status, 405)  # the refusal GitHub gave, not a new one
                self.assertIn("Required status check is expected", str(ctx.exception))
                self.assertEqual(self.pull_calls(gh, n), ["GET", "PUT", "GET"])
                self.assertEqual(gh.refs["brain/integration"], root)

    def test_a_pull_retargeted_to_main_before_a_merge_is_sent_again_is_refused(self):
        gh, wr, n, sha, pauses = self.lagging(1)
        root = gh.refs["main"]

        def pause(seconds):
            gh.pulls[n]["base"] = "main"
        wr.pause = pause
        with self.assertRaises(W.Refused) as ctx:
            wr.merge(n, sha)
        self.assertEqual(ctx.exception.reasons, ["ref_outside_brain"])
        self.assertEqual(self.pull_calls(gh, n), ["GET", "PUT", "GET"])
        self.assertEqual(gh.refs["main"], root)

    def test_a_read_that_fails_before_a_merge_is_sent_again_raises_its_own_error(self):
        gh, wr, n, sha, pauses = self.lagging(1)

        def pause(seconds):
            gh.overrides[("GET", P + "pulls/%d" % n)] = (502, {"message": "bad gateway"})
        wr.pause = pause
        with self.assertRaises(W.ApiError) as ctx:
            wr.merge(n, sha)
        self.assertEqual(ctx.exception.status, 502)
        self.assertEqual(self.pull_calls(gh, n), ["GET", "PUT", "GET"])

    def test_the_pause_is_the_clock_unless_one_is_given(self):
        self.assertIs(W.Writer(REPO, W.Replay({})).pause, time.sleep)

    def test_responses_that_do_not_answer_the_question(self):
        gh, wr, root = world()
        gh.overrides[("GET", P + "git/ref/heads/brain/integration")] = (
            200, {"ref": "refs/heads/brain/integration-old", "object": {"sha": root}})
        with self.assertRaises(W.ApiError):
            wr.head("brain/integration")
        gh.overrides[("GET", P + "git/commits/" + root)] = (200, {"sha": A, "tree": {"sha": B}, "parents": []})
        with self.assertRaises(W.ApiError):
            wr.read_commit(root)
        gh.overrides[("GET", P + "git/ref/heads/main")] = (404, {"message": "Not Found"})
        with self.assertRaises(W.ApiError):
            wr.head("main")
        for sha in ("x", A.upper(), None):
            gh.overrides[("GET", P + "git/ref/heads/brain/state")] = (
                200, {"ref": "refs/heads/brain/state", "object": {"sha": sha}})
            with self.assertRaises(W.ApiError):
                wr.head("brain/state")
        for status in (199, 300, 302, 304, "200", None):  # only a 2xx answer is a success
            gh.overrides[("GET", P + "git/ref/heads/brain/integration")] = (
                status, {"ref": "refs/heads/brain/integration", "object": {"sha": root}})
            with self.assertRaises(W.ApiError) as ctx:
                wr.head("brain/integration")
            self.assertEqual(ctx.exception.status, status)
        gh.overrides[("POST", P + "git/commits")] = (201, {"sha": "x"})
        with self.assertRaises(W.ApiError):
            wr.commit("m", gh.commits[root]["tree"], [root])

    def test_a_merge_response_that_did_not_land(self):
        gh, wr, root = world()
        n, sha = candidate(gh, wr)
        wr.check(sha, GATE, "success")
        for answer in ({"merged": True}, {"merged": True, "sha": "x"}, {"merged": "true", "sha": B}, None):
            gh.overrides[("PUT", P + "pulls/%d/merge" % n)] = (200, answer)
            with self.assertRaises(W.ApiError):
                wr.merge(n, sha)
        del gh.overrides[("PUT", P + "pulls/%d/merge" % n)]

        def unmerged(method, path, body):  # the merge lands but the response says it did not
            status, data = gh(method, path, body)
            return (status, dict(data, merged=False)) if method == "PUT" else (status, data)
        with self.assertRaises(W.ApiError):
            W.Writer(REPO, unmerged).merge(n, sha)

    def test_a_pull_number_is_an_int_not_a_bool(self):
        gh, wr, root = world()
        gh.refs["brain/c/1"] = root
        for number, want in ((5, 5), (True, None), ("5", None), (None, None)):
            gh.overrides[("POST", P + "pulls")] = (201, {"number": number})
            self.assertIs(wr.open_pull("brain/c/1", "brain/integration", "t"), want, number)

    def test_a_pull_created_elsewhere(self):
        gh, wr, root = world()
        gh.refs["brain/c/1"] = root
        gh.overrides[("POST", P + "pulls")] = (201, {"number": 5, "state": "open", "base": {"ref": "brain/other"},
                                                     "head": {"ref": "brain/c/1", "sha": root}})
        with self.assertRaises(W.ApiError):
            wr.open_pull("brain/c/1", "brain/integration", "t")


class NoAnswer(unittest.TestCase):
    def test_a_transport_that_gives_no_answer_is_an_api_error_naming_no_ref(self):
        """A timeout or a broken connection is the API's failure with no status; the request stays in ``sent`` and
        its refs are not ``written`` (whether GitHub carried it out is not known)."""
        import http.client
        for fault, said in ((TimeoutError("timed out"), "TimeoutError"),
                            (ConnectionResetError(104, "Connection reset by peer"), "Connection reset by peer"),
                            (http.client.IncompleteRead(b""), "IncompleteRead")):
            with self.subTest(fault=said):
                gh, wr, root = world()

                def transport(method, path, body, fault=fault):
                    if method == "POST":
                        raise fault
                    return gh(method, path, body)

                wr.transport = transport
                with self.assertRaises(W.ApiError) as ctx:
                    wr.create_branch("brain/c/1", root)
                self.assertEqual((ctx.exception.status, str(ctx.exception)),
                                 (None, "None: POST %sgit/refs: %s" % (P, said)))
                self.assertEqual((wr.written, [m for m, _, _ in wr.sent if m != "GET"]), ([], ["POST"]))


class StateCommit(unittest.TestCase):
    """``POST git/blobs`` and ``git/trees`` (plain files only) and ``commit_files``, the state commit."""

    def test_object_routes(self):
        tree = {"base_tree": A, "tree": [{"path": "state/ledger.jsonl", "mode": "100644", "type": "blob", "sha": B}]}
        self.assertEqual(check("POST", "git/blobs", {"content": "eyJhIjoxfQo=", "encoding": "base64"}), ([], []))
        self.assertEqual(check("POST", "git/blobs", {"content": "", "encoding": "base64"}), ([], []))
        self.assertEqual(check("POST", "git/trees", tree), ([], []))
        entry = tree["tree"][0]
        bad = [
            {"content": "x", "encoding": "utf-8"}, {"content": "eyJhIjoxfQo=", "encoding": "utf-8"},
            {"content": "eyJhIjoxfQo", "encoding": "base64"},
            {"content": "ey JhIjoxfQo=", "encoding": "base64"}, {"content": "eyJhIjoxfQp=", "encoding": "base64"},
            {"content": "eyJhIjoxfQo="}, {"content": 1, "encoding": "base64"},
            {"content": "", "encoding": "base64", "sha": A},
        ]
        for body in bad:
            self.assertEqual(check("POST", "git/blobs", body), (["body_invalid"], []), body)
        bad_entries = [dict(entry, mode=m) for m in ("100755", "120000", "160000", "040000")]
        bad_entries += [dict(entry, type=t) for t in ("tree", "commit")]
        bad_entries += [dict(entry, path=x) for x in (
            "", "/abs", "a//b", "a/", "./a", "a/./b", "../a", "a/../b", ".git/config", "x/.GIT/hooks/a", ".Git",
            "a b", "a\\b", "a\nb", "ü", "a+b", 7)]
        bad_entries += [dict(entry, sha=A.upper()), dict(entry, content="x"), {k: v for k, v in entry.items() if k != "sha"}]
        for e in bad_entries:
            self.assertEqual(check("POST", "git/trees", {"base_tree": A, "tree": [e]}), (["body_invalid"], []), e)
        for body in ({"base_tree": A, "tree": []}, {"tree": []}, {"base_tree": None, "tree": [entry]},
                     {"base_tree": A[:39], "tree": [entry]}, {"tree": [dict(entry, mode="120000")]},
                     {"base_tree": A, "tree": [entry, dict(entry, sha=A)]}, {"base_tree": A, "tree": entry},
                     dict(tree, extra=1)):
            self.assertEqual(check("POST", "git/trees", body), (["body_invalid"], []), body)
        self.assertEqual(check("POST", "git/trees", {"base_tree": A, "tree": [entry, dict(entry, path="b/.gitkeep")]}),
                         ([], []))
        # no base_tree: a tree of only these entries, the orphan brain/state's root (tohum/01a); writes no ref
        self.assertEqual(check("POST", "git/trees", {"tree": [entry]}), ([], []))
        self.assertEqual(check("POST", "git/commits", {"message": "m", "tree": A, "parents": []}), ([], []))

    def state(self):
        gh, wr, root = world()
        state = gh.seed_commit("s0", files={"keep.txt": b"k\n", "ledger.jsonl": b"old\n"})
        gh.refs["brain/state"] = state
        return gh, wr, state

    def test_one_commit_on_the_read_head(self):
        gh, wr, state = self.state()
        before = len(gh.requests)
        sha = wr.commit_files("brain/state", state, {"ledger.jsonl": b"old\nnew\n"}, "cycle 1")
        self.assertEqual(gh.refs["brain/state"], sha)
        self.assertEqual(gh.commits[sha]["parents"], [state])
        self.assertEqual(gh.read_file("brain/state", "ledger.jsonl"), b"old\nnew\n")
        self.assertEqual(gh.read_file("brain/state", "keep.txt"), b"k\n")  # the head's tree is the base
        sent = [(m, path[len(P):]) for m, path, _ in gh.requests[before:]]
        self.assertEqual(sent, [("GET", "git/ref/heads/brain/state"), ("GET", "git/commits/" + state),
                                ("POST", "git/blobs"), ("POST", "git/trees"), ("POST", "git/commits"),
                                ("PATCH", "git/refs/heads/brain/state")])
        self.assertEqual(gh.requests[-1][2], {"sha": sha, "force": False})
        self.assertEqual(wr.written, ["refs/heads/brain/state"])
        self.assertEqual(gh.refs["main"], gh.refs["brain/integration"])

    def test_a_moved_head_is_refused_before_any_object(self):
        gh, wr, state = self.state()
        moved = gh.seed_commit("s1", [state])
        gh.refs["brain/state"] = moved
        before = len(gh.requests)
        with self.assertRaises(W.Refused) as ctx:
            wr.commit_files("brain/state", state, {"ledger.jsonl": b"x\n"}, "cycle 1")
        self.assertEqual(ctx.exception.reasons, ["state_head_moved"])
        self.assertEqual([r[0] for r in gh.requests[before:]], ["GET"])
        self.assertEqual(gh.refs["brain/state"], moved)

    def test_outside_brain_and_bad_paths_are_refused_before_sending(self):
        gh, wr, state = self.state()
        gh.refs["main"] = state
        before = len(gh.requests)
        for branch in ("main", "brainx/state", "brain/../main"):
            with self.assertRaises(W.Refused):
                wr.commit_files(branch, state, {"ledger.jsonl": b"x\n"}, "m")
        self.assertEqual(gh.requests[before:], [])
        with self.assertRaises(W.Refused) as ctx:
            wr.commit_files("brain/state", state, {".git/hooks/post-checkout": b"x"}, "m")
        self.assertEqual(ctx.exception.reasons, ["body_invalid"])
        self.assertNotIn("POST", [r[0] for r in gh.requests[before:] if r[1].endswith("git/trees")])
        self.assertEqual(gh.refs["brain/state"], state)

    def test_responses_without_a_sha(self):
        for route in ("git/blobs", "git/trees"):
            gh, wr, state = self.state()
            gh.overrides[("POST", P + route)] = (201, {"sha": None})
            with self.assertRaises(W.ApiError):
                wr.commit_files("brain/state", state, {"ledger.jsonl": b"x\n"}, "m")
            self.assertEqual(gh.refs["brain/state"], state)

    def test_orphan_holds_only_its_files_and_has_no_parent(self):
        gh, wr, root = world()
        before = len(gh.requests)
        sha = wr.open_orphan("brain/state", {"ledger.jsonl": b"g\n", "chain/root.jsonl": b"r\n"}, "genesis")
        self.assertEqual(gh.refs["brain/state"], sha)
        self.assertEqual(gh.commits[sha]["parents"], [])
        self.assertEqual(gh.trees[gh.commits[sha]["tree"]].keys(), {"ledger.jsonl", "chain/root.jsonl"})
        self.assertEqual(gh.read_file("brain/state", "chain/root.jsonl"), b"r\n")
        sent = [(m, path[len(P):]) for m, path, _ in gh.requests[before:]]
        self.assertEqual(sent, [("GET", "git/ref/heads/brain/state"), ("POST", "git/blobs"), ("POST", "git/blobs"),
                                ("POST", "git/trees"), ("POST", "git/commits"), ("POST", "git/refs")])
        self.assertNotIn("base_tree", gh.requests[before + 3][2])
        self.assertEqual(wr.written, ["refs/heads/brain/state"])

    def test_orphan_over_an_existing_branch_is_refused_before_any_object(self):
        gh, wr, state = self.state()
        before = len(gh.requests)
        with self.assertRaises(W.Refused) as ctx:
            wr.open_orphan("brain/state", {"ledger.jsonl": b"x\n"}, "genesis")
        self.assertEqual(ctx.exception.reasons, ["branch_exists"])
        self.assertEqual([r[0] for r in gh.requests[before:]], ["GET"])
        self.assertEqual(gh.refs["brain/state"], state)
        for branch in ("main", "brain/../main", "Brain/state"):
            with self.assertRaises(W.Refused):
                wr.open_orphan(branch, {"ledger.jsonl": b"x\n"}, "genesis")
        with self.assertRaises(W.Unusable):
            wr.open_orphan("brain/other", {}, "genesis")
        self.assertEqual([r[0] for r in gh.requests[before:]], ["GET"])

    def test_exists_reads_404_as_absent_and_raises_other_errors(self):
        gh, wr, state = self.state()
        self.assertTrue(wr.exists("brain/state"))
        self.assertFalse(wr.exists("brain/none"))
        gh.overrides[("GET", P + "git/ref/heads/brain/x")] = (500, {})
        with self.assertRaises(W.ApiError):
            wr.exists("brain/x")


class Revert(unittest.TestCase):
    def merged(self):
        gh, wr, root = world()
        n, sha = candidate(gh, wr)
        wr.check(sha, GATE, "success")
        return gh, wr, root, wr.merge(n, sha)

    def test_revert_tree_is_the_first_parents_tree(self):
        gh, wr, root, merge = self.merged()
        sent = len(wr.sent)
        out = wr.revert(merge, "brain/integration", "brain/c/revert-1", "revert: test_regression")
        first, second = gh.commits[merge]["parents"]
        self.assertNotEqual(gh.commits[first]["tree"], gh.commits[merge]["tree"])
        self.assertEqual(out["tree"], gh.commits[first]["tree"])
        self.assertNotIn(out["tree"], (gh.commits[merge]["tree"], gh.commits[second]["tree"]))
        self.assertEqual(gh.commits[out["commit"]], {"tree": gh.commits[first]["tree"], "parents": [merge],
                                                     "message": "revert: test_regression"})
        self.assertEqual([(m, p) for m, p, _ in wr.sent[sent:]], [
            ("GET", P + "git/commits/" + merge), ("GET", P + "git/commits/" + first),
            ("GET", P + "git/ref/heads/brain/integration"), ("POST", P + "git/commits"), ("POST", P + "git/refs")])
        self.assertIs(out["standing"], False)
        self.assertEqual(gh.refs["brain/c/revert-1"], out["commit"])
        self.assertEqual(gh.refs["brain/integration"], merge)  # the revert is a branch, not a push
        n = wr.open_pull("brain/c/revert-1", "brain/integration", "revert: test_regression")
        wr.check(out["commit"], GATE, "success")
        reverted = wr.merge(n, out["commit"])
        self.assertEqual(gh.commits[reverted]["tree"], gh.commits[root]["tree"])
        self.assertEqual(gh.commits[reverted]["parents"], [merge, out["commit"]])
        self.assertEqual(gh.refs["main"], root)
        self.assertTrue(all(r.startswith("refs/heads/brain/") for r in written_refs(gh)))
        self.assertEqual(wr.written, written_refs(gh))

    def test_only_the_head_is_reverted(self):
        gh, wr, root, merge = self.merged()
        n, sha = candidate(gh, wr, "brain/c/2", "t2")
        wr.check(sha, GATE, "success")
        wr.merge(n, sha)
        sent = len(writes(gh))
        with self.assertRaises(W.Refused) as ctx:
            wr.revert(merge, "brain/integration", "brain/c/revert-1", "revert")
        self.assertEqual(ctx.exception.reasons, ["revert_not_head"])
        self.assertEqual(len(writes(gh)), sent)

    def test_only_a_merge_is_reverted(self):
        gh, wr, root = world()
        gh.direct_push_denied = set()
        child = wr.commit("plain", gh.commits[root]["tree"], [root])
        wr.update_branch("brain/integration", child)
        sent = len(writes(gh))
        with self.assertRaises(W.Refused) as ctx:
            wr.revert(child, "brain/integration", "brain/c/revert-1", "revert")
        self.assertEqual(ctx.exception.reasons, ["revert_not_merge"])
        self.assertEqual(len(writes(gh)), sent)

    def test_revert_branch_outside_brain_is_refused_before_any_call(self):
        gh, wr, root, merge = self.merged()
        sent = len(gh.requests)
        for branch in ("main", "brain", "brain/../main"):
            with self.assertRaises(W.Refused):
                wr.revert(merge, "brain/integration", branch, "revert")
        self.assertEqual(len(gh.requests), sent)

    def test_a_standing_revert_branch_with_exactly_that_commit_is_taken_up(self):
        """"Standing revert" rules 1 and 2: the second revert of one merge, by a writer that made nothing of the
        first (the next cycle's), creates no object and no ref and names the standing head."""
        gh, wr, root, merge = self.merged()
        first = wr.revert(merge, "brain/integration", "brain/c/revert-1", "revert: lint_regression")
        sent = len(gh.requests)
        again = W.Writer(REPO, gh)
        out = again.revert(merge, "brain/integration", "brain/c/revert-1", "revert: test_regression", take_up=True)
        self.assertEqual(out, dict(first, standing=True))
        self.assertEqual(gh.requests[sent:], [
            ("GET", P + "git/commits/" + merge, None), ("GET", P + "git/commits/" + gh.commits[merge]["parents"][0], None),
            ("GET", P + "git/ref/heads/brain/integration", None), ("GET", P + "git/ref/heads/brain/c/revert-1", None),
            ("GET", P + "git/commits/" + first["commit"], None)])
        self.assertEqual(again.written, [])
        self.assertEqual(gh.refs["brain/c/revert-1"], first["commit"])
        self.assertEqual(gh.commits[first["commit"]]["message"], "revert: lint_regression")  # not compared, not remade

    def test_a_revert_that_takes_up_makes_a_branch_that_is_absent(self):
        gh, wr, root, merge = self.merged()
        sent = len(wr.sent)
        out = wr.revert(merge, "brain/integration", "brain/c/revert-1", "revert", take_up=True)
        self.assertEqual([(m, p) for m, p, _ in wr.sent[sent:]][2:], [
            ("GET", P + "git/ref/heads/brain/integration"), ("GET", P + "git/ref/heads/brain/c/revert-1"),
            ("POST", P + "git/commits"), ("POST", P + "git/refs")])
        self.assertIs(out["standing"], False)
        self.assertEqual((gh.refs["brain/c/revert-1"], gh.commits[out["commit"]]["parents"]), (out["commit"], [merge]))

    def test_a_revert_that_does_not_take_up_meets_github_s_refusal(self):
        """Without ``take_up`` (the default): the branch is not read and a standing one is GitHub's 422."""
        gh, wr, root, merge = self.merged()
        wr.revert(merge, "brain/integration", "brain/c/revert-1", "revert")
        again = W.Writer(REPO, gh)
        with self.assertRaises(W.ApiError) as ctx:
            again.revert(merge, "brain/integration", "brain/c/revert-1", "revert")
        self.assertEqual(ctx.exception.status, 422)
        self.assertEqual([(m, p) for m, p, _ in again.sent][3:], [("POST", P + "git/commits"), ("POST", P + "git/refs")])

    def test_a_standing_revert_branch_with_anything_else_is_refused(self):
        gh, wr, root, merge = self.merged()
        first_parent, second = gh.commits[merge]["parents"]
        right, other = gh.commits[first_parent]["tree"], gh.commits[merge]["tree"]
        for n, (tree, parents) in enumerate(((other, [merge]), (right, [first_parent]), (right, [merge, second]),
                                             (right, []))):
            branch = "brain/c/revert-%d" % n
            wr.create_branch(branch, wr.commit("revert: test_regression", tree, parents))
            again = W.Writer(REPO, gh)
            sent = len(writes(gh))
            with self.assertRaises(W.Refused) as ctx:
                again.revert(merge, "brain/integration", branch, "revert: test_regression", take_up=True)
            self.assertEqual(ctx.exception.reasons, ["revert_branch_differs"], (tree, parents))
            self.assertEqual((len(writes(gh)), again.written), (sent, []))

    def test_a_revert_branch_that_does_not_read_is_absent_only_on_404(self):
        gh, wr, root, merge = self.merged()
        sent = len(writes(gh))
        for status in (500, 403):
            gh.overrides[("GET", P + "git/ref/heads/brain/c/revert-1")] = (status, {})
            with self.assertRaises(W.ApiError) as ctx:
                wr.revert(merge, "brain/integration", "brain/c/revert-1", "revert", take_up=True)
            self.assertEqual(ctx.exception.status, status)
        self.assertEqual(len(writes(gh)), sent)

    def test_the_merge_must_still_be_the_head_over_a_standing_branch(self):
        """The head rule is read before the branch: a standing revert of a merge that is no longer the head is
        ``revert_not_head`` (as the module states for a standing branch whose pull was merged), not taken up."""
        gh, wr, root, merge = self.merged()
        done = wr.revert(merge, "brain/integration", "brain/c/revert-1", "revert")
        n = wr.open_pull("brain/c/revert-1", "brain/integration", "revert")
        wr.check(done["commit"], GATE, "success")
        wr.merge(n, done["commit"])
        with self.assertRaises(W.Refused) as ctx:
            W.Writer(REPO, gh).revert(merge, "brain/integration", "brain/c/revert-1", "revert", take_up=True)
        self.assertEqual(ctx.exception.reasons, ["revert_not_head"])

    def pull_item(self, number=7, state="open", head="brain/c/revert-1", base="brain/integration", sha=A):
        return {"number": number, "state": state, "base": {"ref": base}, "head": {"ref": head, "sha": sha}}

    def standing_pull(self, answer, status=200):
        gh, wr, root = world()
        gh.overrides[("GET", P + "commits/%s/pulls" % A)] = (status, answer)
        return wr, lambda: wr.standing_pull("brain/c/revert-1", "brain/integration", A)

    def test_standing_pull_is_the_one_open_pull_of_that_head_base_and_sha(self):
        """"Standing revert" rule 3, over answers a test writes (each filter alone)."""
        item = self.pull_item
        others = [item(1, state="closed"), item(2, base="brain/state"), item(3, head="brain/c/revert-2"),
                  item(4, sha=B), item(5, base="main")]
        for answer, want in (([], None), (others, None), ([item()], 7), (others + [item(9)], 9),
                             ([item(9)] + others, 9)):
            wr, ask = self.standing_pull(answer)
            self.assertEqual(ask(), want, answer)
            self.assertEqual(wr.sent, [("GET", P + "commits/%s/pulls" % A, None)])
            self.assertEqual(wr.guard.pulls, {})  # not a pull the guard has seen: a merge reads it itself
            with self.assertRaises(W.Refused) as ctx:
                wr._call("PUT", "pulls/9/merge", {"sha": A, "merge_method": "merge"})
            self.assertEqual(ctx.exception.reasons, ["merge_unknown_pull"])

    def test_standing_pull_answers_that_are_errors(self):
        item = self.pull_item
        broken = dict(item(), head={"ref": "brain/c/revert-1"})
        for answer in ([item(7), item(8)], {"number": 7}, None, "x", [item(1, state="closed"), broken], [None],
                       [dict(item(), number="7")]):
            wr, ask = self.standing_pull(answer)
            with self.assertRaises(W.ApiError) as ctx:
                ask()
            self.assertIsNone(ctx.exception.status, answer)
        wr, ask = self.standing_pull({"message": "Not Found"}, 404)
        with self.assertRaises(W.ApiError) as ctx:
            ask()
        self.assertEqual(ctx.exception.status, 404)

    def test_standing_pull_over_the_fake(self):
        """The list as ``fake_github`` models it: the candidate's merged pull is among the pulls of no revert head;
        a closed revert pull and an open one stand side by side only once the first is closed."""
        gh, wr, root, merge = self.merged()
        done = wr.revert(merge, "brain/integration", "brain/c/revert-1", "revert")
        ask = lambda: W.Writer(REPO, gh).standing_pull("brain/c/revert-1", "brain/integration", done["commit"])
        self.assertIsNone(ask())
        n = wr.open_pull("brain/c/revert-1", "brain/integration", "revert")
        self.assertEqual(ask(), n)
        self.assertIsNone(W.Writer(REPO, gh).standing_pull("brain/c/revert-1", "brain/state", done["commit"]))
        gh.pulls[n]["state"] = "closed"
        self.assertIsNone(ask())
        self.assertEqual(wr.open_pull("brain/c/revert-1", "brain/integration", "revert"), n + 1)
        self.assertEqual(ask(), n + 1)
        with self.assertRaises(W.ApiError) as ctx:
            wr.standing_pull("brain/c/revert-1", "brain/integration", B)  # a commit GitHub does not hold
        self.assertEqual(ctx.exception.status, 404)

    def test_the_fake_s_list_of_a_commit_s_pulls_is_no_read_of_a_pull(self):
        """``fake_github``: ``mergeable_pending`` counts reads of ``GET pulls/<n>`` only; the list of a commit's
        pulls neither lowers it nor carries ``mergeable``."""
        gh, wr, root = world()
        n, sha = candidate(gh, wr)
        gh.mergeable_pending[n] = 1
        status, listed = gh("GET", P + "commits/%s/pulls" % sha, None)
        self.assertEqual((status, [item["number"] for item in listed], ["mergeable" in item for item in listed]),
                         (200, [n], [False]))
        self.assertEqual(gh.mergeable_pending[n], 1)
        self.assertEqual([gh("GET", P + "pulls/%d" % n, None)[1]["mergeable"] for _ in range(2)], [None, True])

    def test_pure_rule(self):
        commits = {A: {"tree": "1" * 40, "parents": []}, B: {"tree": "2" * 40, "parents": [A, "c" * 40]},
                   "c" * 40: {"tree": "3" * 40, "parents": [A]}, "d" * 40: {"tree": "4" * 40, "parents": [A]}}
        self.assertEqual(W.revert_commit(commits, B, B), ([], {"tree": "1" * 40, "parents": [B]}))
        self.assertEqual(W.revert_commit(commits, "d" * 40, B), (["revert_not_head"], None))
        self.assertEqual(W.revert_commit(commits, "d" * 40, "d" * 40), (["revert_not_merge"], None))
        self.assertEqual(W.revert_commit(commits, "e" * 40, "e" * 40), (["commit_unknown"], None))
        self.assertEqual(W.revert_commit({B: commits[B]}, B, B), (["commit_unknown"], None))
        for tree in (None, "x", "1" * 39):
            self.assertEqual(W.revert_commit({B: commits[B], A: {"tree": tree, "parents": []}}, B, B),
                             (["commit_unknown"], None), tree)
        three = {B: {"tree": "2" * 40, "parents": [A, A, A]}, A: commits[A]}
        self.assertEqual(W.revert_commit(three, B, B), (["revert_not_merge"], None))


class StandingBranch(unittest.TestCase):
    """``Writer.commit_on`` (``target.write``, "Standing branch"): a branch with one commit of files on a base, made
    or taken up."""

    FILES = {"pkg/a.js": b"let a = 1;\n"}

    def shape(self, gh, sha):
        return {k: gh.commits[sha][k] for k in ("tree", "parents")}

    def test_an_absent_branch_is_created_at_the_base_and_given_the_commit(self):
        gh, wr, root = world()
        out = wr.commit_on("brain/c/1", root, self.FILES, "candidate 1")
        self.assertEqual([(m, p) for m, p, _ in gh.requests], [
            ("GET", P + "git/ref/heads/brain/c/1"), ("POST", P + "git/refs"), ("GET", P + "git/commits/" + root),
            ("POST", P + "git/blobs"), ("POST", P + "git/trees"), ("POST", P + "git/commits"),
            ("PATCH", P + "git/refs/heads/brain/c/1")])
        self.assertEqual(gh.requests[1][2], {"ref": "refs/heads/brain/c/1", "sha": root})
        self.assertIs(out["standing"], False)
        self.assertEqual(sorted(out), ["commit", "standing"])
        self.assertEqual(gh.refs["brain/c/1"], out["commit"])
        self.assertEqual(gh.commits[out["commit"]]["parents"], [root])
        self.assertEqual(gh.commits[out["commit"]]["message"], "candidate 1")
        self.assertEqual(gh.read_file("brain/c/1", "pkg/a.js"), self.FILES["pkg/a.js"])
        self.assertEqual(wr.written, ["refs/heads/brain/c/1"] * 2)

    def test_a_standing_branch_with_exactly_that_commit_is_taken_up(self):
        """Rule 3: the second writer (the next cycle's) creates no commit and moves no ref; the tree it posts is
        the one GitHub holds; the standing commit's message stays the first attempt's."""
        gh, wr, root = world()
        first = wr.commit_on("brain/c/1", root, self.FILES, "candidate 1")
        held = (len(gh.commits), len(gh.trees), len(gh.blobs), dict(gh.refs))
        sent = len(gh.requests)
        again = W.Writer(REPO, gh)
        out = again.commit_on("brain/c/1", root, self.FILES, "candidate 1, again")
        self.assertEqual(out, {"commit": first["commit"], "standing": True})
        self.assertEqual([(m, p) for m, p, _ in gh.requests[sent:]], [
            ("GET", P + "git/ref/heads/brain/c/1"), ("GET", P + "git/commits/" + first["commit"]),
            ("GET", P + "git/commits/" + root), ("POST", P + "git/blobs"), ("POST", P + "git/trees"),
            ("GET", P + "git/commits/" + first["commit"])])
        self.assertEqual((len(gh.commits), len(gh.trees), len(gh.blobs), dict(gh.refs)), held)
        self.assertEqual(again.written, [])
        self.assertEqual(gh.commits[first["commit"]]["message"], "candidate 1")

    def test_a_branch_standing_at_the_base_gets_the_commit_and_is_not_created(self):
        """Rule 2: an earlier attempt ended between the branch and its commit."""
        gh, wr, root = world()
        wr.create_branch("brain/c/1", root)
        sent = len(gh.requests)
        again = W.Writer(REPO, gh)
        out = again.commit_on("brain/c/1", root, self.FILES, "candidate 1")
        self.assertEqual([(m, p) for m, p, _ in gh.requests[sent:]], [
            ("GET", P + "git/ref/heads/brain/c/1"), ("GET", P + "git/commits/" + root),
            ("POST", P + "git/blobs"), ("POST", P + "git/trees"), ("POST", P + "git/commits"),
            ("PATCH", P + "git/refs/heads/brain/c/1")])
        self.assertIs(out["standing"], False)
        self.assertEqual((gh.refs["brain/c/1"], self.shape(gh, out["commit"])["parents"]), (out["commit"], [root]))
        self.assertEqual(gh.read_file("brain/c/1", "pkg/a.js"), self.FILES["pkg/a.js"])

    def test_a_standing_head_that_is_not_on_the_base_is_refused_with_nothing_created(self):
        """Rule 3's first refusal: another parent (the base moved: the id of a candidate merged before), two
        parents, no parent; no object and no ref is sent."""
        gh, wr, root = world()
        made = wr.commit_on("brain/c/0", root, self.FILES, "candidate 0")
        tree = gh.commits[made["commit"]]["tree"]
        other = gh.seed_commit("t9")
        for n, parents in enumerate(([other], [root, other], [other, root], [])):
            branch = "brain/c/%d" % (n + 1)
            wr.create_branch(branch, wr.commit("candidate", tree, parents))
            again = W.Writer(REPO, gh)
            sent = len(writes(gh))
            with self.assertRaises(W.Refused) as ctx:
                again.commit_on(branch, root, self.FILES, "candidate")
            self.assertEqual(ctx.exception.reasons, ["branch_differs"], parents)
            self.assertEqual((len(writes(gh)), again.written), (sent, []))

    def test_a_standing_commit_on_the_base_with_another_tree_is_refused(self):
        """Rule 3's second refusal: other content at the path, a file more, a file less; the tree is posted to be
        compared, and no commit and no ref is."""
        gh, wr, root = world()
        for n, files in enumerate(({"pkg/a.js": b"let a = 2;\n"}, dict(self.FILES, **{"pkg/b.js": b"b\n"}),
                                   {"pkg/b.js": b"b\n"})):
            branch = "brain/c/%d" % n
            wr.commit_on(branch, root, files, "candidate")
            again = W.Writer(REPO, gh)
            sent, held = len(writes(gh)), (len(gh.commits), dict(gh.refs))
            with self.assertRaises(W.Refused) as ctx:
                again.commit_on(branch, root, self.FILES, "candidate")
            self.assertEqual(ctx.exception.reasons, ["branch_differs"], files)
            self.assertEqual([(m, p) for m, p, _ in writes(gh)[sent:]],
                             [("POST", P + "git/blobs"), ("POST", P + "git/trees")])
            self.assertEqual(((len(gh.commits), dict(gh.refs)), again.written), (held, []))

    def test_a_branch_that_does_not_read_is_absent_only_on_404(self):
        gh, wr, root = world()
        for status in (500, 403):
            gh.overrides[("GET", P + "git/ref/heads/brain/c/1")] = (status, {})
            with self.assertRaises(W.ApiError) as ctx:
                wr.commit_on("brain/c/1", root, self.FILES, "candidate 1")
            self.assertEqual(ctx.exception.status, status)
        self.assertEqual(writes(gh), [])

    def test_a_branch_outside_brain_is_refused_before_any_call(self):
        gh, wr, root = world()
        for branch in ("main", "brain", "brain/../main"):
            with self.assertRaises(W.Refused):
                wr.commit_on(branch, root, self.FILES, "candidate")
        self.assertEqual(gh.requests, [])


class ClosedPulls(unittest.TestCase):
    """``Writer.closed_pulls`` and its route (``target.write``, "Closed pull"; tohum/01b:75-80)."""

    ROUTE = "pulls?state=closed&head=acme:brain/c/1&base=brain/integration&per_page=100"

    def item(self, number=7, state="closed", head="brain/c/1", base="brain/integration", merged_at=None):
        return {"number": number, "state": state, "base": {"ref": base}, "head": {"ref": head, "sha": A},
                "merged_at": merged_at}

    def answered(self, answer):
        gh, wr, _ = world()
        gh.overrides[("GET", P + self.ROUTE)] = (200, answer)
        return wr

    def test_the_route_is_taken_in_one_spelling_only(self):
        guard = W.Guard(REPO)
        self.assertEqual(guard.closed_route("brain/c/1", "brain/integration"), self.ROUTE)
        self.assertEqual(check("GET", self.ROUTE), ([], []))
        self.assertEqual(check("GET", self.ROUTE, {}), (["body_invalid"], []))
        for method in ("POST", "PUT", "PATCH", "DELETE"):
            self.assertEqual(check(method, self.ROUTE, {}), (["route_not_allowed"], []), method)
        h, b = "head=acme:brain/c/1", "base=brain/integration"
        for rest in ("pulls?state=open&%s&%s&per_page=100" % (h, b), "pulls?state=all&%s&%s&per_page=100" % (h, b),
                     "pulls?%s&%s&per_page=100" % (h, b), "pulls?state=closed&%s&%s" % (h, b),
                     "pulls?state=closed&%s&%s&per_page=50" % (h, b), "pulls?state=closed&%s&%s&per_page=1000" % (h, b),
                     self.ROUTE + "&page=2", self.ROUTE + "&", self.ROUTE + "#x", self.ROUTE + " ", "x" + self.ROUTE,
                     "pulls?state=closed&%s&%s&per_page=100" % (b, h),
                     "pulls?state=closed&head=other:brain/c/1&%s&per_page=100" % b,
                     "pulls?state=closed&head=brain/c/1&%s&per_page=100" % b,
                     "pulls?state=closed&head=acme:main&%s&per_page=100" % b,
                     "pulls?state=closed&head=acme:brain/a..b&%s&per_page=100" % b,
                     "pulls?state=closed&head=acme:brain/c/1&state=open&%s&per_page=100" % b,
                     "pulls?state=closed&%s&base=main&per_page=100" % h,
                     # tohum/29u:50-52: no other base and no head but a candidate's branch, also under brain/
                     "pulls?state=closed&%s&base=brain/state&per_page=100" % h,
                     "pulls?state=closed&%s&base=brain/c/2&per_page=100" % h,
                     "pulls?state=closed&%s&base=brain/integration/x&per_page=100" % h,
                     "pulls?state=closed&head=acme:brain/revert/%s&%s&per_page=100" % (A, b),
                     "pulls?state=closed&head=acme:brain/drill/9-1&%s&per_page=100" % b,
                     "pulls?state=closed&head=acme:brain/integration&%s&per_page=100" % b,
                     "pulls?state=closed&head=acme:brain/state&%s&per_page=100" % b,
                     "pulls?state=closed&head=acme:brain/c/1/2&%s&per_page=100" % b,
                     "pulls?state=closed&head=acme:brain/c&%s&per_page=100" % b,
                     "pulls?state=closed&head=acme:brain/c/&%s&per_page=100" % b,
                     "pulls?state=closed&head=acme:brain/c/1.lock&%s&per_page=100" % b,
                     "pulls?state=closed&head=acme:brain/cx/1&%s&per_page=100" % b,
                     "pulls?state=closed&head=acme:brain/x/brain/c/1&%s&per_page=100" % b,
                     "pulls?state=closed&%s&base=brain/integration&base=main&per_page=100" % h,
                     "pulls?state=closed&%s&base=brain/c/%%31&per_page=100" % h,
                     "pulls/?state=closed&%s&%s&per_page=100" % (h, b), "pulls?", "pulls?state=closed",
                     "issues?state=closed&%s&%s&per_page=100" % (h, b),
                     "git/refs?state=closed&%s&%s&per_page=100" % (h, b)):
            self.assertEqual(check("GET", rest), (["route_not_allowed"], []), rest)
        self.assertEqual(check("GET", self.ROUTE, prefix="/repos/acme/other/"), (["route_not_allowed"], []))
        for cid in ("k0-17", "a_b-C9", "k" * 128):
            self.assertEqual(check("GET", guard.closed_route("brain/c/" + cid, "brain/integration")), ([], []), cid)
        # tohum/29u:50, 63-68: <id> is a candidate id, without a dot; a valid branch name that is none (a dotted one
        # too), and an id that makes no branch name
        for cid in ("-x", "_x", ".x", "k" * 129, "a.b_c", "1.2", "a..b", "a.", "a.lock", "a~b", "a b"):
            self.assertEqual(check("GET", guard.closed_route("brain/c/" + cid, "brain/integration")),
                             (["route_not_allowed"], []), cid)

    def test_one_read_and_the_closed_unmerged_pulls_of_the_branch(self):
        gh, wr, root = world()
        self.assertEqual(wr.closed_pulls("brain/c/1", "brain/integration"), [])
        self.assertEqual(gh.requests, [("GET", P + self.ROUTE, None)])
        first, _ = candidate(gh, wr)
        self.assertEqual(wr.closed_pulls("brain/c/1", "brain/integration"), [])  # an open one is none
        gh.pulls[first]["state"] = "closed"
        second = wr.open_pull("brain/c/1", "brain/integration", "again")
        gh.pulls[second]["state"] = "closed"
        other, _ = candidate(gh, wr, "brain/c/2", "t2")
        gh.pulls[other]["state"] = "closed"
        sent = len(gh.requests)
        self.assertEqual(wr.closed_pulls("brain/c/1", "brain/integration"), [first, second])
        self.assertEqual(wr.closed_pulls("brain/c/2", "brain/integration"), [other])
        self.assertEqual([r[0] for r in gh.requests[sent:]], ["GET"] * 2)
        self.assertEqual(wr.written, [r for r in wr.written if "brain/integration" not in r])

    def test_a_merged_pull_is_not_counted(self):
        gh, wr, root = world()
        pull, sha = candidate(gh, wr)
        wr.check(sha, GATE, "success", "s")
        wr.merge(pull, sha)
        self.assertEqual((gh.pulls[pull]["state"], gh.pulls[pull]["merged"]), ("closed", True))
        self.assertEqual(wr.closed_pulls("brain/c/1", "brain/integration"), [])

    def test_the_answer_is_read_again_here(self):
        item = self.item
        answers = [
            ([item(9), item(3)], [3, 9]),
            ([item(merged_at="2026-01-01T00:00:00Z")], []),
            ([item(state="open")], []),
            ([item(head="brain/c/2")], []),
            ([item(base="brain/state")], []),
            ([item(1, state="open"), item(2), item(3, merged_at="t"), item(4, head="main")], [2]),
            ([item(n) for n in range(1, 101)], list(range(1, 101))),
            ([item(n, state="open") for n in range(1, 100)], []),
        ]
        for answer, want in answers:
            self.assertEqual(self.answered(answer).closed_pulls("brain/c/1", "brain/integration"), want, answer)

    def test_an_answer_that_cannot_be_read_is_an_api_error(self):
        item = self.item
        no_key = {k: v for k, v in item().items() if k != "merged_at"}
        no_head = {k: v for k, v in item().items() if k != "head"}
        for answer in ({}, {"items": []}, None, "x", [None], [no_key], [no_head], [item(merged_at="")],
                       [item(merged_at=False)], [item(merged_at=0)], [item(merged_at=True)], [item(), no_key],
                       [item(n, state="open") for n in range(1, 101)],
                       [item(n, merged_at="t") for n in range(1, 102)]):
            with self.assertRaises(W.ApiError, msg=repr(answer)[:80]):
                self.answered(answer).closed_pulls("brain/c/1", "brain/integration")

    def test_another_head_or_base_is_refused_with_nothing_sent(self):
        """tohum/29u:50-52: only a candidate's branch into ``brain/integration``; a pull request closed from
        another branch under ``brain/`` (a revert's, a drill's) or into another base is not read at all."""
        for head, base in (("main", "brain/integration"), ("brain/c/1", "main"), ("brain/a..b", "brain/integration"),
                           ("brain/c/1", "brain/c/1&page=2"), (None, "brain/integration"),
                           ("brain/c/1", "brain/state"), ("brain/c/1", "brain/c/2"),
                           ("brain/revert/" + A, "brain/integration"), ("brain/drill/9-1", "brain/integration"),
                           ("brain/state", "brain/integration"), ("brain/c/1/2", "brain/integration"),
                           ("brain/c/", "brain/integration"), ("brain/c", "brain/integration")):
            gh, wr, _ = world()
            gh.pulls[9] = {"base": base, "head": head, "state": "closed", "merged": False, "sha": A}
            with self.assertRaises(W.Refused, msg=(head, base)) as ctx:
                wr.closed_pulls(head, base)
            self.assertEqual((ctx.exception.reasons, gh.requests), (["route_not_allowed"], []), (head, base))


class Said(unittest.TestCase):
    """``said``: what an ``ApiError`` adds from an error answer's body (the module's rules 1 to 3)."""

    def test_rule_1_what_is_read(self):
        for body, want in (
                ({"message": "Reference already exists", "documentation_url": "https://x", "status": "422"},
                 "; GitHub: Reference already exists"),
                ({"message": "Validation Failed", "errors": [
                    {"resource": "PullRequest", "code": "custom", "message": "A pull request already exists"},
                    {"resource": "Issue", "field": "title", "code": "missing_field"}, "plain"]},
                 "; GitHub: Validation Failed | A pull request already exists | Issue.title.missing_field | plain"),
                ({"errors": [{"code": "invalid", "field": 3, "message": None}]}, "; GitHub: invalid"),
                ({"message": "m", "errors": ["a", "b", "c", "d"]}, "; GitHub: m | a | b | c"),  # SAID_ERRORS items
                ({"message": "m", "errors": [5, {}, {"x": "y"}, "d"]}, "; GitHub: m"),  # items that give no part
                ({"message": "m", "errors": {"message": "not a list"}}, "; GitHub: m"),
                ({"message": "m", "errors": "text"}, "; GitHub: m"),
                ({"message": 5}, ""), ({"message": " \n\t"}, ""), ({"message": ""}, ""), ({}, ""),
                ({"error": "other key"}, ""), (None, ""), ([{"message": "in a list"}], ""), ("message", ""), (422, "")):
            self.assertEqual(W.said(body), want, body)
        self.assertEqual(W.SAID_ERRORS, 3)

    def test_rule_2_how_it_is_written(self):
        self.assertEqual(W.said({"message": "Repository rule violations found\n\nCannot create ref\r\n\t due to "
                                            "creations being restricted.\n\n"}),
                         "; GitHub: Repository rule violations found Cannot create ref due to creations being "
                         "restricted.")
        kept = "AZaz09 .,:;'()/_|-"
        self.assertEqual(W.said({"message": kept}), "; GitHub: " + kept)
        for other in '"`<>[]{}=+*&%$#@!?\\~^\x00\x1b\x7f\u00e9':
            self.assertEqual(W.said({"message": "a%sb" % other}), "; GitHub: a?b", repr(other))
        for space in " \t\n\r\x0b\x0c\x1c\x85\u00a0\u2028":  # whitespace is str.split's
            self.assertEqual(W.said({"message": "a%sb" % (space * 2)}), "; GitHub: a b", repr(space))
        self.assertEqual(W.said({"message": "x" * (W.SAID_MAX + 50)}), "; GitHub: " + "x" * W.SAID_MAX)
        self.assertEqual(W.said({"message": "x" * W.SAID_MAX}), "; GitHub: " + "x" * W.SAID_MAX)
        self.assertEqual(W.SAID_MAX, 300)

    def test_rule_3_a_secret_withholds_the_message(self):
        withheld = "; GitHub's message withheld (secret scan)"
        token = "ghp_" + "a1B2" * 9
        self.assertEqual(W.said({"message": "bad credentials %s" % token}), withheld)
        self.assertEqual(W.said({"message": "ok", "errors": [{"message": "saw %s" % token}]}), withheld)
        # scanned as read: rule 2 would turn the '=' into '?' and the scanner would no longer see an assignment
        assigned = "password = hunter2secretvalue"
        self.assertTrue(W.secrets.scan(assigned, "row"))
        self.assertFalse(W.secrets.scan(assigned.replace("=", "?"), "row"))
        self.assertEqual(W.said({"message": assigned}), withheld)
        # and before the cut: a secret past SAID_MAX characters withholds too
        self.assertEqual(W.said({"message": "x" * W.SAID_MAX + " " + token}), withheld)

    def test_writer_error_carries_it(self):
        def refuse(method, path, body):
            return 422, {"message": "Reference already exists"}
        wr = W.Writer(REPO, refuse)
        with self.assertRaises(W.ApiError) as ctx:
            wr.create_branch("brain/c/1", A)
        self.assertEqual((ctx.exception.status, str(ctx.exception)),
                         (422, "422: POST %sgit/refs; GitHub: Reference already exists" % P))
        self.assertEqual(wr.written, [])
        self.assertEqual(str(W.ApiError(None, "ref response without object.sha")), "None: ref response without object.sha")


class _FakeHttps(urllib.request.BaseHandler):
    handler_order = 100

    def __init__(self, answers):
        self.answers = list(answers)
        self.seen = []

    def https_open(self, req):
        self.seen.append(req)
        status, body, extra = self.answers.pop(0)
        headers = Message()
        for k, v in extra.items():
            headers[k] = v
        resp = urllib.response.addinfourl(io.BytesIO(body), headers, req.full_url, status)
        resp.msg = "x"
        return resp


class Transport(unittest.TestCase):
    def test_request_shape(self):
        fake = _FakeHttps([(201, b'{"sha": "%s"}' % A.encode(), {})])
        t = W.HttpTransport("tok", handlers=(fake,))
        status, data = t("POST", P + "git/commits", {"message": "m", "tree": A, "parents": [B]})
        self.assertEqual((status, data), (201, {"sha": A}))
        req = fake.seen[0]
        self.assertEqual(req.full_url, "https://api.github.com" + P + "git/commits")
        self.assertEqual(req.get_method(), "POST")
        self.assertEqual(req.get_header("Authorization"), "Bearer tok")
        self.assertEqual(json.loads(req.data), {"message": "m", "tree": A, "parents": [B]})

    def test_no_redirect_is_followed(self):
        for code in (301, 302, 303, 307, 308):
            fake = _FakeHttps([(code, b"", {"Location": "https://evil.example/x"}), (200, b"{}", {})])
            t = W.HttpTransport("tok", handlers=(fake,))
            with self.assertRaises(W.ApiError) as ctx:
                t("POST", P + "git/refs", {"ref": "refs/heads/brain/c/1", "sha": A})
            self.assertEqual(ctx.exception.status, code)
            self.assertEqual([r.full_url for r in fake.seen], ["https://api.github.com" + P + "git/refs"])

    def test_errors(self):
        fake = _FakeHttps([(422, b'{"message": "no"}', {}), (200, b"<html>", {}), (502, b"<html>", {}),
                           (403, b"", {}), (404, b'["x"]', {})])
        t = W.HttpTransport("tok", handlers=(fake,))
        with self.assertRaises(W.ApiError) as ctx:
            t("GET", P + "pulls/1", None)
        self.assertEqual((ctx.exception.status, str(ctx.exception)), (422, "422: GET %spulls/1; GitHub: no" % P))
        with self.assertRaises(W.ApiError) as ctx:
            t("GET", P + "pulls/1", None)
        self.assertEqual((ctx.exception.status, str(ctx.exception)), (200, "200: response is not JSON"))
        # an error whose body is not JSON, is empty or is no object: the status and the request, nothing added
        for status in (502, 403, 404):
            with self.assertRaises(W.ApiError) as ctx:
                t("GET", P + "pulls/1", None)
            self.assertEqual((ctx.exception.status, str(ctx.exception)), (status, "%d: GET %spulls/1" % (status, P)))
        for token in ("", "a\nb", None):
            with self.assertRaises(W.Unusable):
                W.HttpTransport(token)

    def test_writer_over_http_refuses_before_the_socket(self):
        fake = _FakeHttps([])
        wr = W.Writer(REPO, W.HttpTransport("tok", handlers=(fake,)))
        with self.assertRaises(W.Refused):
            wr.create_branch("main", A)
        self.assertEqual(fake.seen, [])


NET_MODULES = {"urllib.request", "http.client", "socket", "ssl", "requests", "httpx", "urllib3", "aiohttp",
               "http"}
# The modules that may open a connection, each for one job (tohum/01a): ``yaz`` writes the target through
# ``target.write``; ``getir`` reads registry tarballs through ``deps.fetch`` and sends nothing (no request body,
# no method, no header: ``ReadOnlyFetch`` below); ``cek`` reads the bootstrap referee's state through the Actions API
# with ``loop.accepted`` (GET only, no body: ``test_actions_read_is_get_only``) and the root's Rekor entry with
# ``loop.rekor`` (GET only, no token: ``test_actions_read_is_get_only`` too).
NET_ALLOWED = {os.path.join("target", "write.py"), os.path.join("runner", "deps_npm.py"),
               os.path.join("loop", "accepted.py"), os.path.join("loop", "rekor.py")}
# ``httpbody`` opens nothing: it reads the response one of those four opened and names http.client's exception
# types (``test_httpbody_imports_http_client_alone_and_opens_nothing``).
NET_TYPES_ONLY = {"httpbody.py": {"http.client"}}
# The modules that may name GitHub's hosts: the writer, and cek's reader (the API, the brain's URL, the bootstrap
# workflow's certificate identity).
GITHUB_NAMED = {os.path.join("target", "write.py"), os.path.join("loop", "accepted.py")}
# The one module that may hold the text ``push`` without being the writer: ``drift.check`` names GitHub's activity
# types (tohum/01c), ``push`` among them, to judge what the activity API answers. It is data it compares, not a
# program's argument: ``test_the_module_that_names_the_push_activity_starts_no_program``.
PUSH_NAMED = {os.path.join("drift", "check.py")}
STARTS_PROGRAMS = {"subprocess", "pty", "multiprocessing", "os.system", "os.popen", "os.posix_spawn",
                   "os.posix_spawnp", "os.startfile", "os.fork", "os.forkpty"}


def scan(rel, src):
    found = []
    for node in ast.walk(ast.parse(src)):
        mods = []
        if isinstance(node, ast.Import):
            mods = [a.name for a in node.names]
        elif isinstance(node, ast.ImportFrom) and node.module:
            mods = [node.module] + [node.module + "." + a.name for a in node.names]
        if rel not in NET_ALLOWED:
            found += ["%s: import %s" % (rel, m) for m in mods
                      if m in NET_MODULES and m not in NET_TYPES_ONLY.get(rel, ())]
        if isinstance(node, ast.Constant) and isinstance(node.value, str) and rel != os.path.join("target", "write.py"):
            if ("github.com" in node.value.lower() and rel not in GITHUB_NAMED) \
                    or node.value in ("send-pack", "receive-pack") \
                    or (node.value == "push" and rel not in PUSH_NAMED):
                found.append("%s: %r" % (rel, node.value))
    return found


def starts(src):
    """What of ``src`` could start a program: an import of a module of ``STARTS_PROGRAMS`` (or a name from it), an
    ``os`` attribute named there, any ``os.exec*`` or ``os.spawn*``, or an import by a computed name."""
    found = []
    for node in ast.walk(ast.parse(src)):
        if isinstance(node, ast.Import):
            found += [a.name for a in node.names
                      if a.name.split(".")[0] in STARTS_PROGRAMS | {"importlib", "runpy"}]
        elif isinstance(node, ast.ImportFrom) and node.module:
            found += [node.module + "." + a.name for a in node.names
                      if node.module.split(".")[0] in STARTS_PROGRAMS or node.module + "." + a.name in STARTS_PROGRAMS
                      or (node.module == "os" and a.name.startswith(("exec", "spawn")))]
            found += [node.module for a in node.names if node.module in ("importlib", "runpy")]
        elif isinstance(node, ast.Attribute) and isinstance(node.value, ast.Name) and node.value.id == "os" \
                and ("os." + node.attr in STARTS_PROGRAMS or node.attr.startswith(("exec", "spawn"))):
            found.append("os." + node.attr)
        elif isinstance(node, ast.Name) and node.id in ("__import__", "eval", "exec", "importlib", "runpy"):
            found.append(node.id)
    return found


def referee_modules():
    for top, dirs, files in os.walk(REFEREE):
        dirs[:] = [d for d in dirs if d not in ("tests", "__pycache__")]
        for name in files:
            if name.endswith(".py"):
                path = os.path.join(top, name)
                with open(path, encoding="utf-8") as fh:
                    yield os.path.relpath(path, REFEREE), fh.read()


class OneWay(unittest.TestCase):
    def test_no_other_module_reaches_the_network_or_pushes(self):
        offenders = []
        for rel, src in referee_modules():
            offenders += scan(rel, src)
        self.assertEqual(offenders, [])

    def test_the_scan_sees_an_offender(self):
        src = "import urllib.request\nfrom http import client\nimport subprocess\n" \
              "subprocess.run(['git', 'push'])\nURL = 'https://API.GitHub.com/repos'\n"
        self.assertEqual(sorted(scan(os.path.join("gate", "x.py"), src)), [
            "gate/x.py: 'https://API.GitHub.com/repos'", "gate/x.py: 'push'", "gate/x.py: import http",
            "gate/x.py: import http.client", "gate/x.py: import urllib.request"])
        self.assertEqual(scan(os.path.join("runner", "deps_npm.py"), "import urllib.request\n"), [])

    def test_the_module_that_names_the_push_activity_starts_no_program(self):
        """``PUSH_NAMED``'s width: the text ``push`` is allowed only in a module that can start no program (so it
        is no argument of git), and there once, among the activity types the writer's bot may do."""
        self.assertEqual(PUSH_NAMED, {os.path.join("drift", "check.py")})
        modules = dict(referee_modules())
        for rel in PUSH_NAMED:
            self.assertEqual(starts(modules[rel]), [], rel)
            holders = [node for node in ast.walk(ast.parse(modules[rel])) if isinstance(node, ast.Tuple) and any(
                isinstance(e, ast.Constant) and e.value == "push" for e in node.elts)]
            named = [node for node in ast.walk(ast.parse(modules[rel]))
                     if isinstance(node, ast.Constant) and node.value == "push"]
            self.assertEqual((len(named), [[e.value for e in t.elts] for t in holders]),
                             (1, [["push", "branch_creation", "pr_merge"]]), rel)
        # the same text anywhere else offends still, and the exempt module is held to the rest of the scan
        self.assertEqual(scan(os.path.join("drift", "other.py"), "X = 'push'\n"), ["drift/other.py: 'push'"])
        self.assertEqual(scan(os.path.join("drift", "check.py"), "X = ('push', 'send-pack')\nimport socket\n"),
                         ["drift/check.py: import socket", "drift/check.py: 'send-pack'"])
        self.assertEqual(sorted(starts("import subprocess\nfrom os import execv, path\nimport os\nos.system('x')\n"
                                "os.spawnlp(0)\nos.execvp('git', [])\n__import__('subprocess')\nimport pty\n"
                                "from subprocess import run\nimport importlib\nexec('x')\nos.path.join('a')\n"
                                "from importlib import import_module\n")),
                         ["__import__", "exec", "importlib", "importlib", "os.execv", "os.execvp", "os.spawnlp",
                          "os.system", "pty", "subprocess", "subprocess.run"])

    def test_httpbody_imports_http_client_alone_and_opens_nothing(self):
        src = dict(referee_modules())["httpbody.py"]
        imported = sorted(a.name if isinstance(n, ast.Import) else n.module for n in ast.walk(ast.parse(src))
                          if isinstance(n, (ast.Import, ast.ImportFrom)) for a in n.names)
        self.assertEqual(imported, ["__future__", "http.client", "typing"])
        self.assertEqual(scan("httpbody.py", src), [])
        self.assertEqual(scan("httpbody.py", "import http.client\nimport urllib.request\nimport socket\n"),
                         ["httpbody.py: import urllib.request", "httpbody.py: import socket"])
        self.assertEqual(scan("cli.py", "import http.client\n"), ["cli.py: import http.client"])

    def test_actions_read_is_get_only(self):
        """``loop.accepted`` builds every request as ``urllib.request.Request(<url>)``: one argument, no ``data``,
        ``method`` or ``headers``, so it only reads; and it names no git push."""
        src = dict(referee_modules())[os.path.join("loop", "accepted.py")]
        calls = [n for n in ast.walk(ast.parse(src)) if isinstance(n, ast.Call)
                 and isinstance(n.func, ast.Attribute) and n.func.attr == "Request"]
        self.assertEqual(len(calls), 2)
        for call in calls:
            self.assertEqual((len(call.args), call.keywords), (1, []))
        self.assertNotIn("add_data", src)
        self.assertEqual(scan(os.path.join("loop", "accepted.py"), src), [])
        self.assertEqual(scan(os.path.join("loop", "accepted.py"), src + "\nX = 'push'\n"),
                         ["loop/accepted.py: 'push'"])
        self.assertEqual(scan(os.path.join("loop", "job.py"), "U = 'https://github.com/%s'\n"),
                         ["loop/job.py: 'https://github.com/%s'"])
        # loop.rekor: one Request of one argument, and no token, header or body anywhere in it
        src = dict(referee_modules())[os.path.join("loop", "rekor.py")]
        calls = [n for n in ast.walk(ast.parse(src)) if isinstance(n, ast.Call)
                 and isinstance(n.func, ast.Attribute) and n.func.attr == "Request"]
        self.assertEqual([(len(c.args), c.keywords) for c in calls], [(1, [])])
        for word in ("add_data", "add_header", "add_unredirected_header", "Authorization", "headers="):
            self.assertNotIn(word, src)
        self.assertEqual(scan(os.path.join("loop", "rekor.py"), src), [])

    def test_read_only_fetch(self):
        """``deps.fetch`` opens a bare URL: no ``Request``, no ``data``/``method``/``headers`` anywhere."""
        src = dict(referee_modules())[os.path.join("runner", "deps_npm.py")]
        bad = []
        for node in ast.walk(ast.parse(src)):
            if isinstance(node, ast.Attribute) and node.attr in ("Request", "urlopen", "add_header"):
                bad.append(node.attr)
            if isinstance(node, ast.Call):
                bad += [k.arg for k in node.keywords if k.arg in ("data", "method", "headers")]
        self.assertEqual(bad, [])


def cli(*args, api=None, request=None):
    """``python -m target.write`` with ``api`` written to a file (appended to ``args``) and ``request`` on stdin."""
    with tempfile.TemporaryDirectory() as tmp:
        argv = list(args)
        if api is not None:
            path = os.path.join(tmp, "api.json")
            with open(path, "w", encoding="utf-8") as fh:
                fh.write(api if isinstance(api, str) else json.dumps(api))
            argv.append(path)
        stdin = request if isinstance(request, str) else json.dumps(request)
        proc = subprocess.run([sys.executable, "-m", "target.write", *argv], cwd=REFEREE, capture_output=True,
                              text=True, input=stdin, timeout=60)
    assert "Traceback" not in proc.stderr, proc.stderr
    assert proc.stdout.count("\n") == 1, proc.stdout
    return proc.returncode, json.loads(proc.stdout)


M, F1, F2, T1, T2, TM, R, H = ("1" * 40, "2" * 40, "3" * 40, "4" * 40, "5" * 40, "6" * 40, "7" * 40, "8" * 40)
REVERT_API = {
    "GET %sgit/commits/%s" % (P, M): {"sha": M, "tree": {"sha": TM}, "parents": [{"sha": F1}, {"sha": F2}]},
    "GET %sgit/commits/%s" % (P, F1): {"sha": F1, "tree": {"sha": T1}, "parents": []},
    "GET %sgit/commits/%s" % (P, F2): {"sha": F2, "tree": {"sha": T2}, "parents": [{"sha": F1}]},
    "GET %sgit/ref/heads/brain/integration" % P: {"ref": "refs/heads/brain/integration", "object": {"sha": M}},
    "POST %sgit/commits" % P: {"sha": R, "tree": {"sha": T1}},
    "POST %sgit/refs" % P: {"ref": "refs/heads/brain/c/revert-1", "object": {"sha": R}},
}
PULL = {"number": 7, "state": "open", "base": {"ref": "brain/integration"}, "head": {"ref": "brain/c/1", "sha": H}}
MERGE_API = {"GET %spulls/7" % P: PULL, "PUT %spulls/7/merge" % P: {"merged": True, "sha": M}}
REFUSED = {"ok": False, "refs": [], "writes": [], "commit": None, "forced": False}


class CommandLine(unittest.TestCase):
    def test_revert_first_parent_tree(self):
        req = {"op": "revert", "repo": REPO, "merge_sha": M, "onto": "refs/heads/brain/integration",
               "ref": "refs/heads/brain/c/revert-1"}
        self.assertEqual(cli("replay", api=REVERT_API, request=req), (0, {
            "ok": True, "refs": ["refs/heads/brain/c/revert-1"],
            "writes": ["POST %sgit/commits" % P, "POST %sgit/refs" % P],
            "commit": {"tree": T1, "parents": [M]}, "forced": False}))
        # 29i's calls and no other: a recording that also holds the revert's branch, at exactly the revert's
        # commit, changes nothing (the command's revert takes nothing up), and no call is left to a 404
        standing = dict(REVERT_API, **{
            "GET %sgit/ref/heads/brain/c/revert-1" % P: {"ref": "refs/heads/brain/c/revert-1", "object": {"sha": R}},
            "GET %sgit/commits/%s" % (P, R): {"sha": R, "tree": {"sha": T1}, "parents": [{"sha": M}]}})
        self.assertEqual(cli("replay", api=standing, request=req), cli("replay", api=REVERT_API, request=req))
        wr = W.Writer(REPO, W.Replay(standing))
        W.run_request(req, wr)
        self.assertEqual([(m, p) for m, p, _ in wr.sent], [
            ("GET", P + "git/commits/" + M), ("GET", P + "git/commits/" + F1),
            ("GET", P + "git/ref/heads/brain/integration"), ("POST", P + "git/commits"), ("POST", P + "git/refs")])
        moved = dict(REVERT_API, **{"GET %sgit/ref/heads/brain/integration" % P: {
            "ref": "refs/heads/brain/integration", "object": {"sha": H}}})
        code, out = cli("replay", api=moved, request=req)
        self.assertEqual((code, out), (1, dict(REFUSED, reasons=["revert_not_head"])))

    def test_refuse_main_and_lookalikes(self):
        api = {"PATCH %sgit/refs/heads/main" % P: {"ref": "refs/heads/main"},
               "POST %sgit/refs" % P: {"ref": "x"}, "PATCH %sgit/refs/heads/brain" % P: {}}
        for op, ref, reason in (("update", "refs/heads/main", "ref_outside_brain"),
                                ("branch", "refs/heads/main", "ref_outside_brain"),
                                ("update", "refs/heads/brain", "ref_outside_brain"),
                                ("branch", "refs/heads/brainx/y", "ref_outside_brain"),
                                ("branch", "refs/heads/Brain/y", "ref_outside_brain"),
                                ("branch", "refs/tags/brain/y", "ref_outside_brain"),
                                ("branch", "brain/c/1", "ref_outside_brain"),
                                ("branch", "refs/heads/brain/../main", "ref_invalid"),
                                ("update", "refs/heads/brain/./x", "ref_invalid"),
                                ("branch", "refs/heads/brain//x", "ref_invalid"),
                                ("update", "refs/tags/xbrain/c/1", "ref_outside_brain"),  # 11 chars, then brain/
                                ("branch", "xxxxxxxxxxxbrain/c/1", "ref_outside_brain")):
            code, out = cli("replay", api=api, request={"op": op, "repo": REPO, "ref": ref, "sha": A})
            self.assertEqual((code, out), (1, dict(REFUSED, reasons=[reason])), (op, ref))

    def test_branch_and_update_never_force(self):
        api = {"POST %sgit/refs" % P: {}, "PATCH %sgit/refs/heads/brain/c/x" % P: {}}
        self.assertEqual(cli("replay", api=api, request={"op": "branch", "repo": REPO, "ref": "refs/heads/brain/c/x",
                                                         "sha": A}),
                         (0, {"ok": True, "refs": ["refs/heads/brain/c/x"], "writes": ["POST %sgit/refs" % P],
                              "commit": None, "forced": False}))
        req = {"op": "update", "repo": REPO, "ref": "refs/heads/brain/c/x", "sha": A}
        self.assertEqual(cli("replay", api=api, request=req),
                         (0, {"ok": True, "refs": ["refs/heads/brain/c/x"],
                              "writes": ["PATCH %sgit/refs/heads/brain/c/x" % P], "commit": None, "forced": False}))
        wr = W.writer_for(req, W.Replay(api))
        W.run_request(dict(req, force=True), wr)  # a request cannot ask for force
        self.assertEqual(wr.sent, [("PATCH", P + "git/refs/heads/brain/c/x", {"sha": A, "force": False})])

    def test_forced_reports_what_was_sent(self):
        wr = W.Writer(REPO, W.Replay({}))
        wr.sent = [("PATCH", P + "git/refs/heads/brain/x", {"sha": A, "force": True})]
        self.assertTrue(W.outcome(wr)["forced"])
        wr.sent = [("PATCH", P + "git/refs/heads/brain/x", {"sha": A, "force": False}),
                   ("POST", P + "git/refs", {"ref": "refs/heads/brain/y", "sha": A, "force": True})]
        self.assertFalse(W.outcome(wr)["forced"])

    def test_commit_is_the_last_commit_sent(self):
        wr = W.Writer(REPO, W.Replay({}))
        wr.sent = [("POST", P + "git/commits", {"message": "a", "tree": A, "parents": []}),
                   ("GET", P + "git/commits/" + A, None),
                   ("POST", P + "git/commits", {"message": "b", "tree": B, "parents": [A]})]
        self.assertEqual(W.outcome(wr)["commit"], {"tree": B, "parents": [A]})

    def test_merge(self):
        self.assertEqual(cli("replay", api=MERGE_API, request={"op": "merge", "repo": REPO, "pr": 7}),
                         (0, {"ok": True, "refs": ["refs/heads/brain/integration"],
                              "writes": ["PUT %spulls/7/merge" % P], "commit": None, "forced": False}))
        wr = W.writer_for({"op": "merge", "repo": REPO, "pr": 7}, W.Replay(MERGE_API))
        W.run_request({"op": "merge", "repo": REPO, "pr": 7}, wr)
        self.assertEqual(wr.sent[-1][2], {"sha": H, "merge_method": "merge"})  # pinned to the head read

    def test_refuse_merge_into_main(self):
        for base, reason in (("main", "ref_outside_brain"), ("brain", "ref_outside_brain")):
            api = dict(MERGE_API, **{"GET %spulls/7" % P: dict(PULL, base={"ref": base})})
            self.assertEqual(cli("replay", api=api, request={"op": "merge", "repo": REPO, "pr": 7}),
                             (1, dict(REFUSED, reasons=[reason])))
        api = dict(MERGE_API, **{"GET %spulls/7" % P: dict(PULL, state="closed")})
        self.assertEqual(cli("replay", api=api, request={"op": "merge", "repo": REPO, "pr": 7}),
                         (1, dict(REFUSED, reasons=["merge_not_open"])))

    def test_pull_requests(self):
        api = {"POST %spulls" % P: {"number": 3}}
        for head, base in (("brain/c/1", "main"), ("main", "brain/integration"), ("brain/c/1", "refs/heads/main"),
                           ("brain/c/1", "brainx/integration")):
            code, out = cli("replay", api=api, request={"op": "pr", "repo": REPO, "head": head, "base": base,
                                                        "title": "t"})
            self.assertEqual((code, out), (1, dict(REFUSED, reasons=["ref_outside_brain"])), (head, base))
        req = {"op": "pr", "repo": REPO, "head": "refs/heads/brain/c/1", "base": "brain/integration", "title": "t"}
        self.assertEqual(cli("replay", api=api, request=req),
                         (0, {"ok": True, "refs": [], "writes": ["POST %spulls" % P], "commit": None, "forced": False}))
        wr = W.writer_for(req, W.Replay(api))
        W.run_request(req, wr)
        self.assertEqual(wr.sent[0][2]["head"], "brain/c/1")

    def test_check(self):
        api = {"POST %scheck-runs" % P: {"id": 1}}
        req = {"op": "check", "repo": REPO, "sha": A, "name": GATE, "conclusion": "success"}
        self.assertEqual(cli("replay", api=api, request=req),
                         (0, {"ok": True, "refs": [], "writes": ["POST %scheck-runs" % P], "commit": None,
                              "forced": False}))

    def test_unrecorded_call_is_unusable(self):
        code, out = cli("replay", api={}, request={"op": "branch", "repo": REPO, "ref": "refs/heads/brain/c/1",
                                                   "sha": A})
        self.assertEqual((code, out["ok"], out["refs"], out["writes"]), (2, False, [], ["POST %sgit/refs" % P]))
        self.assertTrue(out["error"].startswith("api: 404"), out["error"])
        no_ref = {k: v for k, v in REVERT_API.items() if k != "POST %sgit/refs" % P}
        code, out = cli("replay", api=no_ref,
                        request={"op": "revert", "repo": REPO, "merge_sha": M, "onto": "refs/heads/brain/integration",
                     "ref": "refs/heads/brain/c/revert-1"})
        self.assertEqual((code, out["refs"], out["commit"]), (2, [], {"tree": T1, "parents": [M]}))
        self.assertEqual(out["writes"], ["POST %sgit/commits" % P, "POST %sgit/refs" % P])

    def test_a_fault_after_a_write_reports_the_writes_and_the_type_only(self):
        """The one module handler kept (cli's rule 6): it knows what was sent, and writes the type, not the message."""
        from unittest import mock
        from test_cli import MARK, run_boundary
        real = W.run_request

        def faulty(req, wr):
            real(req, wr)
            raise RuntimeError(MARK)
        req = {"op": "revert", "repo": REPO, "merge_sha": M, "onto": "refs/heads/brain/integration",
               "ref": "refs/heads/brain/c/revert-1"}
        with tempfile.TemporaryDirectory() as tmp:
            api = os.path.join(tmp, "api.json")
            with open(api, "w", encoding="utf-8") as fh:
                json.dump(REVERT_API, fh)
            with mock.patch.object(W, "run_request", faulty), mock.patch.object(W.sys, "stdin", io.StringIO(json.dumps(req))):
                code, out, err = run_boundary(W.main, ["replay", api], W.FAULT_LINE)
        self.assertEqual((code, err), (2, ""))
        self.assertNotIn(MARK, out)
        self.assertEqual(json.loads(out), {"ok": False, "error": "internal error: RuntimeError",
                                           "refs": ["refs/heads/brain/c/revert-1"],
                                           "writes": ["POST %sgit/commits" % P, "POST %sgit/refs" % P],
                                           "commit": {"tree": T1, "parents": [M]}, "forced": False})

    def test_unusable(self):
        good = {"op": "branch", "repo": REPO, "ref": "refs/heads/brain/c/1", "sha": A}
        for args, api, req in ((("replay",), {}, "{"), (("replay",), "[", good), (("replay",), [], good),
                               (("replay",), {}, dict(good, op="delete")), (("replay",), {}, {"op": "branch"}),
                               (("replay",), {}, dict(good, sha="x")), (("replay",), {}, dict(good, repo="x")),
                               (("replay",), {}, dict(good, ref=7)),
                               (("replay",), {}, {"op": "merge", "repo": REPO, "pr": True}),
                               (("replay",), {}, {"op": "merge", "repo": REPO, "pr": "7"}),
                               (("replay",), {}, {"op": "merge", "repo": REPO, "pr": 0}),
                               (("replay",), {}, {"op": "merge", "repo": REPO, "pr": 10 ** 10}),
                               (("replay",), {}, {"op": "check", "repo": REPO, "sha": A, "name": "n",
                                                  "conclusion": "neutral"}),
                               (("replay",), {}, {"op": "pr", "repo": REPO, "head": "brain/c/1",
                                                  "base": "brain/integration", "title": ""}),
                               (("replay",), {}, {"op": "revert", "repo": REPO, "merge_sha": M, "onto": "brain/x",
                                                  "ref": "refs/heads/brain/c/r"}),
                               (("replay",), REVERT_API, {"op": "revert", "repo": REPO, "merge_sha": M,
                                                          "onto": "refs/heads/brain/integration",
                                                          "ref": "refs/heads/brain/c/r", "message": ""}),
                               (("guard",), {}, good), ((), None, good)):
            code, out = cli(*args, api=api, request=req)
            self.assertEqual(code, 2, (args, api, req))
            self.assertFalse(out["ok"])
            self.assertIn("unusable", out["error"])


if __name__ == "__main__":
    unittest.main()
