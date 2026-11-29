"""``gate.revert``: on a red at the watched head (the sentinel's verified red tests, a head that did not build,
or a lint tool's total above the merge's), the referee reverts the merge, with a mechanical ``cause`` (stage 0, MF13).

Rules: asama-0/14 row 13, asama-0/09 test 25, tohum/07 (on red, first the 3/3 rule, then ``gate.revert``
reverts that merge; a revert is written with a ``cause``; it passes the gate like a merge), tohum/26 (``cause``
is a closed set), tohum/29j (group ``cause``), tohum/26a (``gate.revert``: merge SHA and ``cause`` -> a revert
committed with ``target.write``).

**The rule** (``cause``). The request is exactly ``{red_tests, impact, build_ok, lint}``: ``red_tests`` the
verified red tests (the sentinel's ``red``), ``impact`` the impact set declared at the merge, each a list of
non-empty strings read as a set (a repeated id changes nothing); ``build_ok`` a bool, whether the code at the
red head built and loaded; ``lint`` an object ``{tool: {"before": int, "after": int}}`` (tool a non-empty string,
counts non-negative integers, a bool is not one; ``{}`` allowed), each tool's total at the merge's first parent
and at the head. The first rule that holds is the cause:

1. ``build_break``: ``build_ok`` is false (red tests at code that does not build are its result);
2. ``lint_regression``: some tool's ``after`` is greater than its ``before``, per tool (asama-0/08 item 5): one
   tool's drop does not offset another's rise;
3. ``test_regression``: at least one red test is in ``impact``;
4. ``impact_miss``: there are red tests and none is in ``impact``;
5. ``unknown``: otherwise (no red test, the build is fine and no tool rose).

Only these five of tohum/26's ten causes are mechanical at stage 0 (asama-0/09 test 25); the others are never
returned here. Any other shape is unusable (``Unusable``), never a cause.

**The assessment** (``assess``, pure): what is a red, and its cause. It judges the runs itself with
``sentinel.decide`` (calls 12 -> 13), so ``red_tests`` is the sentinel's ``red`` by construction, not a second input
that could disagree. ``facts`` is ``{impact, build_ok, lint}``, checked as the request is, except that ``build_ok``
and ``lint`` may each be ``null``: the fact could not be read (``loop.watch.base_build`` could not tell whether the
head built; the loop's base lint gave no file, or the merge's cycle recorded no ratchet base). The rule is then
walked in its own order and stops at the first rule that holds or whose fact is unread (``stated``):

- ``build_ok`` false: ``build_break``, whatever ``lint`` is (rule 1 holds before ``lint`` is asked);
- ``build_ok`` ``null``: ``unknown``, whatever the other facts are: rule 1 can neither hold nor be ruled out, so
  no later rule is the first that holds (29j's case ``build_break_first``: red tests at code that does not
  build are its result);
- ``build_ok`` true and ``lint`` ``null``: ``unknown`` for the same reason of rule 2, a red test included.

So no cause is given by a rule that stands after a rule whose fact is unread: every value the unread fact can
take gives another answer of the rule, and the mechanical one is ``unknown``. The command line's ``cause`` takes
no ``null`` (29j's request has the facts). An earlier reading of this brain passed the unread rule over and gave
the cause of the facts read (``test_regression`` at a head whose build nobody read); it was refuted against
29j:56-62 and is withdrawn. By the tests' verdict:

- ``rerun`` (fewer than four runs after a first run that was not green): nothing is reverted and ``facts`` are not
  read; the tests have not told yet (tohum/07:39). ``undecided`` is ``"rerun"``;
- else ``facts`` are required and checked (missing or malformed is ``Unusable``);
- ``red`` (the 3/3 rule held): a revert, with the cause, ``unknown`` included: a red verdict's end is the revert
  row (tohum/26f:14). The cause is ``unknown`` when a fact is unread before any rule holds, and when the verdict
  names no test (``gate.sentinel.decide``'s four runs without a result) and the facts state nothing.
  tohum/07:36-37 starts a revert on a cause other than ``unknown``: the two sentences do not meet for these
  reds. Both are asked in ``reports/seed-110``; until an answer the red is reverted, since a merge that itself
  keeps the facts from being read would otherwise never leave ``brain/integration``;
- ``green`` or ``flaky`` (the tests name no red test): a revert exactly when the cause is ``build_break`` or
  ``lint_regression``, the two rules that hold with no red test (29j's cases ``lint_regression`` and
  ``lint_per_tool`` have ``red_tests: []``; tohum/07's ratchet: no merge raises a tool's total; tohum/26f's
  planted ``lint_regression`` leaves tests and build clean and asama-0/10a ``#geri-alma`` wants it reverted).
  Else, with every fact read, it is no red: nothing is reverted and the verdict is decided (``undecided``
  ``null``); with a fact unread nothing is decided and ``undecided`` is ``"facts_unread"``: an unread rule is
  one of the two that revert without a red test (tohum/07:37-38), so neither the revert nor the end can be told.
  A rise of the totals beside an unread build is undecided too (the cause is ``unknown``, and tohum/07:36-37
  starts no revert on it): the rise stays on ``brain/integration`` until the build is read.

``verdict`` and ``red`` in the answer are the tests' (``red`` is ``[]`` on a revert the facts alone gave).
``undecided`` is ``null`` exactly when the answer is a decision: a revert, or a green or flaky verdict that is no
red. What an undecided answer leaves, stated: the caller writes nothing for it and the merge's sentinel stays
unfinished, so no merge follows it (tohum/26f:20-22); how many cycles a fact stays unread is not counted here, and
a green or flaky head whose fact is never read is never decided by this rule.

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
FACTS_UNREAD = "facts_unread"  # ``assess``'s ``undecided``: no red test, no cause that reverts, and a fact unread


class Unusable(ValueError):
    pass


def _ids(value: Any, name: str) -> set[str]:
    if not isinstance(value, list) or not all(isinstance(item, str) and item for item in value):
        raise Unusable("%s must be a list of non-empty strings" % name)
    return set(value)


def _count(value: Any) -> bool:
    return type(value) is int and value >= 0


def _lint(value: Any) -> dict[str, dict]:
    if not isinstance(value, dict):
        raise Unusable("lint must be an object {tool: {before, after}}")
    for tool, counts in value.items():
        if not tool:
            raise Unusable("lint: a tool name must be a non-empty string")
        if not isinstance(counts, dict) or set(counts) != COUNTS or not all(_count(counts[k]) for k in COUNTS):
            raise Unusable("lint: %r must be {before, after}, non-negative integers" % tool)
    return value


def _checked(request: Any, unread: tuple[str, ...] = ()) -> tuple[set[str], set[str], Any, Any]:
    """``(red, impact, build_ok, lint)`` of a request of the rule's shape; a fact named in ``unread`` is ``None``
    and stays so, any other shape is ``Unusable``."""
    if not isinstance(request, dict) or set(request) != REQUEST:
        raise Unusable("the request must be {red_tests, impact, build_ok, lint} and nothing else")
    red = _ids(request["red_tests"], "red_tests")
    impact = _ids(request["impact"], "impact")
    if "build_ok" not in unread and type(request["build_ok"]) is not bool:
        raise Unusable("build_ok must be true or false")
    return red, impact, request["build_ok"], None if "lint" in unread else _lint(request["lint"])


def _first(red: set[str], impact: set[str], build_ok: Any, lint: Any) -> str:
    """The rule, walked in order; ``build_ok`` or ``lint`` ``None`` is an unread fact, at whose rule the walk
    stops with ``unknown`` (the one source of the order, for ``cause`` and ``stated``)."""
    if build_ok is None:
        return "unknown"
    if not build_ok:
        return "build_break"
    if lint is None:
        return "unknown"
    if any(counts["after"] > counts["before"] for counts in lint.values()):
        return "lint_regression"
    if red & impact:
        return "test_regression"
    if red:
        return "impact_miss"
    return "unknown"


def cause(request: Any) -> str:
    """The mechanical cause of a verified red (see the module docstring)."""
    return _first(*_checked(request))


def assess(runs: Any, facts: Any) -> dict:
    """``{revert, verdict, red, cause, undecided}`` of ``runs`` and ``facts`` (see the module docstring); ``cause``
    is null unless ``revert``; ``undecided`` is null, ``"rerun"`` or ``"facts_unread"``. Malformed runs raise
    ``sentinel.Unusable``; malformed or missing facts ``Unusable``, unless the verdict is ``rerun``."""
    verdict = sentinel.decide(runs)
    out = {"revert": False, "verdict": verdict["verdict"], "red": verdict["red"], "cause": None, "undecided": None}
    if verdict["verdict"] == "rerun":
        return dict(out, undecided="rerun")
    found, unread = stated(facts, verdict["red"])
    if verdict["revert"] or found in WITHOUT_RED_TESTS:
        return dict(out, revert=True, cause=found)
    if unread:
        return dict(out, undecided=FACTS_UNREAD)
    return out


def stated(facts: Any, red: list[str]) -> tuple[str, list[str]]:
    """``(cause, unread)`` of ``facts`` (``{impact, build_ok, lint}``, ``build_ok`` and ``lint`` possibly ``None``)
    with the sentinel's ``red``: the rule's answer, ``unknown`` when a fact is unread before any rule holds,
    and the names of the unread facts (see the module docstring). ``Unusable`` for any other shape."""
    if not isinstance(facts, dict) or "red_tests" in facts:
        raise Unusable("facts must be {impact, build_ok, lint}; red_tests is the sentinel's red")
    unread = [name for name in ("build_ok", "lint") if name in facts and facts[name] is None]
    return _first(*_checked(dict(facts, red_tests=red), tuple(unread))), unread


def revert_red(writer: Any, runs: Any, facts: Any, merge: str, onto: str, revert_branch: str) -> dict:
    """Revert ``merge`` (``onto``'s head) when ``assess`` of ``runs`` and ``facts`` (``{impact, build_ok,
    lint}``) is a revert. Returns ``{reverted, verdict, red, cause, undecided, commit, tree, parents, pull,
    taken_up}`` (``cause`` and the last five null when not reverted; ``undecided`` is ``assess``'s); ``taken_up`` is ``{commit, pull}``, each true when this call found it standing and
    made none (the module docstring's "taken up"). Malformed runs raise ``sentinel.Unusable``, malformed facts ``Unusable``; a refused revert
    ``target.write.Refused``; in each case before anything is written."""
    judged = assess(runs, facts)
    out = {"reverted": False, "verdict": judged["verdict"], "red": judged["red"], "cause": None,
           "undecided": judged["undecided"], "commit": None, "tree": None, "parents": None, "pull": None, "taken_up": None}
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
