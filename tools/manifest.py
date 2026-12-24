#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Manifeste courant des sources livrées. Sans option : vérifier. --write : le refaire.

`migration/inventory.json` décrit l'extraction d'origine et ne change jamais.
`migration/current.json` décrit la révision présente : NovaOS et le kit le lisent.
"""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess as sp

ROOT = Path(__file__).resolve().parents[1]
CURRENT = ROOT / "migration/current.json"
# Entretien du dépôt : jamais importé par NovaOS ni placé dans le kit.
UPKEEP = ("AGENTS.md", "LICENSE", "README.md", "README.en.md")


def delivered(name):
    return name not in UPKEEP and not name.startswith(("migration/", "tools/"))


def canonical(files):
    return (json.dumps(files, indent=2, sort_keys=True) + "\n").encode()


def listing(root):
    """Sources suivies par Git, lues dans l'index : un fichier oublié se voit."""
    rows = {}
    for entry in sp.check_output(["git", "-C", root, "ls-files", "--stage", "-z"]).split(b"\0"):
        if not entry:
            continue
        spec, name = entry.decode().split("\t", 1)
        mode, blob, stage = spec.split()
        if stage != "0" or mode not in ("100644", "100755"):
            raise ValueError("unexpected entry " + name)
        if delivered(name):
            data = sp.check_output(["git", "-C", root, "cat-file", "blob", blob])
            rows[name] = dict(mode=mode, blob=blob, bytes=len(data), sha256=hashlib.sha256(data).hexdigest())
    return rows


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--write", action="store_true", help="après `git add` des sources")
    raw = canonical(listing(ROOT))
    if cli.parse_args().write:
        CURRENT.write_bytes(raw)
    elif CURRENT.read_bytes() != raw:
        raise SystemExit("current.json : à refaire avec tools/manifest.py --write")
    print(len(json.loads(raw)), "files", hashlib.sha256(raw).hexdigest())
