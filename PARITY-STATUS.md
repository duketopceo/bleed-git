# Parity Status & Claim Boundary

This file records the verified parity boundary for **Bleed-Git v0.4.0** following the `blood-anything` and `craft-anything` (Study -> Build -> Compare & Refine) methodology.

## Compiler & Baseline Pin

- **Blood compiler:** `blood 0.0.23 (#d1b78d0b, store vintage #ce5d0f30)`
- **Reference implementation:** `git version 2.56.1` (Stock Git)
- **Implementation boundary:** Pure Blood 0.0.23 (`packages/git_core`, `packages/git_cli`, `packages/git_ext`). Zero C source, zero FFI, zero C shims, zero shelling out to stock `git`. Only `packages/git_ext` declares `.Process` for user-configured hooks, credential helpers, difftools, and interactive rebase editors (`GIT_SEQUENCE_EDITOR` / `GIT_EDITOR` / `EDITOR`).
- **Cryptography note:** Blood 0.0.23 is pre-alpha and Bleed-Git's pure-Blood TLS 1.3 + X.509 stack is unaudited. Treat Bleed-Git as an experimental developer preview, not a production replacement for Stock Git.

## Command Surface Summary

From [`docs/parity/command-matrix.md`](docs/parity/command-matrix.md) (152 Stock Git 2.56.1 names):

- **149 Implemented** (`add`, `am`, `annotate`, `apply` incl. `--3way`, `archive` incl. `tar`/`tar.gz`/`tgz`/`zip`/`--list`, `backfill`, `bisect`, `blame`, `branch`, `bugreport`, `bundle`, `cat-file`, `check-attr`, `check-ignore`, `check-mailmap`, `check-ref-format`, `checkout`, `checkout--worker`, `checkout-index`, `cherry`, `cherry-pick`, `clean`, `clone`, `column`, `commit`, `commit-graph`, `commit-tree`, `config` incl. `--file`/`--system`/`--show-origin`/`--show-scope`/`--all`/`--name-only`/`include.path`, `count-objects`, `credential*`, `daemon`, `describe`, `diagnose`, `diff*`, `difftool`, `fast-export`, `fast-import`, `fetch`, `fetch-pack`, `fmt-merge-msg`, `for-each-ref`, `for-each-repo`, `format-patch`, `format-rev`, `fsck*`, `fsmonitor--daemon`, `gc`, `get-tar-commit-id`, `grep`, `hash-object`, `help`, `history`, `hook`, `http-backend`, `index-pack`, `init*`, `interpret-trailers`, `last-modified`, `log` incl. `--graph`, `ls-files` incl. `--others`/`--ignored`/`--deleted`/`--modified`/`--exclude`/`--exclude-standard`/`--error-unmatch`, `ls-remote`, `ls-tree` incl. `--full-tree`/`--full-name`/`--object-only`/`--abbrev`/`--format`, `mailinfo`, `mailsplit`, `maintenance`, `merge*`, `mktag`, `mktree`, `multi-pack-index`, `mv`, `name-rev`, `notes`, `pack-objects`, `pack-redundant`, `pack-refs`, `patch-id`, `pickaxe`, `prune*`, `pull`, `push`, `range-diff`, `read-tree`, `rebase` incl. `-i`/`--interactive`, `receive-pack`, `reflog`, `refs`, `remote`, `repack`, `replace`, `replay`, `repo`, `rerere`, `reset`, `restore`, `rev-list`, `rev-parse`, `revert`, `rm`, `send-pack`, `shortlog`, `show*`, `sparse-checkout`, `stage`, `stash`, `status`, `stripspace`, `submodule`, `switch`, `symbolic-ref`, `tag`, `unpack-file`, `unpack-objects`, `update-index`, `update-ref`, `update-server-info`, `upload-archive`, `upload-archive--writer`, `upload-pack`, `url-parse`, `var`, `verify-commit`, `verify-pack`, `verify-tag`, `version`, `whatchanged`, `worktree`, `write-tree`).
- **1 Partial:** `submodule--helper`.
- **2 Deferred (exit 129):** `remote-ext`, `remote-fd`.

## Verification Suites & Fixtures

| Gate | Suite | Scope | Comparison Rules |
|---|---|---|---|
| G1 / G2 / G5 | `blood build` / `blood check` / `blood lint` | All 3 Blood packages | Exit 0, zero lint warnings |
| G3 | `blood test` | 182 Blood unit & crypto/TLS/core tests | 182/182 pass, 0 skipped, 0 failed |
| G4 | `bench/test_parity.py` | Benchmark harness self-tests | Exact semantic checks |
| G6 | `bench/parity.py --check` | 21 end-to-end Stock Git 2.56.1 functional parity cases | Exact exit codes, outputs, and Stock `git fsck --full --strict` |
| G7 | `bench/parity.py --compare` | 21-case R12 wall-time and peak-RSS gate (Apple M1 Max, 5 runs + 1 warmup) | Blood median wall time and peak RSS <= Stock Git 2.56.1 on 21/21 cases |
| G8 | `bench/test_safety.py` | Lockfiles, concurrency, destructive flows | Atomic rename, lock refusal, Stock `git fsck --full --strict` |
| G8b | `bench/test_o10.py` | Partial-command closure (`cherry-pick`, `revert`, `merge`, `pull`, `rebase`) | Exact state & Stock `git fsck --full --strict` |
| G8c | `bench/test_https.py` | Pure-Blood RFC 8446 TLS 1.3 + X.509 HTTPS (GitHub, GitLab, Codeberg + negative cert tests) | Strict chain/SAN/expiry/signature verification, zero skip-verify |
| G8d | `bench/test_v040_diff.py` | Side-by-side Stock Git 2.56.1 differential fixtures (`log --graph`, `config`, `ls-files`, `ls-tree`, `archive`, `upload-archive`, `rebase -i`, `apply --3way`) + negative fixtures | Byte-for-byte stdout & exit-code parity, archive content equality, Stock `git fsck --full --strict` |
| G10 | `scripts/release-check.py` | Required docs, licenses, showcase references, claim audit | All required artifacts present and consistent |

## Explicit Non-Goals & Remaining Known Gaps

- **No SSH transport (`ssh://`, `git@host:path`):** Recorded in [`docs/blood-gaps.md`](docs/blood-gaps.md). Requires either streaming child pipes in Blood `std.sys.Process` or a dedicated pure-Blood SSHv2 client (planned for `v0.5.0`).
- **TLS 1.3 only for HTTPS:** Legacy TLS 1.2-only servers are unsupported.
- **Protocol v2 only:** Smart HTTP/HTTPS and `git://` speak Git protocol v2; v0/v1 returns a clean error.
- **Platform scope:** Verified in CI on `macos-15` (arm64) and `ubuntu-24.04` (x86_64). Windows is unsupported.
- **Other deferred features:** Rename/modify-delete merge conflicts, pack bitmaps, reverse reftable-to-files migration, OS fsmonitor watcher, maintenance scheduler registration, `remote-ext`/`remote-fd`, and full internal `submodule--helper` subcommand parity.

## Reproducible Verification Command

```sh
python3 scripts/release-check.py
python3 scripts/release-check.py --with-r12   # includes full 21-case R12 benchmark on reference host
python3 bench/test_v040_diff.py               # standalone side-by-side Stock Git 2.56.1 differential check
```
