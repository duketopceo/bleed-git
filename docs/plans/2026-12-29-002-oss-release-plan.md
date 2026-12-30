---
title: Bleed-Git v0.1.0 open-source release - Plan
type: feat
date: 2026-12-29
artifact_contract: ce-unified-plan/v1
artifact_readiness: implementation-ready
execution: code
product_contract_source: ce-plan-bootstrap
---

# Bleed-Git v0.1.0 open-source release - Plan

## Goal Capsule

- **Objective:** Publish `bleed-git` as an MIT-licensed, reproducible, experimental developer preview of Git in pure Blood.
- **Authority:** Release requirements R1–R12 and gates G0–G10 govern scope. Product behavior remains owned by the U1–U16 plan.
- **Deliverable:** A verified v0.1.0 tag, source archive, checksums, release notes, complete user/contributor docs, CI, safety evidence, and launch assets.
- **Positioning:** Experimental clean-room engine, not a production replacement for stock Git. The HTTPS gap and partial commands stay visible.
- **Execution profile:** Finish Phase 0 hardening before the public tag. Phase 1 is post-release usability work.
- **Stop conditions:** Stop the release on any data-safety failure, failing R12 case, missing license, failed lint gate, or unverified public claim.
- **Tail ownership:** A human approves public repository creation, tag publication, and announcement. No remote exists today.

---

## Product Contract

### Summary

`bleed-git` is a Git engine and CLI written in Blood 0.0.23 with no FFI, shims, or stock Git binary. Its compatibility target is stock Git 2.56.1.

The implementation phase is complete through U16. The open-source phase is not. This plan turns the current local result into a release that a stranger can build, test, evaluate, and challenge.

### Current Position

Executed on 2026-12-29 from the clean U16 worktree:

| Signal | Result | Evidence |
|---|---|---|
| Blood build | Pass, exit 0 | `~/.blood/bin/blood build packages/git_cli/main.blood -o bin/git` |
| Blood workspace check | Pass, exit 0 | `~/.blood/bin/blood check` |
| Blood tests | 174 passed, 0 failed, 0 skipped | `~/.blood/bin/blood test` |
| Python harness tests | 12 tests, OK | `python3 -m unittest bench/test_parity.py` |
| Blood lint | **Open**, exit 1 | 3,132 output lines; includes warnings and advice, including `unused_needs`, `needless_clone`, and `clone_in_loop` |
| Functional parity | 21 of 21 cases, exit 0 | U16 parity run; rerun from `bench/parity.py` before tagging |
| R12 benchmark gate | 21 of 21 cases pass wall time and peak RSS | `bench/results/parity-blood.json` vs `baseline-stock-git.json` |
| Command surface | 152 names: 142 implemented, 6 partial, 4 deferred | `docs/parity/command-matrix.md` |
| Source size | 196 `.blood` files, 44,423 lines, 3 packages | `packages/git_core`, `packages/git_cli`, `packages/git_ext` |
| Remote | None configured | Local repository only |

Committed benchmark facts:

- Host: Apple M1 Max, macOS-27.0-arm64, 5 measured runs after 1 warmup run.
- Blood binary: 4,096,112 bytes. Stock Git 2.56.1 binary: 3,759,072 bytes, plus an 18,341,888-byte exec directory.
- Geomean per-case speedup: 1.534x. Aggregate median-time ratio: 1.603x.
- Fastest relative case: `repack_all_medium` at 3.040x. Weakest: `status_clean_medium` at 1.040x.
- Smallest peak-RSS margin: 1.4 MiB on `clone_git_daemon_medium` (16.3 vs 17.7 MiB).
- Peak Blood RSS across all cases: 16.3 MiB.

These numbers are host-specific. They must never be presented as universal performance claims.

### Problem Frame

A public launch creates three risks that the U1–U16 tests do not close:

1. **Expectation risk.** A reader sees "full Git in Blood" and assumes HTTPS, every edge-case merge, and production safety are ready. That would be false.
2. **Reproducibility risk.** The build depends on pre-alpha Blood 0.0.23. A new user needs pinned setup steps and a single verification command.
3. **Maintenance risk.** There is no remote, CI, contribution guide, security policy, or release artifact yet. A public tag without those makes maintenance expensive.

The launch film and local showcase already exist in `showcase/`. They amplify whatever the repository honestly says. The README, docs, and release notes must lead the message.

### Requirements

**Positioning and scope**

- R1. v0.1.0 is labeled an experimental developer preview in the README, release notes, and package description.
- R2. README and release notes state that HTTPS is unsupported because Blood 0.0.23 lacks the required TLS/X.509 stack.
- R3. Partial and deferred commands remain labeled as such. Unsupported flags continue to exit 129.
- R4. v0.1.0 makes no claim of drop-in production replacement, GitHub compatibility, SSH transport, Windows support, or cross-host benchmark superiority.

**Documentation and licensing**

- R5. MIT covers the project code. Bundled showcase fonts ship under OFL with their license texts. No system font files are committed.
- R6. The repository includes install/build steps, architecture, compatibility matrix, benchmark method, security policy, contribution guide, changelog, and release notes.
- R7. Install instructions pin Blood 0.0.23 and show the exact build command plus `./bin/git --version` output.
- R8. Every public numeric claim points to a committed artifact or a reproducible command.

**Verification and safety**

- R9. One release-check entry point runs build, check, Blood tests, Python tests, lint, functional parity, and artifact checks.
- R10. `blood lint` exits 0 through code fixes or an explicit, reviewed `blood-lint.json` policy. An unexplained exit 1 blocks the tag.
- R11. A destructive-command and concurrency suite proves lock and atomic-rename behavior against stock Git 2.56.1. Stock `git fsck --full` stays clean.
- R12. R12 is rerun on the release commit on the reference host, and new JSON replaces the old evidence if sources changed.

**Release and launch**

- R13. Release artifacts are source-first: tagged source archive, checksums, and release notes. A prebuilt binary ships only after build and test pass on that exact platform.
- R14. CI runs correctness gates on pushes and pull requests once a remote exists. Performance is measured on a pinned reference host.
- R15. Launch assets include the 16.8 s film, poster, and local showcase. The dashboard builds its data from committed benchmark and matrix files.
- R16. A human approves public repository creation, the public tag, and the launch announcement.

### Scope Boundaries

**Before v0.1.0**

- Docs, lint, release-check, CI definition, safety suite, packaging, claims audit, license notices, and verified launch assets.
- Honest experimental labeling with documented gaps.

**After v0.1.0**

- Blood-native TLS 1.3 and X.509 verification for HTTPS.
- Edge-case completion for `cherry-pick`, `merge`, `pull`, `rebase`, `revert`, and `submodule--helper`.
- SSH, protocol v0/v1 compatibility, pack bitmaps, cross-platform CI, and package-manager distribution.
- Forge features, Git LFS, hosted services, and GitHub-specific APIs remain out of scope.

### Success Criteria

- A new user can clone, install Blood 0.0.23, build, and run the verification command from the README.
- All mandatory release gates pass on the tagged commit.
- The README's first screen makes the scope, license, and limitations clear.
- The showcase opens offline, states only measured facts, and passes desktop/mobile accessibility checks.
- Release notes list known limits and link the committed evidence.
- No push or public tag happens without explicit human approval.

---

## Planning Contract

### Key Technical Decisions

- KTD1. Ship v0.1.0 as an experimental preview rather than block on HTTPS. Blood std lacks TLS 1.3, X.509, and RSA/ECDSA verification; a release cannot hide that gap. Governs R1–R4.
- KTD2. Keep correctness and performance separate. CI gates functionality; R12 runs on the pinned Apple M1 Max reference host and publishes the host with every number. Governs R8, R12, R14.
- KTD3. Source-first artifacts. Prebuilt binaries are optional and require an executed build/test record for that platform. Governs R13.
- KTD4. One release-check interface. Local runs and CI call the same deterministic checks. Governs R9–R11.
- KTD5. Lint is a gate, not noise. Fix warnings or commit a narrow allowlist with rationale. Governs R10.
- KTD6. Safety evidence outranks launch polish. A green video with unsafe ref updates is a failed release. Governs R11.
- KTD7. Generated showcase data has one source of truth: committed benchmark JSON and command matrix. Governs R8, R15.
- KTD8. Open font licenses cover shipped showcase assets. Render-only system fonts in video output are not redistributed. Governs R5, R15.

### Release Phases

#### Phase 0 — Release hardening

Do not tag until O1–O8 pass.

| Unit | Title | Deliverables | Depends on | Exit |
|---|---|---|---|---|
| O1 | Positioning and user docs | README rewrite, `docs/install.md`, `docs/compatibility.md`, `docs/architecture.md`, `docs/benchmark-method.md`, `CHANGELOG.md`, `CONTRIBUTING.md`, `SECURITY.md` | none | A new user can build and understand limits without reading source |
| O2 | Release-check gate | `scripts/release-check.sh` or Python equivalent; stable pass/fail output; exit 0 only when mandatory gates pass | O1 | One command reproduces build, check, tests, lint, parity, and artifact checks |
| O3 | Lint policy and cleanup | Remove high-volume `unused_needs`, `needless_clone`, and `clone_in_loop` issues; add narrow `blood-lint.json` allowlist only with rationale | none | `blood lint` exits 0 on the tagged commit |
| O4 | Safety and concurrency suite | Lock/rename tests, concurrent ref/index update tests, destructive flow fixtures, stock `fsck --full` checks | O2 | Suite passes and leaves stock-clean repositories |
| O5 | CI definition | GitHub Actions workflow pinned to Blood 0.0.23; correctness gates on push and PR | O2, O4 | Workflow runs green after remote creation; no claim before then |
| O6 | Packaging | Source archive script, SHA-256 sums, optional darwin-arm64 binary only after verified build/test, release notes | O2–O5 | Archive rebuild reproduces tagged commit; checksums verify |
| O7 | Launch assets and notices | Film, poster, showcase, font licenses, README showcase link, claims audit | O1, R15 | Every asset opens locally, links resolve, text and numbers match evidence |
| O8 | Publish v0.1.0 | Human approval, public repo, signed tag, release assets, announcement | O1–O7 | Public tag points to the verified commit; release notes match the archive |

#### Phase 1 — Post-release usability

| Unit | Title | Deliverables | Exit |
|---|---|---|---|
| O9 | HTTPS transport | Blood-native TLS 1.3 client, X.509 chain and hostname verification, RSA-PSS and ECDSA verification, HTTPS interop tests | HTTPS clone/fetch/push against a real remote; gap closed in `docs/blood-gaps.md` |
| O10 | Partial-command closure | Finish documented edge cases for the six partial commands | Command matrix updates and parity tests |
| O11 | Cross-platform CI | Linux runner build, test, parity; separate benchmark host policy | Green Linux CI; benchmark facts labeled by host |
| O12 | Distribution | Signed binaries or package formula after platform CI | Reproducible install path beyond building Blood 0.0.23 |

### Assumptions and Constraints

- A public remote will be created only after human approval. Current work stays local.
- Blood 0.0.23 is pinned. Upgrading Blood is a separate change with full gate reruns.
- Stock Git 2.56.1 remains the reference version for v0.1.0.
- The benchmark host is one Apple M1 Max. Results describe that host.
- A prebuilt binary is optional. Source remains the primary artifact.
- `blood lint` currently fails. It must be resolved before the tag.

### Risks and Mitigations

| Risk | Impact | Mitigation |
|---|---|---|
| Users read "full Git" as production-ready | Trust damage after first merge or missing HTTPS clone | Lead with experimental preview, limitations table, and known gaps |
| Lint cleanup changes behavior | New regressions late in release | Keep changes mechanical, rerun Blood tests, Python tests, parity, and safety suite |
| Safety bugs corrupt refs, indexes, or worktrees | Data loss and severe reputational harm | O4 blocks release; fuzz concurrent writers; run stock fsck after every fixture |
| Benchmark numbers drift or overgeneralize | Misleading launch claims | Re-run on release commit; publish host, run count, JSON, and exact ratios |
| CI is written but never executed | False green signal | Do not claim CI success until a real remote run completes |
| Launch video font rights unclear | Takedown or license criticism | Keep font files out of repo; use OFL fonts for shipped HTML; audit media rights before announcement |
| Prebuilt binary fails on other machines | User cannot run binary | Publish source first; build artifacts only on verified target |

---

## Verification Contract

### Release Gates

| Gate | Command | Pass condition | Status on 2026-12-29 |
|---|---|---|---|
| G0 version | `./bin/git --version` | Prints `git version 2.56.1 (blood 0.0.23)` | Pass earlier build |
| G1 build | `~/.blood/bin/blood build packages/git_cli/main.blood -o bin/git` | Exit 0 | Pass |
| G2 check | `~/.blood/bin/blood check` | Exit 0 | Pass |
| G3 Blood tests | `~/.blood/bin/blood test` | 174 passed, 0 failed, 0 skipped | Pass |
| G4 Python tests | `python3 -m unittest bench/test_parity.py` | All tests OK | Pass, 12 tests |
| G5 lint | `~/.blood/bin/blood lint` | Exit 0 | **Open**, exit 1 |
| G6 parity | `python3 bench/parity.py --impl blood --binary ./bin/git --check --all` | All 21 cases exit 0 | Pass in U16 run; rerun before tag |
| G7 R12 | `python3 bench/parity.py --impl blood --binary ./bin/git --compare bench/results/baseline-stock-git.json` | Every case at or below stock median wall time and peak RSS; same host | Pass in committed JSON; rerun release commit |
| G8 safety | New O4 suite | All destructive, lock, and concurrency checks pass; stock fsck clean | Planned |
| G9 CI | Remote workflow run | Correctness jobs green | Planned; remote absent |
| G10 claims and license audit | Manual plus generated checks | README, film, dashboard, release notes match evidence; licenses present | In progress; showcase and plan exist |

### Required Validation Order

1. Build from a clean checkout with pinned Blood 0.0.23.
2. Run check and Blood tests.
3. Run Python harness tests.
4. Run lint and require exit 0.
5. Run all 21 functional parity cases.
6. Run safety and concurrency suite.
7. Run R12 on the reference host and commit the new JSON if source changed.
8. Regenerate showcase data and confirm displayed numbers match committed JSON.
9. Render and inspect media, then verify metadata and loudness.
10. Only then request approval to create the public tag.

### Media Verification

| Check | Required result |
|---|---|
| Video stream | H.264, 1920x1080, 60 fps, 1,008 frames, 16.8 s |
| Audio stream | AAC stereo, 48 kHz, 16.8 s, about -14 LUFS |
| Decode | All frames decode; no unintended black segments |
| Film review | All seven scenes checked for clipping, overlap, and legibility |
| Poster | 1920x1080 JPEG present and loads offline |
| Dashboard | Desktop and 390x844 mobile views pass with no overflow; keyboard flow and contrast checked |
| Fonts | Bundled OFL files and licenses present; no system font files copied |

---

## Definition of Done

v0.1.0 is ready to tag when:

- All Phase 0 units O1–O7 pass.
- Gates G0–G10 are pass or explicitly marked "post-remote" with a human decision recorded.
- `blood lint` exits 0 or has an approved, narrow policy committed with rationale.
- Safety and concurrency tests pass against stock Git 2.56.1.
- README and release notes lead with experimental status and known limits.
- Benchmark JSON and showcase data are regenerated from the tagged commit.
- MIT and OFL license obligations are satisfied.
- The film, poster, and showcase load locally and make no unverified claims.
- A human has approved public repository creation, tag, and announcement.

---

## Appendix A — Current Evidence Snapshot

Captured on 2026-12-29 before any showcase commit:

```text
~/.blood/bin/blood check   -> exit 0, "ok: check"
~/.blood/bin/blood test    -> exit 0, passed=174 failed=0 skipped=0
python3 -m unittest bench/test_parity.py -> Ran 12 tests, OK
~/.blood/bin/blood lint    -> exit 1, 3132 lines of warnings and advice
```

Benchmark comparison from committed JSON:

```text
cases: 21
Blood total median ms: 2592.35
Stock total median ms: 4156.44
Aggregate ratio: 1.603x
Geomean per-case speedup: 1.534x
Minimum speedup: 1.040x (status_clean_medium)
Maximum speedup: 3.040x (repack_all_medium)
Smallest RSS margin: 1.4 MiB (clone_git_daemon_medium)
```

Command surface from `docs/parity/command-matrix.md`:

```text
152 names total
142 Implemented
6 Partial: cherry-pick, merge, pull, rebase, revert, submodule--helper
4 Deferred: remote-ext, remote-fd, upload-archive, upload-archive--writer
```

Showcase assets in this working tree:

```text
showcase/index.html
showcase/styles.css
showcase/app.js
showcase/data.js
showcase/assets/bleed-git-launch.mp4     16.8 s, 1920x1080, 60 fps, stereo AAC
showcase/assets/launch-poster.jpg
showcase/film/bleed-git-launch.json
showcase/film/build_launch.py
showcase/film/launch-audio.wav
```

No remote is configured. No push, PR, or public tag has been created.
