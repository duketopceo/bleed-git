#!/usr/bin/env python3
"""Repository maintenance cases: repack and object verification."""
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


def measure_repack_all_medium(ctx: Context, i: int) -> tuple[float, int]:
    ctx.ensure_work()
    repo = fresh(ctx.work / f"tmp-repack-{i}")
    shutil.copytree(ctx.fixtures.medium_bare(), repo)
    try:
        return ctx.timed(["repack", "-adq"], cwd=repo)
    finally:
        if repo.exists():
            shutil.rmtree(repo)


def check_repack_all_medium(ctx: Context) -> None:
    ctx.ensure_work()
    repo = fresh(ctx.work / "check-repack")
    shutil.copytree(ctx.fixtures.medium_bare(), repo)
    got = ctx.run(["repack", "-adq"], cwd=repo, check=False)
    if got.returncode != 0:
        raise AssertionError(
            f"{ctx.impl} repack failed ({got.returncode}): "
            f"{got.stderr.decode(errors='replace').strip()}"
        )
    verify_repo_matches(ctx, ctx.fixtures.medium_bare(), repo)
    before = ref_reachable_objects(ctx, ctx.fixtures.medium_bare())
    after = ref_reachable_objects(ctx, repo)
    if before != after:
        raise AssertionError("repack changed the reachable object graph")
    oids = {line.split()[0] for line in before}
    verify_pack_layout(ctx, repo, oids)
    forced = ctx.run(["repack", "-adfq"], cwd=repo, check=False)
    if forced.returncode != 0:
        raise AssertionError(
            f"{ctx.impl} forced repack failed ({forced.returncode}): "
            f"{forced.stderr.decode(errors='replace').strip()}"
        )
    verify_repo_matches(ctx, ctx.fixtures.medium_bare(), repo)
    verify_pack_layout(ctx, repo, oids)


CASES = {
    "repack_all_medium": CaseSpec(
        measure=measure_repack_all_medium,
        check=check_repack_all_medium,
    ),
}
