# bleed-git

A clean-room Git implementation in Blood. The parity target is stock Git 2.56.1,
built with Blood 0.0.23 and no FFI, shims, or shelling out.

## Status

U3 implements the SHA-1 object store and object plumbing commands.

- `hash-object`: `-t`, `-w`, `--stdin`, `--stdin-paths`, and `--`.
- `cat-file`: `-e`, `-p`, `-t`, `-s`, `--batch`, `--batch-check`, `--batch-all-objects`, `-z`/`-Z`, `--`, and `%(objectname)`, `%(objecttype)`, `%(objectsize)`, `%(rest)` formats.
- `unpack-file`: writes a blob to a temporary file and prints its path.
- Loose objects are zlib-compressed, written through an exclusive temporary file, renamed atomically, and chmod 0444.
- Packed object access is pending U8 and exits 128 with a clear message.

The three object benchmark cases pass functional parity and the strict wall-time
and peak-RSS gate against the stock baseline. See `bench/results/u3-blood.json`.

U1 and U2 remain in place: the benchmark harness, workspace, global option
parsing, help, version, and error contract. Commands outside U3 exit 129 as
unimplemented. See `docs/plans/2026-12-29-001-feat-git-in-blood-plan.md`.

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
