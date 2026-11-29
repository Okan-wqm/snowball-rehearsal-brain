"""``gate.revert``: on a red at the watched head (the sentinel's verified red tests, a head read as not built,
or a lint tool's total above the merge's at a head read as built), the referee reverts the merge, with a mechanical
``cause`` (stage 0, MF13).

Rules: asama-0/14 row 13, asama-0/09 test 25, tohum/07 (on red, first the 3/3 rule, then ``gate.revert``
reverts that merge; a revert is written with a ``cause``; it passes the gate like a merge), tohum/26 (``cause``
is a closed set), tohum/29j (group ``cause``), tohum/26a (``gate.revert``: merge SHA and ``cause`` -> a revert
committed with ``target.write``).

**The rule** (``cause``). The request is exactly ``{red_tests, impact, build_ok, lint}``: ``red_tests`` the
verified red tests (the sentinel's ``red``), ``impact`` the impact set declared at the merge, each a list of
non-empty strings read as a set (a repeated id changes nothing); ``build_ok`` a bool, whether the code at the
red head built and loaded; ``lint`` an object ``{tool: {"before": int, "after": int}}`` (tool a non-empty string,
counts non-negative integers, a bool is not one; ``{}`` allowed), each tool's total at the merge's first parent
and at the head. The cause is the first rule that is read and holds (tohum/29j:64-80, "Okunmamış olgu", the
seed's answer to reports/seed-110):

1. ``build_break``: ``build_ok`` is false (red tests at code that does not build are its result);
2. ``lint_regression``: ``build_ok`` is true and some tool's ``after`` is greater than its ``before``, per tool
   (asama-0/08 item 5): one tool's drop does not offset another's rise;
3. ``unknown``: the totals are not read, which in a request is the empty mapping ``{}`` (29j:66-68: an empty
   mapping is unread; an unread fact leaves its own rule and every later rule unstated, it does not pass);
4. ``test_regression``: at least one red test is in ``impact``;
5. ``impact_miss``: there are red tests and none is in ``impact``;
6. ``unknown``: otherwise (no red test, the build is fine and no tool rose).

Only these five of tohum/26's ten causes are mechanical at stage 0 (asama-0/09 test 25); the others are never
returned here. Any other shape is unusable (``Unusable``), never a cause.

**The facts** of an assessment (``stated``) are ``{impact, build_ok, lint}``, the request without ``red_tests``,
checked as the request is, except that a fact may be unread: ``build_ok`` may be ``null`` (whether the head built
could not be read, ``loop.watch.base_build``), ``lint`` may be ``null`` (no totals: the loop's base lint gave no
file, or the merge's cycle recorded no ratchet base), and a tool's ``before`` or ``after`` may be ``null`` (that
side of that tool was not read: ``loop.watch.facts`` gives it for a tool one side does not name). The totals are
read only when ``lint`` is a mapping of at least one tool whose every ``before`` and ``after`` is a count
(29j:66-67). The one rule above, with unread facts:

- ``build_ok`` false: ``build_break``, whatever the totals are;
- ``build_ok`` true and a tool both of whose sides are read rose: ``lint_regression``, whatever the other tools
  are (unread ones included);
- neither, and ``build_ok`` or the totals unread: ``unknown``, and the cause is *unread* (``stated`` says so): also
  beside a risen total when ``build_ok`` is unread, and beside red tests in ``impact`` (29j:69-73; ``test_regression``
  beside an unread fact is what the seed refused);
- every fact read: ``cause``'s rules 4 to 6.

The command line's ``cause`` takes no ``null`` (29j:53, 29j:66).

**The assessment** (``assess``, pure): what is a red, its cause, and whether the sentinel can end. It judges the
runs itself with ``sentinel.decide`` (calls 12 -> 13), so ``red_tests`` is the sentinel's ``red`` by construction,
not a second input that could disagree. With ``stated``'s cause, by the tests' verdict:

- ``red`` (the 3/3 rule held, a red that names no test included: none of the four runs has a result): a revert,
  with the cause, ``unknown`` included, in the same cycle; no fact is waited for (29j:72-75, 29j:79-80);
- ``green`` or ``flaky`` (the tests name no red test): a revert exactly when the cause is ``build_break`` or
  ``lint_regression``, the two rules that hold with no red test (29j's cases ``lint_regression`` and
  ``lint_per_tool`` have ``red_tests: []``; tohum/07:37-38). Else, when the cause is unread, the verdict is
  ``undecided``, as a ``rerun`` is: nothing is reverted and nothing ends, the merge stays unfinished and its head
  is read again in the next cycle; no number of cycles ends it (29j:76-78). Else (every fact read, the cause
  ``unknown``) it is no red and the sentinel ends: nothing is reverted. ``facts`` are required and checked as on
  a red (an end without them is ``Unusable``);
- ``rerun`` (fewer than four runs after a first run that was not green): nothing is reverted and ``facts`` are not
  read; the tests have not told yet.

The answer is ``{revert, verdict, red, cause, undecided}``: ``verdict`` and ``red`` are the tests' (``red`` is
``[]`` on a revert the facts alone gave), ``cause`` is null unless ``revert``, and ``undecided`` is true exactly in
the case named so above (never beside ``revert``, never on a ``rerun``). What ends a sentinel that is neither
reverted nor undecided, and what a caller does with an undecided one, is the caller's (``loop.job``'s ``yaz`` and
``loop.write_cycle``).

**The revert** (``revert_red``). ``assess`` first. No revert: nothing is sent and
``reverted`` is false. A revert: the cause is computed first (an unusable request sends nothing), then ``target.write``'s
``Writer.revert`` (calls 9 -> 13) puts a commit whose tree is the merge's first parent's tree on ``revert_branch``
(refused, nothing written, if the merge is not ``onto``'s head or not a merge), and a pull request from that branch to
``onto`` is opened. The message and the title carry the cause. A ``revert_branch`` that already stands with exactly
that commit shape at its head is taken up, and so is its open pull request when ``Writer.standing_pull`` finds one
(``target.write``, "Standing revert": an earlier cycle's revert that ended before its merge); then ``commit`` is
the standing head, whose message is the earlier attempt's, as is the title of a pull request taken up, and either
may name another cause than the one returned here (a pull request opened now carries this call's title).
``taken_up`` in the answer says which of the two this call found standing: ``{commit, pull}``, each a bool.

Out of scope here, stated: merging that pull request (it passes the gate like any candidate: the gate's
check, then ``Writer.merge``; ``brain/integration`` takes no direct push, tohum/01b; the loop's is
``target.land.revert``), the ledger row that records the revert and its cause (``ledger.events.revert``, written
by ``loop.write_cycle``), and who produces ``build_ok`` and the lint totals (the Founder's code, tohum/29j; the
loop's producers, with their stated rules, are ``loop.watch.base_build`` and ``loop.watch.facts``).

Command line (tohum/29j), run from ``referee/``, one JSON line on stdout, the cause of an error on stderr::

    python -m gate.revert cause   stdin {"red_tests", "impact", "build_ok", "lint"}   -> {"cause": ...}
    exit 0, 2 unusable input ({"cause": null})
"""

from __future__ import annotations

import json
import sys
from typing import Any

from gate import sentinel
from ledger import chain
import cli

CAUSES = ("build_break", "lint_regression", "test_regression", "impact_miss", "unknown")
WITHOUT_RED_TESTS = ("build_break", "lint_regression")  # the causes that are a red with no red test (``assess``)
REQUEST = {"red_tests", "impact", "build_ok", "lint"}
COUNTS = {"before", "after"}


class Unusable(ValueError):
    pass


def _ids(value: Any, name: str) -> set[str]:
    if not isinstance(value, list) or not all(isinstance(item, str) and item for item in value):
        raise Unusable("%s must be a list of non-empty strings" % name)
    return set(value)


def _count(value: Any) -> bool:
    return type(value) is int and value >= 0


def _lint(value: Any, unread: bool = False) -> dict[str, dict]:
    """``value`` as the request's ``lint``; with ``unread`` a side may be ``None`` (the facts' unread side)."""
    if not isinstance(value, dict):
        raise Unusable("lint must be an object {tool: {before, after}}")
    for tool, counts in value.items():
        if not tool:
            raise Unusable("lint: a tool name must be a non-empty string")
        if not isinstance(counts, dict) or set(counts) != COUNTS \
                or not all(_count(counts[k]) or (unread and counts[k] is None) for k in COUNTS):
            raise Unusable("lint: %r must be {before, after}, non-negative integers" % tool)
    return value


def _first(red: set[str], impact: set[str], build_ok: bool | None, lint: dict | None) -> tuple[str, bool]:
    """``(cause, read)`` by the one rule of the module docstring, over facts already checked: ``read`` is false
    exactly when the cause is ``unknown`` because ``build_ok`` or the totals are unread."""
    if build_ok is False:
        return "build_break", True
    sides = [(counts["before"], counts["after"]) for counts in (lint or {}).values()]
    if build_ok and any(None not in pair and pair[1] > pair[0] for pair in sides):
        return "lint_regression", True
    if build_ok is None or not sides or any(None in pair for pair in sides):
        return "unknown", False
    if red & impact:
        return "test_regression", True
    if red:
        return "impact_miss", True
    return "unknown", True


def _checked(request: Any, unread: bool) -> tuple[str, bool]:
    """``_first`` of ``request`` after its shape; ``unread`` lets ``build_ok``, ``lint`` and a side be ``None``."""
    if not isinstance(request, dict) or set(request) != REQUEST:
        raise Unusable("the request must be {red_tests, impact, build_ok, lint} and nothing else")
    red = _ids(request["red_tests"], "red_tests")
    impact = _ids(request["impact"], "impact")
    build_ok = request["build_ok"]
    if type(build_ok) is not bool and not (unread and build_ok is None):
        raise Unusable("build_ok must be true or false")
    lint = None if unread and request["lint"] is None else _lint(request["lint"], unread)
    return _first(red, impact, build_ok, lint)


def cause(request: Any) -> str:
    """The mechanical cause of a request (see the module docstring, "The rule")."""
    return _checked(request, False)[0]


def assess(runs: Any, facts: Any) -> dict:
    """``{revert, verdict, red, cause, undecided}`` of ``runs`` and ``facts`` (see the module docstring, "The
    assessment"). Malformed runs raise ``sentinel.Unusable``; malformed or missing facts ``Unusable``, unless the
    verdict is ``rerun``."""
    verdict = sentinel.decide(runs)
    out = {"revert": False, "verdict": verdict["verdict"], "red": verdict["red"], "cause": None, "undecided": False}
    if verdict["verdict"] == "rerun":
        return out
    found, read = stated(facts, verdict["red"])
    if verdict["revert"] or found in WITHOUT_RED_TESTS:
        return dict(out, revert=True, cause=found)
    return dict(out, undecided=not read)


def stated(facts: Any, red: list[str]) -> tuple[str, bool]:
    """``(cause, read)``: the cause ``facts`` (``{impact, build_ok, lint}``, possibly unread) state with the
    sentinel's ``red``, and whether it was stated from read facts: false exactly for the ``unknown`` an unread
    fact leaves (see the module docstring, "The facts"). ``Unusable`` for any other shape."""
    if not isinstance(facts, dict) or "red_tests" in facts:
        raise Unusable("facts must be {impact, build_ok, lint}; red_tests is the sentinel's red")
    return _checked(dict(facts, red_tests=red), True)


def revert_red(writer: Any, runs: Any, facts: Any, merge: str, onto: str, revert_branch: str) -> dict:
    """Revert ``merge`` (``onto``'s head) when ``assess`` of ``runs`` and ``facts`` (``{impact, build_ok,
    lint}``) is a revert. Returns ``{reverted, verdict, red, cause, commit, tree, parents, pull, taken_up}`` (the last
    six null when not reverted); ``taken_up`` is ``{commit, pull}``, each true when this call found it standing and
    made none (the module docstring's "taken up"). Malformed runs raise ``sentinel.Unusable``, malformed facts ``Unusable``; a refused revert
    ``target.write.Refused``; in each case before anything is written."""
    judged = assess(runs, facts)
    out = {"reverted": False, "verdict": judged["verdict"], "red": judged["red"], "cause": None,
           "commit": None, "tree": None, "parents": None, "pull": None, "taken_up": None}
    if not judged["revert"]:
        return out
    found = judged["cause"]
    title = "revert %s: %s" % (merge, found)
    done = writer.revert(merge, onto, revert_branch, title, take_up=True)
    pull = writer.standing_pull(revert_branch, onto, done["commit"]) if done["standing"] else None
    taken_up = {"commit": done["standing"], "pull": pull is not None}
    if pull is None:
        pull = writer.open_pull(revert_branch, onto, title, "cause: %s; red: %s" % (found, ", ".join(judged["red"])))
    return dict(out, reverted=True, cause=found, commit=done["commit"], tree=done["tree"],
                parents=done["parents"], pull=pull, taken_up=taken_up)


# ---------------------------------------------------------------- command line

USAGE = 'usage: python -m gate.revert cause < {"red_tests", "impact", "build_ok", "lint"}'


def _emit(obj: dict) -> None:
    sys.stdout.write(json.dumps(obj, sort_keys=True) + "\n")


def main(argv: list[str]) -> int:
    try:
        if argv != ["cause"]:
            raise Unusable(USAGE)
        _emit({"cause": cause(chain.parse_row(sys.stdin.buffer.read().decode("utf-8")))})
        return 0
    except (Unusable, UnicodeDecodeError, chain.ChainError) as exc:
        sys.stderr.write("unusable input: %s\n" % cli.cause(exc))
    _emit({"cause": None})
    return 2


FAULT_LINE = {"cause": None}


if __name__ == "__main__":
    sys.exit(cli.run(main, sys.argv[1:], FAULT_LINE))
