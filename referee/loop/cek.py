"""``çek``'s assembly (D1): from what the job has read to the ``pulled`` artifact, pure (stage 0).

Rules: asama-0/01 D1 (``çek`` reads, at the SHA the bootstrap referee last accepted, ``candidates/<target>/`` and
``targets/<target>/units.json``, and the target; it writes ``pulled``), asama-1/05 step 2 (the accepted organs), tohum/26c (``setup/summary.json``
``targets[]``; a ready candidate is ``candidates/<target>/<cid>/`` with ``finding.json``, ``diff.patch`` and
``expect.json``), ``loop.pulled`` (the layout, the one writer and the one reader).

**Inputs** (``assemble``): ``brain``, a ``loop.gitobj`` object source holding the brain repository's commit
``brain_commit`` (the accepted SHA); ``summary`` and ``policy``, the bytes of the referee repository's
``setup/summary.json`` and ``policy.json``; ``target_id``; ``objects``, a ``loop.gitobj`` object source holding the
target's commit; ``commit``, that commit's 40-hex id (``brain/integration``'s head); ``state_head``, the
``brain/state`` head D1 verified, and ``state``, its files of ``target.branches.STATE_CHAINS`` and those of ``STATE_CARRIED`` (the registers, the dev case set) it
has (path -> bytes) as verified; ``status``, that head's ``status.md`` (``None`` when it has none), carried as read. ``state/heads.json`` is ``{brain/state: state_head, brain/integration: commit}``, so the head recorded
for the tree is the commit the tree was read from. Nothing here reads the network or a clock.

**Rules**, every reason that holds is listed (``PulledError``; ``out`` is not created):

- ``target_id_unsafe``: the id is not one path component of ``[A-Za-z0-9][A-Za-z0-9._-]*`` (at most 128),
  since it names directories of the brain; checked first, nothing is read when it fails.
- ``summary_unreadable``: ``summary`` is not a JSON object whose ``targets`` is a list;
  ``target_unknown`` / ``target_ambiguous``: not exactly one ``targets[]`` object has ``id == target_id``. That
  entry is the artifact's ``target``, as read.
- The brain is read from its git objects with ``loop.gitobj`` like the target (one tree reader for both
  repositories): its files are the blobs as committed, so no checkout's ``.gitattributes`` (end of line,
  filters) can change a ``diff.patch``; a symbolic link is an entry of kind link, never followed.
- ``units_missing``: ``targets/<id>/units.json`` is not a file entry reached through trees only
  (``loop.gitobj.lookup``: absent, a link, a tree, a gitlink, or a link or file on the way).
- ``candidates_not_directory``: ``candidates`` or ``candidates/<id>`` is an entry that is not a tree (a link, a
  file, a gitlink, a malformed mode). When ``candidates`` or, under it, ``candidates/<id>`` is absent, the target
  has no ready candidates. A ``loop.gitobj`` reason
  of a brain read (the commit, the trees on the way, a candidate's walk) is listed as ``brain:<reason>``, e.g.
  ``brain:commit_unreadable``, ``brain:tree_submodule:<cid>/x``, so it is not taken for the target's.
  The entries of ``candidates/<id>`` are read from its one tree object (``loop.gitobj.children``), then:
  a directory whose name is a candidate id (``runner.candidate_rerun.ID``, without a dot) is walked whole and
  is a candidate when it holds exactly the three entries, each a file, else ``candidate_invalid:<name>``;
  a directory of any other name (``a.b``, ``.hidden``, ``-x``, a name of 129 characters, ``.git``, a name
  that is not UTF-8) is carried by its name alone, in ``pulled``'s ``refused.json``: nothing under it is read,
  so nothing under it can refuse the pull, and ``koş`` refuses that candidate alone with
  ``candidate_id_invalid`` while the candidates beside it run (tohum/29u:66-68). The name is carried as
  ``loop.gitobj.shown`` gives it: its text, and ``bytes/<hex>`` for a name with no UTF-8 reading (or empty, or
  holding a ``/``), so each name has its own. An entry that is no directory (a file, a link) is
  ``candidate_invalid:<name>`` whatever its name, and a gitlink ``brain:tree_submodule:<name>``: the page
  speaks of a candidate's directory, and a stray entry beside them still refuses the target's pull, which is
  this module's choice. Every entry is taken; none is skipped. What still refuses the whole pull for a
  directory's sake: a tree that lists a name twice (``brain:tree_duplicate:<name>``) and an entry whose mode is
  none (``brain:tree_mode:<name>:<mode>``: whether it is a directory is not known). A name's length has no
  bound here but git's and the artifact's.
- **Entry** (tohum/26j "İzin listesi, MF9": the entry trigger is data committed at the brain SHA the bootstrap
  referee accepted, the entry request ``{organ_ids}``). At ``brain_commit`` the request is the file
  ``accept.json`` of the brain's root, a JSON document ``gate.allowlist.request`` takes (exactly ``{organ_ids}``,
  distinct non-empty strings): no such entry is a request naming no organ; an entry that is no file or another
  document is ``accept_invalid``; an id that is no organ of that commit (below) is ``accept_unknown:<id>``. The
  artifact's ``accept.json`` is ``{brain_sha: brain_commit, run_id, organ_ids}`` (``loop.pulled``, "Entry"),
  from which ``yaz`` writes the ``accept`` rows (``gate.allowlist.rows``). The file's path is tohum/26j (i)'s
  (``accept.json`` at the brain's root; tohum/26r "Taşınma": ``çek`` reads it from the accepted SHA's git
  objects). Not judged here: ``brain_commit`` as a SHA and ``run_id`` (``loop.pulled`` refuses an artifact whose
  entry has another form; that a named organ needs a run id is ``gate.allowlist`` rule 12's, in ``yaz``).
- **Organs** (asama-1/05 step 1 and 2, asama-1/06 item 6: the organs ``koş`` may call are those of the brain SHA
  the bootstrap referee accepted). At ``brain_commit``, an organ is a file ``organs/<oid>.json``, ``<oid>``
  read by ``runner.kos.CANDIDATE_ID`` (a dot may stand), holding a JSON object of exactly ``entry`` and ``files``:
  ``files`` a list of distinct paths, each a file entry of that commit reached through trees only
  (``loop.gitobj.lookup``, as ``units.json``); the organ's definition is ``{entry, files: {path: the blob's
  bytes}}`` and must be a ``runner.organs`` definition (its docstring's shape: the entry a non-empty list of
  non-empty strings, every path relative and normal, none on the way of another). Every entry of ``organs/`` is
  taken, none is skipped: one that is not such a file is ``organ_invalid:<name>`` (a directory, a link, another
  name, a document of another shape, a path that is no file); ``organs_not_directory`` when ``organs`` is an
  entry that is not a tree; no ``organs`` entry is no organ. The artifact's ``organs.json`` maps each ``<oid>``
  to ``runner.organs.definition_sha256`` of its definition, and the definitions are carried
  (``loop.pulled``, "Organs"). This layout is tohum/26r's ("Organın dosyası" and "Taşınma", which adopt it as
  built): the organ is ``organs/<organ_id>.json`` at the brain's root, player code stays where tohum/24a puts it
  (``adapters/``, ``fixers/`` and the like), so a definition names its files by their brain paths and they
  reach the container under those paths. Every organ carried from here is a key of ``organs.json`` with its own hash, so ``runner.organs``'
  refusals are reached in ``koş`` only by an artifact not written by this module. Not checked: which directories the paths are in (a file under ``referee/`` can be named), and a
  file's executable bit (not part of a definition).
- The tree: ``loop.gitobj.tree_tar(objects, commit)``, the commit's tree read object by object with every id
  recomputed, so ``.gitattributes`` (``export-ignore``, ``export-subst``, filters) has no effect; its reasons
  (``object_missing:<sha>``, ``tree_submodule:<path>``, ...) are listed with the others. What the tree may hold
  (links leaving it, devices) is ``loop.pulled.extract_tree``'s rule in ``kos``, not repeated here.
- **The snapshot** (asama-1/13c, tohum/26a: ``snapshot.make``, job ``çek``): ``snapshot.make.make(objects,
  commit, [], "clean", target, max_cases)``, the clean snapshot of the same commit, with the ``targets[]`` entry's
  ``excluded_paths`` and ``max_cases`` ``harness.params.planted_max_cases`` of the policy (tohum/29v; a value that
  is there and is no positive integer refuses the pull, ``policy_invalid:<path>``; a clean snapshot has no case,
  so the number limits nothing here: it is the argument a planted snapshot is judged by, and ``çek`` makes none); its document is the artifact's ``snapshot.json`` (``loop.pulled``, "Snapshot"), which
  ``kos`` writes out from the tree and runs the organs on. ``snapshot:target_invalid``: the entry's lists are
  not ones ``profile.derive`` takes (``DeriveError``: e.g. ``excluded_paths`` that is no list of patterns); the
  tree reader's own reasons are the tree's above and are not listed twice. The commit is walked a second time for
  it (measured on the 15134-file target: 8.0 s for the walk and 0.7 s for the snapshot, whose document
  is 2.0 MB for 14911 files; 223 files are left out).
- **The mutations** (asama-1/13a, tohum/26a: ``cases.build``, job ``çek``): ``cases.build.propose`` over that
  snapshot's files (the clean files of the commit), the ``inputs`` of the units ``units.json`` names, each as
  ``profile.derive.norm_path`` writes it (a
  ``units.json`` of another shape names none, and ``loop.pulled.read`` or the jobs after refuse it) and the
  commit's id as the seed, and the rows of ``state``'s dev case set (``target.branches.STATE_CASES``,
  ``cases.store.held``; none when the head has no such file) as the cases held, so the proposal goes first to
  the rules the set has no case of and passes over the places it has (``cases.build``, "The proposal"), and
  the rules of the target's own census set (tohum/29zd: its ``targets[]`` entry's ``census``, read by
  ``cases.census.of``; the entry's ``kind`` selects nothing) as the rules proposed: an operator of a rule
  outside that set takes no turn, and for an entry without ``census`` nothing is proposed (the set is one of
  the target, not of a unit: a rule the entry enables in one unit is still proposed in the files of another);
  ``census_invalid``: the entry's ``census`` is not the page's form (``cases.census``);
  ``cases_invalid``: that file is no case set (D1's ``loop.state.verify`` refuses such a head before this is
  called; said again here for a caller that did not verify); the proposal is the artifact's ``mutations.json`` (``loop.pulled``, "Mutations"),
  which ``kos`` runs and ``yaz`` judges (``cases.build``).
- ``state_incomplete``: ``state`` does not map the paths of ``STATE_CHAINS``, and none besides those of
  ``STATE_CARRIED``, to bytes;
  ``heads_invalid``: ``state_head`` or ``commit`` is not 40 lowercase hex, ``state_head`` ``None`` (the genesis
  cycle) only with both chains empty and no ``status`` (``loop.pulled.write``'s rules).

Then ``loop.pulled.write`` writes the artifact and ``loop.pulled.read`` reads it back (its refusals, e.g.
``json_unreadable:units.json``, are this step's too, and the written directory is removed), so an artifact
left in ``out`` is one ``loop.pulled.read`` accepts.

Out of scope, stated: the reads themselves (the bootstrap result, the target's heads, the fetches: the ``cek`` job's,
``loop.job.cek_d1``, with ``loop.accepted`` and ``loop.fetch``), D1's other checks (``verify --previous`` of
``brain/state``: ``loop.state``; the root signature: ``ledger.anchor.judge`` with ``loop.rekor``), MF4's judgement
of the assembled artifact (``loop.job``'s, on the artifact read back) and its move to ``out/pulled``
(``loop.job``'s, once every check holds).
Which commit is read is the caller's choice; ``pulled`` does not record it. The tree is held in memory (on the
15134-file target: 175 MB of ``tree.tar``, 518 MB peak).
"""

from __future__ import annotations

import shutil
from typing import Any

import cli
from cases import build as CB
from cases import census as CC
from cases import store as CS
from gate import allowlist as AL
from harness import params as HP
from loop import gitobj as G
from loop import pulled as P
from runner import candidate_rerun as CR
from runner import kos as K
from profile import derive as D
from runner import organs as O
from snapshot import make as SM
from target import branches as B

KINDS = ("toy", "copy")  # 26c: targets[].kind


def _entries(summary: bytes) -> list | None:
    """``setup/summary.json``'s ``targets`` list, or ``None`` when ``summary`` is not a JSON object holding one."""
    try:
        doc = cli.loads(summary.decode("utf-8"))
    except (UnicodeDecodeError, ValueError, RecursionError):
        doc = None
    if not (isinstance(doc, dict) and isinstance(doc.get("targets"), list)):
        return None
    return doc["targets"]


def target_entry(summary: bytes, target_id: str) -> tuple[dict | None, list[str]]:
    entries = _entries(summary)
    if entries is None:
        return None, ["summary_unreadable"]
    found = [t for t in entries if isinstance(t, dict) and t.get("id") == target_id]
    if len(found) != 1:
        return None, ["target_unknown" if not found else "target_ambiguous"]
    return found[0], []


def targets(summary: bytes) -> tuple[list[dict], list[str]]:
    """The targets a run serves (tohum/29s "Hedefler"): every ``targets[]`` entry of ``summary``, in the array's
    order, as read; or ``([], reasons)``: ``summary_unreadable`` (``target_entry``'s), ``targets_empty``,
    ``target_id_unsafe`` (an entry that is not an object whose ``id`` is a target id, ``assemble``'s rule),
    ``target_ambiguous`` (an id twice), ``target_kind_invalid`` (``kind`` not ``toy`` or ``copy``, 26c). The one
    reader of the list: ``cek`` serves it, ``loop.job scope`` scopes the writer token to its repositories."""
    entries = _entries(summary)
    if entries is None:
        return [], ["summary_unreadable"]
    reasons = [] if entries else ["targets_empty"]
    ids = [t.get("id") if isinstance(t, dict) else None for t in entries]
    if not all(isinstance(i, str) and K.CANDIDATE_ID.fullmatch(i) for i in ids):
        reasons.append("target_id_unsafe")
    named = [i for i in ids if isinstance(i, str)]
    if len(set(named)) != len(named):
        reasons.append("target_ambiguous")
    if not all(isinstance(t, dict) and t.get("kind") in KINDS for t in entries):
        reasons.append("target_kind_invalid")
    return ([], reasons) if reasons else (entries, [])


def _census_rules(target: dict | None) -> frozenset[tuple[str, str]]:
    """The rules of this entry's census set (``cases.census.of``); none for no entry or an entry without one."""
    census = CC.of(target) if target else None
    return census.rules if census else frozenset()


def _candidates(brain: G.Source, commit: str,
                target_id: str) -> tuple[dict[str, dict[str, bytes]], list[str], list[str]]:
    """``(the candidates, the names carried alone, the reasons)`` of ``candidates/<target_id>`` (see the module)."""
    for path in ("candidates", "candidates/%s" % target_id):
        found = G.lookup(brain, commit, path)
        if found is None:
            return {}, [], []
        if found[0] != "dir":
            return {}, [], ["candidates_not_directory"]
    out: dict[str, dict[str, bytes]] = {}
    refused: list[str] = []
    reasons: list[str] = []
    broken: list[str] = []
    for name, kind, sha in sorted(G.children(brain, found[1])):
        if kind == "submodule":
            broken.append("tree_submodule:%s" % name)
        elif kind != "dir":
            reasons.append("candidate_invalid:%s" % name)
        elif not CR.ID.fullmatch(name):
            refused.append(name)
        else:
            try:
                under = G.walk(brain, sha, name + "/")
            except P.PulledError as exc:
                broken += exc.reasons
                continue
            if {e.path: e.kind for e in under} == {"%s/%s" % (name, f): "file" for f in P.CANDIDATE_FILES}:
                out[name] = {e.path.split("/", 1)[1]: e.data for e in under}
            else:
                reasons.append("candidate_invalid:%s" % name)
    if broken:
        raise P.PulledError(sorted(set(broken)))
    return out, refused, reasons


ORGANS = "organs"
ORGAN_SUFFIX = ".json"
ENTRY_REQUEST = "accept.json"


def _entry(brain: G.Source, commit: str, organs: dict[str, dict]) -> tuple[list[str], list[str]]:
    """``(organ ids, reasons)``: the entry request of ``commit`` (see the module docstring, "Entry")."""
    found = G.lookup(brain, commit, ENTRY_REQUEST)
    if found is None:
        return [], []
    try:
        if found[0] != "file":
            raise AL.Unusable("not a file")
        ids = AL.request(cli.loads(G.read(brain, found[1], "blob").decode("utf-8")))
    except (AL.Unusable, UnicodeDecodeError, ValueError, RecursionError):
        return [], ["accept_invalid"]
    return ids, ["accept_unknown:%s" % i for i in ids if i not in organs]


def _definition(brain: G.Source, commit: str, data: bytes) -> dict | None:
    """The ``runner.organs`` definition an ``organs/<oid>.json`` document ``data`` names at ``commit``, or ``None``
    (see the module docstring, "Organs")."""
    try:
        doc = cli.loads(data.decode("utf-8"))
    except (UnicodeDecodeError, ValueError, RecursionError):
        return None
    if not (isinstance(doc, dict) and set(doc) == {"entry", "files"} and isinstance(doc["files"], list)
            and all(isinstance(p, str) and p for p in doc["files"]) and len(set(doc["files"])) == len(doc["files"])):
        return None
    files = {}
    for path in doc["files"]:
        found = G.lookup(brain, commit, path)
        if found is None or found[0] != "file":
            return None
        files[path] = G.read(brain, found[1], "blob")
    definition = {"entry": doc["entry"], "files": files}
    try:
        O.definition_sha256(definition)
    except O.OrganError:
        return None
    return definition


def _organs(brain: G.Source, commit: str) -> tuple[dict[str, dict], list[str]]:
    """``({oid: definition}, reasons)``: the organs of ``commit`` (see the module docstring, "Organs")."""
    found = G.lookup(brain, commit, ORGANS)
    if found is None:
        return {}, []
    if found[0] != "dir":
        return {}, ["organs_not_directory"]
    entries = G.walk(brain, found[1])
    out: dict[str, dict] = {}
    reasons = []
    for name in sorted({e.path.split("/", 1)[0] for e in entries}):
        entry = next(e for e in entries if e.path == name)
        oid = name[:-len(ORGAN_SUFFIX)]
        definition = _definition(brain, commit, entry.data) \
            if entry.kind == "file" and name.endswith(ORGAN_SUFFIX) and K.CANDIDATE_ID.fullmatch(oid) else None
        if definition is None:
            reasons.append("organ_invalid:%s" % name)
        else:
            out[oid] = definition
    return out, reasons


def _units(brain: G.Source, commit: str, target_id: str) -> bytes | None:
    found = G.lookup(brain, commit, "targets/%s/units.json" % target_id)
    return G.read(brain, found[1], "blob") if found is not None and found[0] == "file" else None


def _inputs(units: bytes | None) -> list[str]:
    """The ``inputs`` paths of every unit ``units.json``'s bytes name; ``[]`` for a document of another shape."""
    try:
        doc = cli.loads(units.decode("utf-8")) if units is not None else None
    except (UnicodeDecodeError, ValueError, RecursionError):
        return []
    listed = doc.get("units") if isinstance(doc, dict) else None
    out: list[str] = []
    for unit in listed if isinstance(listed, list) else []:
        inputs = unit.get("inputs") if isinstance(unit, dict) else None
        out += [i for i in inputs if isinstance(i, str)] if isinstance(inputs, list) else []
    return [p for p in map(D.norm_path, out) if p is not None]


def _planted_max(policy: bytes) -> int | None:
    """``snapshot.make``'s ``max_cases``: ``harness.params.planted_max_cases`` of the policy, after
    ``harness.params.usable`` has judged the whole of it (tohum/29v "Döngüde eksik anahtar": ``Invalid`` naming
    every path of stage 1 that is absent though required, or off its form, so the cycle's first job refuses the
    pull and no later job runs). ``None`` for bytes that are no JSON: ``pulled.read`` refuses those below
    (``json_unreadable:policy.json``), so nothing is passed over here."""
    try:
        parsed = cli.loads(policy.decode("utf-8"))
    except (UnicodeDecodeError, ValueError, RecursionError):
        return None
    HP.usable(parsed)
    return HP.planted_max_cases(parsed)


def assemble(brain: G.Source, brain_commit: str, summary: bytes, policy: bytes, target_id: str,
             objects: G.Source, commit: str, state_head: str, state: dict[str, bytes], status: bytes | None,
             out: str, run_id: str | None = None) -> dict[str, Any]:
    """Write ``pulled`` into ``out`` (which must not exist) by the rules above; returns its manifest. ``run_id``
    is the run id of the signed result that named ``brain_commit`` (``loop.accepted``), ``None`` when it has none."""
    if not (isinstance(target_id, str) and K.CANDIDATE_ID.fullmatch(target_id)):
        raise P.PulledError(["target_id_unsafe"])
    target, reasons = target_entry(summary, target_id)
    units, candidates, organs, entering = None, {}, {}, []
    try:
        units = _units(brain, brain_commit, target_id)
        if units is None:
            reasons.append("units_missing")
    except P.PulledError as exc:
        reasons += ["brain:%s" % r for r in exc.reasons]
    try:
        candidates, named, bad = _candidates(brain, brain_commit, target_id)
        reasons += bad
    except P.PulledError as exc:
        reasons += ["brain:%s" % r for r in exc.reasons]
    try:
        organs, bad = _organs(brain, brain_commit)
        reasons += bad
        entering, bad = _entry(brain, brain_commit, organs)
        reasons += bad
    except P.PulledError as exc:
        reasons += ["brain:%s" % r for r in exc.reasons]
    snapshot, mutations = None, {}
    try:
        tree = G.tree_tar(objects, commit)
        made = SM.make(objects, commit, [], "clean", target, _planted_max(policy))
        snapshot = made.document
        cases = state.get(B.STATE_CASES, b"") if isinstance(state, dict) else b""
        mutations = CB.propose(made.files, _inputs(units), commit,
                               held=CS.held(cases if isinstance(cases, bytes) else b""),
                               rules=_census_rules(target))
    except CC.Invalid as exc:
        reasons += exc.reasons
    except CS.Broken:
        reasons.append("cases_invalid")
    except P.PulledError as exc:
        reasons += exc.reasons
    except D.DeriveError:
        reasons.append("snapshot:target_invalid")
    except HP.Invalid as exc:
        reasons += exc.reasons
    if reasons:
        raise P.PulledError(list(dict.fromkeys(reasons)))
    manifest = P.write(out, target, tree, units, policy, candidates, {B.STATE: state_head, B.INTEGRATION: commit},
                       state, status, {oid: O.definition_sha256(d) for oid, d in organs.items()}, organs, snapshot,
                       mutations, {"brain_sha": brain_commit, "run_id": run_id, "organ_ids": entering}, named)
    try:
        P.read(out)
    except P.PulledError:
        shutil.rmtree(out)
        raise
    return manifest
