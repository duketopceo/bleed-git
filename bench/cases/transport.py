#!/usr/bin/env python3
"""Transport cases: git:// daemon clone/fetch and local push."""
from __future__ import annotations

import shutil

from bench.fixtures import (
    CaseSpec,
    Context,
    drop_bench_refs,
    fresh,
    ref_refs,
    verify_repo_matches,
)


def measure_clone_git_daemon_medium(ctx: Context, i: int) -> tuple[float, int]:
    url = ctx.ensure_daemon_url()
    ctx.ensure_work()
    dest = fresh(ctx.work / f"tmp-clone-daemon-{i}")
    try:
        return ctx.timed(["clone", "-q", url, str(dest)])
    finally:
        if dest.exists():
            shutil.rmtree(dest)


def check_clone_git_daemon_medium(ctx: Context) -> None:
    url = ctx.ensure_daemon_url()
    ctx.ensure_work()
    dest = fresh(ctx.work / "check-clone-daemon")
    got = ctx.run(["clone", "-q", url, str(dest)], check=False)
    if got.returncode != 0:
        raise AssertionError(
            f"{ctx.impl} daemon clone failed ({got.returncode}): "
            f"{got.stderr.decode(errors='replace').strip()}"
        )
    verify_repo_matches(ctx, ctx.fixtures.medium_bare(), dest)


def measure_fetch_uptodate_daemon_medium(
    ctx: Context, i: int
) -> tuple[float, int]:
    url = ctx.ensure_daemon_url()
    fetcher = ctx.fetcher(url)
    return ctx.timed(["fetch", "-q", "origin"], cwd=fetcher)


def check_fetch_uptodate_daemon_medium(ctx: Context) -> None:
    url = ctx.ensure_daemon_url()
    fetcher = ctx.fetcher(url)
    before_refs = ref_refs(ctx, fetcher)
    before_head = ctx.ref(["rev-parse", "--verify", "HEAD"], cwd=fetcher).stdout
    got = ctx.run(["fetch", "-q", "origin"], cwd=fetcher, check=False)
    if got.returncode != 0:
        raise AssertionError(
            f"{ctx.impl} fetch failed ({got.returncode}): "
            f"{got.stderr.decode(errors='replace').strip()}"
        )
    ctx.ref(["fsck", "--full", "--strict"], cwd=fetcher)
    after_refs = ref_refs(ctx, fetcher)
    after_head = ctx.ref(["rev-parse", "--verify", "HEAD"], cwd=fetcher).stdout
    if before_refs != after_refs or before_head != after_head:
        raise AssertionError("no-op fetch changed local refs or HEAD")


def measure_push_one_commit_bare(ctx: Context, i: int) -> tuple[float, int]:
    pusher, n = ctx.prepare_push_commit()
    return ctx.timed(
        ["push", "-q", "origin", f"HEAD:refs/heads/bench-{n}"], cwd=pusher
    )


def check_push_one_commit_bare(ctx: Context) -> None:
    ctx.ensure_work()
    root = fresh(ctx.work / "check-push")
    root.mkdir(parents=True)
    bare = root / "bare.git"
    shutil.copytree(ctx.fixtures.medium_bare(), bare)
    drop_bench_refs(ctx.reference_git, bare)
    pusher = root / "pusher"
    ctx.ref(["clone", "-q", str(bare), str(pusher)])
    target = pusher / "dir0" / "file00000.txt"
    target.write_bytes(target.read_bytes() + b"\n# push check\n")
    ctx.ref(["add", "-A"], cwd=pusher)
    ctx.ref(["commit", "-qm", "push check"], cwd=pusher)
    local_head = ctx.ref(["rev-parse", "HEAD"], cwd=pusher).stdout.decode().strip()
    ref = "refs/heads/bench-check"
    got = ctx.run(
        ["push", "-q", "origin", f"HEAD:{ref}"], cwd=pusher, check=False
    )
    if got.returncode != 0:
        raise AssertionError(
            f"{ctx.impl} push failed ({got.returncode}): "
            f"{got.stderr.decode(errors='replace').strip()}"
        )
    remote = ctx.ref(["rev-parse", "--verify", ref], cwd=bare).stdout.decode().strip()
    if remote != local_head:
        raise AssertionError(f"remote ref {ref} = {remote}, expected {local_head}")
    ctx.ref(["fsck", "--full", "--strict"], cwd=bare)


def measure_clone_http_local(ctx: Context, i: int) -> tuple[float, int]:
    url = ctx.ensure_http_url()
    ctx.ensure_work()
    dest = fresh(ctx.work / f"tmp-clone-http-{i}")
    try:
        return ctx.timed(["clone", "-q", url, str(dest)])
    finally:
        if dest.exists():
            shutil.rmtree(dest)


def check_clone_http_local(ctx: Context) -> None:
    url = ctx.ensure_http_url()
    ctx.ensure_work()
    dest = fresh(ctx.work / "check-clone-http")
    got = ctx.run(["clone", "-q", url, str(dest)], check=False)
    if got.returncode != 0:
        raise AssertionError(
            f"{ctx.impl} HTTP clone failed ({got.returncode}): "
            f"{got.stderr.decode(errors='replace').strip()}"
        )
    verify_repo_matches(ctx, ctx.fixtures.medium_bare(), dest)
    ctx.ref(["fsck", "--full", "--strict"], cwd=dest)


def measure_push_http_local(ctx: Context, i: int) -> tuple[float, int]:
    url = ctx.ensure_http_url()
    pusher, n = ctx.prepare_push_commit()
    return ctx.timed(
        ["push", "-q", url, f"HEAD:refs/heads/http-bench-{n}"], cwd=pusher
    )


def check_push_http_local(ctx: Context) -> None:
    url = ctx.ensure_http_url()
    ctx.ensure_work()
    root = fresh(ctx.work / "check-http-push")
    root.mkdir(parents=True)
    pusher = root / "pusher"
    ctx.ref(["clone", "-q", str(ctx.fixtures.medium_bare()), str(pusher)])
    target = pusher / "dir0" / "file00000.txt"
    target.write_bytes(target.read_bytes() + b"\n# http push check\n")
    ctx.ref(["add", "-A"], cwd=pusher)
    ctx.ref(["commit", "-qm", "http push check"], cwd=pusher)
    local_head = ctx.ref(["rev-parse", "HEAD"], cwd=pusher).stdout.decode().strip()
    ref = "refs/heads/http-check"
    got = ctx.run(["push", "-q", url, f"HEAD:{ref}"], cwd=pusher, check=False)
    if got.returncode != 0:
        raise AssertionError(
            f"{ctx.impl} HTTP push failed ({got.returncode}): "
            f"{got.stderr.decode(errors='replace').strip()}"
        )
    bare = ctx.ensure_http_root() / "medium.git"
    remote = ctx.ref(["rev-parse", "--verify", ref], cwd=bare).stdout.decode().strip()
    if remote != local_head:
        raise AssertionError(f"HTTP remote ref {ref} = {remote}, expected {local_head}")
    ctx.ref(["fsck", "--full", "--strict"], cwd=bare)


CASES = {
    "clone_git_daemon_medium": CaseSpec(
        measure=measure_clone_git_daemon_medium,
        check=check_clone_git_daemon_medium,
    ),
    "fetch_uptodate_daemon_medium": CaseSpec(
        measure=measure_fetch_uptodate_daemon_medium,
        check=check_fetch_uptodate_daemon_medium,
    ),
    "push_one_commit_bare": CaseSpec(
        measure=measure_push_one_commit_bare,
        check=check_push_one_commit_bare,
    ),
    "clone_http_local": CaseSpec(
        measure=measure_clone_http_local,
        check=check_clone_http_local,
    ),
    "push_http_local": CaseSpec(
        measure=measure_push_http_local,
        check=check_push_http_local,
    ),
}
