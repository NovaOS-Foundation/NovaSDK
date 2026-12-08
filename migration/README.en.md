# Review record · Lot 03

[Français](README.md) · [Reproduction](replay.md) · [Measurements and hashes](qualification.json) · [Layouts](layouts.json)

**Decision requested.** Accept the standalone extraction within the limits below. NovaOS continues to build its historical copy. Integration and removal await separate decisions.

## Scope and history

[Scope](scope.json) and [inventory](inventory.json) specify 123 files, modes, blob IDs, sizes and digests. All match the [locked](source.lock.json) NovaOS revision `ba398f73d57c37738fabfc0e0f1fae6bbee55532`. MIT and existing notices are retained. The kit adds no external Cargo dependency or MPL engine. Migration tools are separate.

The [map](history.json) covers all 620 ancestors including the source tip. Paths before the `3294ebf4` reorganisation are normalized. The projector retains relevant parents, authors, committers, both timestamps with offsets and messages. It produces 77 commits, maps 535 unchanged revisions to an existing state and records eight before scope. Independent reconstruction from restored Git objects reproduced the map and tip `dc2ca03b52bbeecee491ffa21120b813ab8876e9`. Original signatures cannot authenticate rewritten commits. Refer to the original signed object `ded57a47` for `b5e7c309`. Its signature was not authenticated here.

Independent SSD restoration verified 118 named references at capture, 1,108 commits including 86 private, 27,292 objects and strict full fsck. The encrypted increment adds 148 objects. Local recovery state and out-of-base reference names remain private. Eight further commits on current paths across 17 references outside this ancestry are preserved separately. The backup covers inventoried states and excludes blanket cache copies. Keep only main permanently.

## Ownership and dependencies

| Boundary | Allocation |
|---|---|
| SDK | Registry, wire definitions, user gate, no-std Rust library, existing C/C++ interfaces, client scripts and fixtures. Generate a minimal external Cargo workspace. |
| Kernel | Consumes contracts. Retains dispatch, capability enforcement, loader, HAL, scheduler and system builder. The kit builds independently of these internals. |
| Services, shell, applications | Storage client modules, linker script and service contracts remain shared during transition. Keep the provenance of vi_wire.rs referenced by services.toml. Handlers, profile-dependent heap, drivers, CLI library, terminal and private launch context remain with their consumers. |
| CoreUtils and NovaFS | The integrator assembles utilities and the storage adapter. Full pins include CUT. T3 readers remain experimental. The engine, P9 and command implementations stay external. |
| Toolchain | Compilers, target support and linker are external. Schema-specific generators belong with the SDK. Tool installation and image assembly stay outside. |

Clients depend on contracts and build tools. At runtime the gate calls the kernel and services enforce rights. Cross-checks against dispatch, global evidence and external relative links need the [full tree](sources.md). Keep them in integration testing to avoid a build cycle through the kernel. Specialized headers cover only part of the Rust surface.

## Differential evidence

- Inventory, metadata, history and extraction checks reject missing, modified, symlinked and mode-changed inputs and occupied destinations. Unlisted local files are excluded.
- Generated definitions match. Nine full-context registry tests passed. The same 48 selectors and 14 statuses remain. x86_64 uses syscall, RAX, RDI/RSI/RDX and RAX/RDX on return. AArch64 uses svc 0x4e, x8, x0–x2 and x0/x1 on return. Gate, IPC and authority definitions are unchanged. Three host Rust tests passed for unknown status, oversized IPC and TLS bounds. No new rights exercised.
- C11 and C++11 selector checks passed. C11 and C++20 agree on sizes and alignments of 16 records on both targets, including six also checked in Rust. Field offsets were not exhaustively remeasured. The first parser missed named types. It now requires all 16.
- Cold offline baseline and two standalone runs at one path took 8.641, 8.376 and 8.916 seconds. Both matched all 64 products byte for byte. Each target has 12 linked ELF files, ten objects, nine Rust libraries and one metadata file. Examples cover threads, compatibility, process, network and T3. The comparison helper now returns the recorded results to its caller and passed end to end. Nine hashes per target changed at a different path. Compare at the same path or pin it.
- Replacing identical inputs only in a disposable assembly at the 02C reference location reproduced all 84 hashes including two generated catalogs, kernels and clients. Integration alone requires the external locked components and their cache. No persistent connection was made.
- On Darwin ARM64 the Homebrew Clang and host header combination failed. Apple Clang 21 and Rust/Cargo 1.99.1 with installed bare targets passed. Select the recent Python before changing PATH (system Python lacked tomllib) and match the Rust sysroot.
- The archived 0.2.0 package verifies at `0d5808c8` and projection `bb286f2d`. Its old packager fails against later sources including nested modules. Both rebuilt historical ELF witnesses differ from published hashes. They contain paths and vary with the build directory. This does not explain every difference. Retain the dated archive and use the current kit. No reissue.
- Previous thread, ABI and compatibility reports apply to their recorded revisions and profiles. This checks build compatibility. No guest, hardware, network or storage campaign was repeated because NovaOS execution paths did not change. Prototype status is unchanged. Physical A8 remains closed.

## Proposed connection and rollback

1. After approval, use a separate NovaOS branch. Pin the full delivery commit, projection, tree and per-file hashes. Take a local repository parameter. Before parallel Cargo, reject wrong revisions, paths, modes, contents, symlinks and occupied destinations. No implicit download.
2. Assemble offline from objects under OS-build preserving relative paths. Restrict production to consumed inputs. Compare duplicates during transition. Separate tests, archives and evidence. Keep generator cross-checks in full assembly. Consider a common lock reader only after reviewing all three formats. Obtain separate approval for kernel builder edits.
3. Exercise missing and altered sources, headers, both targets, same-path products and remaining direct consumers. Investigate every difference. Submit only restorable duplicates with no remaining users for separate removal approval. Preserve shared contracts and evidence.
4. Today keep building the unchanged historical tree. After a future switch revert integration commits in reverse order, restore previous validated locks and inputs, then compare witnesses. Keep the standalone repository and mapping without rewriting history.
