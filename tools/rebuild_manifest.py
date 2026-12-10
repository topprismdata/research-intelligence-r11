#!/usr/bin/env python3
"""Rebuild and self-verify a package MANIFEST.sha256.

WHY THIS FILE EXISTS (see design_a17_review/REJECTED_A17.md §4, 更正第八次)
--------------------------------------------------------------------------
Package manifests in this repo drifted silently, in three separate ways, and
nothing caught any of them:

  1. **Registered digests stopped matching the files.** A probe was edited
     after the manifest was generated, so the manifest described files that no
     longer existed on disk while the on-disk version was never registered.
  2. **Files appeared on disk unregistered.** Every artifact added by a later
     correction round was outside the manifest.
  3. **Nothing enforced the manifest's own invariants.** A manifest that lists
     its own hash can never be verified; a manifest that omits on-disk files
     still "verifies" cleanly.

This script rebuilds a manifest the same way the frozen A15 builder does
(`tools/rebuild_freeze.py`): every file under the package directory except the
manifest itself, sorted by path, `sha256  relative/path` (two spaces).

It also VERIFIES the invariants, in both directions:
  * every registered path exists and its digest matches the bytes on disk;
  * every file on disk (except the manifest) is registered;
  * the manifest does not list itself.

Usage
-----
    python3 tools/rebuild_manifest.py <package-dir>            # rebuild + verify
    python3 tools/rebuild_manifest.py <package-dir> --check    # verify only
    python3 tools/rebuild_manifest.py <package-dir> --diff     # rebuild, show what changed

Exit code: 0 all invariants hold / 1 any violation
"""

import hashlib
import pathlib
import sys


def sha256(path: pathlib.Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def manifest_entries(root: pathlib.Path) -> list[pathlib.Path]:
    """Every file under the package except the manifest itself."""
    return sorted(
        p for p in root.rglob("*")
        if p.is_file() and p.name != "MANIFEST.sha256"
    )


def read_manifest(manifest: pathlib.Path) -> dict[str, str]:
    out = {}
    if manifest.exists():
        for line in manifest.read_text(encoding="utf-8").splitlines():
            digest, _, name = line.partition("  ")
            if name:
                out[name] = digest
    return out


def build(root: pathlib.Path) -> dict[str, str]:
    manifest = root / "MANIFEST.sha256"
    entries = {
        p.relative_to(root).as_posix(): sha256(p)
        for p in manifest_entries(root)
    }
    manifest.write_text(
        "".join(f"{d}  {n}\n" for n, d in sorted(entries.items())),
        encoding="utf-8",
    )
    return entries


def verify(root: pathlib.Path) -> tuple[int, list[str]]:
    manifest = root / "MANIFEST.sha256"
    listed = read_manifest(manifest)
    on_disk = {p.relative_to(root).as_posix() for p in manifest_entries(root)}
    bad = []
    ok = 0
    for name, digest in sorted(listed.items()):
        p = root / name
        if not p.exists():
            bad.append(f"{name}: registered but MISSING on disk")
        elif sha256(p) != digest:
            bad.append(f"{name}: digest mismatch")
        else:
            ok += 1
    for name in sorted(on_disk - set(listed)):
        bad.append(f"{name}: on disk but UNREGISTERED")
    for name in sorted(set(listed) - on_disk):
        bad.append(f"{name}: registered but MISSING on disk")
    if "MANIFEST.sha256" in listed:
        bad.append("MANIFEST.sha256: manifest lists itself (unverifiable)")
    return len(listed), ok, bad


def main() -> int:
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if not args:
        print(__doc__)
        return 2
    root = pathlib.Path(args[0]).resolve()
    if not root.is_dir():
        print(f"FAIL: not a directory: {root}", file=sys.stderr)
        return 1
    flags = set(sys.argv[1:]) - set(args)
    manifest = root / "MANIFEST.sha256"
    before = read_manifest(manifest)

    if "--check" not in flags:
        after = build(root)
        if "--diff" in flags:
            for name in sorted(set(before) | set(after)):
                b, a = before.get(name), after.get(name)
                if b != a:
                    tag = "ADDED" if b is None else "REMOVED" if a is None else "CHANGED"
                    print(f"  {tag}: {name}")
        print(f"manifest rebuilt: {len(after)} entries")
    else:
        print(f"manifest: check-only")

    n, ok, bad = verify(root)
    print(f"manifest verify: {ok}/{n} entries OK")
    for b in bad:
        print(f"  FAILED: {b}")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
