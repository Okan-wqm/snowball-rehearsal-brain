"""tohum/25a:65-80's old revert row, for tests: a counter (``setup/imports.jsonl``) with an import row and the
transfer of another referee tree after it, a genesis row naming the import, and a revert row with ``merge_sha``
alone. Every value is written here by hand; the ledger rows carry ``test_revert_drill.TS`` unless a ``ts`` is given.
"""

from __future__ import annotations

import hashlib

from test_revert_drill import TS, row

TREE, OTHER_TREE = "2" * 64, "3" * 64
BEFORE, AFTER = "2026-10-29T23:59:59Z", "2026-10-30T00:00:01Z"  # one second either side of the ledger rows' ``TS``
START_ROW = {"ts": "2026-10-28T09:00:00Z", "stage": 0}  # the counter's first row: no import
IMPORT = {"ts": "2026-10-28T10:00:00Z", "stage": 0, "referee_tree_sha256": TREE, "result_sha256": "a" * 64}


def transfer(ts: str = AFTER, tree: str = OTHER_TREE, **over) -> dict:
    """A later import row of the counter: the transfer of ``tree`` at ``ts``."""
    return dict({"ts": ts, "stage": 0, "referee_tree_sha256": tree, "result_sha256": "b" * 64}, **over)


def counter(*rows: dict) -> bytes:
    """The counter's bytes: ``START_ROW``, ``IMPORT``, then ``rows`` (the transfer at ``AFTER`` when none)."""
    from yaz_world import chained  # here: yaz_world's imports reach the modules that read this one

    return chained([START_ROW, IMPORT, *(rows or (transfer(),))])


def line_sha256(imports: bytes, at: int = 1) -> str:
    """The sha256 of line ``at`` of ``imports`` without its LF (``IMPORT``'s line by default), tohum/26c."""
    return hashlib.sha256(imports.split(b"\n")[at]).hexdigest()


def genesis(row_id: str, names: str) -> dict:
    """A genesis row whose ``import_line_sha256`` is ``names``."""
    from test_pass_row import genesis_payload  # here: test_pass_row's imports reach the modules that read this one

    return row(row_id, "events", "genesis", genesis_payload("toy", {"result": b"", "line_sha256": names}))


def old_revert(row_id: str, merge: str, ts: str = TS, cause: str = "test_regression") -> dict:
    """The revert row as the tree before the transfer wrote it: ``{merge_sha}``."""
    return dict(row(row_id, "events", "revert", {"merge_sha": merge}, cause), ts=ts)
