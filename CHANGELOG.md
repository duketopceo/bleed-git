# Changelog

All notable changes to Bleed-Git are documented here.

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
