"""``cases.census``: the reader of a target's census set (tohum/29zd, tohum/26q (10), tohum/29za).

Rules: tohum/29zd (1) (the set is the operator's data, by target: ``setup/summary.json`` ``targets[].census`` =
``{tool, vector, rules: [{rule_id, units: [..]}]}``, exactly these keys, optional; ``units`` each of the target's
``unit_candidates``, in every rule or in none), (3) (``referee/`` keeps no target's set: no table by kind, the
toy's neither, no table of units by rule; ``kind`` selects no set) and (5) (a target without ``census`` has no
count; a set that is not (1), without a rule, with a rule twice or with ``units`` in some rules only is
``census_invalid``).

``of(entry)`` reads the set of one ``targets[]`` entry, as ``loop.cek``'s readers of the list return it:
``None`` when the entry has no ``census`` key, else a ``Census`` whose ``rules`` are the ``(tool, rule_id)``
pairs (what ``harness.score.report`` takes as ``census`` and ``cases.build.propose`` as ``rules``) and whose
``units`` are ``{(tool, rule_id): the units}`` when the rules carry units and ``None`` when none does (what
``report`` takes as ``enabled_in``). It raises ``Invalid`` (reasons ``["census_invalid"]``) when the value is
not an object of exactly ``tool``, ``vector`` and ``rules``; ``tool`` or ``vector`` is not a non-empty string;
``rules`` is not a non-empty list of objects of exactly ``rule_id`` (a non-empty string) or ``rule_id`` and
``units``; a ``rule_id`` is there twice; ``units`` is in some rules only; or a ``units`` is not a non-empty
list of strings each among the entry's ``unit_candidates`` (an entry whose ``unit_candidates`` is no list has
none). One tool: the form has one ``tool`` key, so a set of two tools cannot be written in it.

This module holds no set: every rule id and unit it returns is the entry's. Its one caller that runs is
``loop.cek.assemble`` (the proposal's rules); ``tests/test_score.py`` ``Composed`` gives ``rules`` and
``units`` of an entry to the scorer, which no job runs.

Out of scope, stated: that the entry's set equals the seed's vector group ``vector`` names, and that the group
is bound to this target (tohum/29zd (4): the bootstrap referee's, on every pull; ``vector`` is read here as a
non-empty string and compared with nothing); ``census_sha256`` beside a run's report and ``census_missing`` of
an exit request (no job here writes a report or judges an exit by the set); a unit written twice in one rule's
``units`` (read as one); whether the library has an operator of a rule (``cases.build``); a rule's options.
"""
from __future__ import annotations

from dataclasses import dataclass

KEYS = {"tool", "vector", "rules"}  # tohum/29zd (1)


class Invalid(Exception):
    """The entry's ``census`` is not the form of tohum/29zd (1)."""

    reasons = ["census_invalid"]


@dataclass(frozen=True)
class Census:
    tool: str
    vector: str
    rules: frozenset[tuple[str, str]]
    units: dict[tuple[str, str], frozenset[str]] | None


def _word(value: object) -> bool:
    return isinstance(value, str) and value != ""


def of(entry: dict) -> Census | None:
    """The census set of this ``targets[]`` entry; ``None`` when it has none; ``Invalid`` (see the module)."""
    if "census" not in entry:
        return None
    census = entry["census"]
    if not (isinstance(census, dict) and set(census) == KEYS and _word(census["tool"]) and _word(census["vector"])):
        raise Invalid()
    rows, candidates = census["rules"], entry.get("unit_candidates")
    if not (isinstance(rows, list) and rows and all(isinstance(row, dict) for row in rows)):
        raise Invalid()
    with_units = "units" in rows[0]
    keys = {"rule_id", "units"} if with_units else {"rule_id"}
    if not all(set(row) == keys and _word(row["rule_id"]) for row in rows):
        raise Invalid()
    ids = [row["rule_id"] for row in rows]
    if len(set(ids)) != len(ids):
        raise Invalid()
    if not with_units:
        return Census(census["tool"], census["vector"], frozenset((census["tool"], rule) for rule in ids), None)
    known = [c for c in candidates if isinstance(c, str)] if isinstance(candidates, list) else []
    if not all(isinstance(row["units"], list) and row["units"]
               and all(isinstance(unit, str) and unit in known for unit in row["units"]) for row in rows):
        raise Invalid()
    units = {(census["tool"], row["rule_id"]): frozenset(row["units"]) for row in rows}
    return Census(census["tool"], census["vector"], frozenset(units), units)
