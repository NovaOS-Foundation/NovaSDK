#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Build a fresh offline source kit from verified files. No compiler or network access."""
import argparse
import hashlib
import json
from pathlib import Path
import stat

ROOT = Path(__file__).resolve().parents[1]
META = ROOT / "migration"


def require(ok, message):
    if not ok:
        raise ValueError(message)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def read_source(root, name, spec):
    path = root / name
    require(path.is_relative_to(root) and path.resolve() == path and path.is_file(), name)
    require(stat.S_ISREG(path.stat().st_mode), name)
    mode = "100755" if path.stat().st_mode & 0o111 else "100644"
    data = path.read_bytes()
    require(mode == spec["mode"] and digest(data) == spec["sha256"], "modified input " + name)
    return data


def inventory():
    raw = (META / "inventory.json").read_bytes()
    lock = json.loads((META / "source.lock.json").read_text())
    require(digest(raw) == lock["inventory_sha256"], "inventory mismatch")
    return json.loads(raw), lock


def current():
    """Sources of this revision. The historical inventory only grows into it."""
    files = json.loads((META / "current.json").read_text())
    require(set(inventory()[0]) <= set(files), "historical input missing")
    return files


def kit(root, out):
    files, lock = current(), inventory()[1]
    require(not out.exists() and not out.is_symlink(), "destination occupied")
    require(not out.resolve().is_relative_to(root) and not out.resolve().is_relative_to(ROOT),
            "build outside source repositories")
    # Consume exactly the manifest. Additional local and kernel files never enter the kit.
    data = {n: read_source(root, n, spec) for n, spec in files.items()}
    content = {}
    for name, value in data.items():
        path = name.removeprefix("novaOS/")
        if path.startswith(("abi/", "user/", "libs/nova-system/", "tests/ethernet_v1/",
                            "tests/novafs_t3/", "tests/compat-rust-0200/", "docs/api-publiques/fiches/")):
            content[path] = value
        elif path.startswith("tests/external-threads/"):
            content["examples/threads/" + Path(path).name] = value
    content["LICENSE"] = data["novaOS/LICENSE"]
    content["build.py"] = content["libs/nova-system/build.py"]
    content["link/novaos.ld"] = content["user/novafs/service.ld"]
    content["include/nova/nova_abi.h"] = content["abi/generated/nova_abi.h"]
    for path, value in list(content.items()):
        if path.startswith("libs/nova-system/include/"):
            content["include/nova/" + Path(path).name] = value
    # The original network builder expects sdk.py at the root of its unpacked kit.
    content["sdk.py"] = content["tests/ethernet_v1/sdk_udp.py"]
    content["Cargo.toml"] = (b'[workspace]\nmembers = ["libs/nova-system"]\nresolver = "3"\n'
                             b'[profile.dev]\npanic = "abort"\n[profile.release]\npanic = "abort"\n')
    content["Cargo.lock"] = (b'version = 4\n\n[[package]]\nname = "nova-system"\nversion = "0.2.1"\n')
    out.mkdir(mode=0o700)
    for name, value in sorted(content.items()):
        path = out / name
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("xb") as stream:
            stream.write(value)
        require(path.read_bytes() == value, name)
    receipt = dict(source=lock, files={n: digest(v) for n, v in sorted(content.items())})
    with (out / "kit.json").open("x") as stream:
        json.dump(receipt, stream, indent=2, sort_keys=True)
        stream.write("\n")
    return receipt


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("destination", type=Path)
    args = cli.parse_args()
    print(len(kit(ROOT, args.destination)["files"]), "files")
