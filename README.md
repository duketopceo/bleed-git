# bleed-git

A clean-room Git implementation in Blood. The parity target is stock Git 2.56.1,
built with Blood 0.0.23 and no FFI, shims, or shelling out.

## Status

U8 implements pack v2 reads, idx v2, deltas, and pack maintenance commands.

- Packed object reads through the shared object store, with loose precedence and dedupe across packs, for `cat-file`, `unpack-file`, `ls-tree`, `rev-parse`, and reachability walks.
- `index-pack`: file or `--stdin` input, `--fix-thin`, `--keep`, `-o`, and `-v`. OFS and REF deltas are supported, and idx output is byte-identical to stock for the same pack.
- `verify-pack`: `-v`, `-s`, and corrupt-input rejection. `show-index` reads idx v2 files or stdin. `unpack-objects` supports `-n` and normal unpacking.
- `pack-redundant`: `--all`, `--verbose`, explicit pack arguments, stdin object ignores, and stock deprecation/exit behavior. `--alt-odb` is deferred. `--all` output order follows sorted directory listing.
- Known U8 limits: `index-pack --rev-index` and `pack-redundant --alt-odb` are deferred and exit 129.

The three carried benchmark cases pass functional parity and the strict wall-time and peak-RSS gate against the stock baseline. See `bench/results/u8-blood.json`.

U7 remains in place: commits, history, diff, and local branch operations.

- `commit`: `-m`, `-F`, `-a`, `--allow-empty`, `--amend`, `--author`, `--date`, `-q`, stock nothing-to-commit output, ref updates, and reflogs. Hooks wait for U15.
- `commit-tree`, `log`, `show`, `rev-list`, `merge-base`, `show-branch`, and `rev-parse` revision operators including `~N`, `^N`, `^{type}`, `^{}`, `:path`, and ranges.
- `diff`, `diff-files`, `diff-index`, `diff-tree`, and `diff-pairs`: Myers patches, `--name-status`, `--name-only`, `--stat`, `-U<n>`, `-M` rename detection, `--diff-filter`, `-z`, `--cached`, and `--staged`.
- `branch`, `tag`, `mktag`, `verify-tag`, `verify-commit`, `checkout`, `switch`, `restore`, `reset`, `reflog`, `checkout-index`, `checkout--worker`, `stripspace`, and `whatchanged`.
- Local `clone` with hardlink or copy checkout and `--bare`; `--no-local` waits for U9.
- Known U7 limits: `--graph` waits for U16; checkout hooks wait for U15; worktree `--no-local` pack writing waits for U9.

The three U7 benchmark cases pass functional parity and the strict wall-time and
peak-RSS gate against the stock baseline. See `bench/results/u7-blood.json`.

U6 remains in place: worktree porcelain, ignore matching, and pathspecs.

- Ignore rules: `**`, negation, trailing slash, anchoring, per-directory `.gitignore`, global excludes, and `.git/info/exclude` precedence.
- `status`: XY codes for added, modified, deleted, renamed, copied, and type-changed paths; untracked and ignored entries; `--porcelain`, `--short`, `--long`, `-b`/`--branch`, `--untracked-files`, `--ignored`, `-z`, and pathspecs. Unmerged codes wait for U12.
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
parsing, help, version, and error contract. Commands outside U7 exit 129 as
unimplemented. See `docs/parity/command-matrix.md` and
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
