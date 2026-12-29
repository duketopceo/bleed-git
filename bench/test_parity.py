#!/usr/bin/env python3
"""Unit tests for the parity harness and benchmark gate."""
from __future__ import annotations

import json
import stat
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from bench.cases import CASES  # noqa: E402
from bench.fixtures import (  # noqa: E402
    STOCK_GIT,
    Context,
    Fixtures,
    bench_case,
    build_repo,
    compare_results,
    gen_text,
    parse_time_output,
    run,
    timed,
)

BENCH = REPO_ROOT / "bench"
BASELINE = BENCH / "results" / "baseline-stock-git.json"


def write_script(path: Path, body: str) -> Path:
    path.write_text("#!/bin/sh\n" + body)
    path.chmod(path.stat().st_mode | stat.S_IXUSR)
    return path


class TimeParsingTests(unittest.TestCase):
    def test_macos_rss_bytes(self) -> None:
        text = "        12345678  maximum resident set size\n"
        self.assertEqual(parse_time_output(text), 12345678)

    def test_gnu_rss_kbytes(self) -> None:
        text = "\tMaximum resident set size (kbytes): 2048\n"
        self.assertEqual(parse_time_output(text), 2048 * 1024)

    def test_missing_rss_is_zero(self) -> None:
        self.assertEqual(parse_time_output("no time output"), 0)


def _baseline_build(dest: Path, files: int, size: int, commits: int) -> None:
    """Independent copy of bench/baseline.py's repo generator."""
    import random

    dest.mkdir(parents=True)
    rng = random.Random(0xC0FFEE + files)
    run([STOCK_GIT, "init", "-q", "-b", "main"], cwd=dest)
    names = [f"dir{i % 10}/file{i:05d}.txt" for i in range(files)]
    for name in names:
        path = dest / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(gen_text(rng, size))
    run([STOCK_GIT, "add", "-A"], cwd=dest)
    run([STOCK_GIT, "commit", "-qm", "initial"], cwd=dest)
    for c in range(1, commits):
        for _ in range(5):
            name = names[rng.randrange(len(names))]
            (dest / name).write_bytes(gen_text(rng, size, mutate=True))
        run([STOCK_GIT, "add", "-A"], cwd=dest)
        run([STOCK_GIT, "commit", "-qm", f"change {c}"], cwd=dest)


class DeterministicFixtureTests(unittest.TestCase):
    def test_fixture_generation_is_deterministic(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            first = build_repo(
                root / "one", STOCK_GIT, files=4, size=512, commits=2
            )
            second = build_repo(
                root / "two", STOCK_GIT, files=4, size=512, commits=2
            )
            baseline = root / "baseline"
            _baseline_build(baseline, files=4, size=512, commits=2)
            heads = [
                run([STOCK_GIT, "rev-parse", "HEAD"], cwd=repo).stdout
                for repo in (first, second, baseline)
            ]
            self.assertEqual(heads[0], heads[1])
            self.assertEqual(heads[0], heads[2])
            trees = [
                run([STOCK_GIT, "rev-parse", "HEAD^{tree}"], cwd=repo).stdout
                for repo in (first, second, baseline)
            ]
            self.assertEqual(trees[0], trees[1])
            self.assertEqual(trees[0], trees[2])


class ComparisonGateTests(unittest.TestCase):
    def test_equal_results_pass(self) -> None:
        baseline = {
            "cases": {
                "x": {"median_ms": 10.0, "peak_rss_mib": 5.0},
            }
        }
        result = {"x": {"median_ms": 10.0, "peak_rss_mib": 5.0}}
        self.assertEqual(compare_results(result, baseline), [])

    def test_median_or_rss_regression_fails(self) -> None:
        baseline = {
            "cases": {
                "x": {"median_ms": 10.0, "peak_rss_mib": 5.0},
            }
        }
        slow = {"x": {"median_ms": 11.0, "peak_rss_mib": 5.0}}
        heavy = {"x": {"median_ms": 10.0, "peak_rss_mib": 6.0}}
        self.assertTrue(any("median" in f for f in compare_results(slow, baseline)))
        self.assertTrue(any("RSS" in f for f in compare_results(heavy, baseline)))

    def test_wrapper_sleeping_50ms_fails_median_gate(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            wrapper = write_script(
                Path(tmp) / "slow-git",
                f"sleep 0.05\nexec {STOCK_GIT} \"$@\"\n",
            )
            stock_ms, _ = timed([STOCK_GIT, "--version"])
            wrapper_result = bench_case(
                lambda _: timed([str(wrapper), "--version"]), runs=1, warmup=0
            )
            baseline = {
                "cases": {
                    "version": {
                        "median_ms": round(stock_ms, 2),
                        "peak_rss_mib": 1024.0,
                    }
                }
            }
            failures = compare_results({"version": wrapper_result}, baseline)
            self.assertTrue(
                any("median" in failure for failure in failures), failures
            )


    def test_wrapper_with_higher_rss_fails_rss_gate(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            wrapper = write_script(
                Path(tmp) / "heavy-git",
                "python3 -c 'x = bytearray(64 * 1024 * 1024); x[0] = 1'\n"
                f"exec {STOCK_GIT} \"$@\"\n",
            )
            wrapper_result = bench_case(
                lambda _: timed([str(wrapper), "--version"]), runs=1, warmup=0
            )
            baseline = {
                "cases": {
                    "version": {
                        "median_ms": 1000.0,
                        "peak_rss_mib": 1.0,
                    }
                }
            }
            failures = compare_results({"version": wrapper_result}, baseline)
            self.assertTrue(
                any("RSS" in failure for failure in failures), failures
            )


class FunctionalComparisonTests(unittest.TestCase):
    def test_differing_output_fails_assert_parity(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            bogus = write_script(
                root / "bogus-git",
                "if [ \"$1\" = \"--version\" ]; then\n"
                "  echo 'git version bogus'\n"
                "  exit 0\n"
                "fi\n"
                "exec " + STOCK_GIT + " \"$@\"\n",
            )
            ctx = Context(
                impl="blood",
                binary=str(bogus),
                server_binary=STOCK_GIT,
                reference_git=STOCK_GIT,
                work=root / "work",
                fixtures=Fixtures(root / "fixtures", STOCK_GIT),
            )
            with self.assertRaises(AssertionError):
                ctx.assert_parity(["--version"], cwd=root)

    def test_stock_functional_check_passes(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            proc = subprocess.run(
                [
                    sys.executable,
                    str(BENCH / "parity.py"),
                    "--impl",
                    "stock",
                    "--check",
                    "--case",
                    "init_add_commit_small_200x4K",
                    "--work-dir",
                    str(root / "work"),
                    "--fixtures-dir",
                    str(root / "fixtures"),
                ],
                cwd=REPO_ROOT,
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(proc.returncode, 0, proc.stderr)
            self.assertIn("ok init_add_commit_small_200x4K", proc.stdout)

    def test_stub_binary_failing_check_returns_nonzero(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            stub = write_script(root / "stub-git", "exit 1\n")
            proc = subprocess.run(
                [
                    sys.executable,
                    str(BENCH / "parity.py"),
                    "--impl",
                    "blood",
                    "--binary",
                    str(stub),
                    "--check",
                    "--case",
                    "status_clean_medium",
                    "--work-dir",
                    str(root / "work"),
                    "--fixtures-dir",
                    str(root / "fixtures"),
                ],
                cwd=REPO_ROOT,
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertNotEqual(proc.returncode, 0)
            self.assertIn("FAIL status_clean_medium", proc.stderr)


class BaselineContractTests(unittest.TestCase):
    def test_registry_matches_committed_baseline_cases(self) -> None:
        baseline = json.loads(BASELINE.read_text())
        self.assertEqual(set(CASES), set(baseline["cases"]))
        for result in baseline["cases"].values():
            self.assertEqual(
                set(result),
                {"median_ms", "min_ms", "max_ms", "runs_ms", "peak_rss_mib"},
            )


if __name__ == "__main__":
    unittest.main()
