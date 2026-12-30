# Pre-Release Audit and Failure Tracker (v0.1.0)

This log records every failure, quirk, and release blocker uncovered during the final v0.1.0 pre-release review on 2026-12-29, along with the executed fix and verification status.

## Fixed Defects and Quirks

| ID | Severity | Finding | Root Cause | Fix Applied | Verified By |
|---|---|---|---|---|---|
| F-01 | Blocker (G5) | `blood lint` exited 1 with 3,132 diagnostics (905 warnings, 2,227 advice). | 2,368 unnecessary `.clone()` calls (260 inside loops), 35 genuine `clone_in_loop` copies, 22 `unused_local` bindings, 79 `unused_needs`, 4 `unmarked_copy`, 1 `unwired_export`, plus idiomatic catch fallbacks. | Ran `blood lint --fix`, stripped 2,102 read-borrow `.clone()`s, eliminated all 35 `clone_in_loop` copies (including O(N^2) `raw.clone()` in `midx.blood`), cleaned all 22 `unused_local`, 79 `unused_needs`, 4 `@derive(Copy)`, wired `run_in`, and added narrow `blood-lint.json` (`silent_catch`, `empty_catch_swallow`). Binary shrank 4.10 MB -> 3.88 MB. | `~/.blood/bin/blood lint` exit 0 (0 warnings) |
| F-02 | High (Security/Safety) | `git add .git/config` exited 0 instead of rejecting `.git` internal paths. | `add_walk` skipped `.git`, but `add_execute` pathspec validation only ran `lstat(abs)` which succeeded on `.git/config`. | Added explicit path-segment validation in `packages/git_cli/cmds/add.blood` rejecting `.git` (case-insensitive) and `..` with exit 128 (`error: Invalid path`). | `bench/test_safety.py::test_rejects_dotgit_and_parent_traversal_paths` |
| F-03 | High (Parity) | `git status --porcelain` during a merge conflict emitted `UU x.txt` AND a spurious `?? x.txt` untracked line. | `scan_worktree_dir` in `packages/git_core/status.blood` only checked `stage0` entries, missing stage 1–3 unmerged paths. | Filtered `scanned.entries` against `unmerged` when `!unmerged.is_empty()`. | `bench/test_safety.py::test_merge_conflict_status_has_no_spurious_untracked_and_abort_is_clean` |
| F-04 | Medium (Correctness) | `git cherry <upstream> <head> <limit>` parsed `<limit>` into `limit_oid` but never applied it. | `limit_oid` was bound at `packages/git_cli/cmds/cherry.blood:46` and never pushed to `excluded`. | Added `match limit_oid { .Some(lim) => excluded.push(lim), .None => () }` before `walk_tips`. | `bench/test_safety.py::test_cherry_limit_argument_excludes_ancestor_commits` |
| F-05 | Medium (UX/CLI) | `git checkout -qb <branch>` failed with exit 129 (`unknown option -qb`). | `checkout_parse` only handled single-character short flags (`-q`, `-b`, `-f`) separately. | Added bundled short-flag parser in `packages/git_cli/cmds/checkout.blood` for combinations of `q`/`f` and trailing `b`/`B`/`c`/`C`. | `bench/test_safety.py` (`checkout -qb`) |
| F-06 | High (Safety) | Mutating write/lock errors silently swallowed in `rebase_cmds.blood:122` (`HEAD` lock), `fast.blood:203` (blob write -> `""`), and `worktree.blood:341-342` (`gitdir`/`.git` write). | Catch arms returned `()` or `""` instead of fatal exit 128. | Replaced swallowed catches with explicit `fatal:` stderr messages and `return 128`. | `blood check`, `blood test`, `bench/test_safety.py` |
| F-07 | Medium (Perf/Memory) | `packages/git_core/midx.blood` cloned the entire multi-pack-index byte buffer on every loop iteration (`raw.clone()`). | Passing owned clone to `std.bytes.load_u64_be`/`load_u32_be`. | Passed borrowed `raw` directly; eliminated loop allocations. | `blood lint` (0 `clone_in_loop`), `blood test` |
| F-08 | Release Blocker (O1/O2/O4/O5/O6) | Missing OSS release docs, single release-check script, safety/concurrency suite, CI workflow, and source packaging script. | Phase 0 release hardening was planned (`docs/plans/2026-12-29-002-oss-release-plan.md`) but not yet executed. | Added all O1 docs, `scripts/release-check.py`, `bench/test_safety.py`, `.github/workflows/ci.yml`, and `scripts/package-release.sh`. | `python3 scripts/release-check.py` + `scripts/package-release.sh` |
| F-09 | Release Hygiene | Unused 9.6 MB `showcase/assets/launch-poster.png` existed alongside the 185 KB `launch-poster.jpg` actually referenced by HTML. | Leftover intermediate export from poster rendering. | Removed `launch-poster.png` before commit; verified zero missing references in `showcase/index.html`. | HTML ref check |

## Remaining Known Gaps (Explicitly Documented, Not Hidden)

| ID | Area | Status | Reason / Plan |
|---|---|---|---|
| G-01 | HTTPS transport | Unsupported (exits with explicit error) | Blood 0.0.23 std lacks TLS 1.3 + X.509 verification (`docs/blood-gaps.md`); tracked as Phase 1 O9. |
| G-02 | SSH transport | Unsupported | Tracked post-v0.1.0. |
| G-03 | 6 partial + 4 deferred commands | Documented in `docs/parity/command-matrix.md` and `README.md` | Tracked as Phase 1 O10; unsupported flags/commands exit 129. |
| G-04 | Remote CI execution (Gate G9) | Workflow written (`.github/workflows/ci.yml`), **not yet run** | No git remote configured; will run automatically on first push after human approval (O8). |
| G-05 | Cross-platform builds | macOS arm64 verified only | Linux CI job defined in `.github/workflows/ci.yml`; Windows unsupported in v0.1.0. |
