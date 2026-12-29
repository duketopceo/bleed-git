#!/usr/bin/env python3
"""Core workflows: init/add/commit and history walk."""
from __future__ import annotations

import random
import shutil
from pathlib import Path

from bench.fixtures import CaseSpec, Context, fresh, gen_text

INIT_SEED = 0xABCD


def _write_init_files(dest: Path, files: int, size: int) -> None:
    rng = random.Random(INIT_SEED + files)
    for k in range(files):
        path = dest / f"d{k % 10}" / f"f{k:05d}.txt"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(gen_text(rng, size))


def _measure_init(files: int, size: int):
    def measure(ctx: Context, i: int) -> tuple[float, int]:
        dest = fresh(ctx.work / f"tmp-init-{files}-{i}")
        dest.mkdir(parents=True)
        _write_init_files(dest, files, size)
        total_ms = 0.0
        peak = 0
        for args in (
            ["init", "-q", "-b", "main"],
            ["add", "-A"],
            ["commit", "-qm", "initial"],
        ):
            ms, rss = ctx.timed(args, cwd=dest)
            total_ms += ms
            peak = max(peak, rss)
        shutil.rmtree(dest)
        return total_ms, peak

    return measure


def _check_init(files: int, size: int):
    def check(ctx: Context) -> None:
        ctx.ensure_work()
        label = f"check-init-{files}"
        tested = fresh(ctx.work / label / "tested")
        reference = fresh(ctx.work / label / "reference")
        tested.mkdir(parents=True)
        reference.mkdir(parents=True)
        _write_init_files(tested, files, size)
        _write_init_files(reference, files, size)
        for args in (
            ["init", "-q", "-b", "main"],
            ["add", "-A"],
            ["commit", "-qm", "initial"],
        ):
            got = ctx.run(args, cwd=tested, check=False)
            if got.returncode != 0:
                raise AssertionError(
                    f"{ctx.impl} {args} failed ({got.returncode}): "
                    f"{got.stderr.decode(errors='replace').strip()}"
                )
            ctx.ref(args, cwd=reference)
        ctx.ref(["fsck", "--full", "--strict"], cwd=tested)
        got_head = ctx.ref(["rev-parse", "--verify", "HEAD"], cwd=tested).stdout
        want_head = ctx.ref(["rev-parse", "--verify", "HEAD"], cwd=reference).stdout
        if got_head != want_head:
            raise AssertionError(
                f"commit OID mismatch: {got_head.decode().strip()} != "
                f"{want_head.decode().strip()}"
            )
        ctx.assert_parity(["cat-file", "-p", "HEAD"], cwd=tested)

    return check


def check_log_walk_medium(ctx: Context) -> None:
    ctx.assert_parity(
        ["log", "--format=%H %T", "--all"], cwd=ctx.fixtures.medium()
    )


def measure_log_walk_medium(ctx: Context, i: int) -> tuple[float, int]:
    return ctx.timed(
        ["log", "--format=%H %T", "--all"], cwd=ctx.fixtures.medium()
    )


CASES = {
    "init_add_commit_small_200x4K": CaseSpec(
        measure=_measure_init(200, 4 * 1024),
        check=_check_init(200, 4 * 1024),
    ),
    "init_add_commit_medium_2000x8K": CaseSpec(
        measure=_measure_init(2000, 8 * 1024),
        check=_check_init(2000, 8 * 1024),
    ),
    "log_walk_medium": CaseSpec(
        measure=measure_log_walk_medium,
        check=check_log_walk_medium,
    ),
}
