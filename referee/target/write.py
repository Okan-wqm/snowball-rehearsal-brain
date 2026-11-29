"""``target.write``: the referee's one way to write to a target repository (stage 0, MF9).

Rules: asama-0/14 row 9, asama-0/09 test 49, tohum/29i (group ``refs``: the replay command), asama-0/02 property 13 (the target is written only through
the API and only under ``refs/heads/brain/**``; writes to ``main``: 0), tohum/26a (``target.write``: branch,
PR, check, merge or revert request; GitHub REST and Git Data API), tohum/01b (``brain/integration`` takes
changes only by pull request, merges are serial), tohum/07 (the referee reverts a merge), asama-0/09 test 25
(the revert commit's tree is the tree of the merge's first parent), tohum/07 (no force push).

Every request passes ``Guard.check`` before it is sent; a refused request is never sent (``Refused``). The
guard allows exactly these routes, under ``/repos/<owner>/<repo>/`` of the one configured repository, and
nothing else (no contents API, no ``merges`` endpoint, no ref deletion, no repository settings, no GraphQL,
no other repository):

- ``GET git/ref/heads/<branch>``, ``GET git/commits/<sha>``, ``GET pulls/<n>``, ``GET commits/<sha>/pulls``
  (reads; ``<branch>`` must be a valid branch name, it need not be under ``brain/``; ``<sha>`` is 40 lowercase hex);
- ``GET pulls?state=closed&head=<owner>:brain/c/<id>&base=brain/integration&per_page=100`` (a read, the one route
  with a query, taken only in this spelling, ``Guard.closed_route``'s, tohum/29u:47-53: ``<owner>`` is the
  configured repository's, the head is a candidate's branch, ``brain/c/<id>`` with ``<id>`` a candidate id
  (``runner.candidate_rerun.ID``, without a dot; tohum/29u:63-68), the base is ``brain/integration`` and no other;
  "Closed pull" below);
- ``POST git/refs`` ``{ref, sha}``: ``ref`` under ``refs/heads/brain/``;
- ``PATCH git/refs/heads/<branch>`` ``{sha, force?}``: branch under ``brain/``, ``force`` absent or false;
- ``POST git/commits`` ``{message, tree, parents}``: zero, one or two parents (creates an object, writes no ref;
  zero parents is the root commit of the orphan ``brain/state``, tohum/01a and tohum/24);
- ``POST git/blobs`` ``{content, encoding: base64}``: ``content`` is canonical base64 (creates an object,
  writes no ref);
- ``POST git/trees`` ``{base_tree?, tree}`` (no ``base_tree``: a tree holding only ``tree``, for an orphan
  branch's root commit): ``tree`` is a non-empty list of ``{path, mode: 100644, type: blob,
  sha}`` with distinct paths; a path is ``[A-Za-z0-9._/-]`` components, none empty, ``.``, ``..`` or ``.git``
  (any case), so only plain files are set, never a link, a submodule or an executable (creates an object,
  writes no ref);
- ``POST pulls`` ``{title, head, base, body?}``: ``head`` and ``base`` are branches under ``brain/`` of this
  repository (a ``owner:branch`` head is not a valid name);
- ``POST check-runs`` ``{name, head_sha, status: completed, conclusion: success|failure, output?}`` (a check
  writes no ref; it may name any commit);
- ``PUT pulls/<n>/merge`` ``{sha, merge_method: merge, commit_title?}``: only a pull request this guard has
  read (``GET pulls/<n>``) as open, with base and head under ``brain/`` and head sha equal to ``sha``. ``merge_method`` is ``merge`` so that a merge has two parents and its first
  parent is the base it was made on (the revert rule reads that).

Fields outside the listed ones, a body that is not an object, a sha that is not 40 lowercase hex, and a path
with a query (but the one read of closed pull requests above, in its one spelling), fragment, ``%``, backslash, whitespace, ``..``, an empty segment or a trailing slash are
refused. A branch name under ``brain/`` (``ref_invalid`` otherwise) is ``[A-Za-z0-9._/-]`` only, with git's
rules on top: no empty component (no leading, trailing or double slash), no component starting with ``.`` or
ending with ``.lock``, no ``..``, no trailing ``.``. Prefixes are exact and case-sensitive: ``refs/heads/Brain/x``,
``refs/heads/brain`` and ``refs/heads/brainx/y`` are outside.

Revert (``revert_commit``): only the current head of the branch it is made onto (``onto``) may be reverted,
and only a commit with exactly two parents (a merge); the revert commit has tree = the first parent's tree and
one parent, ``onto``'s head (which is the merge). A merge that is not the head is refused
(``revert_not_head``), since the first parent's tree would also undo every later merge. ``Writer.revert``
reads the merge, its first parent and ``onto``'s head, then puts the commit on a new branch under ``brain/``;
``brain/integration`` takes no direct push (tohum/01b), so the caller opens a pull request from that branch
(``open_pull``) and merges it like any candidate, which leaves the first parent's tree on ``onto``.

Standing revert (``Writer.revert``, ``Writer.standing_pull``). A revert that ended between its branch and its
merge leaves the branch standing, and its name is the merge's, so the next cycle's revert of the same merge meets
it. Observed live (loop run 45268983995 ended on the revert pull's merge, 405; loop run 45280652647, the next
cycle, then ended ``422: POST git/refs; GitHub: Reference already exists``; read from GitHub afterwards: the
branch's head was a commit with the first parent's tree and the merge as its one parent, its pull request open,
and ``GET commits/<that head>/pulls`` answered a list holding that pull with ``number``, ``state``, ``base.ref``,
``head.ref`` and ``head.sha``). Rules, each with a test in ``test_write``:

1. ``Writer.revert`` with ``take_up`` reads ``revert_branch`` after the three reads above and before it creates
   anything. A 404: the commit and the branch are created (``standing`` false). Without ``take_up`` (the default,
   and the command line's ``revert``: tohum/29i lists that request's calls, and a call answered 404 is its exit
   2) the branch is not read, the calls are the five above, and a standing branch is GitHub's 422 to the new ref.
2. The branch reads: its head commit is read. Tree and parents equal to the revert's (``revert_commit``): no
   object and no ref is created, the answer names that head (``standing`` true). Anything else is refused
   (``revert_branch_differs``) with nothing written. The standing commit's message is not compared: it is the
   earlier attempt's text and may name another cause.
3. ``Writer.standing_pull(head, base, sha)`` reads ``GET commits/<sha>/pulls`` and gives the number of the one pull
   in the answer that is ``open``, from ``head`` into ``base``, with head sha ``sha``; ``None`` when there is none;
   an ``ApiError`` when there are two, when the answer is no list, or when an item lacks one of those fields. The
   answer is not kept by the guard: a merge of that number reads the pull itself (``GET pulls/<n>``) and is held to
   the guard's merge rules by that read.

The caller (``gate.revert.revert_red``, the loop's and the drill's revert) reverts with ``take_up``, asks for the
standing pull only on a standing branch and opens a pull request when there is none. GitHub's REST page for the
route (read 2026-11-24): it asks ``pull_requests: read``, lists merged and open pulls for a commit that is not on
the default branch (a revert's commit is on ``brain/`` only), 30 a page. Outside, stated: only the answer's first
page is read (a standing pull beyond it is not found, the pull request is opened again and GitHub's refusal ends
the cycle as before); a branch another actor put there is taken up when its head is exactly that commit shape, since merging it
leaves the same tree on ``onto`` whoever made it; a standing branch whose pull request was already merged is not
met here (``onto``'s head is then no longer the merge: ``revert_not_head``).

Standing branch (``Writer.commit_on``, caller ``target.land.pull_merge``: a candidate's ``brain/c/<id>``, a drill's
``brain/drill/<cycle>``). The same class as the standing revert, not observed live: read from the code (the
sequence is a branch, a commit, a pull request, a check and a merge, each one call, and an error after the first
leaves the earlier ones written) and from the rehearsal toy, where ``brain/c/good`` stands after its merge. A
candidate's branch is named by its id, which the next cycle uses again when it decides the same merge again. The
loop's planted merge (``land.plant``) is named by the running cycle, which no later cycle is (the run's id and
attempt), so its read answers 404 unless another actor put the branch there; ``harness.revert_drill.run_drill``
names its branch by the commitment's cycle, so a second ``run_drill`` of one commitment meets the first one's
branch. The rules are the same for all three. Rules, each with a test in ``test_write``:

1. ``commit_on(branch, base, files, message)`` reads ``branch`` before it creates anything. A 404: the branch is
   created at ``base``, then the commit as in rule 2.
2. The branch stands at ``base`` (an earlier attempt ended between its two calls): the tree (``files`` on
   ``base``'s), the commit and the branch's move to it, as ``commit_files`` makes them. ``standing`` false.
3. The branch stands elsewhere: its head commit is read, and unless ``base`` is its one parent it is refused
   (``branch_differs``) with nothing created. Then the tree is posted (GitHub answers the sha of a tree it holds
   already, so a taken-up branch gains no object; a refused one leaves a blob and a tree no ref reaches) and the
   head's tree must be it, else ``branch_differs``. Equal: no commit and no ref is created, the answer names that
   head (``standing`` true); the caller asks for its open pull request (rule 3 above) and opens one when there is
   none. The standing commit's message is not compared.

Outside, stated: a branch that stands after its pull request was merged (an id used a second time; the base has
moved, so the head's parent is not ``base``) is refused ``branch_differs`` whenever it is asked for; the cycle does
not ask for the id of a merge its ledger holds since the last genesis (tohum/26p:76-80, ``candidate_id_used``:
``loop.decide`` judges no such candidate), and for any other the caller, ``loop.job``, makes this refusal that
candidate's reject.

Closed pull (``Writer.closed_pulls``, caller ``target.land.land``; tohum/01b:75-80: a pull request from the
candidate's branch that was closed without a merge ends that fix, and seeing it wants a read of closed pull requests
in this guard, GET only). Rule 3 above does not see one: it reads the pulls of a commit, and GitHub's REST page for
that route says a commit that is not on the default branch lists its open pulls and the merged one (read as
documentation; a closed one was never observed live there). So the closed pulls are read by the branch's name, from
GitHub's list of pull requests ("List pull requests": ``state``, ``head`` as ``<owner>:<branch>``, ``base``,
``per_page`` at most 100; read as documentation, not observed live; the route asks ``pull_requests: read``, which
the reads above ask too). Rules, each with a test in ``test_write``:

1. ``closed_pulls(head, base)`` sends that one read for a candidate's branch ``brain/c/<id>`` and the base
   ``brain/integration`` (tohum/29u:50-52; for any other head or base the guard's ``Refused``, nothing sent: a
   revert's branch, a drill's, ``brain/state``, ``brain/c/`` with two components after it) and gives the numbers, ascending, of the answer's items with ``state`` ``closed``, ``head.ref`` ``head``,
   ``base.ref`` ``base`` and ``merged_at`` ``null``. An item that is merged (``merged_at`` a non-empty string), is
   not closed, or names another head or base is passed over: the filters are GitHub's, and the answer is read
   again here.
2. An ``ApiError``: an answer that is no list; an item without ``number``, ``state``, ``base.ref``, ``head.ref`` or
   ``head.sha`` (``_pull``), without the key ``merged_at``, or whose ``merged_at`` is neither ``null`` nor a
   non-empty string; and an answer of ``CLOSED_PAGE`` items or more none of which counts, since only the first
   page is read and what lies beyond it is not known.

Outside, stated: a pull request closed from a fork's branch of the same name is told apart only by GitHub's
``head`` filter (an item's repository is not read here); a pull request the writer's own earlier merge closed is
merged and is not counted; who closed it and when is not read, so one that GitHub closed because its branch was
deleted (tohum/25a's deletion before a genesis) counts like a person's, also after that genesis (tohum/29u:57-61:
no bound of time, the built refusal stands). The guard judges ``<id>`` by the one form a candidate id has
(``runner.candidate_rerun.ID``, without a dot; tohum/29u:63-68: a ready candidate's and a run-time candidate's
alike; every id of that form makes a valid branch name); that the id is the cycle's decided candidate is the caller's (``target.land``).

Known limits, stated: the base of a pull request is checked from the response the guard saw; GitHub's merge
endpoint pins the head (``sha``), not the base, so a base changed between that response and the merge is not
seen here (in write mode the target's ruleset keeps the writer App off ``main``, tohum/21). A merge is taken
as done when the API answers ``merged: true`` with a sha; the base's new head is not read back (29i fixes
the calls a merge makes). Rulesets are enforced by GitHub, not here.

Merge read (``Writer.merge``). GitHub computes a pull request's ``mergeable`` in a background job and answers
``mergeable: null`` until it is done (its REST page for ``GET pulls/<n>``; read as documentation, not observed
live), and the writer merges right after it opens the pull request. Rules, each with a test in ``test_write``:
a read whose body carries the key ``mergeable`` with ``null`` is repeated after ``MERGE_PAUSE_S`` seconds, at most
``MERGE_READS`` reads in all; the merge is sent after the first read that answers anything else (``true``,
``false``, or no ``mergeable`` key, the form of tohum/29i's recorded reads), or after the last read; it is pinned
to the head sha of the last read, and every read passes the guard's pull rules again. Outside: what GitHub
answers to a merge sent while ``mergeable`` is still ``null`` or is ``false`` (the ``PUT`` is sent and its answer
is taken as any other).

Merge send (``Writer.merge``). The target's ruleset wants the gate's check on the head, and the writer posts
that check right before it merges (``land._checked_merge``: candidate, drill plant, revert). Observed live once
(loop run 45268983995, the sentinel's revert pull on the rehearsal toy): the ``PUT`` was answered 405 "Required
status check ... is expected" about two seconds after the pull was opened and the check posted; read afterwards,
the pull was open and clean with the check ``success`` on its head, and three earlier reverts had merged the
same way. Read as: GitHub's merge did not yet see the check it had just accepted (my reading of one event, not
a documented rule). Rules, each with a test in ``test_write``: a ``PUT`` answered 405 is sent again after
``MERGE_RESEND_PAUSE_S`` seconds and a new read of the pull, at most ``MERGE_SENDS`` sends in all; each send
carries the same pinned sha; when that read shows the pull not open or its head off the pin, the 405 is raised
and nothing more is sent; a read that fails raises its own error; every read passes the guard's pull rules
again (a base outside ``brain/`` is ``Refused``); any other status is raised at once; after the last send the
405 is raised as it came. Outside: why GitHub answered 405 is not read from its message (any 405 is sent again,
also a missing check or a conflict, which then costs the pauses and ends in the same 405); both numbers are
chosen, not measured (one event shows only that two seconds after the check were not enough once); a merge that
GitHub did carry out while answering 405 would be read as "not open" and end in that 405; the ledger does
not say how many times a merge was sent (tohum/07:76-77): ``Writer.merge_sends`` counts them from ``sent``, each
pull request's ``PUT`` whatever it was answered (also a send that got no answer), for the ``yaz`` job's line
(``loop.job``, ``merge_sends``).

State commit (``commit_files``, caller ``ledger.append``, MF10): one direct commit on a ``brain/`` branch
(``brain/state`` takes no pull request, tohum/01b) whose parent is the head the caller read its files at:
the head is read first and a different head is refused (``state_head_moved``) before any object is created;
blobs, one tree on the head's tree, the commit, then a fast-forward update (``force: false``). A head that
moves between that read and the update makes the update a non-fast-forward, which the ruleset on
``brain/state`` (``non_fast_forward``, tohum/25a row 3) refuses; that refusal is GitHub's, not tested here.

Orphan (``open_orphan``, caller ``activate``, MF18): genesis opens ``brain/state`` as an orphan branch (tohum/01a,
tohum/24): the branch must not exist (``branch_exists``, read first, before any object is created); blobs, a tree
without ``base_tree``, a commit with no parent, then ``POST git/refs``, which GitHub refuses for an existing ref.

Transport: ``HttpTransport`` sends to ``https://api.github.com`` with the token; it follows no redirect (a
redirect would carry the token and the write elsewhere), so a 3xx is an ``ApiError``. ``Writer`` takes any
callable ``(method, path, body) -> (status, json)``; tests give it an in-process fake.

What GitHub said (``said``; the seventh (B)'s ``yaz`` line was ``ApiError: 422: POST .../git/refs`` and did not
say which rule refused the branch). An ``ApiError`` for a status outside 2xx, raised by ``Writer`` or by
``HttpTransport``, ends with what the answer's JSON body says, by these rules, each with a test in ``test_write``:

1. Read: the body's ``message`` when it is a string, then of at most ``SAID_ERRORS`` first items of its ``errors``
   when that is a list: an item that is a string; a ``dict`` item's ``message`` when a string, else its ``resource``,
   ``field`` and ``code`` that are strings, joined with ``.`` (GitHub's REST page "Client errors"; read as
   documentation). The parts that are not empty or all whitespace are joined with `` | ``. A body that is not an
   object, or gives no such part: nothing is added.
2. Written: every run of whitespace (``str.split``'s) is one space, every other character outside ``[A-Za-z0-9 .,:;'()/_|-]`` is ``?``,
   and the text is cut at ``SAID_MAX`` characters, as ``; GitHub: <text>``.
3. Withheld: when ``gate.secrets.scan`` (kind ``row``) matches the text of rule 1 as read (before rule 2 changes
   a character or cuts it), none of it is written, only ``; GitHub's message withheld (secret scan)``.

Outside: an error body that is not JSON (nothing is added), fields other than those of rule 1, and whether the
message names the cause (it is GitHub's text, not judged here).

Two credentials, one rule (``APP_READ``; spec/tohum/CHANGELOG.md 2026-11-15: GitHub answers ``GET /app`` to the
App's JWT and 401 to an installation token). ``GET /app``, exactly that method and path, is sent with ``app()``,
the App's JWT (``target.app_jwt.token``; ``loop.job`` gives it in the genesis cycle only); every other request is
sent with the installation token. A request under ``/app/`` (the App's own routes, which mint tokens and read
installations) or another method on ``/app`` is refused before any socket, with or without ``app``: the JWT is
never sent anywhere else, and the token is not sent where GitHub would only answer the JWT. ``GET /app`` without
``app`` is refused the same way.

Every request the writer sends is kept (``sent``), and the refs each successful write wrote, as the guard
names them (``written``): the outputs below come from those, not from the responses.

Command line (tohum/29i), one JSON line::

    python -m target.write replay API_JSON     stdin: one request
        API_JSON = {"METHOD /repos/...": response body}: a recorded API, played in process without a
        network; a recorded call answers 200 with its body, any other call 404.
        request = {op: branch, repo, ref, sha} | {op: update, repo, ref, sha} | {op: pr, repo, head, base,
                  title} | {op: check, repo, sha, name, conclusion} | {op: merge, repo, pr}
                  | {op: revert, repo, merge_sha, onto, ref, message?}
        -> {ok, refs: [refs written, sorted], writes: ["METHOD /path" of every call but GET, in order],
            commit: {tree, parents} of the revert's new commit | null, forced: a PATCH carried force true,
            reasons?, error?}
        exit 0 written; 1 refused by a rule (nothing written); 2 unusable request or a call the API
        did not answer with 2xx (a 404 included).

``ref``, ``onto`` and a pull request's ``head`` and ``base`` may be given as ``refs/heads/<branch>``; a
``head`` or ``base`` may also be a bare branch name. Every ref the request names to be written is checked
before the first call; ``onto`` is only read.
"""

from __future__ import annotations

import base64
import binascii
import http.client
import json
import re
import sys
import time
import urllib.request
from typing import Any, Callable

from gate import secrets
from runner import candidate_rerun
from target import branches
import cli
import httpbody

API = "https://api.github.com"
HEADS = "refs/heads/"
BRAIN = "refs/heads/brain/"

_SHA = re.compile(r"[0-9a-f]{40}")
_NAME = re.compile(r"[A-Za-z0-9._/-]+")
_REPO = re.compile(r"[A-Za-z0-9._-]+/[A-Za-z0-9._-]+")
_N = r"[1-9][0-9]{0,9}"
_MERGE_REST = r"pulls/(%s)/merge" % _N  # a pull request's merge, after the repository's prefix
_CONCLUSIONS = ("success", "failure")
BRANCH_DIFFERS = "branch_differs"  # ``commit_on``'s refusal of a standing branch that is not its commit
PULL_CLOSED = "pull_closed"  # ``target.land.land``'s refusal of a candidate whose pull request was closed unmerged
# The refusals of a landing that are its candidate's alone, with nothing written (tohum/26p "Yarım kalmış merge",
# tohum/01b:75-80): ``loop.write_cycle`` hands exactly these back to be decided again.
LANDING_REFUSALS = (BRANCH_DIFFERS, PULL_CLOSED)
CLOSED_PAGE = 100  # the items one read of a branch's closed pull requests asks for (GitHub's largest page)
_CLOSED = re.compile(r"pulls\?state=closed&head=([^:&]+):([^&]+)&base=([^&]+)&per_page=%d" % CLOSED_PAGE)

Transport = Callable[[str, str, Any], "tuple[int, Any]"]


class Refused(Exception):
    """The guard refused a request; it was not sent."""

    def __init__(self, reasons: list[str]):
        super().__init__(", ".join(reasons))
        self.reasons = reasons


class ApiError(Exception):
    """The API answered with an error status, or with a body that does not say what was asked, or the transport
    gave no answer (a timeout, a connection that broke: status ``None``; whether GitHub carried the request out is
    then not known, and ``Writer.written`` does not name its refs)."""

    def __init__(self, status: int | None, message: str, body: Any = None):
        super().__init__("%s: %s%s" % (status, message, said(body)))
        self.status = status


SAID_MAX = 300
SAID_ERRORS = 3
_SAID_OTHER = re.compile(r"[^A-Za-z0-9 .,:;'()/_|-]")


def said(body: Any) -> str:
    """What an error answer's JSON ``body`` says, as the end of an ``ApiError``'s text (module docstring, "What
    GitHub said"); ``""`` when it says nothing readable."""
    if not isinstance(body, dict):
        return ""
    parts = [body.get("message")]
    errors = body.get("errors")
    for item in errors[:SAID_ERRORS] if isinstance(errors, list) else []:
        if isinstance(item, dict):
            named = ".".join(item[k] for k in ("resource", "field", "code") if isinstance(item.get(k), str))
            item = item["message"] if isinstance(item.get("message"), str) else named
        parts.append(item)
    read = " | ".join(part for part in parts if isinstance(part, str) and part.strip())
    if not read:
        return ""
    if secrets.scan(read, "row"):
        return "; GitHub's message withheld (secret scan)"
    return "; GitHub: %s" % _SAID_OTHER.sub("?", " ".join(read.split()))[:SAID_MAX]


class Unusable(ValueError):
    pass


# ---------------------------------------------------------------- refs

def branch_syntax(name: Any) -> bool:
    """A branch name (after ``refs/heads/``) this module accepts at all."""
    if not isinstance(name, str) or not _NAME.fullmatch(name) or ".." in name or name.endswith("."):
        return False
    return all(part and not part.startswith(".") and not part.endswith(".lock") for part in name.split("/"))


def file_path(path: Any) -> bool:
    """A path a tree entry may set: ``[A-Za-z0-9._/-]`` components, none empty, ``.``, ``..`` or ``.git``."""
    return (isinstance(path, str) and bool(_NAME.fullmatch(path))
            and all(part not in ("", ".", "..") and part.lower() != ".git" for part in path.split("/")))


def _b64(text: Any) -> bool:
    """``text`` is base64 in its canonical form (what ``base64.b64encode`` writes): it encodes back to itself, so a
    character outside the alphabet, which ``b64decode`` drops, is refused by the comparison."""
    try:
        return isinstance(text, str) and base64.b64encode(base64.b64decode(text)).decode() == text
    except (ValueError, binascii.Error):
        return False


def ref_reasons(ref: Any) -> list[str]:
    """``[]`` when ``ref`` is a writable ref: a valid branch under ``refs/heads/brain/``."""
    if not isinstance(ref, str) or not ref.startswith(BRAIN):
        return ["ref_outside_brain"]
    return [] if branch_syntax(ref[len(HEADS):]) else ["ref_invalid"]


def branch_reasons(name: Any) -> list[str]:
    return ref_reasons(HEADS + name if isinstance(name, str) else name)


# ---------------------------------------------------------------- guard

def _keys(body: Any, required: set[str], optional: set[str] = frozenset()) -> bool:
    return isinstance(body, dict) and required <= set(body) <= required | optional


def _sha(value: Any) -> bool:
    return isinstance(value, str) and bool(_SHA.fullmatch(value))


def _text(value: Any, empty: bool = False) -> bool:
    return isinstance(value, str) and (empty or bool(value))


class Guard:
    """The route and ref rules of the module docstring, with the pull requests seen in responses."""

    def __init__(self, repo: str, pulls: dict[int, dict] | None = None):
        if not isinstance(repo, str) or not _REPO.fullmatch(repo) or ".." in repo:
            raise Unusable("repo must be owner/name")
        self.prefix = "/repos/%s/" % repo
        self.owner = repo.split("/")[0]
        self.pulls: dict[int, dict] = dict(pulls or {})

    def closed_route(self, head: str, base: str) -> str:
        """The read of the closed pull requests from ``head`` into ``base``, under the repository's prefix
        (module docstring, "Closed pull"): the one spelling ``check`` takes."""
        return "pulls?state=closed&head=%s:%s&base=%s&per_page=%d" % (self.owner, head, base, CLOSED_PAGE)

    def _closed(self, path: Any) -> bool:
        if not isinstance(path, str) or not path.startswith(self.prefix):
            return False
        m = _CLOSED.fullmatch(path[len(self.prefix):])
        if not m or m.group(1) != self.owner or m.group(3) != branches.INTEGRATION:
            return False
        head = m.group(2)
        return head.startswith(branches.CANDIDATE_PREFIX) \
            and bool(candidate_rerun.ID.fullmatch(head[len(branches.CANDIDATE_PREFIX):]))

    def _rest(self, path: Any) -> str | None:
        if not isinstance(path, str) or not path.startswith(self.prefix):
            return None
        rest = path[len(self.prefix):]
        if re.search(r"[?#%\\\s]", rest) or ".." in rest or rest.endswith("/") or "//" in rest:
            return None
        return rest

    def check(self, method: Any, path: Any, body: Any = None) -> tuple[list[str], list[str]]:
        """Return ``(reasons, refs)``: why the request is refused, and the refs it writes when allowed."""
        if method == "GET" and self._closed(path):  # the one route with a query, which ``_rest`` takes none of
            return ([] if body is None else ["body_invalid"]), []
        rest = self._rest(path)
        if rest is None:
            return ["route_not_allowed"], []
        if method == "GET":
            if body is not None:
                return ["body_invalid"], []
            m = re.fullmatch(r"git/ref/heads/(.+)", rest)
            if m:
                return ([] if branch_syntax(m.group(1)) else ["ref_invalid"]), []
            if re.fullmatch(r"git/commits/[0-9a-f]{40}|commits/[0-9a-f]{40}/pulls|pulls/" + _N, rest):
                return [], []
            return ["route_not_allowed"], []
        if method == "POST" and rest == "git/refs":
            if not _keys(body, {"ref", "sha"}) or not _sha(body["sha"]):
                return ["body_invalid"], []
            reasons = ref_reasons(body["ref"])
            return reasons, ([] if reasons else [body["ref"]])
        if method == "PATCH":
            m = re.fullmatch(r"git/refs/heads/(.+)", rest)
            if not m:
                return ["route_not_allowed"], []
            reasons = branch_reasons(m.group(1))
            if not _keys(body, {"sha"}, {"force"}) or not _sha(body["sha"]):
                reasons = reasons + ["body_invalid"]
            elif "force" in body and body["force"] is not False:
                reasons = reasons + ["force_update"]
            return reasons, ([] if reasons else [HEADS + m.group(1)])
        if method == "POST" and rest == "git/commits":
            ok = (_keys(body, {"message", "tree", "parents"}) and _text(body["message"]) and _sha(body["tree"])
                  and isinstance(body["parents"], list) and len(body["parents"]) <= 2
                  and all(_sha(p) for p in body["parents"]))
            return ([] if ok else ["body_invalid"]), []
        if method == "POST" and rest == "git/blobs":
            ok = _keys(body, {"content", "encoding"}) and body["encoding"] == "base64" and _b64(body["content"])
            return ([] if ok else ["body_invalid"]), []
        if method == "POST" and rest == "git/trees":
            ok = (_keys(body, {"tree"}, {"base_tree"}) and ("base_tree" not in body or _sha(body["base_tree"]))
                  and isinstance(body["tree"], list)
                  and body["tree"] and all(_keys(e, {"path", "mode", "type", "sha"}) and e["mode"] == "100644"
                                           and e["type"] == "blob" and _sha(e["sha"]) and file_path(e["path"])
                                           for e in body["tree"])
                  and len({e["path"] for e in body["tree"]}) == len(body["tree"]))
            return ([] if ok else ["body_invalid"]), []
        if method == "POST" and rest == "pulls":
            if not _keys(body, {"title", "head", "base"}, {"body"}) or not _text(body["title"]) \
                    or not _text(body.get("body", ""), empty=True):
                return ["body_invalid"], []
            return sorted(set(branch_reasons(body["head"]) + branch_reasons(body["base"]))), []
        if method == "POST" and rest == "check-runs":
            ok = (_keys(body, {"name", "head_sha", "status", "conclusion"}, {"output"}) and _text(body["name"])
                  and _sha(body["head_sha"]) and body["status"] == "completed"
                  and body["conclusion"] in _CONCLUSIONS
                  and ("output" not in body or (_keys(body["output"], {"title", "summary"})
                                                and _text(body["output"]["title"])
                                                and _text(body["output"]["summary"], empty=True))))
            return ([] if ok else ["body_invalid"]), []
        m = re.fullmatch(_MERGE_REST, rest)
        if method == "PUT" and m:
            if not _keys(body, {"sha", "merge_method"}, {"commit_title"}) or not _sha(body["sha"]) \
                    or ("commit_title" in body and not _text(body["commit_title"])):
                return ["body_invalid"], []
            reasons = [] if body["merge_method"] == "merge" else ["merge_method"]
            pull = self.pulls.get(int(m.group(1)))
            if pull is None:
                return reasons + ["merge_unknown_pull"], []
            reasons += branch_reasons(pull.get("base")) + branch_reasons(pull.get("head"))
            if pull.get("state") != "open":
                reasons.append("merge_not_open")
            if pull.get("head_sha") != body["sha"]:
                reasons.append("merge_head_moved")
            reasons = sorted(set(reasons))
            return reasons, ([] if reasons else [HEADS + pull["base"]])
        return ["route_not_allowed"], []

    def observe(self, method: str, path: str, data: Any) -> None:
        """Record a pull request from a response to ``GET pulls/<n>``."""
        rest = self._rest(path)
        if rest is None or method != "GET" or not re.fullmatch(r"pulls/" + _N, rest):
            return
        pull = _pull(data)
        if pull["number"] != int(rest.split("/")[1]):
            raise ApiError(None, "pull response is for another number")
        self.pulls[pull["number"]] = pull


def _pull(data: Any) -> dict:
    try:
        number, state = data["number"], data["state"]
        base, head, head_sha = data["base"]["ref"], data["head"]["ref"], data["head"]["sha"]
    except (KeyError, TypeError) as exc:
        raise ApiError(None, "pull response without one of number, state, base.ref, head.ref, head.sha: %s"
                       % cli.cause(exc)) from None
    if not isinstance(number, int) or isinstance(number, bool) or not _sha(head_sha):
        raise ApiError(None, "pull response with a bad number or head sha")
    return {"number": number, "state": state, "base": base, "head": head, "head_sha": head_sha}


# ---------------------------------------------------------------- revert

def revert_commit(commits: dict, head: str, merge: str) -> tuple[list[str], dict | None]:
    """The revert of ``merge`` onto a branch whose head is ``head``: ``{tree, parents}`` or reasons."""
    if merge != head:
        return ["revert_not_head"], None
    rec = commits.get(merge)
    if not isinstance(rec, dict):
        return ["commit_unknown"], None
    parents = rec.get("parents")
    if not isinstance(parents, list) or len(parents) != 2:
        return ["revert_not_merge"], None
    first = commits.get(parents[0])
    if not isinstance(first, dict) or not _sha(first.get("tree")):
        return ["commit_unknown"], None
    return [], {"tree": first["tree"], "parents": [merge]}


# ---------------------------------------------------------------- writer

MERGE_READS = 10  # reads of a pull request before its merge is sent while GitHub answers mergeable: null
MERGE_PAUSE_S = 1.0  # seconds between two of those reads
MERGE_SENDS = 5  # sends of one merge while GitHub answers 405 (module docstring, "Merge send")
MERGE_RESEND_PAUSE_S = 3.0  # seconds before a merge answered 405 is sent again


class Writer:
    """Branch, commit, state commit, pull request, check, merge and revert on one repository, every request
    guarded."""

    def __init__(self, repo: str, transport: Transport, pause: Callable[[float], None] = time.sleep):
        self.repo = repo
        self.guard = Guard(repo)
        self.transport = transport
        self.pause = pause
        self.sent: list[tuple[str, str, Any]] = []
        self.written: list[str] = []

    def _call(self, method: str, rest: str, body: Any = None) -> Any:
        path = self.guard.prefix + rest
        reasons, refs = self.guard.check(method, path, body)
        if reasons:
            raise Refused(reasons)
        self.sent.append((method, path, body))
        try:
            status, data = self.transport(method, path, body)
        except (OSError, http.client.HTTPException) as exc:  # no answer: a timeout, a connection that broke
            raise ApiError(None, "%s %s: %s" % (method, path, cli.cause(exc))) from None
        if not isinstance(status, int) or not 200 <= status < 300:
            raise ApiError(status, "%s %s" % (method, path), data)
        self.written += refs
        self.guard.observe(method, path, data)
        return data

    def head(self, branch: str) -> str:
        data = self._call("GET", "git/ref/heads/" + branch)
        try:
            sha = data["object"]["sha"]
        except (KeyError, TypeError):
            raise ApiError(None, "ref response without object.sha") from None
        if data.get("ref", HEADS + branch) != HEADS + branch or not _sha(sha):
            raise ApiError(None, "ref response is for %r, not %r" % (data.get("ref"), HEADS + branch))
        return sha

    def read_commit(self, sha: str) -> dict:
        data = self._call("GET", "git/commits/" + sha)
        try:
            tree, parents = data["tree"]["sha"], [p["sha"] for p in data["parents"]]
        except (KeyError, TypeError):
            raise ApiError(None, "commit response without tree or parents") from None
        if data.get("sha", sha) != sha or not _sha(tree) or not all(_sha(p) for p in parents):
            raise ApiError(None, "commit response is not for %s" % sha)
        return {"tree": tree, "parents": parents}

    def create_branch(self, branch: str, sha: str) -> None:
        self._call("POST", "git/refs", {"ref": HEADS + branch, "sha": sha})

    def update_branch(self, branch: str, sha: str) -> None:
        self._call("PATCH", "git/refs/heads/" + branch, {"sha": sha, "force": False})

    def commit(self, message: str, tree: str, parents: list[str]) -> str:
        data = self._call("POST", "git/commits", {"message": message, "tree": tree, "parents": parents})
        sha = data.get("sha") if isinstance(data, dict) else None
        if not _sha(sha):
            raise ApiError(None, "commit created without a sha")
        return sha

    def commit_files(self, branch: str, head: str, files: dict[str, bytes], message: str) -> str:
        """One commit on ``branch`` (under ``brain/``) setting ``files`` on the tree of ``head``, the
        commit the caller read them at; ``branch`` must still be at ``head``. Return the new commit."""
        reasons = branch_reasons(branch)
        if reasons:
            raise Refused(reasons)
        if self.head(branch) != head:
            raise Refused(["state_head_moved"])
        tree = self._tree(files, self.read_commit(head)["tree"])
        sha = self.commit(message, tree, [head])
        self.update_branch(branch, sha)
        return sha

    def commit_on(self, branch: str, base: str, files: dict[str, bytes], message: str) -> dict:
        """``branch`` (under ``brain/``) with one commit at its head that sets ``files`` on ``base``: made here, or
        taken up when it stands with exactly that commit (``standing``; module docstring, "Standing branch").
        ``{commit, standing}``."""
        reasons = branch_reasons(branch)
        if reasons:
            raise Refused(reasons)
        at = self.head_or_none(branch)
        if at is None:
            self.create_branch(branch, base)
            at = base
        elif at != base and self.read_commit(at)["parents"] != [base]:
            raise Refused([BRANCH_DIFFERS])
        tree = self._tree(files, self.read_commit(base)["tree"])
        if at == base:
            sha = self.commit(message, tree, [base])
            self.update_branch(branch, sha)
            return {"commit": sha, "standing": False}
        if self.read_commit(at)["tree"] != tree:
            raise Refused([BRANCH_DIFFERS])
        return {"commit": at, "standing": True}

    def head_or_none(self, branch: str) -> str | None:
        """``branch``'s head, or ``None`` when the API answers 404 to its ref. Any other error is raised."""
        try:
            return self.head(branch)
        except ApiError as exc:
            if exc.status == 404:
                return None
            raise

    def exists(self, branch: str) -> bool:
        """Whether ``branch`` exists: its ref reads, or the API answers 404. Any other error is raised."""
        return self.head_or_none(branch) is not None

    def _tree(self, files: dict[str, bytes], base_tree: str | None) -> str:
        entries = []
        for path in sorted(files):
            data = self._call("POST", "git/blobs", {"content": base64.b64encode(files[path]).decode("ascii"),
                                                    "encoding": "base64"})
            blob = data.get("sha") if isinstance(data, dict) else None
            if not _sha(blob):
                raise ApiError(None, "blob created without a sha")
            entries.append({"path": path, "mode": "100644", "type": "blob", "sha": blob})
        body: dict[str, Any] = {"tree": entries}
        if base_tree is not None:
            body = {"base_tree": base_tree, "tree": entries}
        data = self._call("POST", "git/trees", body)
        tree = data.get("sha") if isinstance(data, dict) else None
        if not _sha(tree):
            raise ApiError(None, "tree created without a sha")
        return tree

    def open_orphan(self, branch: str, files: dict[str, bytes], message: str) -> str:
        """Create ``branch`` (under ``brain/``, not existing yet) at a root commit whose tree holds only ``files``
        (the orphan ``brain/state``, tohum/01a); return the commit. An existing branch is refused
        (``branch_exists``) before any object is created; ``POST git/refs`` does not move an existing ref."""
        reasons = branch_reasons(branch)
        if reasons:
            raise Refused(reasons)
        if not files:
            raise Unusable("an orphan commit needs at least one file")
        if self.exists(branch):
            raise Refused(["branch_exists"])
        sha = self.commit(message, self._tree(files, None), [])
        self.create_branch(branch, sha)
        return sha

    def open_pull(self, head: str, base: str, title: str, body: str = "") -> int | None:
        """Open a pull request; return its number when the response gives one. A response that names
        another base or head is an error; a merge reads the pull request again (``merge``)."""
        data = self._call("POST", "pulls", {"title": title, "head": head, "base": base, "body": body})
        data = data if isinstance(data, dict) else {}
        for side, want in (("base", base), ("head", head)):
            got = data.get(side)
            if isinstance(got, dict) and got.get("ref", want) != want:
                raise ApiError(None, "pull created for another %s" % side)
        number = data.get("number")
        return number if type(number) is int else None

    def check(self, head_sha: str, name: str, conclusion: str, summary: str = "") -> None:
        self._call("POST", "check-runs", {"name": name, "head_sha": head_sha, "status": "completed",
                                          "conclusion": conclusion,
                                          "output": {"title": name, "summary": summary}})

    def merge(self, number: int, head_sha: str | None = None) -> str:
        """Read pull ``number``, then merge it pinned to the head sha read (and to ``head_sha`` when given);
        return the merge commit. A read that answers ``mergeable: null`` is repeated (module docstring, "Merge
        read"); a merge answered 405 is sent again, bounded (module docstring, "Merge send")."""
        data = self._call("GET", "pulls/%d" % number)
        reads = 1
        while isinstance(data, dict) and "mergeable" in data and data["mergeable"] is None and reads < MERGE_READS:
            self.pause(MERGE_PAUSE_S)
            data = self._call("GET", "pulls/%d" % number)
            reads += 1
        pinned = self.guard.pulls[number]["head_sha"]
        if head_sha is not None and head_sha != pinned:
            raise Refused(["merge_head_moved"])
        sends = 1
        while True:
            try:
                data = self._call("PUT", "pulls/%d/merge" % number, {"sha": pinned, "merge_method": "merge"})
                break
            except ApiError as exc:
                if exc.status != 405 or sends >= MERGE_SENDS:
                    raise
                self.pause(MERGE_RESEND_PAUSE_S)
                self._call("GET", "pulls/%d" % number)
                now = self.guard.pulls[number]
                if now["state"] != "open" or now["head_sha"] != pinned:
                    raise  # the 405 as GitHub gave it
                sends += 1
        sha = data.get("sha") if isinstance(data, dict) else None
        if not isinstance(data, dict) or data.get("merged") is not True or not _sha(sha):
            raise ApiError(None, "merge response without merged true and a sha")
        return sha

    def merge_sends(self) -> list[dict]:
        """``[{pull, sends}]``: the pull requests whose merge this writer sent and how many times (the ``PUT``s in
        ``sent``, whatever each was answered), in the order of their first send."""
        counts: dict[int, int] = {}
        for method, path, _ in self.sent:
            m = re.fullmatch(_MERGE_REST, path[len(self.guard.prefix):])
            if method == "PUT" and m:
                counts[int(m.group(1))] = counts.get(int(m.group(1)), 0) + 1
        return [{"pull": number, "sends": sends} for number, sends in counts.items()]

    def standing_pull(self, head: str, base: str, sha: str) -> int | None:
        """The number of the one open pull request from ``head`` into ``base`` whose head sha is ``sha``, among
        the pulls GitHub lists for that commit; ``None`` when there is none (module docstring, "Standing revert",
        rule 3)."""
        data = self._call("GET", "commits/%s/pulls" % sha)
        if not isinstance(data, list):
            raise ApiError(None, "the pulls of a commit are not a list")
        found = [pull["number"] for pull in map(_pull, data)
                 if (pull["state"], pull["head"], pull["base"], pull["head_sha"]) == ("open", head, base, sha)]
        if len(found) > 1:
            raise ApiError(None, "more than one open pull request from %s into %s" % (head, base))
        return found[0] if found else None

    def closed_pulls(self, head: str, base: str) -> list[int]:
        """The numbers, ascending, of the pull requests from ``head`` (a candidate's branch) into ``base``
        (``brain/integration``) that are closed and were not merged, among those GitHub lists (module docstring,
        "Closed pull")."""
        data = self._call("GET", self.guard.closed_route(head, base))  # the guard refuses any other head or base
        if not isinstance(data, list):
            raise ApiError(None, "the closed pulls of a branch are not a list")
        found = []
        for item in data:
            pull = _pull(item)
            if "merged_at" not in item or not (item["merged_at"] is None or _text(item["merged_at"])):
                raise ApiError(None, "a listed pull without merged_at as null or a time")
            if (pull["state"], pull["head"], pull["base"], item["merged_at"]) == ("closed", head, base, None):
                found.append(pull["number"])
        if not found and len(data) >= CLOSED_PAGE:
            raise ApiError(None, "a full page of pulls and no closed unmerged one: the pages after it are not read")
        return sorted(found)

    def revert(self, merge: str, onto: str, revert_branch: str, message: str, take_up: bool = False) -> dict:
        """Revert ``merge``, the head of ``onto``, with a commit on the branch ``revert_branch``: a new branch, or
        with ``take_up`` one that stands with exactly that commit shape at its head (``standing``; module
        docstring, "Standing revert", rules 1 and 2)."""
        reasons = branch_reasons(revert_branch)
        if reasons:
            raise Refused(reasons)
        commits = {merge: self.read_commit(merge)}
        parents = commits[merge]["parents"]
        if len(parents) == 2:
            commits[parents[0]] = self.read_commit(parents[0])
        reasons, spec = revert_commit(commits, self.head(onto), merge)
        if reasons:
            raise Refused(reasons)
        sha = self.head_or_none(revert_branch) if take_up else None
        standing = sha is not None
        if standing:
            if self.read_commit(sha) != spec:
                raise Refused(["revert_branch_differs"])
        else:
            sha = self.commit(message, spec["tree"], spec["parents"])
            self.create_branch(revert_branch, sha)
        return {"commit": sha, "tree": spec["tree"], "parents": spec["parents"], "standing": standing}


# ---------------------------------------------------------------- transport

def _one_line(value: Any) -> bool:
    return isinstance(value, str) and bool(value) and not any(c in value for c in "\r\n")


class _AnyStatus(urllib.request.HTTPErrorProcessor):
    """Hands back the response of any status: urllib's own processor turns a status outside 2xx into its error
    handlers (a 3xx into the redirect handler, the rest into an ``HTTPError`` whose body rule 7 of ``cli`` keeps a
    handler from reading). With this one in its place no redirect is followed and the transport reads an error's
    body like any other."""

    def http_response(self, request, response):  # noqa: D401 - urllib's signature
        return response

    https_response = http_response


APP_READ = ("GET", "/app")  # the one request sent with the App's JWT


class HttpTransport:
    """GitHub REST over HTTPS with a token, ``GET /app`` with ``app()``'s JWT (see the module docstring); no
    redirect is followed; a status outside 2xx is an ``ApiError`` carrying the status and what the body ``said``."""

    def __init__(self, token: str, handlers: tuple = (), timeout: float = 30.0,
                 app: Callable[[], str] | None = None):
        if not _one_line(token):
            raise Unusable("token must be one non-empty line")
        self.token = token
        self.app = app
        self.timeout = timeout
        self.opener = urllib.request.build_opener(_AnyStatus, *handlers)

    def _credential(self, method: str, path: str) -> str:
        if (method, path) != APP_READ:
            if path == APP_READ[1] or path.startswith(APP_READ[1] + "/"):
                raise Unusable("%s %s: only GET /app is sent as the App" % (method, path))
            return self.token
        if self.app is None:
            raise Unusable("GET /app is answered only to the App's JWT and none was given")
        jwt = self.app()
        if not _one_line(jwt):
            raise Unusable("the App's JWT must be one non-empty line")
        return jwt

    def __call__(self, method: str, path: str, body: Any) -> tuple[int, Any]:
        credential = self._credential(method, path)
        data = None if body is None else json.dumps(body).encode("utf-8")
        req = urllib.request.Request(API + path, data=data, method=method)
        req.add_header("Authorization", "Bearer " + credential)
        req.add_header("Accept", "application/vnd.github+json")
        req.add_header("X-GitHub-Api-Version", "2022-11-28")
        if data is not None:
            req.add_header("Content-Type", "application/json")
        with self.opener.open(req, timeout=self.timeout) as resp:
            status, raw = resp.status, httpbody.read(resp)
        try:
            data = cli.loads(raw) if raw else None
        except ValueError:
            if 200 <= status < 300:
                raise ApiError(status, "response is not JSON") from None
            data = None
        if not 200 <= status < 300:
            raise ApiError(status, "%s %s" % (method, path), data)
        return status, data


# ---------------------------------------------------------------- command line

class Replay:
    """A recorded API ``{"METHOD /path": body}``: a recorded call answers 200 with its body, any other 404."""

    def __init__(self, record: Any):
        if not isinstance(record, dict) or not all(isinstance(k, str) for k in record):
            raise Unusable("API_JSON must map 'METHOD /path' to a response body")
        self.record = record

    def __call__(self, method: str, path: str, body: Any) -> tuple[int, Any]:
        key = "%s %s" % (method, path)
        return (200, self.record[key]) if key in self.record else (404, {"message": "Not Found"})


OPS = {"branch": ("ref", "sha"), "update": ("ref", "sha"), "pr": ("head", "base", "title"),
       "check": ("sha", "name", "conclusion"), "merge": ("pr",), "revert": ("merge_sha", "onto", "ref")}


def _branch(value: Any, what: str, bare: bool) -> str:
    """The branch a request names: ``refs/heads/<branch>``, or (``bare``) the branch name itself."""
    if isinstance(value, str) and value.startswith(HEADS):
        return value[len(HEADS):]
    if bare and isinstance(value, str) and value:
        return value
    raise Unusable("%s must be refs/heads/<branch>%s" % (what, " or a branch name" if bare else ""))


def run_request(req: Any, wr: Writer) -> None:
    """Carry out one request through ``wr`` (made by ``writer_for``). Raises ``Unusable``, ``Refused`` or
    ``ApiError``; whatever was sent before is in ``wr.sent``."""
    op = req["op"]
    for key in ("sha", "merge_sha"):
        if key in OPS[op] and not _sha(req[key]):
            raise Unusable("%s must be 40 lowercase hex" % key)
    if op in ("branch", "update", "revert"):
        if not isinstance(req["ref"], str):
            raise Unusable("ref must be a string")
        reasons = ref_reasons(req["ref"])
        if reasons:  # before the branch is cut out of the ref: only refs/heads/brain/... has one
            raise Refused(reasons)
        branch = req["ref"][len(HEADS):]
        if op == "branch":
            wr.create_branch(branch, req["sha"])
        elif op == "update":
            wr.update_branch(branch, req["sha"])
        else:
            message = req.get("message", "Revert %s" % req["merge_sha"])
            if not _text(message):
                raise Unusable("message must be a non-empty string")
            wr.revert(req["merge_sha"], _branch(req["onto"], "onto", False), branch, message)
    elif op == "pr":
        if not _text(req["title"]):
            raise Unusable("title must be a non-empty string")
        wr.open_pull(_branch(req["head"], "head", True), _branch(req["base"], "base", True), req["title"])
    elif op == "check":
        if not _text(req["name"]) or req["conclusion"] not in _CONCLUSIONS:
            raise Unusable("check needs a name and conclusion %s" % "|".join(_CONCLUSIONS))
        wr.check(req["sha"], req["name"], req["conclusion"])
    else:
        if type(req["pr"]) is not int or not 1 <= req["pr"] < 10 ** 10:
            raise Unusable("pr must be a pull request number")
        wr.merge(req["pr"])


def writer_for(req: Any, transport: Transport) -> Writer:
    if not isinstance(req, dict) or req.get("op") not in OPS or not all(k in req for k in OPS[req["op"]]):
        raise Unusable("the request must be {op: %s, repo, ...} with its fields" % "|".join(OPS))
    return Writer(req.get("repo"), transport)


def outcome(wr: Writer | None) -> dict:
    """The outputs of tohum/29i, from the requests sent, not from the responses."""
    sent = wr.sent if wr else []
    commits = [body for method, path, body in sent if method == "POST" and path.endswith("/git/commits")]
    return {"refs": sorted(set(wr.written)) if wr else [],
            "writes": ["%s %s" % (method, path) for method, path, _ in sent if method != "GET"],
            "commit": ({"tree": commits[-1]["tree"], "parents": commits[-1]["parents"]} if commits else None),
            "forced": any(method == "PATCH" and isinstance(body, dict) and body.get("force") is True
                          for method, path, body in sent)}


USAGE = "usage: python -m target.write replay API_JSON < request"


def _emit(obj: dict) -> None:
    sys.stdout.write(json.dumps(obj, sort_keys=True) + "\n")


def main(argv: list[str]) -> int:
    wr: Writer | None = None
    try:
        if len(argv) != 2 or argv[0] != "replay":
            raise Unusable(USAGE)
        with open(argv[1], encoding="utf-8") as fh:
            transport = Replay(cli.load(fh))
        req = cli.loads(sys.stdin.read())
        wr = writer_for(req, transport)
        run_request(req, wr)
        _emit(dict(outcome(wr), ok=True))
        return 0
    except Refused as exc:
        _emit(dict(outcome(wr), ok=False, reasons=exc.reasons))
        return 1
    except ApiError as exc:
        cause = "api: %s" % cli.cause(exc)
    except (Unusable, ValueError, OSError, RecursionError) as exc:
        cause = "unusable input: %s" % cli.cause(exc)
    except Exception as exc:  # noqa: BLE001 - kept, unlike other modules: outcome(wr) says what was already written
        cause = cli.internal_error(exc)
    _emit(dict(outcome(wr), ok=False, error=cause))
    return 2


FAULT_LINE = {"ok": False, "error": "internal error"}  # not outcome(): a fault cannot say what was written


if __name__ == "__main__":
    sys.exit(cli.run(main, sys.argv[1:], FAULT_LINE))
