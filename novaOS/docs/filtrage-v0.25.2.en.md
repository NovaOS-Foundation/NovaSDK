# System call filtering (v0.25.2)

`SYSCALL_FILTER` (`0x1007e`) permanently restricts the calls the calling process may make. Arguments: low mask, high mask, zero. Bit *n* of the 128-bit mask stands for selector `0x1_0000 + n` of ABI v1.

- Restrictions accumulate: the new mask is the intersection with the old one. No call can restore a removed right.
- `PROCESS_EXIT` and `SYSCALL_FILTER` always remain allowed.
- Processes launched afterwards inherit their creator's mask. Threads share their process's mask.
- A filtered call terminates the process with an `ABI` fault whose cause is `filtre`. It does not return an error, so compromised code cannot probe which calls are allowed.
- Error: `BAD_ARGUMENT` if the third argument is not zero.

Rust API: `nova_system::filter::{Calls, restrict}`.
