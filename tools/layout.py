#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Read size and alignment constants from target LLVM IR, without executing guest code."""
import json
from pathlib import Path
import re
import subprocess as sp
import sys
import tomllib

from kit import ROOT, require


def measure(osdir):
    headers = [osdir / "abi/generated/nova_abi.h", *sorted((osdir / "libs/nova-system/include").glob("*.h"))]
    records = {}
    for header in headers:
        names = re.findall(r"typedef\s+struct(?:\s+\w+)?\s*\{[^{}]*\}\s*(\w+)\s*;", header.read_text(), re.S)
        require(len(names) == header.read_text().count("typedef struct"), header)
        for name in names:
            require(name not in records, name)
            records[name] = header
    require(len(records) == 16, "review the set of public records")
    results = {}
    for arch in ("x86_64", "aarch64"):
        for lang in ("c", "c++"):
            prefix = 'extern "C" ' if lang == "c++" else ""
            align = "alignof" if lang == "c++" else "_Alignof"
            flags = ["clang++", "-std=c++20", "-nostdinc++"] if lang == "c++" else ["clang", "-std=c11"]
            measured = {}
            for header in headers:
                source = f'#include "{header.name}"\n'
                for name, owner in records.items():
                    if owner == header:
                        source += f'{prefix}unsigned long long size_{name}() {{return sizeof({name});}}\n'
                        source += f'{prefix}unsigned long long align_{name}() {{return {align}({name});}}\n'
                cmd = flags + ["--target=" + arch + "-none-elf", "-ffreestanding", "-Wall", "-Wextra",
                               "-Werror", "-O2", "-S", "-emit-llvm", "-I", str(header.parent),
                               "-x", lang, "-", "-o", "-"]
                ir = sp.check_output(cmd, input=source, text=True)
                values = dict(re.findall(r"define [^\n]*@(size_\w+|align_\w+)\([^\n]*\n\s*ret i64 (\d+)", ir))
                for name, owner in records.items():
                    if owner == header:
                        measured[name] = [int(values[k + name]) for k in ("size_", "align_")]
            require(measured == results.setdefault(arch, measured), "C/C++ layout mismatch")
    require(results["x86_64"] == results["aarch64"], "ISA layout mismatch")
    reg = tomllib.loads((osdir / "abi/syscalls.toml").read_text())
    for name, expected in reg["layout"].items():
        require(results["x86_64"]["nova_" + name] == expected, name)
    return results


if __name__ == "__main__":
    print(json.dumps(measure(Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else ROOT / "novaOS"),
                     indent=2, sort_keys=True))
