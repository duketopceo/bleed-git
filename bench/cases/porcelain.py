#!/usr/bin/env python3
"""Porcelain cases: status on clean and dirty medium repositories."""
from __future__ import annotations

from bench.fixtures import CaseSpec, Context


def _make_dirty(ctx: Context) -> tuple[object, object]:
    dirty, target = ctx.dirty_target()
    target.write_bytes(target.read_bytes() + b"\n# dirty\n")
    untracked = dirty / "untracked.txt"
    untracked.write_bytes(b"x" * 64)
    return target, untracked


def _clean_dirty(ctx: Context, target: object, untracked: object) -> None:
    ctx.ref(["checkout", "-q", "--", str(target)], cwd=ctx.dirty_repo())
    untracked.unlink(missing_ok=True)


def measure_status_clean_medium(ctx: Context, i: int) -> tuple[float, int]:
    return ctx.timed(["status", "--porcelain"], cwd=ctx.fixtures.medium())


def check_status_clean_medium(ctx: Context) -> None:
    ctx.assert_parity(["status", "--porcelain"], cwd=ctx.fixtures.medium())


def measure_status_dirty_medium(ctx: Context, i: int) -> tuple[float, int]:
    target, untracked = _make_dirty(ctx)
    try:
        return ctx.timed(["status", "--porcelain"], cwd=ctx.dirty_repo())
    finally:
        _clean_dirty(ctx, target, untracked)


def check_status_dirty_medium(ctx: Context) -> None:
    target, untracked = _make_dirty(ctx)
    try:
        ctx.assert_parity(["status", "--porcelain"], cwd=ctx.dirty_repo())
    finally:
        _clean_dirty(ctx, target, untracked)


CASES = {
    "status_clean_medium": CaseSpec(
        measure=measure_status_clean_medium,
        check=check_status_clean_medium,
    ),
    "status_dirty_medium": CaseSpec(
        measure=measure_status_dirty_medium,
        check=check_status_dirty_medium,
    ),
}
