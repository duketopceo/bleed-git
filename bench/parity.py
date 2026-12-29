#!/usr/bin/env python3
"""Implementation-agnostic git benchmark and functional parity harness.

Usage:
  python3 bench/parity.py --impl stock --compare bench/results/baseline-stock-git.json
  python3 bench/parity.py --impl blood --binary ./bin/git --check --case log_walk_medium
"""
from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
from pathlib import Path
from typing import Sequence

REPO_ROOT = Path(__file__).resolve().parent.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from bench.cases import CASES, select_cases  # noqa: E402
from bench.fixtures import (  # noqa: E402
    RESULTS,
    ROOT,
    STOCK_GIT,
    WORK,
    Context,
    Fixtures,
    bench_case,
    binary_version,
    compare_results,
    host_facts,
    print_comparison,
)

DEFAULT_BINARY = {"stock": STOCK_GIT, "blood": str(REPO_ROOT / "bin" / "git")}


def _exec_dir_bytes(git: str) -> int | None:
    prefix = Path(git).resolve().parent.parent
    exec_dir = prefix / "libexec" / "git-core"
    if not exec_dir.exists():
        return None
    du = subprocess.run(
        ["du", "-sk", str(exec_dir)], capture_output=True, text=True, check=False
    )
    parts = du.stdout.split()
    return int(parts[0]) * 1024 if du.returncode == 0 and parts else None


def build_context(args: argparse.Namespace) -> Context:
    impl = args.impl
    binary = str(Path(args.binary or DEFAULT_BINARY[impl]).resolve())
    reference = str(Path(args.reference_binary or STOCK_GIT).resolve())
    server = str(Path(args.server_binary).resolve()) if args.server_binary else (
        binary if impl == "stock" else reference
    )
    for label, path in (
        ("binary", binary),
        ("server binary", server),
        ("reference binary", reference),
    ):
        if not Path(path).is_file() or not os.access(path, os.X_OK):
            raise FileNotFoundError(f"{label} is not executable: {path}")
    work = Path(args.work_dir) if args.work_dir else WORK / "parity" / impl
    fixtures_root = Path(args.fixtures_dir) if args.fixtures_dir else WORK / "fixtures"
    return Context(
        impl=impl,
        binary=str(binary),
        server_binary=str(server),
        reference_git=str(reference),
        work=work,
        fixtures=Fixtures(fixtures_root, reference_git=str(reference)),
    )


def _medium_stats(ctx: Context) -> dict[str, object]:
    bare = ctx.fixtures.medium_bare()
    sizes = ctx.ref(
        ["cat-file", "--batch-all-objects", "--batch-check=%(objectsize)"], cwd=bare
    ).stdout.split()
    raw_bytes = sum(int(size) for size in sizes)
    objects_dir = bare / "objects"
    pack_bytes = sum(path.stat().st_size for path in objects_dir.rglob("*.pack"))
    files = ctx.fixtures.medium_files()
    return {
        "medium_source_files": len(files),
        "medium_source_bytes": sum(path.stat().st_size for path in files),
        "medium_objects": len(sizes),
        "medium_raw_object_bytes": raw_bytes,
        "medium_pack_bytes": pack_bytes,
    }


def build_facts(ctx: Context, runs: int, warmup: int) -> dict[str, object]:
    facts: dict[str, object] = {
        "impl": ctx.impl,
        "git_version": binary_version(ctx.binary),
        "git_binary_bytes": Path(ctx.binary).resolve().stat().st_size,
        "git_exec_dir_bytes": _exec_dir_bytes(ctx.binary)
        if ctx.impl == "stock"
        else None,
        **host_facts(),
        "runs": runs,
        "warmup": warmup,
        "reference_git_version": binary_version(ctx.reference_git),
        "server_binary": ctx.server_binary,
    }
    facts.update(_medium_stats(ctx))
    return facts


def _format_case_table(cases: dict[str, dict[str, object]]) -> None:
    print("| Case | median ms | min ms | max ms | peak RSS MiB |")
    print("|---|---:|---:|---:|---:|")
    for name, result in cases.items():
        print(
            f"| {name} | {float(result['median_ms']):.2f} | "
            f"{float(result['min_ms']):.2f} | {float(result['max_ms']):.2f} | "
            f"{float(result['peak_rss_mib']):.1f} |"
        )


def run_checks(
    ctx: Context,
    cases: dict[str, object],
    stdout=sys.stdout,
    stderr=sys.stderr,
) -> int:
    failures = 0
    for name, spec in cases.items():
        try:
            spec.check(ctx)  # type: ignore[attr-defined]
        except Exception as exc:  # noqa: BLE001 - report every check failure
            failures += 1
            print(f"FAIL {name}: {exc}", file=stderr)
        else:
            print(f"ok {name}", file=stdout)
    return 1 if failures else 0


def run_bench(
    ctx: Context,
    cases: dict[str, object],
    runs: int,
    warmup: int,
    json_path: Path,
    compare_path: Path | None,
) -> int:
    results: dict[str, dict[str, object]] = {}
    for name, spec in cases.items():
        results[name] = bench_case(
            lambda i, s=spec: s.measure(ctx, i), runs, warmup  # type: ignore[attr-defined]
        )
    facts = build_facts(ctx, runs, warmup)
    payload = {"facts": facts, "cases": results}
    json_path.parent.mkdir(parents=True, exist_ok=True)
    json_path.write_text(json.dumps(payload, indent=2) + "\n")

    print(f"{ctx.impl} {facts['git_version']} on {facts['cpu']}")
    print()
    _format_case_table(results)
    print(f"\nwrote {json_path}")

    if compare_path is None:
        return 0
    baseline = json.loads(compare_path.read_text())
    failures = compare_results(results, baseline)
    print()
    print_comparison(results, baseline)
    if failures:
        print("\nFAIL: performance gate", file=sys.stderr)
        for failure in failures:
            print(f"  {failure}", file=sys.stderr)
        return 1
    print("\nPASS: every case is at or below the stock baseline")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--impl", choices=["stock", "blood"], default="stock")
    parser.add_argument("--binary", help="git binary under test")
    parser.add_argument("--server-binary", help="binary used for daemon/server roles")
    parser.add_argument("--reference-binary", default=STOCK_GIT)
    parser.add_argument("--check", action="store_true", help="functional checks only")
    parser.add_argument("--compare", type=Path, help="baseline results JSON")
    parser.add_argument("--runs", type=int, default=5)
    parser.add_argument("--warmup", type=int, default=1)
    parser.add_argument("--json", type=Path, dest="json_path")
    parser.add_argument("--case", action="append", default=[])
    parser.add_argument("--list-cases", action="store_true")
    parser.add_argument("--work-dir", type=Path)
    parser.add_argument("--fixtures-dir", type=Path)
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    if args.list_cases:
        for name in CASES:
            print(name)
        return 0
    if args.runs < 1 or args.warmup < 0:
        print("--runs must be >= 1 and --warmup >= 0", file=sys.stderr)
        return 2
    try:
        cases = select_cases(args.case)
    except KeyError as exc:
        print(str(exc), file=sys.stderr)
        return 2
    if args.check and args.compare:
        print("--check cannot be combined with --compare", file=sys.stderr)
        return 2
    try:
        ctx = build_context(args)
    except FileNotFoundError as exc:
        print(str(exc), file=sys.stderr)
        return 2
    try:
        if args.check:
            return run_checks(ctx, cases)
        json_path = (
            args.json_path
            if args.json_path
            else RESULTS / f"parity-{args.impl}.json"
        )
        return run_bench(ctx, cases, args.runs, args.warmup, json_path, args.compare)
    except (RuntimeError, subprocess.CalledProcessError, AssertionError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    finally:
        ctx.cleanup()


if __name__ == "__main__":
    sys.exit(main())
