"""What merging one accepted candidate, or reverting a red merge, writes on the target, in one place (stage 0; called
by ``activate`` and D6 and D7 of ``yaz``).

Rules: asama-0/08 (an accepted candidate is applied to ``brain/integration``'s head), asama-0/01 D6 (``yaz``
writes ``brain/c/<id>``, the pull request, the check and the merge; every ref under ``refs/heads/brain/``),
tohum/01b (``brain/integration`` takes changes only by pull request, merges are serial), tohum/07 (a verified red
merge is reverted; the revert passes the gate like a merge), ``target.write`` (MF9, the
one writer; its guard checks every request).

``applied(tree, diff_text)``: the candidate's one changed file after its diff, ``{reasons, path, content, hunks}``. The
diff must parse (``gate.diffguard.parse``) and change exactly one file (``diff_not_one_file`` otherwise: the gate's
criterion 4 lets a candidate change only its finding's file, and nothing here writes more than one); the base file is
read from ``tree`` at the block's path (a regular file, no symbolic link on its way, else ``base_file_missing``) and
the hunks applied (``gate.diffguard.apply``, which takes only an in-place text change: a creation, deletion, rename,
copy, mode change or binary patch is ``patch_does_not_apply`` too). ``hunks`` are the block's text hunks in diff
order, each ``{old_start, old_count, new_start, new_count}`` as its ``@@`` header gives them (``gate.diffguard.HUNK_RANGE``; empty for
a block with no hunk), the ranges ``ledger.events.hunk_covered`` records. ``content`` and ``hunks`` are ``None`` with
a reason.

``land(writer, cid, path, content, base, check)``: first the read of the closed pull requests from ``brain/c/<cid>``
into ``brain/integration`` (``refuse_closed``, ``Writer.closed_pulls``): when one was closed without a merge the landing is ``Refused``
(``pull_closed``) with nothing sent after that read, no object and no ref (tohum/01b:75-80: a fix is one pull
request, and a closed one ends it; so no second pull request of one candidate branch is opened here). Then branch
``brain/c/<cid>`` at ``base``, one commit setting ``path``
to ``content``, a pull request into ``brain/integration``, a ``success`` check run named ``check`` on the commit, and
the merge pinned to that commit; returns ``{pull, head_sha, merge_sha}``. Each step is one ``target.write`` call;
an error leaves the earlier steps written (the caller names them, ``writer.written``). The next
cycle that decides the same merge on the same base takes them up (``target.write``, "Standing branch": the branch,
its commit when it is exactly this one, its open pull request) and creates only those of the three that are
missing; the check and the merge are sent in every attempt, so a check an earlier attempt posted is posted a second
time on the same commit (no route here reads a commit's check runs). A standing branch that is anything else is
``Refused`` (``branch_differs``).

``plant(writer, cycle_id, path, content, base, check)``: D8's planted merge (the revert drill's, ``loop.drill``), the
same five steps on branch ``brain/drill/<cycle_id>``, its title and check summary saying it is planted by the drill
and is not a gate decision; returns ``{pull, head_sha, merge_sha}``. ``harness.revert_drill.run_drill`` makes the same
writes through the same function (``pull_merge``). A planted merge is no fix: its closed pull requests are not
read, and neither are a revert's (tohum/01b:78-79: a revert's closed pull request does not end the revert).

``revert(writer, merge_sha, runs, facts, check)``: D7's revert of ``merge_sha``, ``brain/integration``'s head, when
``gate.revert.assess`` of ``runs`` and ``facts`` is a revert: ``gate.revert.revert_red`` (the revert commit, whose tree is the merge's first
parent's, on ``brain/revert/<merge_sha>``, and its pull request into ``brain/integration``), then the same check and
pinned merge as a candidate's. Returns ``{cause, pull, commit, taken_up, merge_sha}`` (``merge_sha`` the revert's merge
commit, the row's ``head_sha``; ``taken_up`` ``gate.revert.revert_red``'s, which of the commit and the pull
request stood from an earlier attempt; ``revert_merge`` is that check and merge alone, which
``harness.revert_drill.run_drill`` finishes its own revert with). Runs and facts that are no revert are ``Unusable``,
before anything is written.

The genesis cycle (``activate``) creates ``brain/integration`` before it calls ``land``, so it asks ``refuse_closed``
among its own reads, before that write, and ``land`` reads a second time. Not covered, stated: a pull request closed
between those two reads (``land``'s refusal after the cut is the activation's failed write, as any refusal there).

Out of scope, stated: whether ``base`` is still ``brain/integration``'s head (the caller reads it before landing;
GitHub refuses a merge that is not a fast-forward of a moved base only by the ruleset's strict check); that the
file is the finding's (the gate's criterion 4, judged before).
"""

from __future__ import annotations

from typing import Any

from gate import diffguard
from gate import revert as gate_revert
from ledger import append
from profile import derive
from target import branches, write

CANDIDATE_PREFIX = branches.CANDIDATE_PREFIX
DRILL_PREFIX = "brain/drill/"
REVERT_PREFIX = "brain/revert/"


class Unusable(ValueError):
    pass


class HardStop(append.HardStop):
    """A cycle's hard stop after its checks (tohum/28: a chain break, a root that cannot be signed, the activation's
    failed write); ``written`` names the refs already written. An ordinary cycle's failed GitHub write is none
    (tohum/28:51-60): ``loop.write_cycle.WriteFailed``."""

    def __init__(self, message: str, written: list[str]):
        super().__init__("%s (written: %s)" % (message, ", ".join(written) or "nothing"))
        self.written = written


def applied(tree: str, diff_text: str) -> dict:
    """``{reasons, path, content}``: see the module docstring."""
    try:
        blocks = diffguard.parse(diff_text)
    except diffguard.DiffError:
        return {"reasons": ["diff_unusable"], "path": None, "content": None, "hunks": None}
    if len(blocks) != 1:
        return {"reasons": ["diff_not_one_file"], "path": None, "content": None, "hunks": None}
    path = blocks[0]["new"] or blocks[0]["old"]
    old = derive._read_regular(tree, path)
    if old is None:
        return {"reasons": ["base_file_missing"], "path": path, "content": None, "hunks": None}
    try:
        content = diffguard.apply(blocks[0], old)
    except diffguard.DiffError:
        return {"reasons": ["patch_does_not_apply"], "path": path, "content": None, "hunks": None}
    return {"reasons": [], "path": path, "content": content,
            "hunks": [{k: h[k] for k in diffguard.HUNK_RANGE} for h in blocks[0]["hunks"]]}


def pull_merge(writer: Any, branch: str, base: str, files: dict[str, bytes], onto: str, title: str, body: str,
               check: str, summary: str) -> dict:
    """``branch`` at ``base``, one commit of ``files``, a pull request into ``onto``, a ``success`` check named
    ``check`` on the commit and the merge pinned to it: ``{pull, head_sha, merge_sha}``. One sequence for a candidate,
    a planted drill merge and ``harness.revert_drill``'s; what of it stands from an earlier attempt is taken up
    (``Writer.commit_on``, ``Writer.standing_pull``)."""
    done = writer.commit_on(branch, base, files, title)
    head = done["commit"]
    pull = writer.standing_pull(branch, onto, head) if done["standing"] else None
    if pull is None:
        pull = writer.open_pull(branch, onto, title, body)
    return {"pull": pull, "head_sha": head, "merge_sha": _checked_merge(writer, pull, head, check, summary)}


def refuse_closed(writer: Any, cid: str) -> None:
    """``Refused`` (``pull_closed``) when a pull request from ``brain/c/<cid>`` into ``brain/integration`` was closed
    unmerged (tohum/01b:75-80): one read, nothing written."""
    if writer.closed_pulls(CANDIDATE_PREFIX + cid, branches.INTEGRATION):
        raise write.Refused([write.PULL_CLOSED])


def land(writer: Any, cid: str, path: str, content: bytes, base: str, check: str) -> dict:
    """Branch, commit, pull request, check and merge of one accepted candidate onto ``brain/integration``, unless a
    pull request from its branch was closed unmerged (``pull_closed``, before anything is written)."""
    refuse_closed(writer, cid)
    return pull_merge(writer, CANDIDATE_PREFIX + cid, base, {path: content}, branches.INTEGRATION, "candidate %s" % cid,
                      "accepted by the gate (asama-0/08)", check, "gate: merge")


def plant(writer: Any, cycle_id: str, path: str, content: bytes, base: str, check: str) -> dict:
    """D8's planted merge onto ``brain/integration`` (see the module docstring)."""
    return pull_merge(writer, DRILL_PREFIX + cycle_id, base, {path: content}, branches.INTEGRATION,
                      planted_title(cycle_id), PLANTED_BODY, check, planted_summary(cycle_id))


PLANTED_BODY = "planted by exit.drill (revert)"


def planted_title(cycle_id: str) -> str:
    return "drill %s: planted merge" % cycle_id


def planted_summary(cycle_id: str) -> str:
    return "planted by exit.drill (revert) for cycle %s; not a gate decision" % cycle_id


def revert(writer: Any, merge_sha: str, runs: Any, facts: Any, check: str) -> dict:
    """D7's revert of ``merge_sha`` onto ``brain/integration`` (see the module docstring)."""
    done = gate_revert.revert_red(writer, runs, facts, merge_sha, branches.INTEGRATION, REVERT_PREFIX + merge_sha)
    if not done["reverted"]:  # revert_red sent nothing
        raise Unusable("the sentinel's runs and facts are no red (%s): nothing to revert" % done["verdict"])
    return {"cause": done["cause"], "pull": done["pull"], "commit": done["commit"], "taken_up": done["taken_up"],
            "merge_sha": revert_merge(writer, merge_sha, done, check)}


def revert_merge(writer: Any, merge_sha: str, done: dict, check: str) -> str:
    """The gate's check on the revert commit ``gate.revert.revert_red`` made of ``merge_sha`` (``done``, a revert)
    and its pull request's pinned merge. Returns the merge commit: the head the revert leaves, the revert row's
    ``head_sha`` (tohum/26f:78-79)."""
    summary = "gate: revert of %s, cause %s" % (merge_sha, done["cause"])
    return _checked_merge(writer, done["pull"], done["commit"], check, summary)


def _checked_merge(writer: Any, pull: Any, head: str, check: str, summary: str) -> str:
    """The gate's ``success`` check on ``head``, then the pull request's merge pinned to it: one step for a
    candidate and a revert."""
    if pull is None:
        raise write.ApiError(None, "pull request created without a number")
    writer.check(head, check, "success", summary)
    return writer.merge(pull, head)
