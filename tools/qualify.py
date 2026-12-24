#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Compile the public surface in a fresh external directory. No guest or network."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess as sp
import sys
import time
import tomllib

from kit import ROOT, kit, require, digest

TARGETS = {"x86_64": "x86_64-unknown-none", "aarch64": "aarch64-unknown-none-softfloat"}


def qualify(source, work):
    require(not work.exists() and not work.is_relative_to(source) and not work.is_relative_to(ROOT),
            "fresh external directory required")
    require(shutil.disk_usage(work.parent).free > 34 * 2**30, "disk reserve")
    work.mkdir(mode=0o700)
    root = work / "kit"
    receipt = kit(source, root)
    env = dict(os.environ, TMPDIR=str(work), CARGO_NET_OFFLINE="true", CARGO_INCREMENTAL="0",
               PYTHONDONTWRITEBYTECODE="1", NOVA_RUST_TOOLCHAIN="stable", RUSTUP_TOOLCHAIN="stable")
    for k in ("CARGO_TARGET_DIR", "RUSTFLAGS", "CARGO_ENCODED_RUSTFLAGS", "RUSTC_WRAPPER",
              "RUSTC_WORKSPACE_WRAPPER", "RUSTC", "CC", "CXX"):
        env.pop(k, None)
    compiler = Path(sp.check_output(["rustup", "which", "--toolchain", "stable", "rustc"], text=True).strip())
    if sys.platform == "darwin":
        # The host Homebrew libc++ availability headers require Apple target macros.
        env["PATH"] = "/usr/bin" + os.pathsep + env["PATH"]
    env["PATH"] = str(compiler.parent) + os.pathsep + env["PATH"]
    env["RUSTC"] = str(compiler)
    require(not any(k.startswith("CARGO_FEATURE_") for k in env), "unexpected test profile")

    def run(*cmd, data=None):
        require(shutil.disk_usage(work).free > 30 * 2**30, "disk reserve")
        return sp.check_output(list(map(str, cmd)), input=data, cwd=root, env=env)

    py = [sys.executable, "-B"]
    start = time.monotonic()
    report = dict(kit_sha256=digest((root / "kit.json").read_bytes()),
                  rust=run("rustc", "-Vv").decode().strip(), clang=run("clang", "--version").decode().splitlines()[0],
                  cargo=run("cargo", "-V").decode().strip(), targets={})
    registry = tomllib.loads((root / "abi/syscalls.toml").read_text())
    calls = registry["call"]
    require(len(calls) == len({v["number"] for v in calls.values()}) == 50, "selector count")
    report.update(calling=registry["calling"], layout=registry["layout"], statuses=registry["statuses"])
    host = run("rustc", "-vV").decode().split("host: ")[1].splitlines()[0]
    unit = run("cargo", "test", "--offline", "--locked", "--lib", "--target", host).decode()
    report["host_tests"] = [s for s in unit.splitlines() if s.startswith(("test ", "test result"))]
    for arch, target in TARGETS.items():
        out = work / arch
        out.mkdir()
        triple = arch + "-none-elf"
        rust = ["rustc", "--edition=2024", "--target", target, "-Cpanic=abort", "-Cno-redzone=yes",
                "-Crelocation-model=static", "-Copt-level=s"]
        for cc, lang, standard, assertion in (("clang", "c", "c11", "_Static_assert"),
                                              ("clang++", "c++", "c++11", "static_assert")):
            code = '#include "nova_abi.h"\n' + ''.join(
                f'{assertion}(NOVA_SYS_{k} == {v["number"]}, "{k}");\n' for k, v in calls.items())
            run(cc, "--target=" + triple, "-ffreestanding", "-pedantic-errors", "-Wall", "-Werror",
                "-std=" + standard, *(["-nostdinc++"] if lang == "c++" else []),
                "-Iinclude/nova", "-x", lang, "-fsyntax-only", "-", data=code.encode())
        code = '#![no_std]\n#![allow(dead_code)]\n#[path="abi/native.rs"] mod native;\n'
        for name, (size, align) in registry["layout"].items():
            code += (f"const _: () = assert!(core::mem::size_of::<native::{name}>() == {size} "
                     f"&& core::mem::align_of::<native::{name}>() == {align});\n")
        run(*rust, "--crate-name", "layout", "--crate-type=lib", "--emit=metadata", "-o",
            out / "layout.rmeta", "-", data=code.encode())
        run("cargo", "build", "--release", "--offline", "--locked", "--all-features", "--target", target)
        shutil.copyfile(root / "target" / target / "release/libnova_system.rlib", out / "all.rlib")
        for profile in ("default", "qualification"):
            run(*py, "build.py", arch, *(["--features", profile] if profile != "default" else []))
            shutil.copyfile(root / "examples/threads/target" / target / "release/temoin", out / (profile + ".elf"))
        lib = out / "libnova_system.rlib"
        run(*rust, "--crate-type=rlib", "--crate-name=nova_system", "libs/nova-system/src/lib.rs", "-o", lib)
        external = ["--extern", "nova_system=" + str(lib)]
        run(*rust, "--crate-type=rlib", "--crate-name=process_example", "docs/api-publiques/fiches/process/self/exemple.rs",
            *external, "-o", out / "libprocess_example.rlib")
        run(*rust, "tests/compat-rust-0200/client.rs", *external, "-Clink-arg=-Tlink/novaos.ld",
            "-Clink-arg=-zmax-page-size=4096", "-o", out / "compat.elf")
        (out / "t3").mkdir()
        run(*py, "tests/novafs_t3/build_peer.py", target, out / "t3")
        for protocol in ("udp", "tcp", "config", "auto"):
            run(*py, "sdk.py", "--protocol", protocol, "--arch", arch, "--out", out / protocol)
        products = {}
        for file in sorted(out.rglob("*")):
            if file.suffix not in (".rlib", ".elf", ".o", ".rmeta"):
                continue
            data = file.read_bytes()
            if file.suffix in (".elf", ".o"):
                require(data[:6] == b"\x7fELF\x02\x01" and
                        int.from_bytes(data[18:20], "little") == (183 if arch == "aarch64" else 62),
                        "wrong ELF machine or encoding")
                if file.suffix == ".elf":
                    require(int.from_bytes(data[16:18], "little") == 2, "expected executable")
            products[str(file.relative_to(out))] = digest(data)
        report["targets"][target] = products
    require(all(digest((root / n).read_bytes()) == h for n,h in receipt["files"].items()), "inputs changed")
    report["seconds"] = round(time.monotonic()-start, 3)
    with (work / "result.json").open("x") as f:
        json.dump(report, f, sort_keys=True, indent=2)
        f.write("\n")
    print({k:len(v) for k,v in report["targets"].items()}, report["seconds"])
    return report


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("work", type=Path)
    cli.add_argument("--source", type=Path, default=ROOT, help="projected repository or matching NovaOS snapshot")
    args = cli.parse_args()
    qualify(args.source.resolve(), args.work.resolve())
