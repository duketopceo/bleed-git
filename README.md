# bleed-git

A clean-room Git implementation in Blood. The parity target is stock Git 2.56.1,
built with Blood 0.0.23 and no FFI, shims, or shelling out.

## Status

U4 implements repository layout, config, and refs on top of the U3 object store.

- `init` and `init-db`: `-b`/`--initial-branch`, `--bare`, `--shared`, and quiet output. Hook samples are deferred to U15.
- `rev-parse`: repository info flags, refs, abbreviated OIDs, `--verify`, `--short`, `--abbrev-ref`, `--symbolic`, and `--symbolic-full-name`. Revision operators wait for U7.
- `update-ref`, `show-ref`, `for-each-ref`, and `symbolic-ref`: loose refs, symbolic refs, packed-refs, peeled lines, reflogs, lock files, and ref transactions. Packed object reads wait for U8.
- `config`: sections, subsections, quoting, escapes, get, set, unset, list, and `--type=bool|int|path`. `--file`, `--system`, `--show-origin`, `--show-scope`, `--all`, and `include.path` are deferred.
- `var`, `check-ref-format`, and `repo`: baseline variable, validation, and repository info/structure output.

U3 remains in place: `hash-object`, `cat-file`, and `unpack-file` implement the loose SHA-1 object store. Packed object access is pending U8.

The two U4 benchmark cases pass functional parity and the strict wall-time and
peak-RSS gate against the stock baseline. See `bench/results/u4-blood.json`.
The three U3 object cases remain recorded in `bench/results/u3-blood.json`.

U1 and U2 remain in place: the benchmark harness, workspace, global option
parsing, help, version, and error contract. Commands outside U4 exit 129 as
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
