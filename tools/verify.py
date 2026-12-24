#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Offline verification. Use --os for an independent comparison with the full Git graph."""
import argparse
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

from kit import ROOT, META, current, digest, inventory, kit, read_source, require
from manifest import listing as tracked
sys.path.insert(0, str(META))
sys.path.insert(0, str(ROOT / "novaOS/scripts"))
import project
import generate_abi as abi


def verify(scratch, source):
    history_files, lock = inventory()
    require(digest((META / "history.json").read_bytes()) == lock["mapping_sha256"], "history digest")
    history = json.loads((META / "history.json").read_text())
    rev = lock["projection"]
    require(history["source"] == lock["revision"] == project.BASE and history["tip"] == rev, "base")
    require(project.git(ROOT, "rev-parse", rev + "^{tree}").decode().strip() == lock["tree"], "tree")
    listing = project.git(ROOT, "ls-tree", "-rz", rev)
    seen = set()
    for entry in listing.split(b"\0"):
        if not entry:
            continue
        spec, name = entry.decode().split("\t", 1)
        row = history_files[name]
        data = project.git(ROOT, "cat-file", "blob", row["blob"])
        require(spec == row["mode"] + " blob " + row["blob"] and len(data) == row["bytes"]
                and digest(data) == row["sha256"], name)
        seen.add(name)
    require(seen == set(history_files), "projection manifest")
    # The present sources: working files, Git index and manifest must agree.
    files = current()
    require(files == tracked(ROOT), "stale current.json, see tools/manifest.py")
    for name, row in files.items():
        read_source(ROOT, name, row)
    projected = {h:r["target"] for h,r in history["revisions"].items() if r["action"] == "projected"}
    require(set(projected.values()) == set(project.git(ROOT, "rev-list", rev).decode().split()), "DAG")
    if source:
        require(project.git(source, "ls-tree", "-rz", project.BASE, "--", *project.SCOPE) == listing, "scope")
        require(set(project.git(source, "rev-list", project.BASE).decode().split()) ==
                set(history["revisions"]), "history coverage")
        for old, new in projected.items():
            original = project.metadata(project.git(source, "cat-file", "commit", old))
            require(original == project.metadata(project.git(ROOT, "cat-file", "commit", new)), old)
    reg = abi.read_toml(abi.ABI / "syscalls.toml")
    template = (abi.ROOT / reg["layout_source"]).read_text()
    calls = abi.validate(reg, template)
    require(len(calls) == 50, "selectors")
    require(abi.native_source(template, calls) == (abi.ABI / "native.rs").read_text(), "Rust gate")
    require(abi.header(calls, template, reg["layout"]) ==
            (abi.ABI / "generated/nova_abi.h").read_text(), "C gate")
    for module in abi.MODULES[1:]:
        lines = ["// " + abi.ORIGIN]
        for name, spec in calls.items():
            if spec["module"] == module:
                lines.append(f"pub const {spec.get('rust_name', name)}: u64 = {spec['number']:#x};")
        require((abi.ABI / "generated" / (module + ".rs")).read_text() == "\n".join(lines)+"\n", module)
    manifest = json.loads((ROOT / "distribution/manifests/novaos-0.20.0-sdk.json").read_text())["sdk"]
    require(digest((ROOT / manifest["archive"]).read_bytes()) == manifest["sha256"], "released kit")
    require(subprocess.run([sys.executable, "-B", ROOT / "distribution/scripts/sdk_rust.py", "--check"],
                           stdout=subprocess.DEVNULL).returncode == 0, "current archive")
    with tempfile.TemporaryDirectory(dir=scratch) as tmp:
        tmp = Path(tmp)
        stage = tmp / "input"
        for n in files:
            (stage / n).parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(ROOT / n, stage / n)
            (stage / n).chmod(int(files[n]["mode"], 8) & 0o777)
        p = stage / "novaOS/user/gate.rs"
        saved = p.read_bytes()
        def reject(label):
            out = tmp / label
            try:
                kit(stage, out)
            except ValueError:
                require(not (out / "kit.json").exists(), label)
                return
            raise ValueError("unexpected acceptance " + label)
        p.unlink()
        reject("missing")
        p.symlink_to(ROOT / "novaOS/user/gate.rs")
        reject("linked")
        p.unlink()
        p.write_bytes(saved+b"\n")
        reject("modified")
        p.write_bytes(saved)
        p.chmod(0o755)
        reject("mode")
        p.chmod(0o644)
        (tmp / "occupied").mkdir()
        marker = tmp / "occupied/keep"
        marker.write_text("unchanged")
        reject("occupied")
        require(marker.read_text() == "unchanged", "overwrite")
        (stage / "untracked").write_text("absent from kit")
        kit(stage, tmp / "valid")
        require(not (tmp / "valid/untracked").exists(), "unexpected export")
    print(len(files), "files,", len(projected), "projected commits, 50 selectors, release and guards OK")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("scratch", type=Path)
    cli.add_argument("--os", type=Path)
    args = cli.parse_args()
    require(sys.version_info >= (3, 12), "Python 3.12+")
    verify(args.scratch, args.os)
