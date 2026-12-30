# Install and Build

Bleed-Git v0.1.0 is a source-first release pinned to **Blood 0.0.23**.

## Prerequisites

- **OS / CPU verified:** macOS arm64 (Apple Silicon). Linux x86_64/arm64 is untested in v0.1.0; Windows is unsupported.
- **Blood toolchain:** `0.0.23` installed at `~/.blood/bin/blood` (matches `workspace.blood`).
- **Python:** 3.11+ (stdlib only) to run `scripts/release-check.py`, `bench/parity.py`, and `bench/test_safety.py`.
- **Reference Git (for parity/safety tests):** Stock Git `2.56.1` on `PATH`.

Check your Blood toolchain version:

```sh
~/.blood/bin/blood --version
```

## Build

Always run from the repository root and pass the CLI entry point explicitly:

```sh
~/.blood/bin/blood build packages/git_cli/main.blood -o bin/git
./bin/git --version
```

Expected output:

```text
git version 2.56.1 (blood 0.0.23)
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
