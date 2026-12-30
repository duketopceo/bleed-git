# bleed-git

A clean-room Git implementation in Blood. The parity target is stock Git 2.56.1,
built with Blood 0.0.23 and no FFI, shims, or shelling out.

## Status

U16 command sweep, U15 process integration, U14 collaboration features, and U13 extended formats are implemented.

- U13 adds SHA-256 repositories, reftable refs, commit-graph, multi-pack-index, split index, bundles, promisor partial clone, backfill, and maintenance tasks. Known limits: reverse reftable-to-files migration, partial-clone historical blob fsck handling, and maintenance scheduler start/stop/register/unregister.
- U14 adds submodule administration, worktree administration, sparse checkout cone and no-cone rules, and fsmonitor query/version responses. Known limits: fsmonitor has no OS watcher, sparse index writes a normal index, submodule recursion is partial, and submodule set-branch prints unsupported.
- U15 adds `git_ext` as the only package with `.Process`, commit pre-commit/commit-msg/post-commit hooks, credential helpers, `help`, `for-each-repo`, `difftool`, and `remote`. Known limit: credential-cache socket daemon protocol and bidirectional `remote-ext`/`remote-fd` transports are deferred.
- U16 adds notes, bisect, diagnose, bugreport, rerere, range-diff, fast-export, fast-import, merge-index, linear replay, last-modified, archive, and the remaining inspection commands. Known limits: fast-import handles a practical subset, archive writes tar only, replay does not replay merges without linearization, and two remote transport helpers remain deferred.
- Blood unit tests pass 174 tests, including notes, rerere, diagnose, and range-diff coverage. The full 21-case stock comparison passes the wall-time and peak-RSS gates for every case; results are in `bench/results/parity-blood.json`.

U12 core implements three-way merge, `merge-file`, non-interactive rebase, `cherry-pick`, `revert`, and `stash`.

- Clean rebase matches stock stdout, stderr, exit code, rebased OIDs, parent chain, worktree, index, and HEAD attachment. `--onto`, conflicts, `--continue`, `--abort`, and `--skip` match stock on linear fixtures.
- Clean merge, fast-forward, conflict state, abort, and continue match stock on tested fixtures.
- Unmerged status codes appear without a false staged deletion alongside `UU`.
- Known U12 core limits: octopus and recursive criss-cross merges, rename and modify/delete conflicts, positional rebase branch selection, `pull --rebase`, `apply --3way`, and some conflict-renaming and merge-helper edge cases remain. `--graph` stays deferred.

U11 implements local and smart HTTP push, `receive-pack`, `send-pack`, `http-backend`, `update-server-info`, and `url-parse`.

- `push` updates local bare repositories and smart HTTP remotes with refspecs, forced updates, deletions, `--tags`, fast-forward checks, `report-status`, tracking reflogs, and non-bare checked-out branch refusal.
- Smart HTTP supports protocol v2 `info/refs`, upload-pack fetch, receive-pack push, Basic auth, gzip, and chunked decoding. Blood clients clone, fetch, push, and `ls-remote` against stock `http-backend`; stock clients clone, fetch, and push against the Blood `http-backend`.
- Compressed sideband fetch responses are compacted in memory before pack installation, avoiding extra file and buffer copies.
- `update-server-info` writes refs with peeled annotated tags and `objects/info/packs`; `url-parse` extracts normalized URL and SCP components.
- HTTPS refuses by default with an explicit error because Blood std lacks TLS and certificate verification. This is recorded in `docs/blood-gaps.md` under KTD15.
- Known U11 limits: smart HTTP protocol v2 only, no receive-pack sideband or atomic push, and received packs always install through the pack indexer instead of loose unpacking.
- `push_one_commit_bare`, `clone_http_local`, and `push_http_local` pass functional parity and the strict wall-time and peak-RSS gate against stock. See `bench/results/u11-push-blood.json` and `bench/results/u11-http-blood.json`.

U10 remains in place: git:// protocol v2 transport, fetch, clone, fetch-pack, ls-remote, upload-pack, and daemon.

- `clone git://host/path` and `fetch` speak protocol v2 to stock daemons and to the Blood daemon. Pack data streams to a temporary file and installs through the lean indexer.
- `fetch` writes remote-tracking refs, tags, `FETCH_HEAD`, and reflogs like stock. Empty remote clones leave an unborn HEAD.
- `fetch-pack` and `ls-remote` match stock plumbing output, including keep checksum lines, patterns, tags, symrefs, exit codes, and `--quiet`.
- `upload-pack` and `daemon` serve stock Git clients. Unknown client capabilities are ignored; protocol v0/v1 requests receive a clean ERR message.
- Stock `git fsck --strict` accepts packs fetched by Blood clients from stock daemons and packs fetched by stock clients from the Blood daemon.
- Known U10 limits: `git://`, protocol v2 only, IPv4 listener, sequential daemon sessions.
- `clone_git_daemon_medium` and `fetch_uptodate_daemon_medium` pass functional parity and the strict wall-time and peak-RSS gate against the stock baseline. See `bench/results/u10-blood.json`.

U9 remains in place: pack writing, maintenance, integrity, and local pack clone.

- `pack-objects`, `repack`, and `gc` write pack v2 with idx v2, OFS/REF deltas, sliding-window delta search, and a maximum delta depth of 50. Stock `git verify-pack` and `git fsck --full` accept Blood-written packs.
- `clone --no-local` writes a local clone pack and checks out from it. `repack -a -d` consolidates to one pack and preserves the reachable object graph. Single-pack reuse is validated before skipping a rewrite.
- `fsck` reports corrupt objects, missing reachable objects, ref/index target errors, and dangling objects with stock-style exit codes. `gc`, `prune`, `prune-packed`, and `count-objects` cover the maintenance flow.
- `pack-refs --all` writes `packed-refs`, peels annotated tags, and removes loose refs under lock.
- Known U9 limits: `fsck --strict`, `--connectivity-only`, and some cosmetic gc flags are accepted without full stock semantics. `pack-objects --thin` and bitmap/reuse options are accepted as no-ops. Delta search uses a prefix/suffix matcher rather than stock's full rolling search.
- `repack_all_medium` and `clone_local_medium` pass functional parity and the strict wall-time and peak-RSS gate against the stock baseline. See `bench/results/u9-blood.json`.

U8 remains in place: pack v2 reads, idx v2, deltas, and pack verification.

- Packed object reads through the shared object store, with loose precedence and dedupe across packs, for `cat-file`, `unpack-file`, `ls-tree`, `rev-parse`, and reachability walks.
- `index-pack`: file or `--stdin` input, `--fix-thin`, `--keep`, `-o`, and `-v`. OFS and REF deltas are supported, and idx output is byte-identical to stock for the same pack.
- `verify-pack`, `show-index`, `unpack-objects`, and `pack-redundant` retain U8 behavior. `--rev-index` and `pack-redundant --alt-odb` remain deferred.

U7 remains in place: commits, history, diff, and local branch operations.

- `commit`: `-m`, `-F`, `-a`, `--allow-empty`, `--amend`, `--author`, `--date`, `-q`, stock nothing-to-commit output, ref updates, and reflogs. Commit runs pre-commit, commit-msg, and post-commit hooks through git_ext.
- `commit-tree`, `log`, `show`, `rev-list`, `merge-base`, `show-branch`, and `rev-parse` revision operators including `~N`, `^N`, `^{type}`, `^{}`, `:path`, and ranges.
- `diff`, `diff-files`, `diff-index`, `diff-tree`, and `diff-pairs`: Myers patches, `--name-status`, `--name-only`, `--stat`, `-U<n>`, `-M` rename detection, `--diff-filter`, `-z`, `--cached`, and `--staged`.
- `branch`, `tag`, `mktag`, `verify-tag`, `verify-commit`, `checkout`, `switch`, `restore`, `reset`, `reflog`, `checkout-index`, `checkout--worker`, `stripspace`, and `whatchanged`.
- Local `clone` with hardlink or copy checkout and `--bare`; `--no-local` is implemented in U9.
- Known U7 limits: `--graph` and checkout hooks remain deferred; editor flows remain deferred.

The three U7 benchmark cases pass functional parity and the strict wall-time and
peak-RSS gate against the stock baseline. See `bench/results/u7-blood.json`.

U6 remains in place: worktree porcelain, ignore matching, and pathspecs.

- Ignore rules: `**`, negation, trailing slash, anchoring, per-directory `.gitignore`, global excludes, and `.git/info/exclude` precedence.
- `status`: XY codes for added, modified, deleted, renamed, copied, and type-changed paths; untracked and ignored entries; `--porcelain`, `--short`, `--long`, `-b`/`--branch`, `--untracked-files`, `--ignored`, `-z`, and pathspecs. Unmerged codes are implemented for U12 core merge and replay conflicts.
- `add`/`stage`: `-A`, `-u`, `-f`, `-n`, `-v`, ignore-removal flags, and ignored-path refusal.
- `rm`: `-r`, `--cached`, `-f` refusal for modified files, dry-run, quiet, and `--ignore-unmatch`.
- `mv`: tracked and untracked sources with force, dry-run, verbose, and skip-errors.
- `clean`: dry-run, force, directory, ignored-mode flags, and refusal without `-f`.
- `check-ignore`: verbose, no-index, stdin, NUL-delimited stdin, and quiet modes. Invalid UTF-8 stdin quoting remains a known parity gap.
- Pathspec magic and worktree path filtering cover the U6 forms.

Both U6 benchmark cases pass functional parity and the strict wall-time and
peak-RSS gate against the stock baseline. See `bench/results/u6-blood.json`.

U5 remains in place: index v2 and trees.

- `ls-files`: `-s`/`--stage`, `-z`, `--cached`, `--full-name`, and path specs.
- `update-index`: `--add`, `--remove`, `--cacheinfo`, `--index-info`, `--refresh`, `--chmod`, and `-q`.
- `write-tree` and `read-tree`: recursive tree building from the index and loading one tree-ish. Unmerged entries fail with stock's exit code and messages.
- `mktree` and `ls-tree`: `-z`, `--missing`, `-r`, `-t`, `-d`, `--name-only`, and `--long` for loose objects.
- Index entries carry DIRC v2 stat data, sorting, stage bits, padding, and checksum validation. Racy entries re-hash content during refresh.

U4 remains in place: `init`, `rev-parse`, refs, `config`, `var`, `check-ref-format`, and `repo`. Packed object reads use the U8 pack reader.

U3 remains in place: `hash-object`, `cat-file`, and `unpack-file` implement the loose SHA-1 object store. Packed object access is supplied by U8.

The two U4 benchmark cases pass functional parity and the strict wall-time and
peak-RSS gate against the stock baseline. See `bench/results/u4-blood.json`.
The three U3 object cases remain recorded in `bench/results/u3-blood.json`.

U1 and U2 remain in place: the benchmark harness, workspace, global option
parsing, help, version, and error contract. Deferred commands and flags exit 129. See `docs/parity/command-matrix.md` and
`docs/plans/2026-12-29-001-feat-git-in-blood-plan.md`.

## Build

```sh
~/.blood/bin/blood build packages/git_cli/main.blood -o bin/git
./bin/git --version
```

`bin/` is generated output and is not tracked.

## Test and lint

Run from the workspace root:

```sh
~/.blood/bin/blood check
~/.blood/bin/blood test
~/.blood/bin/blood lint
```

## Bench and parity

Harness unit tests:

```sh
python3 -m unittest bench/test_parity.py
```

Stock baseline comparison:

```sh
python3 bench/parity.py --impl stock --compare bench/results/baseline-stock-git.json
```

Blood functional check for one case:

```sh
python3 bench/parity.py --impl blood --binary ./bin/git --check --case log_walk_medium
```

Blood benchmark comparison for one case:

```sh
python3 bench/parity.py --impl blood --binary ./bin/git --compare bench/results/baseline-stock-git.json --case log_walk_medium
```

The stock baseline records median wall time and peak RSS on the host that
produced it. Comparisons are only meaningful on the same host and load.

## Layout

- `packages/git_core`: shared Git core library.
- `packages/git_cli`: CLI binary, global parsing, dispatch, and tests.
- `bench`: fixtures, functional checks, benchmarks, and baseline results.
- `docs/blood-gaps.md`: Blood std gaps that block work under R6 and R7.

## License

MIT. See `LICENSE`.
