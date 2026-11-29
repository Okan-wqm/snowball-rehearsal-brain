"""``brain/integration``'s head against the commit the verified ``brain/state`` ledger names (``çek``, D1; stage 0).

Rules: tohum/13 "Zincir kırığı" (E637: a ``brain/integration`` head other than the commit the last signed state row
names, a merge or a revert, is a chain break; the naming row is the merge row's ``merge_sha``, the revert row's
``head_sha`` or the cut row's ``base_sha``, 13:53-55; the break's row and commit are reported; in (B) only tohum/25a's
failure procedure repairs it), tohum/01b (``brain/integration`` takes changes only by the gate's pull requests),
tohum/26f (the ``merge``, ``plant`` and ``revert`` rows), ``ledger.serial.integration_tip`` (the one reader of which
row names the commit), ``target.write`` (a merge is made with ``merge_method: merge``, its first parent the base;
a revert commit has the reverted merge as its one parent and the tree of that merge's first parent),
``target.land.revert`` (the revert commit reaches ``brain/integration`` by its own pull request's merge).

**Input**: ``ledger``, the bytes of the ``brain/state`` head's ``ledger.jsonl`` once D1 verified it as a chain and
against its signed root (``loop.state``, ``ledger.anchor``); ``imports``, the bytes of the checkout's
``setup/imports.jsonl``, by which ``ledger.serial`` tells tohum/25a:65-80's old revert row; ``head``,
``brain/integration``'s head as listed.

**The named commit** (``named``): ``ledger.serial.integration_tip``'s answer ``{row_id, kind, sha}``. A ledger that
does not conform to ``ledger.schema`` is refused with ``ledger.serial``'s reasons; a ledger in which no row records
a write on ``brain/integration`` is ``integration_unnamed`` (``activate`` writes the cut row in a target's first
cycle, so a verified ledger without one names nothing to compare the head with).

**The head** (``reasons``): the head must be the row's ``sha``, whatever its kind (``cut``, ``merge`` or
``revert``, a revert row's ``head_sha``, tohum/26f:78-79), else ``head_not_named``. Nothing is fetched and no
object is read: the comparison is of the two ids. When the row is an old revert row its ``sha`` is ``None``: the
row names no head by id, the head is not judged by the row's shape, and whatever ``head`` is it is
``head_not_named`` (tohum/25a:72-75: tohum/13's chain break).

Out of scope, stated: whether the commit a row names has the content the row's cycle judged (D6 and D7 wrote the
row from GitHub's answer; a revert's head is not read back as the tree before the merge);
``brain/c/*``, ``brain/revert/*`` and ``brain/drill/*`` (no row names their heads); a hard stop row (tohum/28's
watcher is not stage 0's: here the cycle is refused in ``çek`` before anything of the target's tree is fetched, as
for a root that does not anchor the ledger).
"""

from __future__ import annotations

from typing import Any

from ledger import serial
from loop.pulled import PulledError


def named(ledger: bytes, imports: bytes | None = None) -> dict[str, Any]:
    """The row and commit ``ledger`` names for ``brain/integration`` (see the module); ``PulledError``."""
    try:
        tip = serial.integration_tip(ledger, imports)
    except serial.Unusable as exc:
        raise PulledError(exc.reasons) from None
    if tip is None:
        raise PulledError(["integration_unnamed"])
    return tip


def reasons(tip: dict[str, Any], head: str) -> list[str]:
    """Why ``head`` is not the commit ``tip`` names (see the module)."""
    return [] if tip["sha"] is not None and head == tip["sha"] else ["head_not_named"]

