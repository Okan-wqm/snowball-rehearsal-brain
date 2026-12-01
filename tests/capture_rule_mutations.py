"""Capture the tool's judgement of every place the mutation library finds in the rules fixture:
``tests/fixtures/rule-mutations.json`` (asama-1/13a, tohum/29za, tohum/29zc).

The rules fixture (``tests/fixtures/rules-repo/``) is the Founder's own: one package (``pkg/``, the unit) and,
above it and outside the unit's inputs, an ESLint config (``eslint.config.mjs``) that enables, at each rule's
default options, the 69 ESLint core rules written in it (``tests/test_cases.py`` holds that every rule the
library has an operator of here is among them) and declares the global ``console``, for ``.js`` files as modules and
for ``.cjs`` files as CommonJS scripts. The package holds a module that imports a name from a second one
(``src/stats.js``, ``src/zero.js``) and two scripts (``src/total.cjs``; ``src/count.cjs``, whose first line
turns ``no-redeclare`` off for that file): a statement that is a syntax error in strict code can be reported
in a script alone, and ``no-dupe-args``'s only without ``no-redeclare`` beside it. It enables
no plugin's rule, so what a planted statement does under a plugin's rules (``@typescript-eslint`` and the
rest) or under a target's own options is not shown by it. The places are those of the operators of ``RULES``:
the planted statements' rules (``cases.build.PLANTED``), ``no-var``, ``prefer-const`` and ``no-import-assign``. The capture is ``capture_toy_mutations.capture``, the
toy's, with this fixture's unit (``UNIT``); ESLint is the toy's, installed from the toy's lock
(``npm ci --ignore-scripts`` beside ``tests/fixtures/toy-repo/textkit/package-lock.json``), so one version judges
both fixtures and this one brings no lock of its own.

This is how the fixture was made, not what the referee runs: in the loop the lint runs in ``koş``.

Run from the brain root: ``python3 tests/capture_rule_mutations.py NODE_MODULES``.
"""

from __future__ import annotations

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import capture_toy_mutations as toy  # noqa: E402

TREE = os.path.join(toy.ROOT, "tests", "fixtures", "rules-repo")
OUT = os.path.join(toy.ROOT, "tests", "fixtures", "rule-mutations.json")
UNIT = {"path": "pkg", "inputs": ["pkg"],
        "lint_cmd": ["node", "pkg/node_modules/eslint/bin/eslint.js", "--format", "json", "pkg"]}
RULES = frozenset(("eslint", rule) for rule in
                  [row[0] for row in toy.CB.PLANTED] + ["no-var", "prefer-const", "no-import-assign"])


def main(argv: list[str]) -> int:
    if len(argv) != 1 or not os.path.isdir(argv[0]):
        sys.stderr.write("usage: python3 tests/capture_rule_mutations.py NODE_MODULES\n")
        return 2
    toy.write(OUT, toy.capture(TREE, UNIT, argv[0], RULES))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
