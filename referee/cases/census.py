"""``cases.census``: the rule set a target's census is counted over (tohum/26q (10), tohum/29za, tohum/29zc).

Rules: tohum/26q (10) (``rules_total`` is the rule set of the target's ``census`` vectors, per tool; a target
with no such vector has no count), tohum/29za (the denominator is the seed's set: the toy's is the seven ESLint
rules its config enables; "Kopyanın ``census`` vektörü var": the copy's is the union of its units' sets, 186
rules, "her kural etkin olduğu birimleri taşır"), tohum/29zc (the copy's set: the rules its own ESLint enables
at ``base_sha`` 4f47901 in the four unit candidates, and the numbers a test here holds the table to).

``RULES`` is those pages' sets written here once, by target kind (``targets[].kind`` of the policy): ``toy`` has
seven ``(tool, rule_id)`` pairs, ``copy`` 186. ``rules(kind)`` is the set of a kind, ``None`` for a kind with no
vector (any other kind): the scorer (``harness.score.report``) then gives no count and never ``PASS``.

``COPY`` is the copy's set as the seed's ``census_copy`` cases give it: each group is the units a rule is
enabled in (named in the case's purpose) and the rules enabled in exactly those units; a rule is in one group.
``ENABLED_IN`` is the same table by rule, ``{(tool, rule_id): units}``, and ``RULES["copy"]`` is its keys.
``units(kind)`` is that table for the copy and ``None`` for every other kind (the toy is one unit and no page
gives its rules units). tohum/29zc:18-20 asks for a rule's cases in the units it is enabled in: the scorer
takes the table as ``enabled_in`` and lets only a case that lies in such a unit make its rule cased
(``harness.score``, ``census``; ``tests/test_score.py`` ``Composed`` gives it both of a kind).

The seed's vector file (``/vec/cases.json``'s ``census.*`` and ``census_copy.*`` cases, each one ``cases.build
produce TOOL RULE``) is not read at run time: the set is the referee's own, kept in its tree by the target's
kind, and a run reads it from no vector file, policy, ``state_root`` or target (tohum/29za, "Koşan hakem bir
hedefin ``census`` kümesini nerede bulur" (1): the vector is the set's ground and a test input, not a run
input). The tests (``tests/test_cases.py``) hold the toy's set here to the seven rules written there by hand
and the copy's table to the numbers of tohum/29zc (186 rules; 127, 130, 182 and 103 by unit; 101, 25, 3 and 57
by the number of units; 56 in ``web/modules/*`` only, 54 in ``web/modules/messaging-module`` only); only on a
machine that has that vector file does one more test of each kind read it and hold the set to exactly the rules
its cases ask for, and the copy's units to the ones each case's purpose names (they are skipped elsewhere: the
file is the seed's, not this tree's, so without it a wrong rule id that keeps the numbers is not caught).

Open, against tohum/29za:13 ("vektördeki bir kuralı düşüren katalog ... kırmızı bir nedendir"): the library's
catalog (``cases.build``) holds an operator of a part of the copy's rules only (``no-var``, ``prefer-const`` and
the core rules of its planted statements); the ``census_copy`` cases of the others (the rest of the core rules
and every plugin's rule) ask ``produce`` for a rule it answers false for. No test here holds that answer as
right, and the vector test of the copy does not run the cases' commands as the toy's does (it would be red on
each of them); a copy's report over this set is not ``PASS`` while a rule has no case.

``loop.cek`` gives ``rules(kind)`` and ``units(kind)`` of the target's kind to the proposal
(``cases.build.propose``): the operators proposed on a target are those of its kind's set, and on a kind with
units (the copy) an operator has a place only in a file that lies in a unit its rule is enabled in.
``within(path, units)`` is the one rule for a path lying in a unit, the proposal's and the scorer's: the path
is the unit's path or starts with it and a ``/`` (compared as written: a unit written with a trailing slash
or as ``.`` holds nothing).

Out of scope, stated: which rules a target's own config enables at a commit (the
set is the seed's, not read from the target, so a target cannot shrink its own denominator); a rule's options
(the page's record holds them, this table the ids only); a set for any other target kind.
"""
from __future__ import annotations

from typing import Iterable

# tohum/29zc: (the units a rule is enabled in, the rules enabled in exactly those units), ESLint's rule ids
COPY: tuple[tuple[tuple[str, ...], tuple[str, ...]], ...] = (
    (("libs/storage", "platform/libs/outbox", "web/modules/hr-module", "web/modules/messaging-module",), (
        "@typescript-eslint/adjacent-overload-signatures", "@typescript-eslint/ban-ts-comment",
        "@typescript-eslint/no-array-constructor", "@typescript-eslint/no-array-delete",
        "@typescript-eslint/no-duplicate-enum-values", "@typescript-eslint/no-duplicate-type-constituents",
        "@typescript-eslint/no-empty-interface", "@typescript-eslint/no-empty-object-type",
        "@typescript-eslint/no-extra-non-null-assertion", "@typescript-eslint/no-extraneous-class",
        "@typescript-eslint/no-for-in-array", "@typescript-eslint/no-implied-eval",
        "@typescript-eslint/no-invalid-void-type", "@typescript-eslint/no-misused-new",
        "@typescript-eslint/no-namespace", "@typescript-eslint/no-non-null-asserted-nullish-coalescing",
        "@typescript-eslint/no-non-null-asserted-optional-chain", "@typescript-eslint/no-require-imports",
        "@typescript-eslint/no-this-alias", "@typescript-eslint/no-unnecessary-type-constraint",
        "@typescript-eslint/no-unsafe-declaration-merging", "@typescript-eslint/no-unsafe-function-type",
        "@typescript-eslint/no-unsafe-unary-minus", "@typescript-eslint/no-unused-expressions",
        "@typescript-eslint/no-useless-constructor", "@typescript-eslint/no-wrapper-object-types",
        "@typescript-eslint/only-throw-error", "@typescript-eslint/prefer-as-const",
        "@typescript-eslint/prefer-literal-enum-member", "@typescript-eslint/prefer-namespace-keyword",
        "@typescript-eslint/prefer-promise-reject-errors", "@typescript-eslint/triple-slash-reference",
        "@typescript-eslint/unbound-method", "@typescript-eslint/unified-signatures", "constructor-super",
        "for-direction", "getter-return", "no-async-promise-executor", "no-case-declarations", "no-class-assign",
        "no-compare-neg-zero", "no-cond-assign", "no-const-assign", "no-constant-binary-expression",
        "no-constant-condition", "no-control-regex", "no-debugger", "no-delete-var", "no-dupe-args",
        "no-dupe-class-members", "no-dupe-else-if", "no-dupe-keys", "no-duplicate-case", "no-empty",
        "no-empty-character-class", "no-empty-pattern", "no-empty-static-block", "no-ex-assign",
        "no-extra-boolean-cast", "no-fallthrough", "no-func-assign", "no-global-assign", "no-import-assign",
        "no-invalid-regexp", "no-irregular-whitespace", "no-loss-of-precision", "no-misleading-character-class",
        "no-new-native-nonconstructor", "no-nonoctal-decimal-escape", "no-obj-calls", "no-octal",
        "no-prototype-builtins", "no-redeclare", "no-regex-spaces", "no-restricted-imports", "no-restricted-syntax",
        "no-self-assign", "no-setter-return", "no-shadow-restricted-names", "no-sparse-arrays",
        "no-this-before-super", "no-undef", "no-unexpected-multiline", "no-unreachable", "no-unsafe-finally",
        "no-unsafe-negation", "no-unsafe-optional-chaining", "no-unused-labels", "no-unused-private-class-members",
        "no-unused-vars", "no-useless-backreference", "no-useless-catch", "no-useless-escape", "no-var", "no-with",
        "prefer-const", "prefer-rest-params", "prefer-spread", "require-yield", "use-isnan", "valid-typeof",)),
    (("libs/storage", "platform/libs/outbox", "web/modules/messaging-module",), (
        "@nx/enforce-module-boundaries", "@typescript-eslint/await-thenable",
        "@typescript-eslint/explicit-function-return-type", "@typescript-eslint/no-base-to-string",
        "@typescript-eslint/no-dynamic-delete", "@typescript-eslint/no-empty-function",
        "@typescript-eslint/no-explicit-any", "@typescript-eslint/no-floating-promises",
        "@typescript-eslint/no-inferrable-types", "@typescript-eslint/no-misused-promises",
        "@typescript-eslint/no-non-null-assertion", "@typescript-eslint/no-redundant-type-constituents",
        "@typescript-eslint/no-unnecessary-type-assertion", "@typescript-eslint/no-unsafe-argument",
        "@typescript-eslint/no-unsafe-assignment", "@typescript-eslint/no-unsafe-call",
        "@typescript-eslint/no-unsafe-enum-comparison", "@typescript-eslint/no-unsafe-member-access",
        "@typescript-eslint/no-unsafe-return", "@typescript-eslint/no-unused-vars",
        "@typescript-eslint/require-await", "@typescript-eslint/restrict-plus-operands",
        "@typescript-eslint/restrict-template-expressions", "import/order", "no-console",)),
    (("libs/storage", "platform/libs/outbox",), (
        "aquaculture/no-high-cardinality-metric-label",)),
    (("web/modules/hr-module", "web/modules/messaging-module",), (
        "no-alert", "react-hooks/rules-of-hooks",)),
    (("libs/storage",), (
        "aquaculture/no-claude-sdk-raw-call", "aquaculture/no-direct-event-publish",
        "aquaculture/no-unpinned-ssrf-fetch",)),
    (("web/modules/messaging-module",), (
        "aquaculture/no-bare-graphql-query-string", "aquaculture/no-bare-tenant-query-key",
        "aquaculture/no-unsandboxed-html-frame", "jsx-a11y/alt-text", "jsx-a11y/anchor-has-content",
        "jsx-a11y/anchor-is-valid", "jsx-a11y/aria-activedescendant-has-tabindex", "jsx-a11y/aria-props",
        "jsx-a11y/aria-proptypes", "jsx-a11y/aria-role", "jsx-a11y/aria-unsupported-elements",
        "jsx-a11y/autocomplete-valid", "jsx-a11y/click-events-have-key-events", "jsx-a11y/heading-has-content",
        "jsx-a11y/html-has-lang", "jsx-a11y/iframe-has-title", "jsx-a11y/img-redundant-alt",
        "jsx-a11y/interactive-supports-focus", "jsx-a11y/label-has-associated-control",
        "jsx-a11y/media-has-caption", "jsx-a11y/mouse-events-have-key-events", "jsx-a11y/no-access-key",
        "jsx-a11y/no-autofocus", "jsx-a11y/no-distracting-elements",
        "jsx-a11y/no-interactive-element-to-noninteractive-role", "jsx-a11y/no-noninteractive-element-interactions",
        "jsx-a11y/no-noninteractive-element-to-interactive-role", "jsx-a11y/no-noninteractive-tabindex",
        "jsx-a11y/no-redundant-roles", "jsx-a11y/no-static-element-interactions",
        "jsx-a11y/role-has-required-aria-props", "jsx-a11y/role-supports-aria-props", "jsx-a11y/scope",
        "jsx-a11y/tabindex-no-positive", "react-hooks/exhaustive-deps", "react/display-name", "react/jsx-key",
        "react/jsx-no-comment-textnodes", "react/jsx-no-duplicate-props", "react/jsx-no-target-blank",
        "react/jsx-no-undef", "react/jsx-uses-react", "react/jsx-uses-vars", "react/no-children-prop",
        "react/no-danger-with-children", "react/no-deprecated", "react/no-direct-mutation-state",
        "react/no-find-dom-node", "react/no-is-mounted", "react/no-render-return-value", "react/no-string-refs",
        "react/no-unescaped-entities", "react/no-unknown-property", "react/require-render-return",)),
)

ENABLED_IN: dict[tuple[str, str], frozenset[str]] = {
    ("eslint", rule): frozenset(units) for units, group in COPY for rule in group}

RULES: dict[str, frozenset[tuple[str, str]]] = {
    "toy": frozenset(("eslint", rule) for rule in (
        "dot-notation", "no-var", "object-shorthand", "operator-assignment", "prefer-const", "prefer-template",
        "yoda")),
    "copy": frozenset(ENABLED_IN),
}


def rules(kind: object) -> frozenset[tuple[str, str]] | None:
    """The census rule set of a target of this kind; ``None`` when the seed has no ``census`` vector for it."""
    return RULES.get(kind) if isinstance(kind, str) else None


def units(kind: object) -> dict[tuple[str, str], frozenset[str]] | None:
    """The units each census rule of a target of this kind is enabled in; ``None`` when no page gives them."""
    return ENABLED_IN if isinstance(kind, str) and kind == "copy" else None


def within(path: str, units: Iterable[str]) -> bool:
    """Whether ``path`` is one of ``units`` or lies under one (see the module docstring)."""
    return any(path == unit or path.startswith(unit + "/") for unit in units)
