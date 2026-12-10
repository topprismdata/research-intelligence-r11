"""One canonical form for a phase's per-record results, used by both the
runner and the record checker.

WHY THIS IS A SEPARATE MODULE
------------------------------
The runner writes a digest of each phase's per-record statuses into
`a18_check.json`; the checker recomputes the same digest from the ARCHIVED
`results.json` in the package and compares. If the two sides implemented the
canonicalisation separately they could drift (a different sort, a different
separator, a different field order) and the comparison would fail for a reason
that has nothing to do with the data — or, worse, pass for the wrong reason.
⇒ One implementation, imported by both.

WHAT IS HASHED
---------------
The list of `(test_id, viewport, status)` triples, sorted, serialised as
canonical JSON (sort_keys, no whitespace) and hashed with sha256.

The per-record `actual` payload is deliberately EXCLUDED: it contains measured
geometry with floating-point values, and it is not what the reconciliation is
about. The statuses are the claim ("this criterion passed at this viewport");
the `actual` is the evidence, which lives in the archived results.json itself
and is registered by the package manifest.

Including the statuses per record is what makes the reconciliation sensitive
to a status SWAP (one record flipped FAIL->PASS while another goes
PASS->FAIL): the pass COUNT stays the same, the failing SET may stay the same,
but the per-record status list changes and the digest changes.
"""
from __future__ import annotations

import hashlib
import json


def canonical_records(results) -> list:
    """The canonical (test_id, viewport, status) list for one phase."""
    out = []
    for rec in results:
        out.append([str(rec['test_id']),
                    list(rec['viewport']),
                    str(rec['status'])])
    out.sort()
    return out


def records_digest(results) -> str:
    """sha256 over the canonical per-record status list."""
    payload = json.dumps(canonical_records(results),
                         sort_keys=True, separators=(',', ':'),
                         ensure_ascii=False)
    return hashlib.sha256(payload.encode('utf-8')).hexdigest()
