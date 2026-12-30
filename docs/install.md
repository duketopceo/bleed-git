# Install, Doctor, and Build

Bleed-Git is distributed both as a prebuilt `darwin-arm64` release archive and as a source-first release pinned to **Blood 0.0.23**.

## One-Line CLI Install

Installs `bleed-git` into `~/.local/bin/bleed-git` (without shadowing stock `git`), verifies `SHA256SUMS`, and runs `bleed-git doctor`:

```sh
curl -fsSL https://raw.githubusercontent.com/duketopceo/bleed-git/main/scripts/install.sh | sh
```

Installer options (`./scripts/install.sh --help`):

- `--prefix DIR` — install into a custom directory (default: `~/.local/bin`).
- `--version TAG` — install a specific release tag (default: `v0.2.0`).
- `--from-source` — build from the source archive or local checkout using Blood `0.0.23`.
- `--as-git` — also create `<prefix>/git -> bleed-git` (shadows stock `git` when `<prefix>` precedes it on `PATH`).
- `--uninstall` — remove `<prefix>/bleed-git` (and `<prefix>/git` if it points to `bleed-git`).

## Built-In `install` and `doctor` Commands

Once built, Bleed-Git includes pure-Blood `install` and `doctor` commands:

```sh
./bin/git install                         # copies binary to ~/.local/bin/bleed-git (0755)
./bin/git install --prefix /usr/local/bin # custom prefix
./bin/git install --as-git                # also link git -> bleed-git
./bin/git install --uninstall             # remove installed binary/link

bleed-git doctor                          # check version, install, PATH, toolchain, transports, repo health
bleed-git doctor --json                   # machine-readable JSON diagnostics
```

`bleed-git doctor` exits `0` when healthy and `1` if the current repository has a corrupt config/index or stale lockfile (`index.lock`, `HEAD.lock`, `packed-refs.lock`, `config.lock`).

## Build from Source

### Prerequisites

- **OS / CPU verified in CI:** macOS arm64 (`macos-15`) and Linux x86_64 (`ubuntu-24.04`). Windows is unsupported.
- **Blood toolchain:** `0.0.23` installed at `~/.blood/bin/blood` (matches `workspace.blood`).
- **Python:** 3.11+ (stdlib only) to run `scripts/release-check.py`, `bench/parity.py`, `bench/test_safety.py`, and `bench/test_o10.py`.
- **Reference Git (for parity/safety tests):** Stock Git `2.56.1` on `PATH`.

Check your Blood toolchain version:

```sh
~/.blood/bin/blood --version
```

### Build

Always run from the repository root and pass the CLI entry point explicitly:

```sh
~/.blood/bin/blood build packages/git_cli/main.blood -o bin/git
./bin/git --version
# git version 2.56.1 (blood 0.0.23)
```

`bin/` is gitignored build output. Bare `blood build` fails at the workspace root because the workspace contains three packages (`git_core`, `git_ext`, `git_cli`).

## Verify

Run every mandatory release check:

```sh
python3 scripts/release-check.py
```

Add `--with-r12` on the reference host to include the full 21-case wall-time and peak-RSS comparison.

## Open the Local Showcase

```sh
python3 -m http.server 8765 --bind 127.0.0.1 --directory showcase
```

Then open `http://127.0.0.1:8765/` in a browser. Regenerate `showcase/data.js` after any benchmark or matrix update with:

```sh
python3 showcase/build_data.py
```
