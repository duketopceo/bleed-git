# Changelog

All notable changes to Bleed-Git are documented here.

## [0.2.0] - 2026-12-30 (Partial-Command Closure + CLI Install & Doctor)

### Added
- Built-in pure-Blood `bleed-git install` (`--prefix`, `--name`, `--source`, `--as-git`, `--symlink`, `--uninstall`) writing atomic `0755` executables without shelling out.
- Built-in pure-Blood `bleed-git doctor` (`--json` supported) checking binary version/size, installation and `PATH`, Blood toolchain, transport availability, and current repository health (HEAD, object/ref format, config, index, stale lockfiles, and in-progress merge/sequencer state).
- Standalone curl-pipeable installer `scripts/install.sh` with `SHA256SUMS` verification and automatic `--from-source` fallback.
- Phase 1 O10 partial-command closure:
  - `cherry-pick` and `revert`: `-m`/`--mainline` merge selection, separate `-s`/`--signoff` vs `-x`, `A..B` revision ranges, and fixed multi-commit `--continue`/`--skip` queue state.
  - `merge` & `commit`: `--allow-unrelated-histories`, `SQUASH_MSG` state (single-parent squash commits), multi-parent octopus merge with exit-2 conflict refusal, recursive virtual merge bases for criss-cross graphs, and `MERGE_HEAD` parent consumption in `git commit`.
  - `rebase`: positional `<branch>`, `--keep-base`, `--root`, `--onto` ancestor safety, and dirty-worktree guard.
  - `fetch`, `pull`, & `clone`: pure-Blood local-path and `file://` fetch with refspecs, `FETCH_HEAD` resolution in `git_core`, local clone remote/tracking config, and `pull` forwarding of `--allow-unrelated-histories` and multi-head targets.
  - `checkout --orphan`: true unborn branch creation without parent linkage.
- End-to-end O10 + CLI install/doctor verification suite (`bench/test_o10.py`, gate `G8b`) and 4 MemFs Blood unit tests (`packages/git_cli/cmds/merge_tests.blood`).

### Updated
- Command parity matrix updated from `142 / 6 / 4` to `146 implemented, 2 partial (rebase, submodule--helper), 4 deferred` out of 152 commands.

## [0.1.0] - 2026-12-29 (Experimental Developer Preview)

### Added
- Clean-room Git engine and CLI in Blood 0.0.23 (`git_core`, `git_ext`, `git_cli`), targeting Stock Git 2.56.1 compatibility with zero FFI and zero C shims.
- 142 implemented commands, 6 partial commands (`cherry-pick`, `merge`, `pull`, `rebase`, `revert`, `submodule--helper`), and 4 deferred commands (`remote-ext`, `remote-fd`, `upload-archive`, `upload-archive--writer`).
- Loose and packed v2/idx v2 storage, delta writer, SHA-256 repos, reftable, commit-graph, MIDX, split index, bundles, worktrees, sparse-checkout, smart HTTP protocol v2, and `git://` protocol v2 client/daemon.
- Safety and concurrency test suite (`bench/test_safety.py`) verifying lockfiles, concurrent ref/object writes, destructive flows, path-traversal rejection, and stock `git fsck --full --strict`.
- Deterministic release gate (`scripts/release-check.py`), source packaging script (`scripts/package-release.sh`), CI workflow (`.github/workflows/ci.yml`), local evidence dashboard (`showcase/`), and animated launch videos.

### Fixed in Pre-Release Audit
- `git cherry <upstream> <head> <limit>` now excludes `<limit>` and its ancestors as documented.
- `git add` now rejects `.git` internal paths (case-insensitive) and `..` traversal components instead of exiting 0 silently.
- `git checkout` now parses bundled short flags such as `-qb`, `-qB`, `-qf`, `-fb`.
- `git status --porcelain` during merge conflicts no longer emits a spurious `??` untracked line alongside `UU`.
- `rebase --finish`, `fast-import`, and `worktree move` now report fatal write/lock errors instead of swallowing them.
- Eliminated 2,368 unnecessary `.clone()` allocations (including 295 loop allocations and O(N^2) buffer clones in `midx.blood`), shrinking `./bin/git` from 4.10 MB to 3.88 MB and bringing `blood lint` to exit 0.

### Known Limits
- HTTPS (`https://`) and SSH (`ssh://`) transports are unsupported in v0.1.0.
- Protocol v2 only; tar-only `archive`; `--graph` deferred; verified on macOS arm64 only.
