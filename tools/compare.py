#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Reproduce the 03 differential test with three cold builds at the same path."""
import argparse
import filecmp
import json
from pathlib import Path
import tempfile

from kit import ROOT, require
from qualify import qualify, TARGETS


def compare(os_root, parent):
    dest = Path(tempfile.mkdtemp(prefix="sdk03-", dir=parent))
    print("Working directory", dest, flush=True)
    current = dest / "pair"
    reference = qualify(os_root, current)
    current.rename(dest / "baseline")
    for label in ("extracted", "repeat"):
        result = qualify(ROOT, current)
        for key in ("kit_sha256", "targets", "calling", "layout", "statuses", "rust", "cargo", "clang"):
            require(result[key] == reference[key], key)
        for arch, target in TARGETS.items():
            items = result["targets"][target]
            require(len(items) == 32, target)
            for path in items:
                require(filecmp.cmp(dest / "baseline" / arch / path, current / arch / path,
                                    shallow=False), path)
        current.rename(dest / label)
    print("Two sets of 64 products identical to the baseline")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("os_snapshot", type=Path)
    cli.add_argument("build_parent", type=Path)
    args = cli.parse_args()
    compare(args.os_snapshot.resolve(), args.build_parent.resolve())
