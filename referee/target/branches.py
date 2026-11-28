"""The target branches the system keeps (tohum/01, asama-0/00 "Veri iki hedefin ``brain/state`` dalında, çalışma dalı
``brain/integration``"): the one place their names are written. Read by ``loop.job`` (D1's heads), ``ledger.append``
(the state writer), ``ledger.schema`` and ``activate``. Also the paths, in ``brain/state``'s commit, of its chained
files (tohum/01b: ``chain/*`` and ``ledger.jsonl`` are append only; tohum/26, tohum/27a), written by
``ledger.append`` and ``ledger.anchor`` and read by ``loop.state`` (D1's ``verify --previous`` and its root check),
of its ``status.md`` (asama-0/14 row 16), written by ``status.block`` and carried by D1 to D6 (``loop.pulled``), and
of the Sigstore bundle of a root (``state_bundle``; written by ``ledger.cycle``).

**The state directory** (``STATE_ROOT``; tohum/01a ``<state_root>``, tohum/26d "Yer"): every file of ``brain/state``
is under the one directory ``.brain/`` at the root of the commit, where the operator's ``stage-open`` reads
``.brain/ledger.jsonl``, ``.brain/chain/root.jsonl`` and the last root's bundle ``.brain/chain/<root>.sigstore.json``.
The directory is written here and nowhere else: a path of the commit is one of the constants below or
``state_bundle``'s; ``state_name`` is the file's name under the directory, for a place that carries a state file
outside a commit (``loop.pulled``'s artifact, whose ``state/`` holds no hidden directory).

``CHECK`` is the name of the check run the referee writes on a candidate's head before merging it into
``brain/integration`` (``target.land``, called by ``activate`` and D6 of ``yaz``): tohum/25a row 3's required
check of ``brain/integration``'s ruleset, "adı ``snowball-gate``".
"""

STATE = "brain/state"
INTEGRATION = "brain/integration"
CANDIDATE_PREFIX = "brain/c/"  # a candidate's branch is ``brain/c/<id>`` (asama-0/01 D6; ``target.land``, ``target.write``)

STATE_ROOT = ".brain"
STATE_LEDGER = STATE_ROOT + "/ledger.jsonl"
STATE_ROOTS = STATE_ROOT + "/chain/root.jsonl"
STATE_CHAINS = (STATE_LEDGER, STATE_ROOTS)
STATE_STATUS = STATE_ROOT + "/status.md"
# The chained state files beside the ledger (tohum/26, tohum/26j "Kök"): written by ``findings.write`` through D6,
# absent until their first row, and covered by the cycle's root under their names (``ledger.anchor.tips``).
STATE_FINDINGS = STATE_ROOT + "/findings.jsonl"
STATE_UNRESOLVED = STATE_ROOT + "/unresolved.jsonl"
STATE_REGISTERS = (STATE_FINDINGS, STATE_UNRESOLVED)
# The dev case set (tohum/26m "Dev vaka seti" (1), (2)): one JSON-lines file, a case a line, written by D6 from
# ``cases.build``'s judgement through ``cases.store`` and absent until its first case. It is no chain and no root
# covers it (tohum/26n defers its hash chain to the stage 1 exit party): only the prefix rule holds, judged by
# ``cases.store.check``.
STATE_CASES = STATE_ROOT + "/cases/dev.jsonl"
# The files a head has only once something was written to them: D1 carries the ones it finds (``loop.state``,
# ``loop.pulled``).
STATE_CARRIED = STATE_REGISTERS + (STATE_CASES,)


def state_bundle(root: str) -> str:
    """The path of the Sigstore bundle of the root ``root`` (64 hex): beside the root rows (tohum/26d "Yer")."""
    return "%s/chain/%s.sigstore.json" % (STATE_ROOT, root)


def state_name(path: str) -> str:
    """``path``'s name under the state directory; ``ValueError`` for a path that is not under it."""
    prefix = STATE_ROOT + "/"
    if not path.startswith(prefix) or len(path) == len(prefix):
        raise ValueError("%r is not under %s" % (path, prefix))
    return path[len(prefix):]

CHECK = "snowball-gate"
