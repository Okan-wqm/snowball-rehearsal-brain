"""Values of tohum/26r:15-17's organ id form and values outside it, for the tests of every place the one rule
(``ledger.schema.organ_id``) stands: the ``accept`` row, a package's ``organ_ids``, a finding's ``proposed_by``."""

GOOD = ("a", "A.b_c-9", "9", "lint.discover", "a" * 128)
BAD = ("lint/discover", ".", "..", ".lint", "lint discover", "lint.discover ", "-lint", "_lint", "a" * 129,
       "lint\n", "lınt", "")
