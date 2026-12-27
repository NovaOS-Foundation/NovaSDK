# Rust SDK nova-system 0.2.3 for NovaOS

[Français](sdk-rust-v0.25.3.md)

This source archive builds native Rust applications for NovaOS v0.25.3 on the host. It holds the `no_std` crate, its ABI definitions, the linker script, the build launcher and a two-thread example. Licence: MIT.

## Changes since 0.2.2

`abi/files.rs` describes the `SELECT_REPLACE` scope, which `nsh` uses to save a `vi` file over the old one. The library does not expose it. No function changes: an application made with 0.2.2 needs no rebuild.

## Changes from 0.2.1 to 0.2.2

On an ARM processor with BTI, NovaOS stops any program whose indirect branch reaches an unmarked instruction. Applications built with 0.2.1 carry no marker: rebuild them with 0.2.2. For ARM the launcher uses the `nightly-2026-12-18` toolchain, because stable Rust does not emit these markers, and rebuilds `core`. The linker refuses any unmarked object. An application with assembly code must put `bti c` at the entry point and at the start of every function called by address. x86_64 applications are still built with stable Rust.

## Changes from 0.2.0 to 0.2.1

- `nova_system::random` returns random bytes from the kernel. `nova_system::filter` permanently reduces the calls a process may make. `random` needs a NovaOS v0.25.1 kernel, `filter` needs v0.25.2. To create keys, require v0.25.3: earlier kernels do not report a missing hardware generator.
- The linker script places the application at a fixed address and no longer emits a `DYNAMIC` segment, which the kernel refuses.
- The archive contains every source file the build needs.

Code written for 0.2.0 rebuilds unchanged. The 0.2.0, 0.2.1 and 0.2.2 archives are still distributed as historical references.

## Build

Python 3 and rustup are required. For x86_64: stable Rust with Cargo, rust-lld and the bare target. For ARM: the `nightly-2026-12-18` toolchain with the `rust-src` component.

Install what is missing once, before building offline. The last command downloads the dependencies of the Rust library, which the ARM build needs even for `core` alone.

```sh
rustup target add --toolchain stable x86_64-unknown-none
rustup toolchain install nightly-2026-12-18 --profile minimal --component rust-src
cargo +nightly-2026-12-18 fetch --locked --manifest-path \
  "$(rustc +nightly-2026-12-18 --print sysroot)/lib/rustlib/src/rust/library/Cargo.toml"
```

```sh
shasum -a 256 -c nova-system-0.2.3.tar.gz.sha256
tar -xzf nova-system-0.2.3.tar.gz
cd nova-system-0.2.3
python3 build.py aarch64
python3 build.py x86_64
```

To build another application, pass its manifest: `python3 build.py x86_64 /path/to/application/Cargo.toml`. The crate modules and the full contract are described in the [French guide](sdk-rust-v0.25.3.md).
