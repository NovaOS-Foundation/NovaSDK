# Rust SDK nova-system 0.2.1 for NovaOS

[Français](sdk-rust-v0.25.3.md)

This source archive builds native Rust applications for NovaOS v0.25.3 on the host. It holds the `no_std` crate, its ABI definitions, the linker script, the build launcher and a two-thread example. Licence: MIT.

## Changes since 0.2.0

- `nova_system::random` returns random bytes from the kernel. `nova_system::filter` permanently reduces the calls a process may make. `random` needs a NovaOS v0.25.1 kernel, `filter` needs v0.25.2. To create keys, require v0.25.3: earlier kernels do not report a missing hardware generator.
- The linker script places the application at a fixed address and no longer emits a `DYNAMIC` segment, which the kernel refuses.
- The archive contains every source file the build needs.

Code written for 0.2.0 rebuilds unchanged. The 0.2.0 archive is still distributed as a historical reference.

## Build

Python 3, stable Rust with Cargo, rust-lld and both bare targets are required.

```sh
shasum -a 256 -c nova-system-0.2.1.tar.gz.sha256
tar -xzf nova-system-0.2.1.tar.gz
cd nova-system-0.2.1
python3 build.py aarch64
python3 build.py x86_64
```

To build another application, pass its manifest: `python3 build.py x86_64 /path/to/application/Cargo.toml`. The crate modules and the full contract are described in the [French guide](sdk-rust-v0.25.3.md).
