# Cryptographic randomness for programs — v0.25.1

[Français](alea-v0.25.1.md) · [Public ABI](abi.md) · [Registry index](registre-abi.md)

## Contract

| Item | Value |
|---|---|
| Selector | `RANDOM_FILL = 0x1007d` (module `native`) |
| Arguments | buffer address, length from 1 to `RANDOM_MAX` (256), zero |
| Result | number of bytes filled |
| Rights | no additional right; any process may call it, including a secondary thread |
| Errors | `BAD_ARGUMENT` (zero length, length above 256, non-zero third argument); `BAD_ADDRESS` (range missing, not writable or outside user space) |
| Rust API | `nova_system::random::fill(&mut [u8])` (split into 256-byte chunks) and `nova_system::random::u64()` |

The buffer is never partially filled: on error, no byte is written.

## Entropy source

The kernel runs a ChaCha20 generator with fast key erasure after each request. The initial seed hashes with SHA-256 the available hardware instruction (RDSEED/RDRAND on x86_64, RNDR on AArch64), the KASLR and HHDM slides drawn by the loader, cycle-counter jitter, and then the UEFI boot-identifier seed. Each request mixes in a fresh hardware sample when one exists.

## Usage

TLS, SSH, nonces, salts and ephemeral keys (network programs planned from v0.26.1) must use this call instead of a local generator with a fixed seed.
