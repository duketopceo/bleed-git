# Architecture

Bleed-Git is organized as a three-package Blood workspace (`workspace.blood`, toolchain `0.0.23`).

## Packages

| Package | Role | Capabilities |
|---|---|---|
| `packages/git_core` | Pure storage and protocol core: SHA-1/SHA-256 hashing, zlib inflate/deflate, loose objects, pack v2 / idx v2 reader and delta writer, DIRC v2 + split index, trees, refs + packed-refs + reftable, config, ignore, pathspecs, Myers diff, three-way merge, revwalk, commit-graph, MIDX, protocol v2 framing. | No `.Process`, no `.Net`. Filesystem/clock/env passed explicitly via Blood `needs { ... }` rows. |
| `packages/git_ext` | Minimal process-integration boundary for user hooks (`pre-commit`, `commit-msg`, `post-commit`), credential helpers, and external `difftool`. | **Only** package allowed to declare `std.sys.Process`. |
| `packages/git_cli` | CLI global parser, virtual working directory (`-C`), command dispatch across 152 subcommands, `git://` TCP client/daemon, smart HTTP client and `http-backend`, parallel fast paths for `grep` and `clone`. | Composes `git_core` and `git_ext`. |

## Design Invariants

- **Pure Blood, zero FFI:** No C libraries, no `libgit2`, no `zlib` C bindings, and no shelling out to stock `git`.
- **Virtual working directory:** `-C <path>` never mutates process cwd; all paths resolve through `GlobalOptions.cwd` via `std.path.join` and `std.path.normalize`.
- **Lockfile atomicity:** Index, config, and ref updates write through `.lock` files (`write_locked`) and refuse to clobber held locks.
- **Strict error codes:** Usage errors and deferred commands exit `129`; fatal repository errors exit `128`.
- **Lint policy:** `blood-lint.json` allows only `silent_catch` and `empty_catch_swallow` for explicit Option/fallback parsers after auditing and fixing write-path error handling; all other warning rules (`clone_in_loop`, `needless_clone`, `unused_local`, `unwired_export`) are enforced at zero warnings.
