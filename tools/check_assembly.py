#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Check an already built lot 02C witness. Never change the assembly."""
import argparse
import json
from pathlib import Path

from kit import META, digest, inventory, read_source, require
from qualify import TARGETS


def check(root):
    files, _ = inventory()
    for name, spec in files.items():
        read_source(root, name, spec)
    evidence = json.loads((META / "qualification.json").read_text())
    old = json.loads((root / "components/raccordement/novafs/retrait/evidence.json").read_text())
    reference = evidence["integration"]["products"]
    require(set(reference) == set(TARGETS.values()), "targets")
    for target, products in reference.items():
        require(len(products) == 42 and products == old["comparison"]["targets"][target]["identical"],
                "02C reference mismatch")
        release = root / "novaOS/target" / target / "release"
        matches = list((release / "build").glob("novaos-*/out/cli_catalog.rs"))
        require(len(matches) == 1, "need exactly one generated catalog per target")
        for name, expected in products.items():
            path = (release if name == "novaos" else matches[0].parent) / name
            require(path.resolve() == path and digest(path.read_bytes()) == expected, str(path))
        print(target, len(products), "identical to 02C")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("assembly", type=Path)
    check(cli.parse_args().assembly.resolve(strict=True))
