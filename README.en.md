# NovaSDK · Standalone extraction, lot 03

[Français](README.md) · [Review report](migration/README.en.md) · [Commands](migration/replay.md) · [Documents in context](migration/sources.md)

This MIT repository supplies the existing Rust `nova-system` 0.2.2 library, C and C++ interfaces and NovaOS v1 client contracts. Identify the extraction by its Git commit. Version 0.2.1 fixes the archive and adds the `random` and `filter` modules. Version 0.2.2 lets ARM applications run on a processor that checks indirect branches ([guide](novaOS/docs/sdk-rust-v0.25.3.en.md)). Monorepo integration awaits approval.

| Path | Contents |
|---|---|
| `novaOS/abi`, `novaOS/scripts` | Registries, wire definitions and Rust/C generation |
| `novaOS/libs/nova-system` | No-std crate, bindings and headers |
| `novaOS/user`, `components/libraries` | Call gate, required shared modules and client examples |
| `novaOS/tests`, `novaOS/docs` | Examples, contracts, checks and dated evidence |
| `distribution` | Historical Rust release, manifest and original recipe |
| `migration`, `tools` | Revision mapping, verification and isolated build |

Use the [current kit procedure](migration/replay.md). The historical 0.2.0 package matches an earlier revision. Imported instructions and links retain their original context. T3 experiments and network profiles retain their qualification limits.
