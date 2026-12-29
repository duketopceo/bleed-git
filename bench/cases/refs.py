#!/usr/bin/env python3
"""Repository layout, config, and refs: U4 read-path cases."""
from __future__ import annotations

import shutil

from bench.fixtures import CaseSpec, Context, fresh, run

REF_FORMAT = "%(refname) %(objectname) %(objecttype)"
CONFIG_LIST = ["config", "--local", "--list"]


def measure_config_read_medium(ctx: Context, i: int) -> tuple[float, int]:
    return ctx.timed(CONFIG_LIST, cwd=ctx.refs_medium())


def measure_refs_read_medium(ctx: Context, i: int) -> tuple[float, int]:
    return ctx.timed(
        ["for-each-ref", f"--format={REF_FORMAT}"], cwd=ctx.refs_medium()
    )


def check_refs_config_medium(ctx: Context) -> None:
    repo = ctx.refs_medium()
    ctx.assert_parity(CONFIG_LIST, cwd=repo)
    ctx.assert_parity(["config", "--local", "--get", "bench.key0999"], cwd=repo)
    ctx.assert_parity(
        ["for-each-ref", f"--format={REF_FORMAT}"], cwd=repo
    )
    ctx.assert_parity(["show-ref", "--heads"], cwd=repo)
    ctx.assert_parity(["rev-parse", "--verify", "HEAD"], cwd=repo)
    ctx.assert_parity(["symbolic-ref", "HEAD"], cwd=repo)

    interop = fresh(ctx.work / "refs-config-interop")
    shutil.copytree(repo, interop)
    head = ctx.ref(["rev-parse", "--verify", "HEAD"], cwd=interop).stdout.decode().strip()
    new_ref = "refs/heads/bench-0500"
    if ctx.run(["update-ref", new_ref, head], cwd=interop, check=False).returncode:
        raise AssertionError("tested binary failed update-ref")
    stock_ref = run(
        [ctx.reference_git, "show-ref", "--hash", new_ref], cwd=interop
    ).stdout.decode().strip()
    if stock_ref != head:
        raise AssertionError(f"stock cannot read written ref: {stock_ref!r}")
    ctx.run(["symbolic-ref", "refs/heads/bench-alias", "refs/heads/main"], cwd=interop)
    if ctx.ref(["symbolic-ref", "refs/heads/bench-alias"], cwd=interop).stdout != b"refs/heads/main\n":
        raise AssertionError("stock cannot read written symbolic ref")
    ctx.run(["config", "--local", "bench.interop", "one"], cwd=interop)
    if ctx.ref(["config", "--local", "--get", "bench.interop"], cwd=interop).stdout != b"one\n":
        raise AssertionError("stock cannot read written config value")
    if ctx.impl == "blood":
        ctx.ref(["fsck", "--full", "--strict"], cwd=interop)


CASES = {
    "config_read_medium": CaseSpec(
        measure=measure_config_read_medium,
        check=check_refs_config_medium,
    ),
    "refs_read_medium": CaseSpec(
        measure=measure_refs_read_medium,
        check=check_refs_config_medium,
    ),
}
