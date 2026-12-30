#!/usr/bin/env python3
"""Workflow cases: merge, rebase, grep, and blame on medium repositories."""
from __future__ import annotations

import shutil
from pathlib import Path

from bench.fixtures import CaseSpec, Context, fresh


def _head(ctx: Context, repo: Path) -> str:
    return ctx.ref(["rev-parse", "--verify", "HEAD"], cwd=repo).stdout.decode().strip()


def _prepare_merge(ctx: Context) -> tuple[Path, str]:
    cached = getattr(ctx, "_merge_fixture", None)
    if cached is not None:
        return cached
    ctx.ensure_work()
    repo = fresh(ctx.work / "merge-clean-medium")
    shutil.copytree(ctx.fixtures.medium(), repo)
    main_tip = _head(ctx, repo)
    changed = set(
        ctx.ref(["diff", "--name-only", "HEAD~1", "HEAD"], cwd=repo)
        .stdout.decode()
        .splitlines()
    )
    files = ctx.fixtures.medium_files()
    rel = next(
        str(path.relative_to(ctx.fixtures.medium()))
        for path in files
        if str(path.relative_to(ctx.fixtures.medium())) not in changed
    )
    ctx.ref(["checkout", "-q", "-b", "side", "HEAD~1"], cwd=repo)
    path = repo / rel
    path.write_bytes(path.read_bytes() + b"\n# side\n")
    ctx.ref(["add", "--", rel], cwd=repo)
    ctx.ref(["commit", "-qm", "side change"], cwd=repo)
    ctx.ref(["checkout", "-q", "main"], cwd=repo)
    ctx._merge_fixture = (repo, main_tip)  # type: ignore[attr-defined]
    return repo, main_tip


def _reset_merge(ctx: Context, repo: Path, main_tip: str) -> None:
    ctx.ref(["reset", "--hard", "-q", main_tip], cwd=repo)
    ctx.ref(["clean", "-fdq"], cwd=repo)


def measure_merge_clean_medium(ctx: Context, i: int) -> tuple[float, int]:
    repo, main_tip = _prepare_merge(ctx)
    _reset_merge(ctx, repo, main_tip)
    return ctx.timed(["merge", "--no-edit", "side"], cwd=repo)


def check_merge_clean_medium(ctx: Context) -> None:
    repo, main_tip = _prepare_merge(ctx)
    ctx.ensure_work()
    tested = fresh(ctx.work / "check-merge-tested")
    reference = fresh(ctx.work / "check-merge-reference")
    shutil.copytree(repo, tested)
    shutil.copytree(repo, reference)
    _reset_merge(ctx, tested, main_tip)
    _reset_merge(ctx, reference, main_tip)
    got = ctx.run(["merge", "--no-edit", "side"], cwd=tested, check=False)
    want = ctx.ref(["merge", "--no-edit", "side"], cwd=reference)
    if got.returncode != 0 or want.returncode != 0:
        raise AssertionError(
            f"merge failed: {ctx.impl}={got.returncode} stock={want.returncode}: "
            f"{got.stderr.decode(errors='replace').strip()}"
        )
    if got.stdout != want.stdout:
        raise AssertionError(f"{ctx.impl} merge stdout differs from stock")
    if got.stderr != want.stderr:
        raise AssertionError(f"{ctx.impl} merge stderr differs from stock")
    if _head(ctx, tested) != _head(ctx, reference):
        raise AssertionError(f"{ctx.impl} merge commit OID differs from stock")
    ctx.ref(["fsck", "--full", "--strict"], cwd=tested)


def _prepare_rebase(ctx: Context) -> tuple[Path, str]:
    cached = getattr(ctx, "_rebase_fixture", None)
    if cached is not None:
        return cached
    ctx.ensure_work()
    repo = fresh(ctx.work / "rebase-chain-medium")
    shutil.copytree(ctx.fixtures.medium(), repo)
    changed = set(
        ctx.ref(["diff", "--name-only", "HEAD~6", "HEAD"], cwd=repo)
        .stdout.decode()
        .splitlines()
    )
    files = ctx.fixtures.medium_files()
    rels = [
        str(path.relative_to(ctx.fixtures.medium()))
        for path in files
        if str(path.relative_to(ctx.fixtures.medium())) not in changed
    ][:5]
    if len(rels) != 5:
        raise RuntimeError("medium fixture lacks five unchanged files")
    ctx.ref(["checkout", "-q", "-b", "side", "HEAD~6"], cwd=repo)
    for k, rel in enumerate(rels):
        path = repo / rel
        path.write_bytes(path.read_bytes() + f"\n# side {k}\n".encode())
        ctx.ref(["add", "--", rel], cwd=repo)
        ctx.ref(["commit", "-qm", f"side {k}"], cwd=repo)
    side_orig = _head(ctx, repo)
    ctx.ref(["checkout", "-q", "main"], cwd=repo)
    ctx._rebase_fixture = (repo, side_orig)  # type: ignore[attr-defined]
    return repo, side_orig


def _reset_rebase(ctx: Context, repo: Path, side_orig: str) -> None:
    ctx.ref(["rebase", "--abort"], cwd=repo, check=False)
    ctx.ref(["checkout", "-q", "side"], cwd=repo)
    ctx.ref(["reset", "--hard", "-q", side_orig], cwd=repo)
    ctx.ref(["clean", "-fdq"], cwd=repo)


def measure_rebase_chain_medium(ctx: Context, i: int) -> tuple[float, int]:
    repo, side_orig = _prepare_rebase(ctx)
    _reset_rebase(ctx, repo, side_orig)
    return ctx.timed(["rebase", "main"], cwd=repo)


def check_rebase_chain_medium(ctx: Context) -> None:
    repo, side_orig = _prepare_rebase(ctx)
    ctx.ensure_work()
    tested = fresh(ctx.work / "check-rebase-tested")
    reference = fresh(ctx.work / "check-rebase-reference")
    shutil.copytree(repo, tested)
    shutil.copytree(repo, reference)
    _reset_rebase(ctx, tested, side_orig)
    _reset_rebase(ctx, reference, side_orig)
    got = ctx.run(["rebase", "main"], cwd=tested, check=False)
    want = ctx.ref(["rebase", "main"], cwd=reference)
    if got.returncode != 0 or want.returncode != 0:
        raise AssertionError(
            f"rebase failed: {ctx.impl}={got.returncode} stock={want.returncode}: "
            f"{got.stderr.decode(errors='replace').strip()}"
        )
    if got.stdout != want.stdout:
        raise AssertionError(f"{ctx.impl} rebase stdout differs from stock")
    if got.stderr != want.stderr:
        raise AssertionError(f"{ctx.impl} rebase stderr differs from stock")
    if _head(ctx, tested) != _head(ctx, reference):
        raise AssertionError(f"{ctx.impl} rebase tip OID differs from stock")
    ctx.ref(["fsck", "--full", "--strict"], cwd=tested)


def measure_grep_medium(ctx: Context, i: int) -> tuple[float, int]:
    return ctx.timed(["grep", "-n", "guba"], cwd=ctx.fixtures.medium())


def check_grep_medium(ctx: Context) -> None:
    ctx.assert_parity(["grep", "-n", "guba"], cwd=ctx.fixtures.medium())


def measure_blame_medium(ctx: Context, i: int) -> tuple[float, int]:
    return ctx.timed(
        ["blame", "-s", "dir0/file00000.txt"], cwd=ctx.fixtures.medium()
    )


def check_blame_medium(ctx: Context) -> None:
    ctx.assert_parity(["blame", "-s", "dir0/file00000.txt"], cwd=ctx.fixtures.medium())
    ctx.assert_parity(["blame", "dir0/file00000.txt"], cwd=ctx.fixtures.medium())


CASES = {
    "merge_clean_medium": CaseSpec(
        measure=measure_merge_clean_medium,
        check=check_merge_clean_medium,
    ),
    "rebase_chain_medium": CaseSpec(
        measure=measure_rebase_chain_medium,
        check=check_rebase_chain_medium,
    ),
    "grep_medium": CaseSpec(
        measure=measure_grep_medium,
        check=check_grep_medium,
    ),
    "blame_medium": CaseSpec(
        measure=measure_blame_medium,
        check=check_blame_medium,
    ),
}
