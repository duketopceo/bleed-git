# Changelog

All notable changes to Bleed-Git are documented here.

## [0.4.0] - 2026-12-30 (Differential Parity Loop vs Stock Git 2.56.1)

### Added
- `git log --graph` with topological ordering (`--topo-order`) matching Stock Git 2.56.1 byte-for-byte on linear, branching, and merge histories (including `--oneline`, `-n`, multi-line default format, `Merge: ` spacing fix, and `--graph --reverse` rejection).
- `git config` `--file`/`-f`, `--system` (`GIT_CONFIG_SYSTEM` / `/etc/gitconfig`), `--show-origin`, `--show-scope`, `--all`, `--name-only`, and recursive `include.path` resolution (`--includes` / `--no-includes`, depth-guarded).
- `git ls-files` `--others`/`-o`, `--ignored`/`-i`, `--deleted`/`-d`, `--modified`/`-m`, `--exclude`/`-x`, `--exclude-standard`, and `--error-unmatch`.
- `git ls-tree` `--full-tree`, `--full-name`, `--object-only`, `--abbrev[=<n>]`, and `--format=<fmt>` (`%(objectmode)`, `%(objecttype)`, `%(objectname)`, `%(objectsize)`, `%(objectsize:padded)`, `%(path)`).
- `git archive` pure-Blood `tar.gz`/`tgz` (via `std.compress.gzip`), `zip`, `--list` (`tar`, `tgz`, `tar.gz`, `zip`), output extension format auto-detection, nested directory creation, and `--prefix` parity — plus `git upload-archive` (pkt-line `argument` + `ACK` + sideband channel 1) and `git upload-archive--writer`.
- `git rebase -i` / `--interactive` supporting `pick`, `reword`, `edit` (with pause and `--continue`), `squash`, `fixup`, and `drop` via `GIT_SEQUENCE_EDITOR` / `GIT_EDITOR` / `EDITOR`.
- `git apply --3way` / `-3` with 3-way merge fallback (`git_core.merge_text3`), clean auto-merge staging, and conflict markers with unmerged index stages 1/2/3 (`UU`).
- Side-by-side Stock Git 2.56.1 differential verification suite (`bench/test_v040_diff.py`, gate `G8d`) and formal claim-boundary document (`PARITY-STATUS.md`).

### Updated
- Command parity matrix updated from `146 / 2 / 4` to `149 implemented, 1 partial (submodule--helper), 2 deferred (remote-ext, remote-fd)` out of 152 commands.

## [0.3.0] - 2026-12-30 (Pure-Blood TLS 1.3 HTTPS Transport — O9)

### Added
- Pure-Blood RFC 8446 TLS 1.3 client (`packages/git_cli/net/tls13.blood`) supporting `TLS_AES_128_GCM_SHA256`, `TLS_AES_256_GCM_SHA384`, and `TLS_CHACHA20_POLY1305_SHA256` with X25519 key share, SNI, ALPN `http/1.1`, `NewSessionTicket` handling, and zero FFI / zero OpenSSL.
- Pure-Blood multi-precision unsigned arithmetic with CIOS Montgomery multiplication (`packages/git_cli/net/tls_bigint.blood`) and signature verification (`packages/git_cli/net/tls_sig.blood`) covering ECDSA P-256, ECDSA P-384, RSA PKCS#1 v1.5 (SHA-256/384/512), RSA-PSS (SHA-256/384/512), and Ed25519.
- Pure-Blood ASN.1 DER and X.509 v3 certificate chain verifier (`packages/git_cli/net/tls_x509.blood`) with OS trust-root loading (`GIT_SSL_CAINFO`, `SSL_CERT_FILE`, `std.sys.TlsRoots.system_roots()`, and standard OS CA bundles), validity checks, and RFC 6125 DNS wildcard + IP SAN hostname matching.
- OS DNS resolution via `std.sys.Dns.resolve`, HTTP `301`/`302`/`307`/`308` redirect following (preserving redirected repo base URLs and stripping credentials on cross-origin redirects), and full `https://` support in `clone`, `fetch`, `pull`, `ls-remote`, `push`, and partial-clone promisor fetches.
- Deterministic offline HTTPS/TLS 1.3 end-to-end test suite (`bench/test_https.py`, gate `G8c`) covering ECDSA P-256, ECDSA P-384, RSA-2048/RSA-PSS, redirects, and KTD15 negative security cases (untrusted CA, hostname mismatch, expired certificate), plus pure-Blood TLS unit tests (`packages/git_cli/net/tls_tests.blood`).

### Fixed
- `http_decode_chunked` in `packages/git_cli/net/http_client.blood` now parses HTTP/1.1 chunk sizes in hexadecimal instead of decimal (fixing real-world GitHub/GitLab/Codeberg chunked responses).
- `checkout_write_file_stat` in `packages/git_core/checkout.blood` now preserves `0755` executable file permissions on cloned/checked-out scripts.
- `bleed-git doctor` now reports `https:// (pure-Blood TLS 1.3 + X.509)` as supported.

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
