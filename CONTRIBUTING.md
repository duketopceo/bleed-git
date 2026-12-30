# Contributing to Bleed-Git

Bleed-Git is an experimental developer preview. Open an issue before starting large changes so scope and Blood 0.0.23 constraints are aligned.

## Rules

1. **Pure Blood only:** Do not add C FFI, external C libraries, or shell-outs to stock `git`. Only `packages/git_ext` may depend on `std.sys.Process` (strictly for user hooks, credential helpers, and difftools).
2. **Pin Blood 0.0.23:** Changes must pass with Blood 0.0.23 (`workspace.blood`). Toolchain upgrades are separate changes with full gate reruns.
3. **Conventional commits:** Use `feat:`, `fix:`, `perf:`, `docs:`, `test:`, `refactor:`, `chore:`.
4. **Tests required:** Every bug fix adds a regression test in Blood (`*_tests.blood`) or Python (`bench/test_safety.py` / `bench/test_parity.py`).
5. **No unverified claims:** Benchmark numbers must come from `bench/parity.py` on the same host against Stock Git 2.56.1.

## Lint Policy

`blood lint` must exit 0. Root `blood-lint.json` narrowly allows only `silent_catch` and `empty_catch_swallow` for explicit Option/fallback parsers (`parse_u64`, optional config/file reads). Never swallow errors on mutating write, lock, or ref-update paths.

## Local Verification

Run before submitting a pull request:

```sh
python3 scripts/release-check.py
```

If you modify performance-sensitive code, also verify the R12 benchmark gate:

```sh
python3 bench/parity.py --impl blood --binary ./bin/git --compare bench/results/baseline-stock-git.json
```
