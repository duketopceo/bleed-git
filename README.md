# bleed-git

A clean-room Git implementation in Blood. The parity target is stock Git 2.56.1,
built with Blood 0.0.23 and no FFI, shims, or shelling out.

## Status

U6 implements worktree porcelain and ignore matching on top of the U5 index layer.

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

U4 remains in place: `init`, `rev-parse`, refs, `config`, `var`, `check-ref-format`, and `repo`. Revision operators wait for U7 and packed object reads wait for U8.

U3 remains in place: `hash-object`, `cat-file`, and `unpack-file` implement the loose SHA-1 object store. Packed object access is pending U8.

The two U4 benchmark cases pass functional parity and the strict wall-time and
peak-RSS gate against the stock baseline. See `bench/results/u4-blood.json`.
The three U3 object cases remain recorded in `bench/results/u3-blood.json`.

U1 and U2 remain in place: the benchmark harness, workspace, global option
parsing, help, version, and error contract. Commands outside U6 exit 129 as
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
