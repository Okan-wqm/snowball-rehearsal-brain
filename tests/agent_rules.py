"""The rules this brain's agents are built, run and measured by, judged against the runs.

Why (tohum/00e E697): the owner's task is that agents are set up by rules the Founder writes and keeps in the
brain, that each rule says what it expects and is tested again against the runs, and that a rule the runs
refute is rewritten. The rules are data, ``skills/agents/rules.json`` (the skill ``brain:agents`` is their
prose and the order of work); this tool judges each against the founder ledger, the definitions under
``agents/`` and, when one is readable, the session's log. It calls no model. A session tool, not in
``referee/``. From anywhere:

    python3 tests/agent_rules.py [--ledger FILE] [--log FILE | --no-log]

What it does, each rule bound by ``tests/test_agent_rules.py``:

1. **The rules file** (``load``) is a JSON object ``{"schema": "agent_rules/2", "designs": [...], "rules":
   [...]}``; a rule has exactly ``id``, ``says``, ``expects`` (texts) and ``check``, a name of ``CHECKS``; no id
   twice, and every check of ``CHECKS`` is some rule's (a check no rule names would judge nothing); ``designs``
   are the closed designs by ``agent_run.check_designs`` (the one reader of their form), and a closed design
   whose ``recorded_in`` names a row the ledger does not hold is the fault ``design_not_recorded:<n>``
   (``judge``). Anything else is a fault.
2. **The agents** are the files ``<name>.md`` of ``agents/`` (``files``; a directory that cannot be listed is the
   fault ``agents_unreadable``). The **runs** are read by ``agent_run.runs`` (the one reader of run rows) for
   each agent and for each other name a ledger row tags with a ref ``agent_run:<name>`` (``tagged``; an agent
   whose definition was removed keeps its runs). A run **under the rules** is a row of the form ``agent_run/2``;
   **before the rules**, of ``agent_run/1``. The session is the ledger's last ``session_start`` row.
3. **The checks**, each giving a state and what it observed:
   - ``definitions``: ``refuted`` when a file of ``agents/`` is not named ``<name>.md``, is no definition by
     ``agent_run.definition``, has a text that does not start with ``Origin. Gap: `` or holds no ``Measure: ``,
     or states no ``tools`` or one outside ``READ_ONLY``; else ``held``.
   - ``calls_are_rows``: ``not_due`` without a log. With one: every call of the tool ``Agent`` or ``Task`` in it
     (``calls``) must be of the type ``brain:<name>`` and its prompt's sha256 the ``message_sha256`` of a run row
     of ``<name>`` under the rules, written in this session, that no other call took; a call with no such row
     is listed and the rule is ``refuted``; so is every call of the tool ``SendMessage`` (a text given to an
     agent beside its packet's message has no row); else ``held`` (a log with no call holds too).
   - ``no_unjudged_left``: ``refuted`` when a finding is ``unjudged`` in a run, of an agent or of another tagged
     name, whose session is not the ledger's last ``session_start`` row (a run before any such row is of no
     session and is listed too); else ``held``.
   - ``outcomes_known``: ``refuted`` when a run, of an agent or of another tagged name, whose session is not
     the ledger's last ``session_start`` row (a run before any such row too) has no outcome row
     (``unanswered``), or when the outcome of any run lists a miss with ``in_diff`` true and no ``lesson``
     (``unlearned``); else ``held`` when there is a run of an earlier session, ``not_due`` when there is none.
   - ``repeats_rare``: over each agent's runs under the rules, ``not_due`` with no finding, ``refuted`` when
     ten times the findings that carry ``repeat_of`` reach the findings, else ``held``.
   - ``earns``: ``not_due`` for an agent with no run; ``refuted`` when ``agent_run.measure`` says
     ``retire_due`` (five sessions with nothing caught, or with a cost over what it can have saved) or,
     under the rules, more findings are ``false_alarm`` than ``caught``; else ``held``.
   - ``improves``: of ``agent_run.measure``'s ``designs`` (the closed designs are the rules file's) the last,
     the design in force, is judged against the one before it. ``not_due`` while the design in force has fewer
     than ``AFTER_SESSIONS`` ``judged_sessions`` (sessions with a run whose outcome is accepted or rejected);
     then ``refuted`` when its missed share (``missed`` over ``caught_judged`` plus ``missed``) is higher than
     the other design's, ``held`` when it is not higher and either it is lower or the share of ``caught`` among
     all findings is higher, else ``refuted``. A side with nothing to divide by shows neither higher nor lower
     on that share. Whether the tokens per ``caught`` finding are fewer is observed beside them and decides
     nothing.
   - ``open_given``: over each agent's runs of the design in force (``agent_run.design_of``: under the rules
     and of no closed design), ``not_due`` with none, ``refuted`` when one carries no ``open_sha256`` (its
     packet held no open list; the runs are listed), else ``held``.
   - ``own_diff_repaired``: over the same runs, ``not_due`` with none, ``refuted`` when a finding, as last read,
     carries no ``in_diff`` (``unstated``) or is ``carried`` with ``in_diff`` true (``carried``; ``agent_run``
     refuses to write either, so only a row written past the tool shows one) or is ``false_alarm`` with
     ``in_diff`` true and no ``shown_by`` (``unshown``; the same), else ``held``. That ``in_diff`` is said
     rightly, and that the test ``shown_by`` names shows the finding wrong, is the session's word and is not
     judged.
   The last five are judged for each agent (a name with runs and no definition is not judged by them: its
   definition was removed). A rule over several agents is ``refuted`` when one agent refutes it, ``not_due``
   when every agent is (or there is none), else ``held``.
4. **The log** (``calls``) is the session's transcript, JSON Lines: each line with ``type`` ``assistant`` whose
   ``message.content`` holds items of ``type`` ``tool_use`` named ``Agent`` or ``Task`` gives one call per such
   item, ``{type, sha256}`` from its ``input``'s ``subagent_type`` (null when absent) and ``prompt``; an item
   named ``SendMessage`` gives a call with both null. A line that
   is no JSON object is a fault, except a last line with no line feed (the log is being written). Without
   ``--log`` the log is the newest ``session-*.jsonl`` of ``LOGS``, or none when there is no such file or
   ``--no-log`` is given.
5. One JSON line ``{"ok", "rules": [{"id", "check", "state", "observed"}]}``; exit 0 when no rule is
   ``refuted``, 1 when one is, 2 with ``{"ok": false, "reason"}`` on a fault.

What this does not say, stated. ``held`` is that no run refuted the rule so far, not that the rule is right. The
log is what the capsule wrote: a call the log does not hold is not seen, and that a row's tokens or wall time
are the call's is not checked. The tools of ``TOOLS`` are the ones this capsule gives a session to start or
address an agent; a tool of another name that did so would not be seen. That an agent changed nothing is its
definition's tools (``READ_ONLY``), which the capsule enforces, not this tool. ``improves`` compares two folds
of rows the session wrote: of the owner's three measures (E697, condition 3) it reads true catches as the
share of findings that are ``caught`` (the Founder's own verdicts) and as the missed share, which knows a miss
only from a rejection (a defect no later judge found is in no row, and the runs so far hold one rejection, so
the share moves by whole runs); cost per useful finding is observed as tokens per ``caught`` and decides nothing
here (the cost in money is in the rows of ``agent_run.py cost``, and ``earns`` reads it through ``retire_due``,
from one side only: see that tool's docstring); rework is not measured, and the comparison of sessions with and
without an agent (E692's third condition) is not here. That a design was closed when it was refuted is the
session's act: nothing here closes one, and ``recorded_in`` is checked to name rows, not what they say (which
rule closed a design is in those rows and nowhere in the file). ``open_given`` reads that a run's row carries
the sha256 of an open list, which ``agent_run.py record`` copies from the packet it pinned; that the agent read
the list, or that the list named the defect a later judge found, is not read here: whether the list helps is
``improves``' comparison of the design that carries it with the one before.
"""

from __future__ import annotations

import argparse
import glob
import hashlib
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import agent_run as A  # noqa: E402

SCHEMA = "agent_rules/2"
RULE_KEYS = ("id", "says", "expects", "check")
READ_ONLY = ("Read", "Grep", "Glob")
STARTS = ("Agent", "Task")
TOOLS = (*STARTS, "SendMessage")
MD = ".md"
LOGS = "/work/logs"
AFTER_SESSIONS = 5
HELD, REFUTED, NOT_DUE = "held", "refuted", "not_due"
Fault = A.Fault


def load(root: str) -> list[dict]:
    """Rule 1: the rules of ``root``'s rules file."""
    doc = A._load(os.path.join(root, A.RULES), "rules_unreadable")
    rules = doc.get("rules")
    if sorted(doc) != ["designs", "rules", "schema"] or doc["schema"] != SCHEMA or not isinstance(rules, list):
        raise Fault("rules_unreadable")
    A.check_designs(doc["designs"])
    for rule in rules:
        if not (isinstance(rule, dict) and sorted(rule) == sorted(RULE_KEYS) and all(A._text(v) for v in rule.values())
                and rule["check"] in CHECKS):
            raise Fault("bad_rule")
    if len({r["id"] for r in rules}) != len(rules):
        raise Fault("rule_id_twice")
    if {r["check"] for r in rules} != set(CHECKS):
        raise Fault("check_without_rule")
    return rules


def files(root: str) -> list[str]:
    """Rule 2: the names of ``agents/``'s files, sorted."""
    try:
        return sorted(os.listdir(os.path.join(root, A.AGENTS)))
    except OSError:
        raise Fault("agents_unreadable") from None


def tagged(data: bytes) -> tuple[str | None, list[str]]:
    """Rule 2: the ledger's last ``session_start`` row id (or none) and the names its rows tag as an agent's."""
    session, names = None, set()
    for raw in data.splitlines():
        try:
            row = json.loads(raw)
            if row["kind"] == "session_start":
                session = row["row_id"]
            refs = row["payload"]["refs"]
            names |= {r[len(A.TAG):] for r in (refs if isinstance(refs, list) else ())
                      if isinstance(r, str) and r.startswith(A.TAG)}
        except (ValueError, KeyError, TypeError):
            raise Fault("ledger_unreadable") from None
    return session, sorted(names)


def calls(log: str) -> list[dict]:
    """Rule 4: the agent calls of the session log at ``log``."""
    try:
        with open(log, "rb") as f:
            lines = f.read().split(b"\n")
    except OSError:
        raise Fault("log_unreadable") from None
    out = []
    for i, raw in enumerate(lines):
        if not raw.strip():
            continue
        try:
            row = json.loads(raw)
            if not isinstance(row, dict):
                raise ValueError
        except (ValueError, RecursionError):
            if i == len(lines) - 1:
                continue
            raise Fault("log_unreadable") from None
        message = row.get("message")
        content = message.get("content") if row.get("type") == "assistant" and isinstance(message, dict) else None
        for item in content if isinstance(content, list) else ():
            if isinstance(item, dict) and item.get("type") == "tool_use" and item.get("name") in TOOLS:
                given = item["input"] if isinstance(item.get("input"), dict) else {}
                kind, prompt = given.get("subagent_type"), given.get("prompt")
                out.append({"type": kind if isinstance(kind, str) and item["name"] in STARTS else None,
                            "sha256": hashlib.sha256(prompt.encode("utf-8", "surrogatepass")).hexdigest()
                            if isinstance(prompt, str) and item["name"] in STARTS else None})
    return out


def definitions(ctx: dict) -> tuple[str, dict]:
    broken = []
    for file in ctx["files"]:
        name = file[:-len(MD)] if file.endswith(MD) else file
        try:
            if not file.endswith(MD):
                raise Fault("not_a_definition_file")
            agent = A.definition(ctx["root"], name)
            with open(os.path.join(ctx["root"], A.AGENTS, name + ".md"), "rb") as f:
                _, body = A.front_matter(f.read(), A.AGENT_KEYS)
            if not body.startswith("Origin. Gap: ") or "Measure: " not in body:
                raise Fault("no_origin")
            if agent["tools"] is None or not set(agent["tools"]) <= set(READ_ONLY):
                raise Fault("tools_not_read_only")
        except Fault as e:
            broken.append("%s:%s" % (name, e))
    return (REFUTED if broken else HELD), {"files": len(ctx["files"]), "broken": broken}


def calls_are_rows(ctx: dict) -> tuple[str, dict]:
    if ctx["log"] is None:
        return NOT_DUE, {"log": None}
    free = {name: [r["message_sha256"] for r in ctx["runs"][name].values()
                   if r["form"] == 2 and r["session"] is not None and r["session"] == ctx["session"]]
            for name in ctx["runs"]}
    made = calls(ctx["log"])
    unrecorded = []
    for call in made:
        name = call["type"][len(A.BRAIN):] if (call["type"] or "").startswith(A.BRAIN) else None
        if name in free and call["sha256"] in free[name]:
            free[name].remove(call["sha256"])
        else:
            unrecorded.append(call)
    return (REFUTED if unrecorded else HELD), {"calls": len(made), "unrecorded": unrecorded}


def no_unjudged_left(ctx: dict) -> tuple[str, dict]:
    left = ["%s#%d" % (row_id, f["n"]) for name in ctx["runs"] for row_id, run in ctx["runs"][name].items()
            for f in run["findings"]
            if f["verdict"] == A.UNJUDGED and (run["session"] is None or run["session"] != ctx["session"])]
    return (REFUTED if left else HELD), {"left": left}


def outcomes_known(ctx: dict) -> tuple[str, dict]:
    found = [(row_id, run) for name in ctx["runs"] for row_id, run in ctx["runs"][name].items()]
    earlier = [(row_id, run) for row_id, run in found if run["session"] is None or run["session"] != ctx["session"]]
    unanswered = [row_id for row_id, run in earlier if run["outcome"] is None]
    unlearned = [row_id for row_id, run in found if run["outcome"] is not None
                 and any(m["in_diff"] and m["lesson"] is None for m in run["outcome"]["missed"])]
    state = REFUTED if unanswered or unlearned else HELD if earlier else NOT_DUE
    return state, {"runs": len(earlier), "unanswered": unanswered, "unlearned": unlearned}


def _each(ctx: dict, judge) -> tuple[str, dict]:
    """Rule 3's last sentence: ``judge`` over each agent's measure."""
    seen = {name: judge(A.measure(ctx["data"], name, ctx["closed"])) for name in ctx["agents"]}
    states = [state for state, _ in seen.values()]
    state = REFUTED if REFUTED in states else HELD if HELD in states else NOT_DUE
    return state, {name: {"state": s, **o} for name, (s, o) in seen.items()}


def repeats_rare(ctx: dict) -> tuple[str, dict]:
    def judge(m: dict) -> tuple[str, dict]:
        under = m["under_rules"]
        state = NOT_DUE if not under["findings"] else REFUTED if 10 * under["repeats"] >= under["findings"] else HELD
        return state, {"findings": under["findings"], "repeats": under["repeats"]}
    return _each(ctx, judge)


def earns(ctx: dict) -> tuple[str, dict]:
    def judge(m: dict) -> tuple[str, dict]:
        under = m["under_rules"]
        state = (NOT_DUE if not m["runs"] else
                 REFUTED if m["retire_due"] or under[A.FALSE_ALARM] > under[A.CAUGHT] else HELD)
        return state, {"retire_due": m["retire_due"], "cost_over_gain": m["cost_over_gain"],
                       "caught": under[A.CAUGHT], "false_alarm": under[A.FALSE_ALARM]}
    return _each(ctx, judge)


def _lower(a: int, per_a: int, b: int, per_b: int) -> bool:
    """``a / per_a`` is lower than ``b / per_b``; false when either side has nothing to divide by."""
    return per_a > 0 and per_b > 0 and a * per_b < b * per_a


def improves(ctx: dict) -> tuple[str, dict]:
    def judge(m: dict) -> tuple[str, dict]:
        *closed, before, now = m["designs"]
        share = lambda d: (d["missed"], d["caught_judged"] + d["missed"])  # noqa: E731
        seen = {"design": now["design"], "against": before["design"], "sessions": now["judged_sessions"],
                "missed_share_higher": _lower(*share(before), *share(now)),
                "missed_share_lower": _lower(*share(now), *share(before)),
                "useful_share_higher": _lower(before[A.CAUGHT], before["findings"], now[A.CAUGHT], now["findings"]),
                "tokens_per_caught_lower": _lower(now["tokens"], now["caught_tokens_known"], before["tokens"],
                                                  before["caught_tokens_known"])}
        if now["judged_sessions"] < AFTER_SESSIONS:
            return NOT_DUE, seen
        better = seen["missed_share_lower"] or seen["useful_share_higher"]
        return (HELD if better and not seen["missed_share_higher"] else REFUTED), seen
    return _each(ctx, judge)


def _worst(seen: dict) -> tuple[str, dict]:
    """Rule 3's last sentence for a check that judges each agent itself: one refuting refutes."""
    states = [o["state"] for o in seen.values()]
    return (REFUTED if REFUTED in states else HELD if HELD in states else NOT_DUE), seen


def open_given(ctx: dict) -> tuple[str, dict]:
    seen = {}
    for name in ctx["agents"]:
        now = {row_id: run for row_id, run in ctx["runs"][name].items()
               if A.design_of(run, ctx["closed"]) == len(ctx["closed"]) + 1}
        without = [row_id for row_id, run in now.items() if run["open_sha256"] is None]
        seen[name] = {"state": NOT_DUE if not now else REFUTED if without else HELD, "runs": len(now),
                      "without": without}
    return _worst(seen)


def own_diff_repaired(ctx: dict) -> tuple[str, dict]:
    seen = {}
    for name in ctx["agents"]:
        now = [(row_id, f) for row_id, run in ctx["runs"][name].items()
               if A.design_of(run, ctx["closed"]) == len(ctx["closed"]) + 1 for f in run["findings"]]
        unstated = ["%s#%d" % (row_id, f["n"]) for row_id, f in now if A.IN_DIFF not in f]
        carried = ["%s#%d" % (row_id, f["n"]) for row_id, f in now
                   if f.get(A.IN_DIFF) is True and f["verdict"] == A.CARRIED]
        unshown = ["%s#%d" % (row_id, f["n"]) for row_id, f in now
                   if f.get(A.IN_DIFF) is True and f["verdict"] == A.FALSE_ALARM and A.SHOWN_BY not in f]
        runs = sum(A.design_of(run, ctx["closed"]) == len(ctx["closed"]) + 1 for run in ctx["runs"][name].values())
        seen[name] = {"state": NOT_DUE if not runs else REFUTED if unstated or carried or unshown else HELD,
                      "runs": runs, "unstated": unstated, "carried": carried, "unshown": unshown}
    return _worst(seen)


CHECKS = {"definitions": definitions, "calls_are_rows": calls_are_rows, "no_unjudged_left": no_unjudged_left,
          "outcomes_known": outcomes_known, "repeats_rare": repeats_rare, "earns": earns, "improves": improves,
          "open_given": open_given, "own_diff_repaired": own_diff_repaired}


def judge(root: str, data: bytes, log: str | None) -> list[dict]:
    """Rules 2 and 3: each rule of ``root`` with its state over ``data``, the ledger's bytes."""
    rules = load(root)
    found = files(root)
    names = [file[:-len(MD)] for file in found if file.endswith(MD)]
    session, others = tagged(data)
    closed = A.designs(root)
    try:
        held = {json.loads(raw)["row_id"] for raw in data.splitlines()}
    except (ValueError, KeyError, TypeError):
        raise Fault("ledger_unreadable") from None
    for design in closed:
        if not set(design["recorded_in"]) <= held:
            raise Fault("design_not_recorded:%d" % design["design"])
    ctx = {"root": root, "data": data, "log": log, "files": found, "agents": names, "session": session,
           "closed": closed,
           "runs": {name: A.runs(data, name) for name in sorted({*names, *others})}}
    out = []
    for rule in rules:
        state, observed = CHECKS[rule["check"]](ctx)
        out.append({"id": rule["id"], "check": rule["check"], "state": state, "observed": observed})
    return out


def newest(logs: str) -> str | None:
    """Rule 4: the newest session log of ``logs`` by name, or none."""
    found = sorted(glob.glob(os.path.join(glob.escape(logs), "session-*.jsonl")))
    return found[-1] if found else None


def main(argv: list[str] | None = None, root: str = ROOT, logs: str = LOGS) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--ledger", default=os.path.join(root, A.LEDGER))
    parser.add_argument("--log", default=None)
    parser.add_argument("--no-log", action="store_true")
    args = parser.parse_args(argv)
    try:
        try:
            with open(args.ledger, "rb") as f:
                data = f.read()
        except OSError:
            raise Fault("ledger_unreadable") from None
        log = None if args.no_log else args.log or newest(logs)
        rules = judge(root, data, log)
    except Fault as e:
        print(json.dumps({"ok": False, "reason": str(e)}))
        return 2
    ok = all(rule["state"] != REFUTED for rule in rules)
    print(json.dumps({"ok": ok, "rules": rules}, ensure_ascii=False, sort_keys=True))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
