# NovaSDK · Standalone extraction, lot 03

[Français](README.md) · [Review report](migration/README.en.md) · [Commands](migration/replay.md) · [Documents in context](migration/sources.md)

This MIT repository supplies the existing Rust `nova-system` 0.2.0 library, C and C++ interfaces and NovaOS v1 client contracts. Identify the extraction by its Git commit. There is no new functional release. Monorepo integration awaits approval.

| Path | Contents |
|---|---|
| `novaOS/abi`, `novaOS/scripts` | Registries, wire definitions and Rust/C generation |
| `novaOS/libs/nova-system` | No-std crate, bindings and headers |
| `novaOS/user`, `components/libraries` | Call gate, required shared modules and client examples |
| `novaOS/tests`, `novaOS/docs` | Examples, contracts, checks and dated evidence |
| `distribution` | Historical Rust release, manifest and original recipe |
| `migration`, `tools` | Revision mapping, verification and isolated build |

Use the [current kit procedure](migration/replay.md). The historical 0.2.0 package matches an earlier revision. Imported instructions and links retain their original context. T3 experiments and network profiles retain their qualification limits.
