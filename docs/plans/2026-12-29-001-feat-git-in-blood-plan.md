---
title: git in Blood: a git-compatible engine written in Blood - Plan
type: feat
date: 2026-12-29
artifact_contract: ce-unified-plan/v1
artifact_readiness: implementation-ready
execution: code
product_contract_source: ce-plan-bootstrap
---

# git in Blood: a git-compatible engine written in Blood - Plan

## Goal Capsule

- **Objective:** Reimplement the git engine and its builtin commands in pure Blood, measured against stock git 2.56.1 on a committed benchmark harness.
- **Authority:** Product behavior is owned by R1–R19; implementation mechanism by KTD1–KTD15; units override neither.
- **Deliverable:** One native `git` binary with a 149-name builtin command surface, plus `submodule`, `daemon`, and `http-backend` entry points stock git ships outside the builtin list.
- **Execution profile:** Sequential units U1–U16 in dependency order; functional parity gates every optimization.
- **Stop conditions:** A unit stops when it needs a primitive Blood 0.0.23 std lacks; record the gap per R7.
- **Tail ownership:** Sign-off comes from the Verification Contract and Definition of Done, not from unit completion.

---

## Product Contract

### Summary

Build git in Blood: a git-compatible repository engine and command-line tool written in pure Blood on the standard library. The work starts by committing a reproducible benchmark of stock git 2.56.1. Each Blood unit then must match stock behavior and baseline performance before the next unit lands. Full parity means the builtin command surface (`git --list-cmds=builtins`, 149 names on stock git 2.56.1) and the on-disk formats those commands produce.

### Problem Frame

Git is the substrate for everything else, and stock git is large. The git v2.56.0 source tree holds 396,333 lines of C across 641 files; the installed Homebrew git 2.56.1 exposes a 3,759,072-byte binary plus an 18,341,888-byte exec-path directory. Replacing it means replacing object storage, pack compression, the index, refs, merge, and three transports.

The alternatives considered were not engines. Gitea is a web forge written mostly in Go that shells out to the git binary for repository work. Grok Build Origin is a closed hosted product. Neither replaces git, so neither removes the dependency being tested. Rewriting raw git in Blood is the option that puts a pre-alpha systems language against a real systems workload.

### Requirements

**Target and compatibility**

- R1. The product is a git engine and CLI, not a forge or hosted service.
- R2. Repositories, refs, indexes, packs, and objects written by Blood must be read by stock git 2.56.1, and Blood must read what stock git writes.
- R3. Final parity covers all 149 names returned by stock git 2.56.1 `git --list-cmds=builtins`, plus the `submodule` script command, `daemon`, and `http-backend` that stock git ships outside the builtin list.
- R4. CLI behavior matches stock git 2.56.1: identical exit codes, byte-identical machine-readable output, semantically equivalent prose output, and stock global options including `-c`, `-C`, `--git-dir`, `--work-tree`, `--version`, `--help`, and pathspec magic switches.
- R5. Baseline on-disk formats are SHA-1 repositories, loose zlib objects, pack v2 with idx v2, index v2, loose refs and packed-refs, and protocol v2 for fetch.

**Language and toolchain**

- R6. All product code is Blood 0.0.23 using only the Blood standard library, with no C shim, no FFI, and no runtime dependency on the stock git binary.
- R7. When a unit needs a primitive Blood 0.0.23 std lacks, record the gap in `docs/blood-gaps.md` and stop the dependent unit instead of adding a binding or shelling out.
- R8. Capabilities split by package: `git_core` declares `.Fs` only; `git_cli` adds `.Net`, `.Stdio`, `.Env`, `.Clock`, and `.Random`; `.Process` appears only in `git_ext`, introduced in U15.
- R9. `blood check`, `blood test`, and `blood lint` pass in the workspace at every unit boundary.

**Benchmark and performance**

- R10. A committed benchmark harness and stock-git baseline JSON exist before any Blood product code is written.
- R11. The same harness, environment, and case definitions measure both binaries, and each unit commits Blood results JSON in the same schema.
- R12. For every case, once it passes functional parity, Blood median wall time and peak RSS must each be at or below the stock baseline. No waivers.

**Transports**

- R13. Transports land in this order: local filesystem, `git://` protocol v2, then smart HTTP and HTTPS. SSH is deferred.
- R14. Each transport is tested in both directions against stock git: Blood client with stock server, and stock client with Blood server.

**Safety and integrity**

- R15. Ref, index, and object updates use lock files and atomic renames that remain safe beside a concurrent stock git process.
- R16. Commands refuse to overwrite untracked files or unmerged entries wherever stock git refuses, with the same exit codes.

**Delivery**

- R17. Units land in dependency order, and each unit's commit includes its tests, parity cases, and benchmark results.
- R18. Every unit leaves a runnable CLI with no stubbed commands.
- R19. `docs/parity/command-matrix.md` records implemented and deferred status per command and flag. Unimplemented flags exit 129 like unknown stock options and are never silently accepted.

### Scope Boundaries

In scope: everything in R1–R19.

Deferred to follow-up work:

- SSH transport, which needs a Blood-native SSH client.
- Pack reachability bitmaps and pack reuse heuristics.
- Windows host support.
- GitHub-specific APIs and server-side policy beyond the documented hook interface.
- `grep -P` and other pattern syntax outside BRE and ERE.

Outside the product's identity:

- Forge features such as issues, pull requests, web UI, and user management.
- Git LFS and other object-store extensions.
- A hosted service.

### Success Criteria

- `blood check`, `blood test`, and `blood lint` are green at every unit boundary.
- All 13 baseline cases pass functional parity under the Blood binary and meet R12.
- Every name in R3 appears in `docs/parity/command-matrix.md` as implemented or explicitly deferred.
- Stock `git fsck --full` reports no errors on repositories, packs, indexes, and refs created or mutated by Blood.

---

## Planning Contract

### Key Technical Decisions

- KTD1. The target is the git engine, not a forge. (session-settled: user-directed — chosen over Gitea and Grok Build Origin: Gitea is a forge that shells out to git and Origin is a closed hosted product, so neither replaces the git engine.) Governs R1.
- KTD2. Pure Blood on std only, with no C shim or FFI. (session-settled: user-approved — chosen over a thin FFI layer to zlib and libc: a rewrite that delegates its hot path to C is not git in Blood.) Governs R6–R9.
- KTD3. Interop is proven by two-way round trips against a pinned stock git 2.56.1. Golden outputs are generated by stock git, never hand-written. Governs R2 and R14.
- KTD4. Workspace layout is `packages/git_core` with `.Fs` and `packages/git_cli` with `.Fs .Net .Stdio .Env .Clock .Random`. U15 adds `packages/git_ext` with `.Process`. The pkt-line codec lives pure in `git_core`; sockets live in `git_cli`. Governs R8.
- KTD5. One harness, `bench/parity.py`, drives both implementations through an impl-agnostic binary descriptor and shared case modules, with `--impl`, `--binary`, and `--compare`. Governs R10–R12.
- KTD6. Parity gates performance. A case passes functional checks before optimization starts; inner-loop tuning uses `blood bench` and `blood profile --against`, and the exit signal is the harness JSON. Governs R12 and R17.
- KTD7. Object IDs are SHA-1 behind one OID module so U13 can parameterize 20-byte and 32-byte hashes. Governs R5.
- KTD8. Compression uses `std.compress.deflate`, `std.compress.gzip`, and `std.hash.crc32`. Pack framing is parsed in Blood over bounded buffers, never unbounded whole-pack reads. Governs R6 and pack memory under R12.
- KTD9. The index v2 module owns entry encoding, the stat cache, and the racy-git rule. `.gitignore` matching is one module shared by `add`, `status`, `clean`, and `check-ignore`. Governs R5 and R16 on the index side.
- KTD10. Fetch uses protocol v2 (`ls-refs`, `fetch`). Receive-pack keeps v0 framing (`report-status`, `side-band-64k`) because protocol v2 defines no push commands. Local transport runs in-process rather than spawning pack subprocesses. Governs R13 and R14.
- KTD11. Argument parsing is hand-written per command. Byte-identical machine-readable outputs cover `rev-parse`, `cat-file --batch` and `--batch-check`, `log --format`, `status --porcelain`, `ls-files`, `diff --name-status`, and `for-each-ref`. Exit codes follow stock conventions 0, 1, 128, and 129. `--version` prints `git version 2.56.1 (blood 0.0.23)`; parity compares the leading version token. Governs R4 and R19.
- KTD12. Every mutable file (refs, index, packed-refs, config, lock files) is written to a temp file, fsynced where stock git fsyncs, and renamed into place. Lock acquisition uses git's `.lock` naming and fails cleanly when another process holds the lock. Governs R15 and R16.
- KTD13. Three test layers: Blood unit tests in sibling `*_tests.blood` files, Python parity tests that diff Blood against stock git on generated fixtures, and benchmark cases. Fixtures pin author and committer identity and dates so generated commit OIDs equal stock git's. Governs R2 and R17.
- KTD14. Versions are pinned and recorded in every results JSON: stock git 2.56.1, Blood 0.0.23, Python 3.14.10, and the benchmark host Apple M1 Max, 32 GB, macOS arm64. Governs R10 and R11.
- KTD15. HTTP/1.1 client and server are written in Blood over `std.sys.Net`. TLS 1.3 is a Blood-native client on std.crypto primitives: X25519, HKDF-SHA256/384, and AES-GCM or ChaCha20-Poly1305. Certificate verification needs X.509 parsing plus RSA-PSS and ECDSA P-256/P-384, which std lacks. If verification cannot be written in Blood, HTTPS becomes a recorded gap under R7, plain HTTP remains shipped, and an https URL without verification never falls back silently. Governs R13.

### High-Level Technical Design

Component topology:

```mermaid
flowchart TB
  CLI["git_cli: argv, dispatch, cmds"] --> CORE["git_core: pure engine over std"]
  CLI --> NET["git_cli: tcp, http, tls, daemon"]
  CLI --> EXT["git_ext: process features, U15"]
  CORE --> OID["oid and hash"]
  CORE --> OBJ["loose objects"]
  CORE --> PACK["pack read, write, delta"]
  CORE --> IDX["index v2 and worktree"]
  CORE --> REFS["refs, config, locks"]
  CORE --> HIST["commit, tree, log, diff"]
  CORE --> MERGE["merge, rebase, sequencer"]
  CORE --> WIRE["pkt-line, protocol v2, pack protocol"]
  NET --> WIRE
  EXT --> CORE
  OBJ --> STD["Blood std: compress, hash, crypto, sys.Fs"]
  PACK --> STD
```

Fetch over `git://` with protocol v2:

```mermaid
sequenceDiagram
  participant C as git_cli fetch
  participant W as git_core wire
  participant S as stock upload-pack or Blood daemon
  C->>S: git-upload-pack request with version=2
  S-->>C: version 2 and capability list
  C->>S: ls-refs with symrefs, peel, unborn
  S-->>C: ref list
  C->>S: fetch want, have, done
  S-->>C: acknowledgments then packfile over sideband
  C->>C: index-pack, refs/remotes, FETCH_HEAD
```

Unit dependency graph:

```mermaid
flowchart TB
  U1["U1 harness"] --> U2["U2 workspace"]
  U2 --> U3["U3 objects"]
  U3 --> U4["U4 layout, config, refs"]
  U4 --> U5["U5 index, trees"]
  U4 --> U8["U8 pack read"]
  U5 --> U6["U6 worktree porcelain"]
  U6 --> U7["U7 commit, history, diff"]
  U7 --> U9["U9 pack write, maintenance"]
  U8 --> U9
  U9 --> U10["U10 git protocol"]
  U7 --> U10
  U9 --> U11["U11 push, smart HTTP"]
  U10 --> U11
  U7 --> U12["U12 merge family"]
  U8 --> U12
  U9 --> U13["U13 extended formats"]
  U12 --> U13
  U9 --> U14["U14 topology"]
  U12 --> U14
  U13 --> U15["U15 process integrations"]
  U14 --> U15
  U15 --> U16["U16 command sweep"]
```

Output structure:

```text
workspace.blood
README.md
docs/plans/
docs/blood-gaps.md
docs/parity/command-matrix.md
bench/parity.py
bench/baseline.py
bench/fixtures.py
bench/test_parity.py
bench/cases/          core, objects, porcelain, packs, transport, maintenance, merge modules
bench/results/        baseline-stock-git.json, blood-<unit>.json
packages/git_core/    oid, object, loose, index, tree, refs, config, diff, commit, merge, pack, wire modules
packages/git_cli/     main, dispatch, args, output, error, cmds/, net/, http, tls
packages/git_ext/     hooks, editor, pager, credentials, aliases; added in U15
```

### Assumptions and Constraints

- Stock git 2.56.1 installed by Homebrew is the behavioral reference; behavior changes in other git releases are out of scope.
- Repositories under test use SHA-1 and default configuration until U13 adds SHA-256, reftable, and related extensions.
- Blood 0.0.23 is pre-alpha (toolchain reports `blood 0.0.23 (#d1b78d0b, store vintage #ce5d0f30)`). It has no imports, no `dyn`, no associated types, no generic trait methods, no `Map.iter()` or `Vec.iter()`, no `String` or `Substring` types, no arithmetic overloads, no `as`, and no `/* */` comments. Code uses full std paths, `str`, `std.bytes.Bytes`, `region`, `recur`, and totality `requires` clauses.
- Blood std 0.0.23 has no HTTP, TLS, or regex modules, and no RSA or ECDSA verification primitives. It does have TCP sockets, filesystem calls, zlib/deflate/gzip, CRC-32, SHA-1/SHA-256/SHA-384/SHA-512, AES-GCM, ChaCha20-Poly1305, X25519, Ed25519, HKDF, HMAC, JSON, URL, MIME, base32/hex/percent, and time.
- Python 3.14.10 is a development-only dependency for the harness and parity tests; the product binary never needs it.
- Benchmarks run on one host with `GIT_CONFIG_GLOBAL=/dev/null`, `GIT_CONFIG_NOSYSTEM=1`, fixed author and committer identity and dates, `LC_ALL=C`, one warmup run, five measured runs, median reporting, and peak RSS from `/usr/bin/time -l`.

### Risks & Dependencies

| Risk | Impact | Mitigation |
|---|---|---|
| Blood 0.0.23 is pre-alpha and std lacks HTTP, TLS, regex, RSA, and ECDSA | A unit stops under R7 and parity slips | Record gaps in `docs/blood-gaps.md`; order units so gaps surface early (U11, U16); ship plain HTTP before HTTPS |
| R12 is strict on inflate and deflate cases while stock git links tuned C zlib | Parity passes but the performance gate fails | Profile with `blood profile --against`; word-at-a-time or SIMD kernels via `std.simd`; bounded buffers; optimize only after parity |
| 149 builtin names and 396,333 lines of C is multi-year scope | Long-tail commands starve core quality | Phased order from plumbing to porcelain to packs to transport to merge to sweep; command matrix shows progress honestly |
| Repository engine bugs can corrupt user data | Data loss | KTD12 locks and atomic renames; stock `git fsck --full` and `git verify-pack` on Blood output; two-way fixture tests |
| Benchmark noise from daemon startup, page cache, or background load | False pass or fail | Fixed environment, warmup, median of five, same host, all runs retained in JSON |
| HTTPS certificate verification needs X.509 plus RSA-PSS and ECDSA P-256/P-384 written in Blood | HTTPS parity stalls | KTD15; plain HTTP via stock `http-backend` CGI shape ships first; gap recorded under R7 if verification proves infeasible |
| Protocol v2-only fetch excludes pre-2.26 servers | Interop gap | v0 and v1 fetch deferred and recorded in the command matrix; version 2 is stock default since git 2.26 |
| Python harness is a development-only dependency and RSS fields differ on macOS and Linux | Harness misreads | Harness normalizes RSS to bytes per platform; parser unit tests cover both formats |

---

## Implementation Units

| Unit | Title | Files touched | Depends on |
|---|---|---|---|
| U1 | Parity benchmark harness | `bench/parity.py`, `bench/cases/`, `bench/test_parity.py` | none |
| U2 | Blood workspace and CLI skeleton | `workspace.blood`, `packages/git_core/package.blood`, `packages/git_cli/` | U1 |
| U3 | Object store | `packages/git_core/{oid,object,loose,zlib}.blood`, `cmds/{hash_object,cat_file,unpack_file}.blood` | U2 |
| U4 | Layout, config, refs | `packages/git_core/{repo,config,refs,lockfile}.blood`, `cmds/{init,rev_parse,update_ref,show_ref,for_each_ref,config,var}.blood` | U3 |
| U5 | Index v2 and trees | `packages/git_core/{index,tree}.blood`, `cmds/{ls_files,update_index,write_tree,read_tree,mktree,ls_tree}.blood` | U4 |
| U6 | Worktree porcelain | `packages/git_core/{ignore,pathspec,status,rename}.blood`, `cmds/{add,status,rm,mv,clean,check_ignore}.blood` | U5 |
| U7 | Commit, history, diff, branches | `packages/git_core/{commit,revwalk,diff,myers,checkout,reset}.blood`, `cmds/{commit,log,diff,branch,tag,checkout,reset}.blood` | U6 |
| U8 | Pack reader and index-pack | `packages/git_core/{pack_read,pack_index,delta}.blood`, `cmds/{index_pack,verify_pack,unpack_objects}.blood` | U4 |
| U9 | Pack writer and maintenance | `packages/git_core/{pack_write,delta_search,fsck,gc}.blood`, `cmds/{pack_objects,repack,gc,fsck,pack_refs}.blood` | U7, U8 |
| U10 | git:// protocol v2 and daemon | `packages/git_core/{pkt_line,protocol_v2}.blood`, `cmds/{fetch,clone,upload_pack,ls_remote,daemon}.blood` | U7, U9 |
| U11 | Push, receive-pack, smart HTTP(S) | `packages/git_cli/{http_client,http_server,tls_client}.blood`, `cmds/{push,send_pack,receive_pack,http_backend}.blood` | U10, U9 |
| U12 | Merge family and patch flow | `packages/git_core/{merge,rebase,stash,apply,conflict}.blood`, `cmds/{merge,rebase,cherry_pick,revert,stash,pull,apply,am}.blood` | U7, U8 |
| U13 | Extended formats and ref backends | `packages/git_core/{oid256,commit_graph,midx,bundle,promisor}.blood`, `reftable/` | U9, U12 |
| U14 | Submodules, worktrees, sparse checkout | `packages/git_core/{submodule,worktree,sparse,fsmonitor}.blood`, `cmds/{submodule,worktree,sparse_checkout}.blood` | U12, U9 |
| U15 | Process integrations | `packages/git_ext/`, `cmds/{hook,credential,help,remote,difftool}.blood` | U13, U14 |
| U16 | Remaining command sweep | `packages/git_core/{regex,attributes,blame,bisect,notes,archive}.blood`, remaining `cmds/` | U15 |

### U1. Parity benchmark harness

- **Goal:** Give every later unit one harness that runs the baseline cases against any binary, checks functional parity, and compares performance to the committed stock JSON.
- **Requirements:** R10, R11, R12; KTD5, KTD13, KTD14.
- **Dependencies:** none.
- **Files:** `bench/parity.py`, `bench/fixtures.py`, `bench/cases/__init__.py`, `bench/cases/core.py`, `bench/cases/objects.py`, `bench/cases/porcelain.py`, `bench/cases/packs.py`, `bench/cases/transport.py`, `bench/cases/maintenance.py`, `bench/test_parity.py`, `bench/results/baseline-stock-git.json`.
- **Approach:** Port the 13 cases in `bench/baseline.py` into impl-agnostic case modules that receive a binary descriptor instead of a hardcoded git path. `bench/baseline.py` stays as provenance for the first stock baseline. The CLI accepts `--impl stock|blood`, `--binary PATH`, `--server-binary PATH`, `--compare BASELINE_JSON`, `--runs`, `--warmup`, and `--json OUT`. Case modules cover the 13 existing cases; transport cases select client and server binaries independently so stock and Blood servers can both be exercised. `--check` runs functional parity assertions, and comparison exits nonzero when any case median or peak RSS exceeds the baseline, printing a per-case table. RSS is normalized to bytes from `/usr/bin/time -l` on macOS and `/usr/bin/time -v` on Linux. Fixtures pin identity and dates per KTD13.
- **Patterns to follow:** `bench/baseline.py` fixed environment dictionary, median helper, `/usr/bin/time` RSS parsing, daemon startup with random port and `--base-path`, and the cleanup helper that deletes pushed refs before reading facts.
- **Test scenarios:**
  - Stock git compared to its own baseline exits 0.
  - A wrapper binary that sleeps 50 ms per call fails the median gate.
  - A wrapper that reports higher RSS fails the RSS gate.
  - Two clean fixture regenerations produce identical commit OIDs equal to stock git's.
  - A stub binary that exits 1 on `status --porcelain` fails the functional check.
- **Verification:** `python3 -m unittest bench/test_parity.py`; `python3 bench/parity.py --impl stock --compare bench/results/baseline-stock-git.json` exits 0.

### U2. Blood workspace and CLI skeleton

- **Goal:** A Blood workspace that builds one binary and dispatches commands with stock-compatible global options and exit codes.
- **Requirements:** R1, R4, R6, R8, R9, R18; KTD1, KTD4, KTD11, KTD14.
- **Dependencies:** U1.
- **Files:** `workspace.blood`, `packages/git_core/package.blood`, `packages/git_core/version.blood`, `packages/git_cli/package.blood`, `packages/git_cli/main.blood`, `packages/git_cli/dispatch.blood`, `packages/git_cli/args.blood`, `packages/git_cli/output.blood`, `packages/git_cli/error.blood`, `packages/git_cli/*_tests.blood`, `docs/blood-gaps.md`, `README.md`.
- **Approach:** Create a Blood workspace with members `packages/git_core` and `packages/git_cli`. `git_core` declares `.Fs`; `git_cli` declares `.Fs .Net .Stdio .Env .Clock .Random`. An error enum maps failures to stock exit codes 0, 1, 128, and 129. Global options `-c`, `-C`, `--git-dir`, `--work-tree`, `--version`, `--help`, and pathspec magic parse before the subcommand. An unknown global option exits 129 with usage on stderr; an unknown subcommand exits 1 with stock's message. Dispatch returns not-implemented for names absent from the table. `docs/blood-gaps.md` opens with a header and a gap format recording the gap, std signature evidence, and affected units. `README.md` documents build, test, and bench commands.
- **Patterns to follow:** The Keep Receipts `compact_core` Blood package layout: one `package.blood`, namespace per module, severity error enum, sibling `*_tests.blood` files, Python parity and bench scripts, and a parity status document.
- **Test scenarios:**
  - `--version` prints `git version 2.56.1 (blood 0.0.23)`.
  - Unknown global option exits 129; unknown subcommand exits 1.
  - `-C dir` updates the effective working directory before dispatch without process chdir.
  - `-c key=value` is visible to later config reads.
  - A command absent from the dispatch table exits 129 and names the command.
- **Verification:** `blood check`, `blood test`, and `blood lint` pass in the workspace; `blood build packages/git_cli/main.blood -o bin/git`; `./bin/git --version`.

### U3. Object store

- **Goal:** Read and write SHA-1 loose objects with stock-identical bytes, and implement the object-level plumbing commands.
- **Requirements:** R2, R4, R5, R6, R7, R12, R14; KTD2, KTD3, KTD7, KTD8, KTD11, KTD12.
- **Dependencies:** U2.
- **Files:** `packages/git_core/oid.blood`, `packages/git_core/hash.blood`, `packages/git_core/object.blood`, `packages/git_core/loose.blood`, `packages/git_core/zlib.blood`, `packages/git_cli/cmds/hash_object.blood`, `packages/git_cli/cmds/cat_file.blood`, `packages/git_cli/cmds/unpack_file.blood`, sibling tests, `bench/cases/objects.py`.
- **Approach:** One OID module hashes through `std.crypto.sha1` and formats 40-hex IDs. The object codec writes `<type> <size>\0` plus payload and compresses with `std.compress.deflate`. Loose writes go to a temp name under `objects/xx/`, then rename and chmod 0444 per KTD12. Reads inflate with bounded scratch, verify stored size, and verify the SHA-1. `hash-object` supports `-t`, `-w`, `--stdin`, and `--stdin-paths`. `cat-file` supports `-t`, `-s`, `-e`, `-p`, `--batch`, `--batch-check`, `--batch-all-objects`, `-z`, and the atoms `%(objectname)`, `%(objecttype)`, `%(objectsize)`, and `%(rest)`. Packed object access arrives in U8; until then a packed object reports a clear exit-128 error and the command matrix marks packed storage as pending U8.
- **Patterns to follow:** `std.sys.Fs` read, write, stat, and rename calls; `std.compress.deflate` inflate and deflate scratch APIs; Keep Receipts error enum propagation.
- **Test scenarios:**
  - Empty blob hashes to `e69de29bb2d1d6434b8b29ae775ad8c2e48c5391`.
  - Blob, tree, and commit round trips equal stock bytes exactly.
  - Stock `cat-file -p` reads Blood-written loose objects.
  - Blood `cat-file -p` on a stock fixture is byte-identical, including tree formatting.
  - A corrupt zlib stream or size mismatch exits 128.
  - `--batch-check` atom output is byte-identical to stock.
  - `hash_object_all_medium`, `cat_file_check_all_medium`, and `cat_file_full_inflate_all_medium` reach functional parity and meet R12.
- **Verification:** `blood test`; `python3 -m unittest bench/test_parity.py`; harness run for the three object cases.

### U4. Repository layout, config, and refs

- **Goal:** Initialize and discover repositories, read stock config files, and read and write loose refs, packed-refs, and reflogs under locks.
- **Requirements:** R2, R4, R5, R15, R18; KTD7, KTD11, KTD12.
- **Dependencies:** U3.
- **Files:** `packages/git_core/repo.blood`, `packages/git_core/discover.blood`, `packages/git_core/config.blood`, `packages/git_core/refs.blood`, `packages/git_core/refname.blood`, `packages/git_core/lockfile.blood`, `packages/git_core/reflog.blood`, `packages/git_core/packed_refs.blood`, `packages/git_cli/cmds/init.blood`, `packages/git_cli/cmds/rev_parse.blood`, `packages/git_cli/cmds/update_ref.blood`, `packages/git_cli/cmds/show_ref.blood`, `packages/git_cli/cmds/for_each_ref.blood`, `packages/git_cli/cmds/symbolic_ref.blood`, `packages/git_cli/cmds/config.blood`, `packages/git_cli/cmds/var.blood`, `packages/git_cli/cmds/check_ref_format.blood`, `packages/git_cli/cmds/repo.blood`, sibling tests.
- **Approach:** Discovery walks upward for a `.git` directory or `gitdir:` pointer file and honors `GIT_DIR`, `GIT_WORK_TREE`, `--git-dir`, and `--work-tree`. `init` creates the stock layout with `-b`, `--bare`, and `--shared`; hook samples are deferred to U15 and recorded in the matrix. The config parser handles sections, subsections, quoting, escapes, and value normalization; `include.path` waits for U15. `config` supports get, set, unset, list, and `--type=bool|int|path`. Ref handling covers loose refs, symbolic refs, `packed-refs` with peeled lines, reflog append on update, and `update-ref` transactions using `.lock` files per KTD12. `show-ref`, `for-each-ref`, and `symbolic-ref` support the baseline atoms and flags. `rev-parse` resolves names, abbreviated OIDs, `--verify`, `--abbrev-ref`, `--short`, `--symbolic`, `--git-dir`, `--show-toplevel`, `--is-inside-work-tree`, and `--is-bare-repository`; revision operators wait for U7. `var` prints repository variables stock exposes; `check-ref-format` and `repo` match stock.
- **Patterns to follow:** KTD12 lock-and-rename; stock ref name validation rules; stock config quoting rules.
- **Test scenarios:**
  - `init -b main` creates the same baseline layout as stock (everything except hook samples).
  - `symbolic-ref HEAD refs/heads/main` is readable by stock git, and reflog lines written by Blood parse in stock `git log -g`.
  - A second `update-ref` while a lock is held fails with stock's message and exit code.
  - `rev-parse` output on a stock repo with branches and tags is byte-identical.
  - `for-each-ref` atoms match stock output byte-for-byte.
  - `config --type=bool` matches stock for true, false, yes, no, on, off, 1, and 0.
  - `packed-refs` written by Blood is read by stock, including peeled tag lines.
- **Verification:** `blood test`; parity tests; stock git reads Blood refs and Blood reads stock refs.

### U5. Index v2 and trees

- **Goal:** Read, write, and query the index v2 and tree objects with stock-identical bytes.
- **Requirements:** R2, R4, R5, R15, R18; KTD9, KTD11, KTD12.
- **Dependencies:** U4.
- **Files:** `packages/git_core/index.blood`, `packages/git_core/index_entry.blood`, `packages/git_core/stat_cache.blood`, `packages/git_core/tree.blood`, `packages/git_core/tree_builder.blood`, `packages/git_cli/cmds/ls_files.blood`, `packages/git_cli/cmds/update_index.blood`, `packages/git_cli/cmds/write_tree.blood`, `packages/git_cli/cmds/read_tree.blood`, `packages/git_cli/cmds/mktree.blood`, `packages/git_cli/cmds/ls_tree.blood`, sibling tests.
- **Approach:** The index module encodes DIRC version 2: header, 62-byte entries, path padding to eight-byte boundaries, stage entries, and trailing SHA-1 checksum. The stat cache refreshes through `std.sys.Fs.stat` and applies the racy-git rule from KTD9. Tree encoding sorts entries treating trees as name plus slash; `write-tree` recurses the index into nested trees and fails on unmerged entries with stock's exit code and message. `read-tree` loads a single tree; `mktree` reads `ls-tree` format lines. `ls-files` supports `-s`, `--stage`, `-z`, `--cached`, and `--full-name`. `update-index` supports `--add`, `--remove`, `--cacheinfo`, `--index-info`, `--refresh`, and `--chmod`. `ls-tree` supports `-r`, `-t`, `-d`, `-z`, `--name-only`, and `--long` for loose objects until U8.
- **Patterns to follow:** KTD12 atomic write for the index file; stock path sort order; `std.sys.Fs.stat` metadata fields.
- **Test scenarios:**
  - An index written by Blood reads byte-identically in stock `git ls-files --stage -z`.
  - A stock index reads identically in Blood.
  - A corrupted checksum or truncated entry fails with exit 128.
  - `write-tree` produces the same root OID as stock for the same index.
  - Entries `foo.bar` and `foo/x` sort the way stock sorts them.
  - Unmerged index entries make `write-tree` exit 128.
  - `--refresh` updates changed stat data; racy-git entries trigger content re-hashing.
- **Verification:** `blood test`; parity tests; stock `git fsck` accepts Blood-written trees.

### U6. Worktree porcelain

- **Goal:** Compare worktree, index, and HEAD, and stage, remove, move, and clean files with stock semantics.
- **Requirements:** R4, R12, R16, R18; KTD9, KTD11, KTD13.
- **Dependencies:** U5.
- **Files:** `packages/git_core/ignore.blood`, `packages/git_core/pathspec.blood`, `packages/git_core/status.blood`, `packages/git_core/worktree.blood`, `packages/git_core/rename.blood`, `packages/git_cli/cmds/add.blood`, `packages/git_cli/cmds/stage.blood`, `packages/git_cli/cmds/status.blood`, `packages/git_cli/cmds/rm.blood`, `packages/git_cli/cmds/mv.blood`, `packages/git_cli/cmds/clean.blood`, `packages/git_cli/cmds/check_ignore.blood`, sibling tests, `bench/cases/porcelain.py`.
- **Approach:** A custom `.gitignore` matcher handles `**`, negation, trailing slash, anchoring, per-directory files, global excludes, and `.git/info/exclude` in stock precedence order; std has no regex module. One pathspec module serves all commands with literal and glob magic. `status` emits XY codes for untracked, ignored, added, modified, deleted, renamed, copied, and typechanged entries; unmerged codes wait for U12 and are marked pending in the matrix. `status` supports `--porcelain`, `-s`, `-b`, `--branch`, `--untracked-files`, `--ignored`, and `-z`. Stat-dirty entries re-hash through KTD9. `add` supports `-A`, `-u`, `-f`, `-n`, and refuses ignored files without `-f` using stock's exit code. `rm` supports `-r`, `--cached`, and `-f` refusal rules. `mv` handles tracked and untracked sources like stock. `clean` supports `-n`, `-f`, `-d`, `-x`, and `-X` and refuses without `-f`. The rename module implements stock similarity scoring for the status and later diff layers.
- **Patterns to follow:** KTD9 shared ignore module; stock refusal messages and exit codes; pathspec matching shared with U7 commands.
- **Test scenarios:**
  - `status --porcelain` on the dirty medium fixture is byte-identical to stock.
  - An ignore-pattern matrix of 40 cases matches stock `git check-ignore -v`.
  - Untracked directory collapse matches stock.
  - Paths with spaces and non-ASCII bytes round trip under `-z`.
  - `rm` on a modified file refuses with stock's exit code.
  - `clean -n` leaves the tree untouched.
  - `status_clean_medium` and `status_dirty_medium` reach functional parity and meet R12.
- **Verification:** `blood test`; parity tests; harness runs for both status cases.

### U7. Commits, history, diff, and local branch operations

- **Goal:** Record commits, walk history, diff trees, and manage branches, tags, checkout, reset, and local clone.
- **Requirements:** R2, R4, R12, R14, R15, R16, R18; KTD11, KTD12, KTD13.
- **Dependencies:** U6.
- **Files:** `packages/git_core/commit.blood`, `packages/git_core/signature.blood`, `packages/git_core/ident.blood`, `packages/git_core/revwalk.blood`, `packages/git_core/revparse.blood`, `packages/git_core/dag.blood`, `packages/git_core/diff.blood`, `packages/git_core/myers.blood`, `packages/git_core/diff_output.blood`, `packages/git_core/tag.blood`, `packages/git_core/checkout.blood`, `packages/git_core/reset.blood`, `packages/git_cli/cmds/` files for `commit`, `commit_tree`, `log`, `show`, `diff`, `diff_files`, `diff_index`, `diff_tree`, `diff_pairs`, `rev_list`, `merge_base`, `show_branch`, `branch`, `tag`, `mktag`, `verify_tag`, `verify_commit`, `checkout`, `switch`, `restore`, `reset`, `checkout_index`, `checkout__worker`, `reflog`, `stripspace`, and `whatchanged`, sibling tests.
- **Approach:** Signature codec parses and writes `author` and `committer` lines from identity environment variables (`GIT_AUTHOR_NAME`, `GIT_AUTHOR_EMAIL`, `GIT_AUTHOR_DATE`, `GIT_COMMITTER_NAME`, `GIT_COMMITTER_EMAIL`, `GIT_COMMITTER_DATE`, and `EMAIL` fallback) with local offset from `std.time.local`. `commit` supports `-m`, `-F`, `-a`, `--allow-empty`, `--amend`, `--author`, `--date`, and `--quiet`; nothing-to-commit exits 1 with stock's message; ref and reflog updates follow KTD12. `commit-tree` reads the message from stdin and accepts `-p` and `-F`. Rev parse adds `~N`, `^N`, `^{type}`, `^{}`, `A..B`, and `A...B`; the walker uses date order with the stock SLOP window. `log` supports default and `--oneline` formats, `--format` atoms (`%H`, `%h`, `%T`, `%t`, `%P`, `%p`, `%an`, `%ae`, `%aI`, `%cn`, `%ce`, `%cI`, `%s`, `%b`, `%B`, `%n`, `%%`), `--all`, `-n`, `--reverse`, and pathspec limiting; `--graph` is deferred to U16. `diff` uses Myers with the indent heuristic for patch text, which R4 treats as semantically equivalent; `--name-status` and `--name-only` are byte-identical; it supports `-p`, `--stat`, `-U<n>`, `-M`, `--diff-filter`, `-z`, `--cached`, and `--staged`. `branch` covers list, create, delete, rename, `--show-current`, `-v`, and remote-tracking display. `tag` covers lightweight and annotated create, `-m`, `-l`, `-d`, and `-f`. `checkout`, `switch`, and `restore` refuse to clobber local modifications per R16, with `-f`, `-b`, `-B`, `--detach`, and path restore. `reset` covers `--soft`, `--mixed`, `--hard`, `-- <paths>`, and `ORIG_HEAD`. `reflog` reads and expires entries. `clone` covers local default hardlink or copy and `--bare`; `--no-local` arrives in U9 with pack writing. `checkout--worker` implements the stdin work-item protocol for name parity. `--no-verify` and hooks are wired in U15.
- **Patterns to follow:** KTD11 output contracts; KTD12 ref updates; KTD13 fixed identity fixtures.
- **Test scenarios:**
  - Fixture commit OIDs equal stock's for the same pinned identity and dates.
  - `--amend` replaces the tip and appends a reflog entry.
  - Nothing-to-commit exits 1.
  - `log --format` output is byte-identical on generated history.
  - `diff --name-status -M` matches stock on a rename fixture.
  - `checkout` refuses when a tracked file has local changes and leaves it untouched.
  - `reset --hard` restores worktree, index, and HEAD.
  - `branch -d` refuses an unmerged branch with exit 1.
  - Annotated tag output parses in stock git.
  - Local clone passes stock `git fsck`.
  - `init_add_commit_small_200x4K`, `init_add_commit_medium_2000x8K`, and `log_walk_medium` reach parity and meet R12.
- **Verification:** `blood test`; parity tests; harness runs for the three cases.

### U8. Packfile reader and index-pack

- **Goal:** Read pack v2 with idx v2 including deltas, and produce byte-identical idx files.
- **Requirements:** R2, R4, R5, R12, R18; KTD8, KTD11.
- **Dependencies:** U4.
- **Files:** `packages/git_core/pack_read.blood`, `packages/git_core/pack_index.blood`, `packages/git_core/delta.blood`, `packages/git_core/pack_object.blood`, `packages/git_core/packed_store.blood`, `packages/git_cli/cmds/index_pack.blood`, `packages/git_cli/cmds/verify_pack.blood`, `packages/git_cli/cmds/unpack_objects.blood`, `packages/git_cli/cmds/show_index.blood`, `packages/git_cli/cmds/pack_redundant.blood`, sibling tests.
- **Approach:** idx v2 parsing handles the magic, version, 256-entry fanout, sorted names, CRC32 table, 4-byte offsets with the MSB large-offset table, and both checksums. Pack v2 object headers decode type and variable-length size; `OBJ_OFS_DELTA` and `OBJ_REF_DELTA` bases resolve through bounded buffers, and delta application validates copy and insert opcodes and result size. The object store resolves packed objects with loose precedence and dedupes across packs. `index-pack` supports stdin input, `--fix-thin`, and `--keep`, writes pack and idx through temp and rename, and produces idx files byte-identical to stock for the same pack. `verify-pack` verifies checksums and object bounds. `unpack-objects` supports `-n`. `show-index` and `pack-redundant` read index data. `cat-file` and `rev-parse` resolve packed objects after this unit, closing the U3 pending entry.
- **Patterns to follow:** KTD8 bounded buffers; optional whole-file mmap read via `std.sys.Fs.mmap_ro_fd`; stock exit 128 on corrupt input.
- **Test scenarios:**
  - Blood `index-pack` produces a byte-identical idx to stock on the same pack.
  - Stock `git verify-pack` accepts Blood-written pack and idx.
  - OFS and REF delta fixtures decode with correct type and size.
  - A thin pack with `--fix-thin` resolves bases from existing objects.
  - Truncated pack, bad CRC, and bad trailer exit 128.
  - `pack-redundant` output matches stock on two overlapping packs.
  - Packed `cat-file` atom output is byte-identical to stock.
- **Verification:** `blood test`; parity tests; stock `git verify-pack` and `git fsck --full` on Blood output.

### U9. Pack writer, maintenance, and local clone packs

- **Goal:** Write efficient packs and implement maintenance and integrity commands against them.
- **Requirements:** R2, R4, R5, R12, R16, R18; KTD6, KTD8, KTD11.
- **Dependencies:** U7, U8.
- **Files:** `packages/git_core/pack_write.blood`, `packages/git_core/delta_search.blood`, `packages/git_core/reach.blood`, `packages/git_core/fsck.blood`, `packages/git_core/gc.blood`, `packages/git_core/refs_pack.blood`, `packages/git_cli/cmds/pack_objects.blood`, `packages/git_cli/cmds/repack.blood`, `packages/git_cli/cmds/gc.blood`, `packages/git_cli/cmds/fsck.blood`, `packages/git_cli/cmds/pack_refs.blood`, `packages/git_cli/cmds/prune.blood`, `packages/git_cli/cmds/prune_packed.blood`, `packages/git_cli/cmds/count_objects.blood`, `bench/cases/maintenance.py`.
- **Approach:** `pack-objects` enumerates objects reachable from its rev arguments, sorts by type, size, and name like stock, searches deltas with sliding window 10 and depth 50, and writes OFS deltas when `--delta-base-offset` is given and REF deltas otherwise. `fsck` checks connectivity, object format, ref validity, and dangling objects with `--full` and `--no-dangling`. `gc` applies stock default policy for loose limits, pack consolidation, and pruning. `repack` supports `-a`, `-A`, `-d`, `-f`, `-q`, and `-l`. `pack-refs --all` writes packed-refs with peeled `^` lines and removes loose refs under lock. `prune`, `prune-packed`, and `count-objects -v` match stock. `clone --no-local` from U7's deferral is wired here. `repack_all_medium` and `clone_local_medium` reach parity and meet R12.
- **Patterns to follow:** KTD6 parity before tuning; `blood profile --against` for the delta search hot path; bounded memory per KTD8.
- **Test scenarios:**
  - A pack written by Blood passes stock `git verify-pack` and `git fsck --full`.
  - Repacking a stock pack preserves every reachable object.
  - Delta chains never exceed the depth cap.
  - `repack -a -d` leaves one pack and no duplicate objects.
  - `fsck` reports a corrupt object and a missing object with stock's exit codes.
  - `packed-refs` from Blood parses in stock including peeled tags.
  - `gc` leaves the same reachable object set.
  - `repack_all_medium` and `clone_local_medium` reach parity and meet R12.
- **Verification:** `blood test`; parity tests; harness runs for repack and clone_local; stock fsck.

### U10. git:// protocol v2 transport and daemon

- **Goal:** Fetch and clone over `git://` protocol v2 against stock servers, and serve stock clients from the Blood daemon.
- **Requirements:** R2, R4, R13, R14, R18; KTD4, KTD10, KTD11.
- **Dependencies:** U7, U9.
- **Files:** `packages/git_core/pkt_line.blood`, `packages/git_core/protocol_v2.blood`, `packages/git_core/ls_refs.blood`, `packages/git_core/pack_protocol.blood`, `packages/git_core/sideband.blood`, `packages/git_cli/net/tcp.blood`, `packages/git_cli/net/url.blood`, `packages/git_cli/cmds/fetch.blood`, `packages/git_cli/cmds/clone.blood`, `packages/git_cli/cmds/fetch_pack.blood`, `packages/git_cli/cmds/upload_pack.blood`, `packages/git_cli/cmds/ls_remote.blood`, `packages/git_cli/cmds/daemon.blood`, `bench/cases/transport.py`.
- **Approach:** The pkt-line codec (length prefix, flush `0000`, delim `0001`, response-end `0002`) lives pure in `git_core`. Capability advertisement is limited to implemented capabilities: `version 2`, `agent`, `ls-refs=unborn`, `fetch=ofs-delta`, and `object-format=sha1`. The server dispatches `ls-refs` and `fetch`. The client sends want, have, and done, handles acknowledgments, and reads the packfile from side-band-64k channels: progress on channel 2 shown under stock rules, fatal on channel 3. `upload-pack` serves over stdio for the daemon. `daemon` supports `--listen`, `--port`, `--base-path`, `--export-all`, `--reuseaddr`, `--inetd`, and `--verbose`, and enforces the service request form `git-upload-pack 'path'`. Fetch writes `refs/remotes/<remote>/<branch>`, `FETCH_HEAD`, and reflogs. Clone over `git://` performs init, fetch, and checkout; an empty remote yields unborn HEAD. Protocol v0 and v1 requests get a clean error per the command matrix. `ls-remote` prints refs like stock. `fetch-pack` serves the plumbing role.
- **Patterns to follow:** KTD10 in-process local transport elsewhere and protocol v2 only here; stock sideband progress rules; `std.sys.Net` TCP calls.
- **Test scenarios:**
  - `clone_git_daemon_medium` with Blood client against stock daemon reaches parity and meets R12.
  - `fetch_uptodate_daemon_medium` reaches parity and meets R12.
  - Stock git clones from the Blood daemon and the result passes stock `git fsck`.
  - Blood fetch writes remote refs and `FETCH_HEAD` identically to stock.
  - A daemon pack with OFS deltas indexes and checks out.
  - Unknown server capabilities are ignored; a v0 client receives a clear error.
  - Empty remote clone leaves an unborn HEAD like stock.
- **Verification:** `blood test`; parity harness with `--server-binary`; stock interop both directions.

### U11. Push, receive-pack, and smart HTTP(S)

**Implementation status:** Plain HTTP smart transport shipped. HTTPS is recorded as a gap in `docs/blood-gaps.md` under KTD15 because std lacks TLS and certificate verification.


- **Goal:** Push over local paths and smart HTTP (and HTTPS where KTD15 permits), and serve smart HTTP through a CGI-compatible `http-backend`.
- **Requirements:** R2, R4, R7, R13, R14, R16, R18; KTD10, KTD11, KTD15.
- **Dependencies:** U10, U9.
- **Files:** `packages/git_core/receive_protocol.blood`, `packages/git_core/refspec.blood`, `packages/git_cli/net/http_client.blood`, `packages/git_cli/net/http_server.blood`, `packages/git_cli/net/cgi.blood`, `packages/git_cli/net/tls_client.blood`, `packages/git_cli/net/x509.blood`, `packages/git_cli/net/rsa.blood`, `packages/git_cli/net/ecdsa.blood`, `packages/git_cli/cmds/push.blood`, `packages/git_cli/cmds/send_pack.blood`, `packages/git_cli/cmds/receive_pack.blood`, `packages/git_cli/cmds/http_backend.blood`, `packages/git_cli/cmds/update_server_info.blood`, `packages/git_cli/cmds/url_parse.blood`, `bench/cases/transport.py`.
- **Approach:** Local push runs receive-pack logic in-process per KTD10: refspec parsing with `+` and `:`, `--force`, `--delete`, `--tags`, and `--all`; fast-forward policy; report-status `ok` and `ng`; unpack limit 100 choosing unpack-objects or index-pack; reflogs; and refusal to push the checked-out branch of a non-bare repository like stock. `send-pack` and `receive-pack` expose stdio and daemon flows. Smart HTTP uses an HTTP/1.1 client written over `std.sys.Net` because std has no HTTP module: GET `info/refs?service=...` with `Git-Protocol: version=2` for fetch, POST `/git-upload-pack` and `/git-receive-pack`, gzip bodies through `std.compress.gzip`, chunked transfer both ways, Basic auth from URL userinfo, and `GIT_SSL_NO_VERIFY`. The server side is `http-backend` reading CGI variables (`GIT_PROJECT_ROOT`, `GIT_HTTP_EXPORT_ALL`, `PATH_INFO`, `QUERY_STRING`, `REQUEST_METHOD`, `CONTENT_TYPE`, `CONTENT_LENGTH`, `REMOTE_USER`, `Git-Protocol`, `GIT_CONFIG_PARAMETERS`) behind a stock reverse proxy; server TLS is not needed. HTTPS uses a Blood-native TLS 1.3 client record layer on std.crypto X25519, HKDF-SHA256/384, and AES-GCM or ChaCha20-Poly1305, with SNI and ALPN http/1.1. Certificate verification needs X.509 parsing and RSA-PSS or ECDSA P-256/P-384 verification written in Blood. Order inside the unit: plain HTTP interop, then TLS 1.3 handshake and records, then certificate validation against `GIT_SSL_CAINFO` or the system bundle. If verification cannot be completed with std, HTTPS becomes a recorded gap under R7, and an https URL refuses by default instead of skipping verification. New HTTP cases (`clone_http_local`, `push_http_local`) append to the harness with stock baselines generated through a Python CGI host for stock `http-backend`.
- **Patterns to follow:** KTD11 exit codes and report-status framing; KTD15 TLS boundary; stock http-backend CGI variable contract.
- **Test scenarios:**
  - Local push fast-forward updates a bare ref; non-fast-forward fails with stock's exit code and message.
  - `--force` succeeds; pushing a checked-out branch fails; report-status carries `ng`.
  - Blood clones, fetches, and pushes against stock `http-backend` with stock-compatible output.
  - Stock git clones and pushes against Blood `http-backend`.
  - Chunked and gzip request bodies both work.
  - URL credentials never appear in stderr.
  - Verified HTTPS against a local test CA server, or an explicit recorded gap with refusal by default.
  - `push_one_commit_bare` and the new HTTP cases reach parity and meet R12.
- **Verification:** `blood test`; parity harness including push and HTTP cases; stock interop both directions.

### U12. Merge, rebase, cherry-pick, revert, stash, and patch flow

- **Goal:** Integrate histories with stock-compatible merge results, conflict state, and patch workflows.
- **Requirements:** R2, R4, R5, R12, R16, R18; KTD11, KTD12, KTD13.
- **Dependencies:** U7, U8.
- **Files:** `packages/git_core/merge.blood`, `packages/git_core/merge_tree.blood`, `packages/git_core/merge_recursive.blood`, `packages/git_core/conflict.blood`, `packages/git_core/sequencer.blood`, `packages/git_core/rebase.blood`, `packages/git_core/stash.blood`, `packages/git_core/apply.blood`, `packages/git_core/mailinfo.blood`, `packages/git_core/patch_id.blood`, `packages/git_core/fmt_merge_msg.blood`, `packages/git_core/trailers.blood`, `packages/git_core/rerere.blood`, `packages/git_cli/cmds/` files for `merge`, `merge_tree`, `merge_file`, `merge_index`, `merge_ours`, `merge_recursive`, `rebase`, `cherry_pick`, `revert`, `stash`, `pull`, `apply`, `am`, `format_patch`, `mailinfo`, `mailsplit`, `patch_id`, `fmt_merge_msg`, `interpret_trailers`, `rerere`, and `cherry`, `bench/cases/merge.py`, status unmerged code enablement in U6.
- **Approach:** Three-way tree merge merges trees recursively and uses U6 rename detection; clean merges match stock tree OIDs. Conflicts write seven-character markers, diff3 style when `conflictStyle=diff3`, index stages 1, 2, and 3, plus `MERGE_HEAD`, `MERGE_MSG`, `MERGE_MODE`, and `AUTO_MERGE` as stock 2.56 does. Status gains unmerged codes `UU`, `AA`, `AU`, `UA`, `DD`, `DU`, and `UD`. Recursive merge base merging handles criss-cross histories. `merge` supports `--ff-only`, `--no-ff`, `--ff`, `--squash`, `--no-commit`, `--abort`, `--continue`, `-s ours|recursive`, `-X ours|theirs`, and `-m`. `rebase` covers the non-interactive merge backend with `--onto`, `--continue`, `--abort`, and `--skip`; `-i` waits for the U15 editor. `cherry-pick` and `revert` support `--continue`, `--abort`, `--skip`, `-x`, and `--no-commit`, with sequencer state names stock reads. `stash` supports push including `-u`, list, show, pop, apply, drop, and clear, with the stock stash commit structure and `refs/stash` reflog so each binary can consume the other's stashes. `pull` fetches then merges or rebases with `--rebase` and `--ff-only`. `apply` parses unified patches with `-p`, `-R`, `--check`, `--index`, and `--3way`; `am` and `format-patch` pair around mailsplit and mailinfo; `patch-id`, `fmt-merge-msg`, `interpret-trailers`, `rerere`, and `cherry` match stock contracts. New bench cases `merge_clean_medium` and `rebase_chain_medium` append to the harness with stock baselines.
- **Patterns to follow:** KTD13 pinned identity and dates so replay OIDs equal stock; KTD12 state file writes; stock conflict file contents.
- **Test scenarios:**
  - Clean merge tree OID equals stock's on fixture branches.
  - Criss-cross history picks the same merge base as stock.
  - Conflict fixture produces identical worktree files and index stages to stock.
  - diff3 conflict style matches stock.
  - `merge --abort` restores the pre-merge state.
  - Rebasing a 10-commit chain ends at stock's OID.
  - `cherry-pick` and `revert` OIDs equal stock's under pinned dates.
  - Stock pops a Blood stash and Blood pops a stock stash.
  - `apply --check` then `apply` matches stock's result.
  - `pull --rebase` matches stock.
  - New merge and rebase cases reach parity and meet R12.
- **Verification:** `blood test`; parity tests; harness runs for the new cases.

### U13. Extended object formats, ref backends, and repository metadata

- **Goal:** Support SHA-256 repositories, reftable refs, commit-graph, multi-pack-index, split index, bundles, and partial clone.
- **Requirements:** R2, R4, R18; KTD7, KTD8, KTD11.
- **Dependencies:** U9, U12.
- **Files:** `packages/git_core/oid256.blood`, `packages/git_core/reftable/` modules, `packages/git_core/commit_graph.blood`, `packages/git_core/midx.blood`, `packages/git_core/split_index.blood`, `packages/git_core/bundle.blood`, `packages/git_core/promisor.blood`, `packages/git_cli/cmds/commit_graph.blood`, `packages/git_cli/cmds/multi_pack_index.blood`, `packages/git_cli/cmds/bundle.blood`, `packages/git_cli/cmds/backfill.blood`, `packages/git_cli/cmds/maintenance.blood`, `packages/git_cli/cmds/refs.blood`, plus `--object-format` and `--ref-format` flags on `init` and `clone`.
- **Approach:** The OID module from KTD7 gains 20-byte and 32-byte variants selected by repository config `extensions.objectformat`. The reftable backend implements the reftable format git 2.56 reads and writes, selected by `--ref-format=reftable`, and `refs` lists or migrates ref stores. `commit-graph` reads, writes, and verifies with `--reachable` support. `multi-pack-index` writes, verifies, and expires. Split index honors `core.splitIndex` and the shared-index file. `bundle` supports create, verify, list-heads, and unbundle for bundle v2 and v3. Partial clone adds the protocol v2 `filter` capability, `pack-objects --filter`, promisor remote configuration, lazy blob fetch on access, and `backfill`. `maintenance run` performs gc, commit-graph, midx, and loose-object tasks.
- **Patterns to follow:** KTD7 parameterized hashing; stock verification tools (`git commit-graph verify`, `git multi-pack-index verify`) as acceptance oracles.
- **Test scenarios:**
  - A SHA-256 repo created by Blood passes stock `git fsck` and stock reads every ref; the reverse also passes.
  - A reftable repo written by Blood is read by stock git and vice versa.
  - Blood-written commit-graph passes `git commit-graph verify`.
  - Blood-written multi-pack-index passes `git multi-pack-index verify`.
  - Stock reads a Blood split index.
  - A Blood bundle unbundles in stock git.
  - A Blood `blob:none` clone from a stock server fetches a blob lazily on checkout with identical content.
  - `backfill` completes a partial clone.
  - `maintenance run` is idempotent.
- **Verification:** `blood test`; parity tests on extended fixtures; stock verifiers.

### U14. Submodules, worktrees, sparse checkout, and fsmonitor

- **Goal:** Manage submodules, multiple worktrees, sparse checkout, and the fsmonitor protocol.
- **Requirements:** R2, R4, R16, R18; KTD11, KTD12.
- **Dependencies:** U12, U9.
- **Files:** `packages/git_core/submodule.blood`, `packages/git_core/gitmodules.blood`, `packages/git_core/worktree_admin.blood`, `packages/git_core/sparse.blood`, `packages/git_core/sparse_index.blood`, `packages/git_core/fsmonitor.blood`, `packages/git_cli/cmds/submodule.blood`, `packages/git_cli/cmds/submodule__helper.blood`, `packages/git_cli/cmds/worktree.blood`, `packages/git_cli/cmds/sparse_checkout.blood`, `packages/git_cli/cmds/fsmonitor__daemon.blood`.
- **Approach:** Submodules use `.gitmodules` config parsing, gitlink mode `160000` in trees and index, and gitfile indirection. `submodule` covers add, status, init, update with `--init` and `--recursive`, sync, and deinit; `submodule--helper` implements the internal entry points the stock script calls; `foreach` waits for U15 processes. Gitlinks participate in status, checkout, and merge conflicts like stock. Worktrees use `.git/worktrees/<id>` admin directories, `gitdir` pointer files, per-worktree HEAD and index, and shared refs; `worktree` covers add, list, remove, prune, lock, unlock, and move. Sparse checkout defaults to cone mode, stores patterns in `info/sparse-checkout`, and covers init, set, add, list, disable, reapply, and check-rules, with sparse index directory entries stock can read. `fsmonitor--daemon` implements the version, query, start, and stop protocol with a fallback that reports no watched paths, forcing a full scan; this is semantically correct and recorded in the matrix as a fallback without OS watchers.
- **Patterns to follow:** KTD12 admin file writes; stock per-worktree ref rules; protocol-valid fsmonitor responses.
- **Test scenarios:**
  - A submodule added by Blood matches stock layout and `.gitmodules`, and stock `git submodule status` works.
  - Blood status, update, and checkout on a stock repo with submodules match stock.
  - A worktree added by Blood is usable by stock git concurrently; per-worktree branches stay isolated.
  - `worktree prune` removes stale admin entries.
  - Cone sparse checkout hides the same files as stock, and stock reads a Blood sparse index.
  - Stock's fsmonitor client accepts Blood's query response.
- **Verification:** `blood test`; two-binary choreography parity tests.

### U15. Process integrations: hooks, editor, pager, credentials, aliases

- **Goal:** Add the `.Process`-capable extension package for everything that runs an external program, without ever launching stock git.
- **Requirements:** R4, R6, R8, R18; KTD4, KTD11.
- **Dependencies:** U13, U14.
- **Files:** `packages/git_ext/package.blood`, `packages/git_ext/proc.blood`, `packages/git_ext/hook.blood`, `packages/git_ext/editor.blood`, `packages/git_ext/pager.blood`, `packages/git_ext/credentials.blood`, `packages/git_ext/alias.blood`, `packages/git_ext/includes.blood`, `packages/git_cli/cmds/hook.blood`, `packages/git_cli/cmds/credential.blood`, `packages/git_cli/cmds/credential_cache.blood`, `packages/git_cli/cmds/credential_cache__daemon.blood`, `packages/git_cli/cmds/credential_store.blood`, `packages/git_cli/cmds/help.blood`, `packages/git_cli/cmds/remote.blood`, `packages/git_cli/cmds/remote_ext.blood`, `packages/git_cli/cmds/remote_fd.blood`, `packages/git_cli/cmds/difftool.blood`, `packages/git_cli/cmds/for_each_repo.blood`.
- **Approach:** `git_ext` declares `.Process` and is the only package that does. The hook runner passes stock environment (`GIT_DIR`, `GIT_INDEX_FILE`, `GIT_WORK_TREE`, `GIT_PREFIX`) and arguments, honors exit codes, supports `core.hooksPath`, and checks the executable bit. Editor resolution follows `GIT_EDITOR`, `core.editor`, `VISUAL`, `EDITOR`, then `vi`; interactive rebase todo editing arrives here, and commit message editing strips comments using `core.commentChar`. Pager logic follows `--no-pager`, `GIT_PAGER`, `core.pager`, and TTY detection. `help` opens a man page or prints usage like stock. Credentials cover the `credential` protocol (get, store, erase), `credential-store` file format, `credential-cache` with its daemon socket, and askpass via `GIT_ASKPASS` and `SSH_ASKPASS`; the HTTP transport wires these helpers. Aliases expand non-shell aliases in-process and `!` aliases through Process. Config `include.path` and `includeIf` conditional includes land here. `remote`, `remote-ext`, `remote-fd`, `for-each-repo`, and `difftool` match stock. No code path in any package invokes a `git` binary.
- **Patterns to follow:** `std.sys.Process.run` and `run_status`; capability minimalism per KTD4; stock hook environment contract.
- **Test scenarios:**
  - A failing pre-commit hook aborts the commit and propagates its exit code.
  - A failing commit-msg hook message is shown like stock.
  - `core.hooksPath` redirects hook lookup.
  - A fake `GIT_EDITOR` script supplies a commit message; the resulting commit matches stock's.
  - Pager starts only when requested on a TTY; `--paginate` forces it.
  - `credential-store` file format round trips with stock.
  - `credential-cache` serves get, store, and erase through its daemon in the test.
  - Alias `co = checkout` works; a `!` alias runs a shell.
  - `includeIf gitdir` matches the intended repo.
  - The full test suite passes with no `git` binary on PATH.
- **Verification:** `blood test`; parity tests for hook, editor, and credential flows; PATH-without-git test.

### U16. Remaining command sweep

- **Goal:** Close the command matrix by implementing the remaining builtin names with parity tests.
- **Requirements:** R3, R4, R7, R18, R19; KTD11, KTD13.
- **Dependencies:** U15.
- **Files:** `packages/git_core/regex.blood`, `packages/git_core/attributes.blood`, `packages/git_core/blame.blood`, `packages/git_core/bisect.blood`, `packages/git_core/notes.blood`, `packages/git_core/replace.blood`, `packages/git_core/archive.blood`, `packages/git_core/fast_import.blood`, `packages/git_core/fast_export.blood`, `packages/git_core/describe.blood`, `packages/git_core/range_diff.blood`, remaining `packages/git_cli/cmds/` files for the 26 names in Appendix B, `docs/parity/command-matrix.md` completion, and `bench/cases/` long-tail cases.
- **Approach:** The 26 remaining names group by subsystem. Search and attribution: `grep` with a Blood-native BRE and ERE regex engine (no std regex), `-P` deferred per scope; `blame` and `annotate`; `pickaxe` per stock 2.56 behavior. Inspection and description: `describe`, `name-rev`, `shortlog`, `column`, `check-mailmap`, `check-attr` over the attribute stack in `.gitattributes`, and `last-modified`. History and streams: `replace`, `fast-import` and `fast-export`, `replay`, `history`, `bisect` (with `run` using `git_ext` processes), `notes`, `range-diff`, `format-rev`, `get-tar-commit-id`, `archive` (tar and zip writers honoring `export-ignore` and `export-subst`), `upload-archive`, `upload-archive--writer`, `bugreport`, and `diagnose`. Attribute conversions in checkout and add are not needed for R5 baseline repos; `check-attr` owns attribute evaluation here and other commands adopt it where stock does. Experimental stock commands (`history`, `replay`, `backfill`, `pickaxe`) match pinned 2.56.1 behavior. Every command records implemented flags and deferred flags in the matrix; unknown flags exit 129.
- **Patterns to follow:** KTD13 parity fixtures from stock; R19 matrix discipline; KTD11 output contracts.
- **Test scenarios:**
  - The matrix covers every name from stock `git --list-cmds=builtins` with a status, plus the three extras.
  - Each implemented command has at least one parity fixture where byte-identical output exists.
  - The regex corpus matches stock `git grep` for BRE and ERE edge cases including backrefs, intervals, character classes, and anchors.
  - `archive` tar and zip outputs extract to the same file set and bytes as stock.
  - A `fast-export` stream re-imported with `fast-import` yields identical OIDs under pinned identity.
  - `blame` and `grep` benchmarks added in this unit reach parity before optimization per KTD6.
- **Verification:** `blood test`; parity suite; matrix diff test against `git --list-cmds=builtins`; long-tail bench runs.

---

## Verification Contract

Per R17, each unit's commit includes its tests, parity cases, and benchmark results.

| Check | Command | Applies | Done signal |
|---|---|---|---|
| Blood type check | `blood check` in workspace root | every unit | exit 0 |
| Blood unit tests | `blood test` in workspace root | every unit | all pass |
| Blood lint | `blood lint` in workspace root | every unit | exit 0 |
| Build | `blood build packages/git_cli/main.blood -o bin/git` | every unit | binary produced |
| Harness self-tests | `python3 -m unittest bench/test_parity.py` | every unit | all pass |
| Benchmark and comparison | `python3 bench/parity.py --impl blood --binary ./bin/git --compare bench/results/baseline-stock-git.json` | every unit owning cases | exit 0 per R12 |
| Stock reads Blood artifacts | stock `git fsck --full --strict` and `git verify-pack` on Blood-written repos and packs | every unit that writes objects | no errors |
| OID invariant | parity fixture asserting Blood commit OIDs equal stock's under pinned identity and dates | U7 onward | exact match |
| Command matrix check | test diffing `git --list-cmds=builtins` against `docs/parity/command-matrix.md` | U16 onward | no missing names |

Case ownership and when each baseline case becomes a gate:

| Cases | Owning unit | Gate |
|---|---|---|
| `hash_object_all_medium`, `cat_file_check_all_medium`, `cat_file_full_inflate_all_medium` | U3 | parity and R12 |
| `status_clean_medium`, `status_dirty_medium` | U6 | parity and R12 |
| `init_add_commit_small_200x4K`, `init_add_commit_medium_2000x8K`, `log_walk_medium` | U7 | parity and R12 |
| `repack_all_medium`, `clone_local_medium` | U9 | parity and R12 |
| `clone_git_daemon_medium`, `fetch_uptodate_daemon_medium` | U10 | parity and R12 |
| `push_one_commit_bare` | U11 | parity and R12 |

New cases added in U11 (HTTP clone and push), U12 (clean merge, rebase chain), and U16 (grep, blame) enter the same harness and must carry stock baselines appended to `bench/results/baseline-stock-git.json` before Blood comparison.

---

## Definition of Done

- All units U1–U16 complete in dependency order with their verification commands passing.
- All baseline and appended cases reach functional parity and meet R12 with both wall time and peak RSS.
- All 149 builtin names plus `submodule`, `daemon`, and `http-backend` appear in `docs/parity/command-matrix.md`; deferred flags are listed and exit 129.
- `docs/blood-gaps.md` records the final gap list, expected to be empty except possibly HTTPS certificate verification under KTD15.
- `README.md` and the benchmark documentation describe the current build, test, and bench commands accurately.
- No stubs, no dead experimental code from abandoned approaches, and no runtime dependency on stock git or Python.

---

## Appendix

### Appendix A: Stock git 2.56.1 baseline

Recorded in `bench/results/baseline-stock-git.json` from the committed harness, one warmup run, five measured runs, on 2026-12-29.

| Fact | Value |
|---|---|
| git version | `git version 2.56.1` |
| git binary size | 3,759,072 bytes |
| exec-path directory size | 18,341,888 bytes |
| host | macOS-27.0-arm64-arm-64bit-Mach-O |
| CPU | Apple M1 Max |
| runs and warmup | 5 runs, 1 warmup |
| medium source | 2,000 files, 16,384,000 bytes |
| medium objects after cleanup | 2,280 |
| raw object bytes | 18,282,131 |
| pack bytes | 9,348,011 (51.1 percent of raw) |

| Case | median ms | min ms | max ms | peak RSS MiB |
|---|---:|---:|---:|---:|
| init_add_commit_small_200x4K | 189.28 | 179.51 | 208.65 | 8.6 |
| init_add_commit_medium_2000x8K | 1426.74 | 1406.57 | 1437.80 | 9.2 |
| status_clean_medium | 14.81 | 14.63 | 15.79 | 8.7 |
| status_dirty_medium | 18.02 | 16.22 | 18.76 | 8.9 |
| log_walk_medium | 13.90 | 13.08 | 15.84 | 7.9 |
| cat_file_check_all_medium | 128.42 | 124.46 | 131.77 | 7.6 |
| cat_file_full_inflate_all_medium | 273.19 | 271.60 | 277.94 | 7.7 |
| repack_all_medium | 65.19 | 63.13 | 68.19 | 20.2 |
| clone_local_medium | 443.90 | 439.85 | 509.84 | 17.9 |
| clone_git_daemon_medium | 445.73 | 435.85 | 447.29 | 17.8 |
| fetch_uptodate_daemon_medium | 52.91 | 51.59 | 56.27 | 8.7 |
| push_one_commit_bare | 85.77 | 82.68 | 94.64 | 9.0 |
| hash_object_all_medium | 100.74 | 97.71 | 120.43 | 7.2 |

### Appendix B: Command to unit map

All 149 names from stock git 2.56.1 `git --list-cmds=builtins`, each assigned to exactly one unit.

| Unit | Count | Commands |
|---|---:|---|
| U2 | 1 | version |
| U3 | 3 | hash-object, cat-file, unpack-file |
| U4 | 11 | init, init-db, rev-parse, update-ref, show-ref, for-each-ref, symbolic-ref, config, var, check-ref-format, repo |
| U5 | 6 | ls-files, update-index, write-tree, read-tree, mktree, ls-tree |
| U6 | 7 | add, stage, status, rm, mv, clean, check-ignore |
| U7 | 26 | commit, commit-tree, log, show, diff, diff-files, diff-index, diff-tree, diff-pairs, rev-list, merge-base, show-branch, branch, tag, mktag, verify-tag, verify-commit, checkout, switch, restore, reset, checkout-index, checkout--worker, reflog, stripspace, whatchanged |
| U8 | 5 | index-pack, verify-pack, unpack-objects, show-index, pack-redundant |
| U9 | 9 | pack-objects, repack, gc, fsck, fsck-objects, pack-refs, prune, prune-packed, count-objects |
| U10 | 5 | fetch, clone, fetch-pack, upload-pack, ls-remote |
| U11 | 5 | push, send-pack, receive-pack, update-server-info, url-parse |
| U12 | 24 | merge, merge-tree, merge-file, merge-index, merge-ours, merge-recursive, merge-recursive-ours, merge-recursive-theirs, merge-subtree, rebase, cherry-pick, revert, stash, pull, apply, am, format-patch, mailinfo, mailsplit, patch-id, fmt-merge-msg, interpret-trailers, rerere, cherry |
| U13 | 5 | backfill, commit-graph, multi-pack-index, bundle, maintenance |
| U14 | 5 | submodule--helper, worktree, sparse-checkout, fsmonitor--daemon, refs |
| U15 | 11 | hook, credential, credential-cache, credential-cache--daemon, credential-store, help, remote, remote-ext, remote-fd, difftool, for-each-repo |
| U16 | 26 | annotate, archive, bisect, blame, bugreport, check-attr, check-mailmap, column, describe, diagnose, fast-export, fast-import, format-rev, get-tar-commit-id, grep, history, last-modified, name-rev, notes, pickaxe, range-diff, replay, replace, shortlog, upload-archive, upload-archive--writer |

Extras outside the builtin list: `submodule` (a shell script in stock git), `daemon` (`git-daemon` binary), and `http-backend` (`git-http-backend` binary). Stock git also ships deprecated aliases inside the 149 (for example `stage`, `init-db`, `fsck-objects`, and the `merge-recursive-*` names).

### Appendix C: Blood 0.0.23 std evidence

Checked against the toolchain's 7,053-line `std.sig` shipped with `blood 0.0.23 (#d1b78d0b, store vintage #ce5d0f30)`.

Present and relevant:

- Compression and checksums: `std.compress.deflate` (`inflate_zlib`, `deflate_zlib`, `deflate_zlib_level`, `adler32`, scratch types), `std.compress.gzip` encoder and decoder, `std.compress.zstd`, `std.hash.crc32`, `crc32c`, `crc32_from`.
- Hashing and crypto: `std.crypto.Sha1`, `sha1`, `sha1_into`, SHA-256/384/512, HMAC, HKDF, Ed25519, X25519, AES-GCM, ChaCha20-Poly1305, `SignatureCheck`.
- Filesystem and time: `std.sys.Fs` read, write, write_atomic, with_lock, try_lock_path, stat, lstat, rename, remove, list, read_link, symlink, link_os, set_times, create_dir_mode, mmap_ro_fd, sync; `std.time.local`, `format_date`, civil date conversions; `std.sys.Net` TCP socket calls; `std.sys.Process.run` and `run_status`.
- Data and text: `std.json`, `std.url`, `std.mime`, `std.enc` base32, hex, and percent, `std.bytes.Bytes`, `std.perf`, `std.simd`.

Absent from std:

- HTTP (`std.http` not present).
- TLS (`std.tls` not present).
- Regular expressions (no regex or PCRE module).
- RSA and ECDSA signature verification (Ed25519 only).
- SQL, database, template, and session modules.

### Appendix D: Reference material

- git v2.56.0 source tree: 641 `.c` files, 396,333 lines of C, 46,973 lines of headers, 130 builtin `.c` files. The installed 2.56.1 reports 149 builtin command names because some files implement multiple commands and deprecated aliases are included; `status` lives in `commit.c`.
- Installed stock git 2.56.1 at Homebrew on macOS arm64; Python 3.14.10; host Apple M1 Max, 32 GB, macOS-27.0-arm64.
- Gitea project figures used for KTD1: MIT license, 59,916 stars, repository size 382,811 KB, language bytes Go 17,595,550, Handlebars 1,415,795, TypeScript 1,152,656, CSS 328,797, Vue 219,522 ([GitHub languages API](https://api.github.com/repos/go-gitea/gitea/languages)).
- Git protocol v2 documentation ([git-scm](https://git-scm.com/docs/protocol-v2)) and pack format documentation ([git-scm](https://git-scm.com/docs/gitformat-pack)).
- TLS 1.3 specification ([RFC 8446](https://www.rfc-editor.org/rfc/rfc8446)) for KTD15.
