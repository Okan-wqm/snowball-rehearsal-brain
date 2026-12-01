"""``cases.build``: K0 dev cases by mutation (stage 1, P1 row 3): the catalog, the proposal, the validity
judgement over the mutation's hunk, the case, the hit rule tests 2 and 4 read, and the ``produce`` command.

Rules: asama-1/13a (a known violation of the tool's rule catalog is injected into a clean file by a deterministic
operator; the tool runs on the tree with and without the mutation; lines are mapped over the mutation's hunk by
stage 0's mapped line; the case is valid when **exactly one** new (rule, line) violation arises in the mutation's
region; every step that runs the tool is ``koş``'s, selection and judgement are referee code), asama-0/08 "Eşlenmiş
satır" (``gate.check.map_line``, the one mapped line, used here and not written again), asama-1/13e and
tohum/29a (match-rule v2), tohum/26 (the ``case`` and ``finding`` fields), tohum/26a (``cases.build``: job
``çek``, out: dev cases), tohum/29za (the ``census`` vectors: the library must produce each rule of the seed's
set; the command).

**Where each part runs** (``loop.job``): ``çek`` proposes (``propose``, over the files of the clean snapshot it
makes) and ``pulled`` carries the proposal (``mutations.json``); ``koş`` applies each mutation to a copy of the
staged base worktree and runs the unit's ``lint_cmd`` three times on it (``runner.kos``, ``m/<mid>/mut.jsonl``);
``yaz`` judges (``build``) from the ``results`` artifact and puts the cases on its line. Nothing here runs a tool,
reads a clock or the network.

**The catalog** (``CATALOG``; ``rules()`` gives its distinct ``(tool, rule_id)`` pairs, sorted: the rules this
library has an operator for): each operator is ``{id, tool, rule_id, match, replace}``; it rewrites one line,
the first place ``match`` (a regular expression, ``^`` the start of a line, blanks being spaces and tabs) is
found in it, by ``replace``; what it puts there is one line, or two when ``replace`` holds a newline (one
operator's does, ``no-unexpected-multiline``'s). One operator a rule, all of ``eslint``. Eight are written one
by one; a "code line" below is one whose first non-blank text is not ``import``, ``//``, ``/*`` or ``*``:

- ``no-var``: a line that starts a ``const`` or ``let`` declaration starts a ``var`` one;
- ``prefer-const``: a ``const <name> =`` line becomes ``let``;
- ``dot-notation``: on a code line, the first ``.name`` after a word character, ``)`` or ``]`` becomes
  ``["name"]``;
- ``object-shorthand``: on a code line, the first ``name.`` that starts a member chain (not after a word
  character, ``.``, ``)``, ``]`` or a quote; not ``this``, ``super``, ``import``, ``new``) becomes
  ``({ name: name }).name.``;
- ``operator-assignment``: a line that is a ``let`` or ``var`` declaration of one name ending in ``;``, with
  no ``,`` and no other ``;`` after its ``=``, gets `` name = name + 0;`` after it, on the same line;
- ``prefer-template``: on a code line, the first one-line ``"..."`` or ``'...'`` with no backslash that follows
  ``(``, ``[``, ``,``, ``=`` or ``:`` and is not followed by ``:`` becomes ``("..." + [])``;
- ``yoda``: the first ``name == literal`` (``===``, ``!==``, ``==``, ``!=``; the left side a name or a dotted
  chain of names that does not start with ``true``, ``false`` or ``null``; the literal a number, a one-line
  string with no backslash, ``true``, ``false`` or ``null``) on a line with no word ``typeof`` before it
  becomes ``literal == name``;
- ``no-import-assign``: a line that is one whole ``import`` declaration ending in ``;`` whose first binding is a
  default import (``import name from``, ``import name,``) or the first name in braces written without ``as``
  (``import { name,``, ``import { name }``) gets `` name = 0;`` after it, on the same line. An import of a
  namespace (``* as``), of a renamed first name, of types (``import type``), for effect alone, over several
  lines, with a ``;`` before its last one (in the module's name, say), or with anything after its ``;`` has no
  place.

**The planted statements** (``PLANTED``, rows ``(rule_id, words, statement)``; ``_planted`` makes each
row's operator, whose id is the rule's). One mechanism for a rule whose violation is a statement that can
stand after any declaration: the line is ``operator-assignment``'s (a declaration of one name by one of the
row's ``words``, ``const``, ``let`` or ``var``, ending in ``;`` with no ``,`` and no other ``;`` after its
``=``) and it gets a blank and the row's statement after it, on the same line, ``<n>`` in the statement being
the declared name. ``no-const-assign`` takes a ``const`` line only, ``no-self-assign`` and ``no-cond-assign``
a ``let`` or ``var`` line only; every other row takes all three. One statement holds a newline
(``no-unexpected-multiline``'s: the rule reports the start of a second line), so its mutation replaces the
declaration line by two lines and its violation is on the second. The rows are ESLint core rules, each
enabled by the rules fixture's config; a new rule of this kind is one row and one capture.

**The script statements** (five of the rows: ``no-delete-var``, ``no-dupe-args``,
``no-nonoctal-decimal-escape``, ``no-octal``, ``no-with``). What each plants is a syntax error in strict code,
so the rule can report it only in a file the tool parses as a script that is not strict; in a module the tool
gives a parse error and no violation. Their operators take the same lines of the same files as every other
row's: nothing here knows how the target's configuration parses a file, and where the mutation is a parse
error ``koş`` refuses it (a lint output that is fatal is no run: ``lint_output:fatal:<path>``) and ``build``
carries that reason (``kos:<reason>``); the judgement does not see it. So on a tree
with no such file these five never make a case and their turns in a proposal are spent; no filter is built.
``no-dupe-args``'s statement breaks ``no-redeclare`` too wherever that rule is on (ESLint reports a name
declared twice as a parameter under both), so there it is refused as two violations and is valid only where
``no-redeclare`` is off.

An operator reads text, not syntax, and nothing here says a mutation keeps the program's meaning (13a asks for
a violation, not for an equivalent program): a match inside a comment or a string plants nothing or breaks the
line, a place whose line already violates the rule plants no new violation, and a rule the target's
configuration does not enable reports nothing. Each of these is refused: a line so broken that the tool cannot
parse the file by ``koş`` (as a script statement in a module is, above), every other one by the judgement
below; a valid judgement is the only thing that makes a mutation a case. What is shown of each operator, and no
more:

- on the toy fixture every one of the seven rules tohum/29za lists for the toy has a place the tool's own runs judge valid
  (``tests/fixtures/toy-mutations.json``, the capture of ESLint over every place of those seven rules'
  operators in the fixture; ``tests/test_cases.py``);
- on the rules fixture (``tests/fixtures/rules-repo/``: this brain's own, a module that imports another and
  two CommonJS scripts, under a config that enables the ESLint core rules written in it (69, the catalog's
  among them: ``tests/test_cases.py`` ``Planted``) at their default options and the global ``console``; one of the scripts turns ``no-redeclare`` off for itself by a
  comment) every planted statement's operator, ``no-var``'s, ``prefer-const``'s and ``no-import-assign``'s has
  a place ESLint 10.13.0 judges valid: one new violation, of the operator's rule, in the mutation's region
  (on the mutated line; for ``no-unexpected-multiline`` on the second of its two lines), with the other rules
  on; ``no-dupe-args``'s alone has none with all of them on: its one valid place is in the script without
  ``no-redeclare``, and in the script that has every rule it is refused as two violations. For a script
  statement the valid place is in a script, and each of its places in the module is a parse error. ``tests/test_cases.py``
  (``Planted``) holds the whole table: every place of the fixture, valid or with its reason
  (``tests/fixtures/rule-mutations.json``, ``tests/capture_rule_mutations.py``);
- on any other tree, under another config, another version of the tool, a rule's options, a plugin's rules
  (the copy enables ``@typescript-eslint`` and others, which the rules fixture does not; the statements were
  written to stay clear of unused expressions, written with ``void``, and that is not shown by a run), in a
  TypeScript file, or where the declaration stands somewhere a statement cannot follow: nothing.
  ``no-alert``'s statement calls ``globalThis.alert``: where the configuration does not know the global
  ``globalThis`` (the fixture's does, by its ``ecmaVersion``) ``no-undef`` would report beside it; not run.

**The census** (tohum/29za): ``producible(tool, rule_id)`` is whether the catalog holds an operator of that
pair; the seven rules tohum/29za lists for the toy each have one (``tests/test_cases.py``). The catalog's
other operators are of ``no-import-assign`` and of each planted statement's rule, all ESLint core rules. Which
rules a target's set holds is the operator's data (tohum/29zd: ``targets[].census``, read by
``cases.census``), not this module's: for a rule of a set that the catalog holds no operator of (a rule of a
plugin, a core rule that reports only what its options name) the answer is false, which tohum/29za:13 calls a
red reason and no smaller denominator; their operators are not written, no test holds that answer or their
number as right, and the Founder ledger's open row keeps the count. ``producible`` says an operator exists, not that a case of the rule can be made on a given
target (29za:15-17 asks the valid case at the exit).

**The proposal** (``propose(files, inputs, seed, limit, held, rules)``): ``files`` maps a path to its bytes, ``inputs`` are
the unit's input paths (``.`` is the whole tree). ``rules`` is the set of ``(tool, rule_id)`` whose operators
take part: ``loop.cek`` gives the rules of the target's own census set (``cases.census.of`` of its ``targets[]``
entry), so an operator of a rule the target's set does not hold takes no turn there; a pair of the set the catalog has no operator of proposes nothing,
and so does an empty set. A place is (operator, path, line) where: the path is one of ``inputs`` or under one, ends
in one of ``SUFFIXES`` and is written in ``PLAIN_PATH``'s characters only (a path git would quote in a diff
header is left out); the file is UTF-8; the line ends in a newline, holds no carriage return, and the operator
changes it. The places of each operator are ordered by ``sha256(seed, operator, path, line)``, the operators by
``sha256(seed, "operator", operator)``; the proposal takes them in rounds over the operators in that order
(each operator's first place, then each one's second, ...) until ``limit`` (default ``LIMIT``, 2: each mutation
costs ``koş`` three lint runs every cycle). The operators' order is the seed's so that a catalog longer than
the limit is not always cut to its first two: which operators one proposal holds changes with the seed
(``çek`` gives the commit). ``held`` is the rows of the dev case set as the cycle read it (``cases.store.held``;
none by default), and it changes the proposal in two ways, so that a set kept across cycles grows towards a
case of every rule the catalog can plant: the operators whose ``(tool, rule_id)`` no held row has come first
(each half in the seed's order), and a place whose case id (``case_id``) a held row has is passed over, the
operator's next place taking its turn. A held row is an object (``cases.store`` checks its ``case_id``, not its
``tool`` or ``rule_id``): one whose ``tool`` or ``rule_id`` is no string cases no rule, and a ``case_id`` that
is no string is no place's. One proposal still holds at most ``limit`` mutations, and nothing here
remembers a place the judgement refused: with the same seed it is proposed again (the seed is the commit, so
until ``brain/integration`` moves). Each is ``{operator, tool,
rule_id, path, line, diff}`` under its mutation id ``<operator>-<16 hex of sha256(operator, path, line, the
file's sha256)>``; ``diff`` is a git diff of one hunk that replaces that one line (by one line, or by the two
of a ``replace`` with a newline). Same inputs, same proposal.

**The judgement** (``judge(mutation, base_run, mut_run)``; the two run files are ``runner.kos``'s, three run
records each). Every reason that holds is listed, in this order; with any of the first four nothing more is
judged:

- ``mutation_unusable``: the mutation is not the object above, or its diff is not one in-place block of its
  ``path`` whose every hunk has a line on the mutated side;
- ``run_unusable``: a run file ``gate.check.run_file`` refuses;
- ``tool_nondeterministic``: the three records of a run file are not byte-identical;
- ``tool_unexpected``: a run's tool is not the mutation's;
- a violation of the mutated run is **new** unless a violation of the base run with the same rule and path maps,
  through the mutation's diff (``gate.check.map_line``), to a range holding its line: a violation a hunk only
  shifted is not new, and neither is one of a rule the replaced lines already violated. New violations are counted
  as distinct (rule, line) pairs. The **region** is the mutated side of the diff's hunks in ``path``.
  ``violation_none``: no new violation in the region; ``violations_many:<n>``: ``n`` > 1 of them (13a: a mutation
  that plants more than one is refused);
- ``violation_outside_region:<n>``: ``n`` new violations outside the region (in another file or on another
  line). 13a counts "in the region" and is silent on the others; refusing is the choice made here, so a case's
  tree differs from its base by exactly one violation (reports/seed-075);
- ``rule_unexpected``: the one new violation in the region is not of the mutation's ``rule_id`` (the injected
  violation is a *known* one of the catalog, 13a; e.g. ``no-redeclare`` alone where the operator meant
  ``no-var``; the same report). A parse error is never this reason: it is no violation of a run record, the
  run is ``koş``'s refusal and no run file reaches this function.

Valid (no reason) gives the violation's line and the hunk that holds it.

**The case** (``build(base_sha, mutations, index, read, source, fingerprint, unit_root)``: ``index`` is the ``results``
artifact's ``index.json`` parsed, ``read(path)`` the bytes of one of its files or ``None``; ``source(path)`` the
bytes of a file of the tree the mutations were proposed on or ``None``, and ``fingerprint(finding, read)`` the
function that makes a finding's fingerprint, both the caller's: ``loop.job`` gives ``findings.write.fingerprint``,
which this module cannot import, since that module imports this one). For each mutation, in id order:
``mutation_unusable`` (the judgement's); ``kos:<reason>`` for each reason the index's ``mutations`` entry gives a
mutation ``koş`` did not verify (``kos:<verdict>`` without reasons, ``kos:missing`` without an entry; the same
words ``loop.decide`` gives a candidate); ``artefact_hash_mismatch`` when ``base.jsonl`` or
``m/<mid>/mut.jsonl`` is absent or its sha256 is not the index's (``base_run_sha256``, the entry's
``run_sha256``): a run file is read only under its hash; then the judgement's reasons; then, for a mutation
the judgement found valid, **the planted violation's fingerprint** (tohum/26q (7); the reason names are this
module's). The case's tree holds the mutated file: ``source(path)`` with the mutation's diff applied
(``gate.diffguard.apply``, at its own line or not at all). The planted violation's fingerprint is
``fingerprint`` of the oracle finding below, read on that file; that of every other violation of the mutated
run in the same ``path`` on another line is ``fingerprint`` of ``{file, rule_id, evidence_refs}`` with the
violation's rule and one reference at its line. ``fingerprint_unmade``: the planted one has none (``source``
gives no file, the diff does not apply to it, or ``fingerprint`` gives ``None``); nothing more is judged.
``fingerprint_shared``: another violation's equals the planted one's: the scorer could not tell the two
findings apart. With the writer's function that is another line of the file breaking the same rule whose text
is the planted line's, or differs from it only in how long its runs of blanks are and in blanks at its ends
(``findings.write.normalize``; ``var a=1;`` and ``var a = 1;`` are two texts); a violation in another file, of another rule, or
on a line of other text shares nothing. A valid mutation with neither reason is the
tohum/26 case ``{case_id: "k0-<mid>", class_level: "K0", property: "lint", provenance: "mutation", base_sha,
mutation_id, touched_paths: [{path, hunks: [{start, end}]}], tool, rule_id, validity_evidence: {kind:
"tool_diff", ref: "m/<mid>/mut.jsonl", output_sha256}, split: "dev", group}``: the hunk is the mutated side of the
hunk holding the violation (lines of the mutated file: the case's mapped line), ``group`` the case's module
group (``group``, below; a mutation with none is refused, ``group_unmade``). Its oracle finding is
``{class_level, property, file, tool, rule_id, evidence_refs: [{path, line_start, line_end}]}`` at the
violation's line. Output ``{cases: [case], oracle: {case_id: finding}, refused: {mid: [reason]}}``.

**The group** (``group(path, source, unit_root)``; tohum/26e:68-69 with tohum/26m:77-80 and tohum/26n:73-78, the
answer to reports/seed-105). The package manifest is a file ``source`` reads under the base name
``package.json``: ``gate.diffguard.SEED_MANIFEST_NAMES``, the gate's ``manifest`` of tohum/29k, so the gate's
manifest and the group's are one list. The search goes from the mutated file's own directory up to
``unit_root``, the unit's ``path`` (``loop.job`` gives it as ``profile.derive.norm_path`` writes it; ``.`` is
the tree's root), and no higher: the group is the first directory under ``unit_root`` on that way that holds
the manifest, and ``unit_root`` when none does. The root's own manifest is not asked for: the root is the
group with it and without it. A manifest above the unit's root is not looked at; Nx's ``project.json`` and
another ecosystem's manifest (``pyproject.toml``, ``Cargo.toml``, ``go.mod``) mark nothing, and neither does a
``package.json`` that ``source`` does not read (with ``loop.job``'s reader a link or a directory). Two
readings are this module's, the pages being silent: a file that does not lie under ``unit_root`` has no
directory on that way, so no manifest is asked for and its group is ``unit_root``; and with no ``unit_root``
(``None``: the unit names no usable path) there is no bound to search within and no group, whatever the tree
holds: ``build`` refuses the mutation with ``group_unmade`` alone (judged after the judgement's reasons and
before the fingerprint's). So every group ``build`` writes is ``unit_root`` or a directory under it.

**The hit** (``hit(finding, case, window)``, match-rule v2 for one finding and one case):

- ``class_level`` K0, K1 or K2: ``tool`` and ``rule_id`` equal (strings), and the finding's **primary**
  reference, ``evidence_refs[0]`` and only when its ``path`` is the finding's ``file``
  (``primary``, tohum/26q (3): a finding whose first reference is on another path, or with no
  ``file``, has no line and hits no such case), lies whole inside one hunk of the case's touched path of the same ``path``
  (``start <= line_start <= line_end <= end``): the mapped line (tohum/26m "Dev vaka seti" 6). So the right file
  and rule on another line is no hit, a reference wider than the hunk is none either, and no later reference
  makes a hit: not when the first one is elsewhere, and not when the first entry is no reference at all;
- any other ``class_level``: ``property`` equal, ``required_change`` a non-empty list, and one evidence reference
  (any of them, asama-1/13e) on a touched path either with the finding's ``symbol`` equal to that touched path's ``symbol`` (both strings)
  or whole inside one of its hunks widened by ``window`` lines on each side (``window``: the caller's
  ``stage_params.match_window_lines``; ``None`` leaves the symbol alone to decide).

Anything of another shape is no hit. That a finding takes at most one case and a case counts once in a run is
the scorer's rule (``harness.score.match``), not this function's; the scorer is this function's caller,
``build`` itself does not call it.

Out of scope, stated: the dev set's file (``cases.store``: ``yaz`` adds this module's cases to
``<state_root>/cases/dev.jsonl`` through ``loop.write_cycle``, tohum/26m); 13a's first source (history, ``human_fix``); a mutation that replaces more than one line or of a
file that is not UTF-8; tools other than ESLint; the exit sample (``exit.sample``).

**The command**, run from ``referee/`` (tohum/29za's ``census`` vectors)::

    python -m cases.build produce TOOL RULE

prints ``{"producible": true}`` when the catalog holds an operator of that tool and rule, ``{"producible":
false}`` otherwise, exit 0; it reads no file and no tree. Any other argument list: ``{"ok": false, "error":
usage}``, exit 2.
"""

from __future__ import annotations

import hashlib
import json
import posixpath
import re
import sys
from typing import Any, Callable, Iterable, Iterator

import cli
from gate import check as GC
from gate import diffguard
from runner import candidate_rerun as CR

TOOL = "eslint"
_CODE = r"^(?![ \t]*(?:import\b|//|/\*|\*))"      # the start of a line that begins neither an import nor a comment
_NAME = r"[A-Za-z_$][\w$]*"
# A declaration line of one name by one of the words given (``%s``), ending in ``;``: group 1 the line without
# its trailing blanks, group 2 the name. ``operator-assignment`` and every planted statement take this line.
_DECLARED = r"^([ \t]*(?:%s)[ \t]+(" + _NAME + r")[ \t]*=[^,;\n]*;)[ \t]*$"
CATALOG = (
    {"id": "no-var", "tool": TOOL, "rule_id": "no-var",
     "match": r"^([ \t]*)(?:const|let)([ \t]+[A-Za-z_$\[{])", "replace": r"\1var\2"},
    {"id": "prefer-const", "tool": TOOL, "rule_id": "prefer-const",
     "match": r"^([ \t]*)const([ \t]+[A-Za-z_$][\w$]*[ \t]*=)", "replace": r"\1let\2"},
    {"id": "dot-notation", "tool": TOOL, "rule_id": "dot-notation",
     "match": _CODE + r"(.*?[\w$)\]])\.(" + _NAME + ")", "replace": r'\1["\2"]'},
    {"id": "object-shorthand", "tool": TOOL, "rule_id": "object-shorthand",
     "match": _CODE + r"(.*?)(?<![\w$.)\]\"'`])(?!(?:this|super|import|new)\.)(" + _NAME + r")\.(?=[A-Za-z_$])",
     "replace": r"\1({ \2: \2 }).\2."},
    {"id": "operator-assignment", "tool": TOOL, "rule_id": "operator-assignment",
     "match": _DECLARED % "let|var", "replace": r"\1 \2 = \2 + 0;"},
    {"id": "prefer-template", "tool": TOOL, "rule_id": "prefer-template",
     "match": _CODE + r"(.*?[(\[,=:][ \t]*)([\"'])((?:(?!\2)[^\\\n])*)\2(?![ \t]*:)", "replace": r"\1(\2\3\2 + [])"},
    {"id": "yoda", "tool": TOOL, "rule_id": "yoda",
     "match": r"^((?:(?!(?<![\w$])typeof(?![\w$])).)*?)(?<![\w$.])(?!(?:true|false|null)(?![\w$]))"
              r"(" + _NAME + r"(?:\." + _NAME + r")*)([ \t]*)(===|!==|==|!=)([ \t]*)"
              r"(-?\d+(?:\.\d+)?|\"[^\"\\\n]*\"|'[^'\\\n]*'|true|false|null)(?![\w$.])",
     "replace": r"\1\6\3\4\5\2"},
    {"id": "no-import-assign", "tool": TOOL, "rule_id": "no-import-assign",
     "match": r"^([ \t]*import[ \t]+(?:\{[ \t]*)?(" + _NAME + r")(?=[ \t]*[,}]|[ \t]+from[ \t])[^;\n]*;)[ \t]*$",
     "replace": r"\1 \2 = 0;"},
)
# The planted statements: (rule_id, the declaration words whose line takes it, the statement; ``<n>`` is the
# declared name). See the module docstring, "The planted statements".
PLANTED = (
    ("constructor-super", "const|let|var", "void class extends Object { constructor() { void <n>; } };"),
    ("for-direction", "const|let|var", "for (let i = 0; i < <n>; i--) void i;"),
    ("getter-return", "const|let|var", "void { get a() { void <n>; } };"),
    ("no-alert", "const|let|var", "globalThis.alert(<n>);"),
    ("no-async-promise-executor", "const|let|var", "void new Promise(async () => <n>);"),
    ("no-case-declarations", "const|let|var", "switch (<n>) { case 0: class C {} void C; }"),
    ("no-class-assign", "const|let|var", "void class C { m() { C = <n>; } };"),
    ("no-compare-neg-zero", "const|let|var", "void (<n> === -0);"),
    ("no-cond-assign", "let|var", "if (<n> = Math.random()) void 0;"),
    ("no-console", "const|let|var", "console.log(<n>);"),
    ("no-const-assign", "const", "<n> = 0;"),
    ("no-constant-binary-expression", "const|let|var", "void (<n> === {});"),
    ("no-constant-condition", "const|let|var", "void (true ? <n> : 0);"),
    ("no-control-regex", "const|let|var", "void /\\x00/.test(<n>);"),
    ("no-debugger", "const|let|var", "debugger;"),
    ("no-delete-var", "const|let|var", "delete <n>;"),
    ("no-dupe-args", "const|let|var", "void function (a, a) { return a; };"),
    ("no-dupe-class-members", "const|let|var", "void class { a() { return <n>; } a() { return <n>; } };"),
    ("no-dupe-else-if", "const|let|var", "if (<n>) void 0; else if (<n>) void 0;"),
    ("no-dupe-keys", "const|let|var", "void { <n>: 0, <n>: 0 };"),
    ("no-duplicate-case", "const|let|var", "switch (<n>) { case 0: case 0: }"),
    ("no-empty", "const|let|var", "{}"),
    ("no-empty-character-class", "const|let|var", "void /a[]/.test(<n>);"),
    ("no-empty-pattern", "const|let|var", "void (({}) => <n>);"),
    ("no-empty-static-block", "const|let|var", "void class { static {} };"),
    ("no-ex-assign", "const|let|var", "try { void <n>; } catch (e) { e = <n>; throw e; }"),
    ("no-extra-boolean-cast", "const|let|var", "void (!!<n> ? 0 : 1);"),
    ("no-fallthrough", "const|let|var", "switch (<n>) { case 0: void 0; case 1: void 1; }"),
    ("no-func-assign", "const|let|var", "void function f() { f = <n>; };"),
    ("no-global-assign", "const|let|var", "Object = <n>;"),
    ("no-invalid-regexp", "const|let|var", 'void new RegExp("[");'),
    ("no-irregular-whitespace", "const|let|var", "void <n>;"),
    ("no-loss-of-precision", "const|let|var", "void 9007199254740993;"),
    ("no-misleading-character-class", "const|let|var", "void /[\U0001f44d]/.test(<n>);"),
    ("no-new-native-nonconstructor", "const|let|var", "void new Symbol();"),
    ("no-nonoctal-decimal-escape", "const|let|var", 'void "\\8";'),
    ("no-obj-calls", "const|let|var", "void Math();"),
    ("no-octal", "const|let|var", "void 01;"),
    ("no-prototype-builtins", "const|let|var", 'void Object(<n>).hasOwnProperty("a");'),
    ("no-redeclare", "const|let|var", "void function () { function f() {} function f() {} return f; };"),
    ("no-regex-spaces", "const|let|var", "void /a  b/.test(<n>);"),
    ("no-self-assign", "let|var", "<n> = <n>;"),
    ("no-setter-return", "const|let|var", "void { set a(v) { return v; } };"),
    ("no-shadow-restricted-names", "const|let|var", "void ((undefined) => undefined);"),
    ("no-sparse-arrays", "const|let|var", "void [<n>, , <n>];"),
    ("no-this-before-super", "const|let|var", "void class extends Object { constructor() { this.a = <n>; super(); } };"),
    ("no-undef", "const|let|var", "void snowballUndefined;"),
    ("no-unexpected-multiline", "const|let|var", "void <n>\n(0);"),
    ("no-unreachable", "const|let|var", "void (() => { return <n>; void 0; });"),
    ("no-unsafe-finally", "const|let|var", "void (() => { try { void <n>; } finally { return 0; } });"),
    ("no-unsafe-negation", "const|let|var", "void (!<n> in {});"),
    ("no-unsafe-optional-chaining", "const|let|var", "void (<n>?.a)();"),
    ("no-unused-labels", "const|let|var", "unused: void <n>;"),
    ("no-unused-private-class-members", "const|let|var", "void class { #a = <n>; };"),
    ("no-unused-vars", "const|let|var", "const <n>$unused = 0;"),
    ("no-with", "const|let|var", "with (Object(<n>)) void 0;"),
    ("no-useless-backreference", "const|let|var", "void /\\1(a)/.test(<n>);"),
    ("no-useless-catch", "const|let|var", "try { void <n>; } catch (e) { throw e; }"),
    ("no-useless-escape", "const|let|var", 'void "\\q";'),
    ("prefer-rest-params", "const|let|var", "void function () { return arguments; };"),
    ("prefer-spread", "const|let|var", "void Math.max.apply(Math, <n>);"),
    ("require-yield", "const|let|var", "void function* () { return <n>; };"),
    ("use-isnan", "const|let|var", "void (<n> === NaN);"),
    ("valid-typeof", "const|let|var", 'void (typeof <n> === "strnig");'),
)


def _planted(rule_id: str, words: str, statement: str) -> dict:
    """The operator that puts ``statement`` after a one-name declaration line of ``words``."""
    return {"id": rule_id, "tool": TOOL, "rule_id": rule_id,
            "match": _DECLARED % words,
            "replace": r"\1 " + statement.replace("\\", r"\\").replace("<n>", r"\2")}


CATALOG += tuple(_planted(*row) for row in PLANTED)
SUFFIXES = (".js", ".jsx", ".mjs", ".cjs", ".ts", ".tsx", ".mts", ".cts")
PLAIN_PATH = re.compile(r"[A-Za-z0-9._/@+\-\[\]()]+\Z")
LIMIT = 2
_MATCH = {op["id"]: re.compile(op["match"], re.MULTILINE) for op in CATALOG}
MUTATION_KEYS = ("operator", "tool", "rule_id", "path", "line", "diff")
DETERMINISTIC = ("K0", "K1", "K2")   # match-rule v2: the classes hit by tool, rule and mapped line
EVIDENCE_KIND = "tool_diff"


def rules() -> list[tuple[str, str]]:
    """The distinct ``(tool, rule_id)`` of the catalog's operators, sorted."""
    return sorted({(op["tool"], op["rule_id"]) for op in CATALOG})


def producible(tool: str, rule_id: str) -> bool:
    """Whether the catalog holds an operator of this tool and rule (tohum/29za, the ``census`` vectors' question)."""
    return (tool, rule_id) in rules()


def _sha(*parts: str) -> str:
    return hashlib.sha256("\x00".join(parts).encode("utf-8")).hexdigest()


def run_path(mid: str) -> str:
    """Where ``runner.kos`` writes mutation ``mid``'s run file in ``results``, and a case's evidence ``ref``."""
    return "m/%s/mut.jsonl" % mid


# ---------------------------------------------------------------- the proposal

def _diff(path: str, line: int, old: str, new: str) -> str:
    """The diff that replaces line ``line`` of ``path``, ``old``, by the line or lines of ``new``."""
    lines = new.split("\n")
    return "diff --git a/{p} b/{p}\n--- a/{p}\n+++ b/{p}\n@@ -{n} +{n}{count} @@\n-{old}\n{new}".format(
        p=path, n=line, count="" if len(lines) == 1 else ",%d" % len(lines), old=old,
        new="".join("+%s\n" % one for one in lines))


def _of(rules: frozenset[tuple[str, str]]) -> tuple[dict, ...]:
    """The catalog's operators whose ``(tool, rule_id)`` is one of ``rules``, in the catalog's order."""
    return tuple(op for op in CATALOG if (op["tool"], op["rule_id"]) in rules)


def _places(files: dict[str, bytes], inputs: list[str], catalog: tuple[dict, ...]) -> dict[str, list[tuple[str, int]]]:
    """Every place ``(path, line)`` of every operator of ``catalog`` (see the module docstring), by operator id.
    One scan of each file per distinct pattern (the planted operators share theirs), and nothing is kept of a
    place but its path and line."""
    out: dict[str, list[tuple[str, int]]] = {op["id"]: [] for op in catalog}
    sharing: dict[str, list[str]] = {}
    for op in catalog:
        sharing.setdefault(op["match"], []).append(op["id"])
    for path in sorted(files):
        if not (path.endswith(SUFFIXES) and PLAIN_PATH.match(path)
                and any(i == "." or path == i or path.startswith(i + "/") for i in inputs)):
            continue
        try:
            text = files[path].decode("utf-8")
        except UnicodeDecodeError:
            continue
        for ids in sharing.values():
            line, at, last = 1, 0, 0
            for found in _MATCH[ids[0]].finditer(text):
                line += text.count("\n", at, found.start())
                at = found.start()
                if line == last:
                    continue        # the line's first match decided it
                last = line
                end = text.find("\n", at)
                if end >= 0 and "\r" not in text[text.rfind("\n", 0, at) + 1:end]:
                    for op_id in ids:       # not a last line without its newline, no carriage return
                        out[op_id].append((path, line))
    return out


def _mutation(op: dict, path: str, line: int, data: bytes) -> tuple[str, dict]:
    """``(mutation id, mutation)`` of operator ``op`` at the place ``(path, line)`` of the file ``data``."""
    old = data.decode("utf-8").split("\n")[line - 1]
    new = _MATCH[op["id"]].sub(op["replace"], old)     # every pattern starts at the line's start: one match a line
    mid = "%s-%s" % (op["id"], _sha(op["id"], path, str(line), hashlib.sha256(data).hexdigest())[:16])
    return mid, {"operator": op["id"], "tool": op["tool"], "rule_id": op["rule_id"], "path": path, "line": line,
                 "diff": _diff(path, line, old, new)}


def case_id(mid: str) -> str:
    """The id of the case mutation ``mid`` makes."""
    return "k0-%s" % mid


def propose(files: dict[str, bytes], inputs: list[str], seed: str, limit: int = LIMIT,
            held: Iterable[dict] = (), *, rules: Iterable[tuple[str, str]]) -> dict[str, dict]:
    """``{mutation id: mutation}``, at most ``limit``; see the module docstring, "The proposal"."""
    catalog = _of(frozenset(rules))
    places = _places(files, inputs, catalog)
    for op_id, found in places.items():
        found.sort(key=lambda p: _sha(seed, op_id, p[0], str(p[1])))
    held = list(held)
    cased = {pair for pair in ((row.get("tool"), row.get("rule_id")) for row in held)
             if all(isinstance(part, str) for part in pair)}
    ids = {cid for cid in (row.get("case_id") for row in held) if isinstance(cid, str)}

    def fresh(op: dict) -> Iterator[tuple[str, dict]]:
        for path, line in places[op["id"]]:
            mid, mutation = _mutation(op, path, line, files[path])
            if case_id(mid) not in ids:
                yield mid, mutation

    out: dict[str, dict] = {}
    turns = [fresh(op) for op in sorted(catalog, key=lambda op: ((op["tool"], op["rule_id"]) in cased,
                                                                 _sha(seed, "operator", op["id"])))]
    while turns and len(out) < limit:
        turn = turns.pop(0)
        found = next(turn, None)
        if found is not None:
            out[found[0]] = found[1]
            turns.append(turn)
    return out


# ---------------------------------------------------------------- the judgement

def _block(mutation: Any) -> dict | None:
    """The one block of a usable mutation's diff, else ``None``."""
    if not (isinstance(mutation, dict) and set(mutation) == set(MUTATION_KEYS)
            and all(isinstance(mutation[k], str) and mutation[k] for k in MUTATION_KEYS if k != "line")
            and type(mutation["line"]) is int):
        return None
    try:
        blocks = diffguard.parse(mutation["diff"])
    except diffguard.DiffError:
        return None
    if len(blocks) != 1:
        return None
    block = blocks[0]
    if block["kind"] != "modify" or block["old"] != block["new"] or block["old"] != mutation["path"] \
            or block["binary"] or not block["hunks"] or not all(h["new_count"] for h in block["hunks"]):
        return None
    return block


def _region(block: dict) -> list[dict]:
    return [{"start": h["new_start"], "end": h["new_start"] + h["new_count"] - 1} for h in block["hunks"]]


def _new(block: dict, base: dict, mutated: dict) -> list[tuple[str, str, int]]:
    """The mutated run's new violations, distinct ``(rule_id, path, line)``, sorted."""
    carried: dict[tuple[str, str], list[list[int]]] = {}
    for v in base["violations"]:
        mapped = GC.map_line([block], v["path"], v["line"])
        if mapped:
            carried.setdefault((v["rule_id"], v["path"]), []).append(mapped)
    return sorted({(v["rule_id"], v["path"], v["line"]) for v in mutated["violations"]
                   if not any(first <= v["line"] <= last for first, last in carried.get((v["rule_id"], v["path"]), []))})


def judge(mutation: Any, base_run: bytes, mut_run: bytes) -> tuple[list[str], dict | None]:
    """``(reasons, None)``, or ``([], {line, hunk: {start, end}})`` for a valid mutation; see the module
    docstring, "The judgement"."""
    block = _block(mutation)
    if block is None:
        return ["mutation_unusable"], None
    try:
        base, base_same = GC.run_file(base_run, "base.jsonl")
        mutated, mut_same = GC.run_file(mut_run, "mut.jsonl")
    except GC.Unusable:
        return ["run_unusable"], None
    if not (base_same and mut_same):
        return ["tool_nondeterministic"], None
    if base["tool"] != mutation["tool"] or mutated["tool"] != mutation["tool"]:
        return ["tool_unexpected"], None
    region = _region(block)
    new = _new(block, base, mutated)
    inside = [(rule, line) for rule, path, line in new
              if path == mutation["path"] and any(h["start"] <= line <= h["end"] for h in region)]
    reasons = []
    if not inside:
        reasons.append("violation_none")
    elif len(inside) > 1:
        reasons.append("violations_many:%d" % len(inside))
    if len(new) > len(inside):
        reasons.append("violation_outside_region:%d" % (len(new) - len(inside)))
    if len(inside) == 1 and inside[0][0] != mutation["rule_id"]:
        reasons.append("rule_unexpected")
    if reasons:
        return reasons, None
    line = inside[0][1]
    return [], {"line": line, "hunk": next(h for h in region if h["start"] <= line <= h["end"])}


# ---------------------------------------------------------------- the hit

def _refs(finding: dict) -> list[dict | None]:
    """The finding's ``evidence_refs`` in their order, ``None`` in the place of an entry that is no reference."""
    refs = finding.get("evidence_refs")
    if not isinstance(refs, list):
        return []
    return [r if isinstance(r, dict) and isinstance(r.get("path"), str)
            and type(r.get("line_start")) is int and type(r.get("line_end")) is int
            and r["line_start"] <= r["line_end"] else None for r in refs]


def _touched(case: dict) -> list[dict]:
    touched = case.get("touched_paths")
    if not isinstance(touched, list):
        return []
    return [t for t in touched if isinstance(t, dict) and isinstance(t.get("path"), str)
            and isinstance(t.get("hunks"), list)
            and all(isinstance(h, dict) and type(h.get("start")) is int and type(h.get("end")) is int
                    for h in t["hunks"])]


def _inside(ref: dict, touched: dict, widen: int) -> bool:
    return any(h["start"] - widen <= ref["line_start"] and ref["line_end"] <= h["end"] + widen
               for h in touched["hunks"])


def primary(finding: dict) -> dict | None:
    """The ref a finding's line is read from (tohum/26q (3)): ``evidence_refs[0]`` when its ``path`` is a string
    and the finding's ``file``, else None. The fingerprint's content (``findings.write``), the gate's line
    (``loop.candidates.found``) and the K0-K2 hit read this one. ``finding`` is an object, of any keys and
    values: one without such a ref has none."""
    refs = finding.get("evidence_refs")
    ref = refs[0] if isinstance(refs, list) and refs else None
    path = ref.get("path") if isinstance(ref, dict) else None
    return ref if isinstance(path, str) and path == finding.get("file") else None


def hit(finding: Any, case: Any, window: int | None = None) -> bool:
    """Whether ``finding`` hits ``case`` by match-rule v2; see the module docstring, "The hit"."""
    if not (isinstance(finding, dict) and isinstance(case, dict) and isinstance(case.get("class_level"), str)):
        return False
    refs = _refs(finding)
    if case["class_level"] in DETERMINISTIC:
        first = refs[0] if refs and primary(finding) is not None else None
        return all(isinstance(case.get(k), str) and finding.get(k) == case[k] for k in ("tool", "rule_id")) \
            and first is not None \
            and any(_inside(first, t, 0) for t in _touched(case) if t["path"] == first["path"])
    pairs = [(r, t) for r in refs if r is not None for t in _touched(case) if r["path"] == t["path"]]
    change = finding.get("required_change")
    if not (isinstance(case.get("property"), str) and finding.get("property") == case["property"]
            and isinstance(change, list) and change):
        return False
    symbol = finding.get("symbol")
    return any((isinstance(symbol, str) and t.get("symbol") == symbol)
               or (type(window) is int and window >= 0 and _inside(r, t, window)) for r, t in pairs)


# ---------------------------------------------------------------- the case

def _under_hash(read: Callable[[str], "bytes | None"], path: str, want: Any) -> bytes | None:
    data = read(path)
    if data is None or not isinstance(want, str) or hashlib.sha256(data).hexdigest() != want:
        return None
    return data


def _shared(block: dict, oracle: dict, mut_run: bytes, source: Callable[[str], "bytes | None"],
            fingerprint: Callable[[dict, Callable[[str], "bytes | None"]], "str | None"]) -> list[str]:
    """Why the planted violation of a valid mutation cannot be told from another (``fingerprint_unmade``,
    ``fingerprint_shared``), or ``[]``; see the module docstring, "The case"."""
    path, line = oracle["file"], oracle["evidence_refs"][0]["line_start"]
    old = source(path)
    try:
        mutated = None if old is None else diffguard.apply(block, old)
    except diffguard.DiffError:
        mutated = None
    planted = None if mutated is None else fingerprint(oracle, lambda asked: mutated if asked == path else None)
    if planted is None:
        return ["fingerprint_unmade"]
    run, _ = GC.run_file(mut_run, "mut.jsonl")
    for v in run["violations"]:
        if v["path"] == path and v["line"] != line:
            other = {"file": path, "rule_id": v["rule_id"],
                     "evidence_refs": [{"path": path, "line_start": v["line"], "line_end": v["line"]}]}
            if fingerprint(other, lambda asked: mutated if asked == path else None) == planted:
                return ["fingerprint_shared"]
    return []


def group(path: str, source: Callable[[str], "bytes | None"], unit_root: str | None) -> str | None:
    """The module group of a case that mutates ``path`` in the unit at ``unit_root``; see the module docstring,
    "The group"."""
    if unit_root is None:
        return None
    below = "" if unit_root == "." else unit_root + "/"     # what the path of every directory under the root starts with
    at = posixpath.dirname(path)
    while at and at.startswith(below):
        if any(source(posixpath.join(at, name)) is not None for name in diffguard.SEED_MANIFEST_NAMES):
            return at
        at = posixpath.dirname(at)
    return unit_root


def _one(base_sha: str, mid: str, mutation: Any, index: dict, read: Callable[[str], "bytes | None"],
         source: Callable[[str], "bytes | None"], fingerprint: Callable, unit_root: str | None) -> tuple:
    """``(reasons, case, oracle)`` of one mutation."""
    block = _block(mutation)
    if block is None:
        return ["mutation_unusable"], None, None
    entries = index.get("mutations")
    entry = entries.get(mid) if isinstance(entries, dict) else None
    reasons = CR.kos_reasons(entry)
    if reasons:
        return reasons, None, None
    base_run = _under_hash(read, GC.RUN_FILES[0], index.get("base_run_sha256"))
    mut_run = _under_hash(read, run_path(mid), entry.get("run_sha256"))
    if base_run is None or mut_run is None:
        return ["artefact_hash_mismatch"], None, None
    reasons, found = judge(mutation, base_run, mut_run)
    if reasons:
        return reasons, None, None
    path = mutation["path"]
    module = group(path, source, unit_root)
    if module is None:
        return ["group_unmade"], None, None
    case = {"case_id": case_id(mid), "class_level": "K0", "property": "lint", "provenance": "mutation",
            "base_sha": base_sha, "mutation_id": mid,
            "touched_paths": [{"path": path, "hunks": [found["hunk"]]}],
            "tool": mutation["tool"], "rule_id": mutation["rule_id"],
            "validity_evidence": {"kind": EVIDENCE_KIND, "ref": run_path(mid),
                                  "output_sha256": hashlib.sha256(mut_run).hexdigest()},
            "split": "dev", "group": module}
    oracle = {"class_level": "K0", "property": "lint", "file": path, "tool": mutation["tool"],
              "rule_id": mutation["rule_id"],
              "evidence_refs": [{"path": path, "line_start": found["line"], "line_end": found["line"]}]}
    reasons = _shared(block, oracle, mut_run, source, fingerprint)
    if reasons:
        return reasons, None, None
    return [], case, oracle


def build(base_sha: str, mutations: Any, index: Any, read: Callable[[str], "bytes | None"],
          source: Callable[[str], "bytes | None"], fingerprint: Callable, unit_root: str | None) -> dict[str, Any]:
    """``{cases, oracle, refused}`` of the proposed ``mutations`` (``{mid: mutation}``; any other value is no
    mutation) from ``koş``'s results; see the module docstring, "The case"."""
    out: dict[str, Any] = {"cases": [], "oracle": {}, "refused": {}}
    index = index if isinstance(index, dict) else {}
    for mid in sorted(mutations if isinstance(mutations, dict) else {}):
        reasons, case, oracle = _one(base_sha, mid, mutations[mid], index, read, source, fingerprint, unit_root)
        if reasons:
            out["refused"][mid] = reasons
        else:
            out["cases"].append(case)
            out["oracle"][case["case_id"]] = oracle
    return out


# ---------------------------------------------------------------- the command

FAULT_LINE = {"ok": False, "error": "internal error"}
USAGE = "usage: cases.build produce TOOL RULE"


def main(argv: list[str]) -> int:
    if len(argv) != 3 or argv[0] != "produce":
        sys.stdout.write(json.dumps({"ok": False, "error": USAGE}) + "\n")
        return 2
    sys.stdout.write(json.dumps({"producible": producible(argv[1], argv[2])}) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(cli.run(main, sys.argv[1:], FAULT_LINE))
