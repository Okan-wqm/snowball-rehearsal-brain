"""The transfer rows of ``setup/imports.jsonl`` (tohum/26c, 29n, 29o): the one place that says which rows of the
counter are transfers.

The file is a chain of JSON objects (``ledger.chain.verify_bytes``; the empty file is a chain with no row) and
also the human-touch counter: every row is a touch, and a transfer is a row that has the key
``referee_tree_sha256`` (tohum/29o: "the last imports row carrying ``referee_tree_sha256``; the counter's other
touches are skipped"). ``transfers`` gives those rows in file order, each with its line's bytes without the LF
(what ``import_line_sha256`` is the sha256 of), or ``None`` when the bytes are no valid chain. It judges no value:
whether a row's ``referee_tree_sha256`` is 64 hex is the reader's (``loop.accepted.last_import``,
``ledger.serial.old_before``), each for the row it uses.
"""

from __future__ import annotations

from ledger import chain

TREE = "referee_tree_sha256"


def transfers(data: bytes) -> list[tuple[dict, bytes]] | None:
    """``(row, line)`` of every transfer row of ``data`` in order, ``None`` when ``data`` is no valid chain."""
    if not chain.verify_bytes(data)["valid"]:
        return None
    rows = [(chain.parse_row(line.decode("utf-8")), line) for line in chain._lines(data)]  # objects: verify_bytes's rule
    return [(row, line) for row, line in rows if TREE in row]
