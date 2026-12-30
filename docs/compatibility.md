# Compatibility and Known Limits

Bleed-Git v0.4.0 targets **Stock Git 2.56.1** command and on-disk compatibility for local repositories, `file://`, `git://`, plain `http://`, and pure-Blood TLS 1.3 `https://` protocol v2 remotes. See [`PARITY-STATUS.md`](../PARITY-STATUS.md) for the formal claim boundary and compiler pin.

## Command Surface Summary

From [`docs/parity/command-matrix.md`](parity/command-matrix.md):

- **152** command names cataloged.
- **149 Implemented:** core plumbing, object store, index v2, split index, pack v2 + idx v2, multi-pack-index, commit-graph, SHA-256 repos, reftable, worktree, sparse-checkout, status (incl. unmerged `UU`/`AA`/`DD`/`AU`/`UA`/`DU`/`UD`), add, commit, diff, log (incl. `--graph` with `--topo-order`), branch, tag, reset, clean, stash, blame, grep, bisect, notes, bundle, archive (`tar`, `tar.gz`/`tgz`, `zip`, `--list`, auto-detect), `upload-archive`, `upload-archive--writer`, `apply` (incl. `--3way`), `config` (incl. `--file`/`-f`, `--system`, `--show-origin`, `--show-scope`, `--all`, `--name-only`, `include.path`), `ls-files` (incl. `--others`, `--ignored`, `--deleted`, `--modified`, `--exclude`, `--exclude-standard`, `--error-unmatch`), `ls-tree` (incl. `--full-tree`, `--full-name`, `--object-only`, `--abbrev`, `--format`), fast-export, fast-import, merge (three-way, fast-forward, squash, octopus, criss-cross virtual base, unrelated histories), cherry-pick/revert (with `-m` mainline, `-s`/`-x`, `A..B` ranges), rebase (non-interactive `--onto`, `--keep-base`, `--root`, positional `<branch>`, and interactive `-i`/`--interactive` with `pick`, `reword`, `edit`, `squash`, `fixup`, `drop`), clone/fetch/pull/ls-remote/push (local path, `file://`, `git://`, `http://`, and pure-Blood TLS 1.3 `https://` with redirects and OS DNS), daemon, upload-pack, receive-pack, http-backend, hooks, and credential helpers.
- **1 Partial:** `submodule--helper`.
- **2 Deferred (exit 129):** `remote-ext`, `remote-fd`.

Unsupported flags and deferred commands exit `129` rather than silently succeeding.

## Major Limitations in v0.4.0

1. **No SSH transport.** `ssh://` and SCP-style `git@host:path` remotes are unsupported because Blood 0.0.23 `std.sys.Process` lacks streaming child stdin/stdout pipes. See [`docs/blood-gaps.md`](blood-gaps.md).
2. **TLS 1.3 only for HTTPS.** `https://` negotiates TLS 1.3 (RFC 8446) with X25519 key exchange (`TLS_AES_128_GCM_SHA256`, `TLS_AES_256_GCM_SHA384`, `TLS_CHACHA20_POLY1305_SHA256`) and full X.509 verification (ECDSA P-256/P-384, RSA PKCS#1 v1.5, RSA-PSS, Ed25519). Legacy TLS 1.2-only servers are unsupported.
3. **Protocol v2 only.** Smart HTTP/HTTPS and `git://` clients and servers speak protocol v2. Protocol v0/v1 requests receive a clean error. The daemon listens on IPv4 sequentially.
4. **Remaining merge edge cases.** Rename/modify-delete merge conflicts remain incomplete.
5. **Other deferred features.** Pack bitmaps, reverse reftable-to-files migration, OS fsmonitor watcher, and maintenance scheduler registration.
6. **Platform scope.** Built and verified in CI on `macos-15` (arm64) and `ubuntu-24.04` (x86_64). Windows is unsupported.

## On-Disk Compatibility

Repositories written by Bleed-Git are verified against Stock Git 2.56.1 with `git fsck --full --strict` across the parity suite (`bench/parity.py`), safety/concurrency suite (`bench/test_safety.py`), O10 suite (`bench/test_o10.py`), HTTPS suite (`bench/test_https.py`), and `v0.4.0` differential suite (`bench/test_v040_diff.py`).
