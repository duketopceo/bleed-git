#!/usr/bin/env python3
"""Pack read/write cases: local clones and pack verification."""
from __future__ import annotations

import shutil

from bench.fixtures import (
    CaseSpec,
    Context,
    fresh,
    ref_reachable_objects,
    verify_pack_layout,
    verify_repo_matches,
)


def measure_clone_local_medium(ctx: Context, i: int) -> tuple[float, int]:
    ctx.ensure_work()
    dest = fresh(ctx.work / f"tmp-clone-local-{i}")
    try:
        return ctx.timed(
            [
                "clone",
                "-q",
                "--no-local",
                str(ctx.fixtures.medium_bare()),
                str(dest),
            ]
        )
    finally:
        if dest.exists():
            shutil.rmtree(dest)


def check_clone_local_medium(ctx: Context) -> None:
    ctx.ensure_work()
    dest = fresh(ctx.work / "check-clone-local")
    got = ctx.run(
        [
            "clone",
            "-q",
            "--no-local",
            str(ctx.fixtures.medium_bare()),
            str(dest),
        ],
        check=False,
    )
    if got.returncode != 0:
        raise AssertionError(
            f"{ctx.impl} clone failed ({got.returncode}): "
            f"{got.stderr.decode(errors='replace').strip()}"
        )
    verify_repo_matches(ctx, ctx.fixtures.medium_bare(), dest)
    reachable = ref_reachable_objects(ctx, ctx.fixtures.medium_bare())
    verify_pack_layout(ctx, dest, {line.split()[0] for line in reachable})


CASES = {
    "clone_local_medium": CaseSpec(
        measure=measure_clone_local_medium,
        check=check_clone_local_medium,
    ),
}
