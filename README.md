# Bleed-Git

An experimental clean-room Git engine and CLI written in pure [Blood](https://blood-lang.org) 0.0.23.

> **Experimental developer preview (v0.4.0).** Bleed-Git is not a drop-in production replacement for stock Git. HTTPS (`https://`) works via a pure-Blood TLS 1.3 + X.509 certificate verification stack with zero FFI/OpenSSL; SSH (`ssh://`) remains unsupported. 149 of 152 commands are implemented, 1 is partial (`submodule--helper`), and 2 are deferred (`remote-ext`, `remote-fd`). See [`PARITY-STATUS.md`](PARITY-STATUS.md) for the verified claim boundary. Keep backups of repositories you cannot afford to lose.

- **Zero FFI, zero C shims, zero shelling out to stock Git.** Only `packages/git_ext` uses `.Process` for user-configured hooks, credential helpers, difftools, and interactive rebase editors.
- **Compatibility target:** Stock Git 2.56.1.
- **License:** MIT (`LICENSE`).
- **Launch video:** [`showcase/assets/bleed-git-x.mp4`](showcase/assets/bleed-git-x.mp4) (22 s, 1080p, 60 fps, animated blood explainer).
- **Local evidence dashboard:** [`showcase/index.html`](showcase/index.html) (offline HTML/CSS/JS built from committed JSON and matrix files; see [`showcase/README.md`](showcase/README.md)).

## Measured Performance (Apple M1 Max, macOS-27.0-arm64)

Measured on one Apple M1 Max host (5 runs after 1 warmup run) against Stock Git 2.56.1 across all 21 parity benchmarks ([`bench/results/parity-blood.json`](bench/results/parity-blood.json) vs [`bench/results/baseline-stock-git.json`](bench/results/baseline-stock-git.json)). Results are host-specific and must not be read as cross-platform claims.

| Metric | Bleed-Git (`0.0.23`) | Stock Git `2.56.1` | Comparison |
|---|---:|---:|---:|
| Binary footprint | 4.63 MB (4,518 KiB single binary) | 22.10 MB (3.76 MB + 18.34 MB exec dir) | 4.8x smaller |
| Aggregate median wall time (21 cases) | 2,383.76 ms | 4,156.44 ms | 1.74x faster (1.65x geomean) |
| Mean peak RSS (21 cases) | 5.96 MiB | 10.42 MiB | 1.75x lower RSS |
| Fastest case (`repack_all_medium`) | 17.00 ms / 4.9 MiB | 58.42 ms / 20.0 MiB | 3.44x faster / 4.08x lower RSS |
| Tightest case (`status_clean_medium`) | 14.00 ms / 4.3 MiB | 15.55 ms / 8.7 MiB | 1.11x faster / 2.02x lower RSS |
| R12 gate (every case <= stock wall and RSS) | 21 / 21 pass | baseline | 0 waivers |

## Known Limitations (v0.4.0)

| Area | Status in v0.4.0 | Reference |
|---|---|---|
| HTTPS (`https://`) remotes | **Supported (pure-Blood TLS 1.3 + X.509).** Verifies X.509 chains, validity, RFC 6125 hostnames, and TLS 1.3 `CertificateVerify` (ECDSA P-256/P-384, RSA PKCS#1 v1.5, RSA-PSS, Ed25519) against OS trust roots or `GIT_SSL_CAINFO`. No skip-verify fallback. | [`docs/blood-gaps.md`](docs/blood-gaps.md) |
| SSH (`ssh://`, `git@...`) remotes | **Unsupported** (Blood 0.0.23 `std.sys.Process` lacks streaming child pipes). | [`docs/compatibility.md`](docs/compatibility.md) |
| Partial commands (1 of 152) | `submodule--helper` (internal protocol parity incomplete). | [`docs/parity/command-matrix.md`](docs/parity/command-matrix.md) |
| Deferred commands (2 of 152) | `remote-ext`, `remote-fd` exit 129. | [`docs/parity/command-matrix.md`](docs/parity/command-matrix.md) |
| Other limits | Protocol v2 only; IPv4 sequential daemon; rename/modify-delete merge conflicts, pack bitmaps, and Windows remain unsupported. | [`PARITY-STATUS.md`](PARITY-STATUS.md) |

## Quick Start

### One-line CLI install

Installs `bleed-git` into `~/.local/bin/bleed-git` (without shadowing stock `git`) and runs `bleed-git doctor`:

```sh
curl -fsSL https://raw.githubusercontent.com/duketopceo/bleed-git/main/scripts/install.sh | sh
bleed-git doctor
```

Pass `--as-git` to also symlink `git -> bleed-git`, or `--from-source` to compile locally with Blood 0.0.23.

### Build and install from source

Requires pinned **Blood 0.0.23** (`~/.blood/bin/blood`) and Python 3.11+ for parity and safety suites. See [`docs/install.md`](docs/install.md) for setup details.

```sh
~/.blood/bin/blood build packages/git_cli/main.blood -o bin/git
./bin/git install          # installs ~/.local/bin/bleed-git
bleed-git doctor           # checks binary, PATH, toolchain, transports, and repo health
bleed-git doctor --json    # machine-readable diagnostics
```

Note: invoke `blood build` with `packages/git_cli/main.blood` from the workspace root; bare `blood build` does not select the CLI entry point.

## Verify Locally

Run the full release verification gate with one command:

```sh
python3 scripts/release-check.py
```

Or run individual checks:

```sh
~/.blood/bin/blood check
~/.blood/bin/blood test
~/.blood/bin/blood lint
python3 -m unittest bench/test_parity.py bench/test_safety.py
python3 bench/parity.py --impl blood --binary ./bin/git --check
```

To re-run the full R12 benchmark comparison against the committed baseline on the same host:

```sh
python3 bench/parity.py --impl blood --binary ./bin/git --compare bench/results/baseline-stock-git.json
```

## Documentation

- [`PARITY-STATUS.md`](PARITY-STATUS.md) — Formal claim boundary, compiler pin, verification suites, and non-goals.
- [`docs/install.md`](docs/install.md) — Pinned Blood 0.0.23 install, build, and local showcase steps.
- [`docs/compatibility.md`](docs/compatibility.md) — Supported surface (149 implemented, 1 partial, 2 deferred) and non-goals.
- [`docs/architecture.md`](docs/architecture.md) — Package layout (`git_core`, `git_cli`, `git_ext`), capabilities, and storage engine.
- [`docs/benchmark-method.md`](docs/benchmark-method.md) — Fixture specs, sanitized env, R12 rules, and reproducibility caveats.
- [`docs/blood-gaps.md`](docs/blood-gaps.md) — Upstream Blood 0.0.23 std gaps (TLS 1.3 + X.509).
- [`docs/release-review.md`](docs/release-review.md) — Final pre-release audit: every quirk and failure caught and fixed.
- [`docs/release-notes-v0.1.0.md`](docs/release-notes-v0.1.0.md) — v0.1.0 developer preview release notes.
- [`CHANGELOG.md`](CHANGELOG.md), [`CONTRIBUTING.md`](CONTRIBUTING.md), [`SECURITY.md`](SECURITY.md), [`THIRD-PARTY-NOTICES.md`](THIRD-PARTY-NOTICES.md).

## License

MIT. See [`LICENSE`](LICENSE). Bundled showcase fonts ship under the SIL Open Font License 1.1; see [`THIRD-PARTY-NOTICES.md`](THIRD-PARTY-NOTICES.md).
