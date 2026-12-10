#!/usr/bin/env python3
"""Check that the version in every manifest matches.

Manifests:
  .claude-plugin/marketplace.json  (top-level "version")
  .claude-plugin/plugin.json       ("version")
  plugin.json                      ("version", Agent Plugins)

With --tag vX.Y.Z (or X.Y.Z), also check that the tag matches that version.
"""
import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MANIFESTS = [
    ".claude-plugin/marketplace.json",
    ".claude-plugin/plugin.json",
    "plugin.json",
]
SEMVER = re.compile(r"^\d+\.\d+\.\d+(?:-[0-9A-Za-z.-]+)?(?:\+[0-9A-Za-z.-]+)?$")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--tag", help="release tag, e.g. v0.1.0")
    args = ap.parse_args()

    versions: dict[str, object] = {}
    ok = True
    for m in MANIFESTS:
        p = ROOT / m
        if not p.is_file():
            print(f"::error file={m}::{m} is missing")
            ok = False
            continue
        try:
            data = json.loads(p.read_text(encoding="utf-8"))
        except json.JSONDecodeError as e:
            print(f"::error file={m}::{m} is not valid JSON: {e}")
            ok = False
            continue
        v = data.get("version") if isinstance(data, dict) else None
        versions[m] = v
        print(f"{m}: {v}")
        if not isinstance(v, str) or not SEMVER.match(v):
            print(f"::error file={m}::{m} has no valid semver 'version' (got {v!r})")
            ok = False

    distinct = set(versions.values())
    if len(distinct) > 1:
        print("::error::Manifest versions are out of sync: " + ", ".join(f"{m}={v}" for m, v in versions.items()))
        ok = False

    if args.tag:
        tag = args.tag[1:] if args.tag.startswith("v") else args.tag
        if tag not in distinct or len(distinct) != 1:
            print(f"::error::Tag {args.tag} does not match manifest version {', '.join(sorted(str(v) for v in distinct))}")
            ok = False
        elif ok:
            print(f"Tag {args.tag} matches manifest version {tag}.")

    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
