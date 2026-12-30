#!/usr/bin/env python3
"""Stock git baseline benchmarks for the git-in-Blood rewrite.

Runs reproducible workloads against Homebrew git (no shims), records median
wall time and peak RSS, and writes JSON + a markdown table.

Usage: python3 bench/baseline.py [--runs 5] [--warmup 1] [--json OUT]
"""
from __future__ import annotations

import argparse
import json
import os
import platform
import random
import re
import shutil
import socket
import subprocess
import sys
import time
from pathlib import Path

GIT = (
    os.environ.get("STOCK_GIT_BIN")
    or ("/opt/homebrew/bin/git" if os.access("/opt/homebrew/bin/git", os.X_OK) else None)
    or shutil.which("git")
    or "/usr/bin/git"
)
ROOT = Path(__file__).resolve().parent
WORK = ROOT / "work"
RESULTS = ROOT / "results"
TIME_BIN = "/usr/bin/time"

ENV = dict(os.environ)
ENV.update(
    {
        "GIT_CONFIG_GLOBAL": "/dev/null",
        "GIT_CONFIG_NOSYSTEM": "1",
        "GIT_AUTHOR_NAME": "bench",
        "GIT_AUTHOR_EMAIL": "bench@example.invalid",
        "GIT_COMMITTER_NAME": "bench",
        "GIT_COMMITTER_EMAIL": "bench@example.invalid",
        "GIT_AUTHOR_DATE": "2026-01-01T00:00:00+0000",
        "GIT_COMMITTER_DATE": "2026-01-01T00:00:00+0000",
        "LC_ALL": "C",
    }
)

SIZES = {
    "small": dict(files=200, size=4 * 1024, commits=1),
    "medium": dict(files=2000, size=8 * 1024, commits=25),
}


def run(cmd, cwd=None, input_bytes=None, check=True):
    return subprocess.run(
        cmd,
        cwd=cwd,
        input=input_bytes,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        env=ENV,
        check=check,
    )


def git(args, cwd=None, **kw):
    return run([GIT, *args], cwd=cwd, **kw)


def timed(cmd, cwd=None):
    """Run cmd under /usr/bin/time -l, return (ms, rss_bytes)."""
    t0 = time.perf_counter()
    p = subprocess.run(
        [TIME_BIN, "-l", *cmd],
        cwd=cwd,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.PIPE,
        env=ENV,
    )
    ms = (time.perf_counter() - t0) * 1000.0
    if p.returncode != 0:
        err = p.stderr.decode(errors="replace").strip().splitlines()
        raise RuntimeError(f"{cmd} failed: " + " | ".join(err[:6]))
    m = re.search(r"(\d+)\s+maximum resident set size", p.stderr.decode())
    rss = int(m.group(1)) if m else 0
    return ms, rss


def word(rng: random.Random) -> str:
    cons = "bcdfghklmnprstvz"
    vow = "aeiou"
    n = rng.randint(2, 4)
    return "".join(
        cons[rng.randrange(len(cons))] + vow[rng.randrange(len(vow))] for _ in range(n)
    )


def gen_text(rng: random.Random, size: int, mutate: bool = False) -> bytes:
    out = bytearray()
    if mutate:
        out += b"# change\n"
    while len(out) < size:
        line = " ".join(word(rng) for _ in range(12)) + "\n"
        out += line.encode()
    return bytes(out[:size])


def build_repo(name: str, files: int, size: int, commits: int) -> Path:
    """Create a deterministic repo at WORK/src-<name> with `commits` commits."""
    dest = WORK / f"src-{name}"
    if dest.exists():
        return dest
    dest.mkdir(parents=True)
    rng = random.Random(0xC0FFEE + files)
    git(["init", "-q", "-b", "main"], cwd=dest)
    names = [f"dir{i % 10}/file{i:05d}.txt" for i in range(files)]
    for n in names:
        p = dest / n
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(gen_text(rng, size))
    git(["add", "-A"], cwd=dest)
    git(["commit", "-qm", "initial"], cwd=dest)
    for c in range(1, commits):
        for _ in range(5):
            n = names[rng.randrange(len(names))]
            (dest / n).write_bytes(gen_text(rng, size, mutate=True))
        git(["add", "-A"], cwd=dest)
        git(["commit", "-qm", f"change {c}"], cwd=dest)
    return dest


def setup():
    WORK.mkdir(parents=True, exist_ok=True)
    RESULTS.mkdir(parents=True, exist_ok=True)
    repos = {}
    for name, spec in SIZES.items():
        src = build_repo(name, **spec)
        repos[name] = src
    # Bare copy of medium for clone/push benchmarks (gc'd).
    bare = WORK / "repos" / "medium.git"
    if not bare.exists():
        bare.parent.mkdir(parents=True, exist_ok=True)
        run([GIT, "clone", "-q", "--bare", str(repos["medium"]), str(bare)])
        git(["gc", "-q", "--prune=now"], cwd=bare)
    repos["medium_bare"] = bare
    return repos



def drop_bench_refs(bare: Path) -> None:
    """Delete every refs/heads/bench-* ref and prune its objects.

    for-each-ref treats a pattern without a glob as exact, so the trailing
    wildcard is required; without it this silently deletes nothing.
    """
    refs = git(
        ["for-each-ref", "--format=%(refname)", "refs/heads/bench-*"], cwd=bare
    ).stdout.decode().split()
    for ref in refs:
        git(["update-ref", "-d", ref], cwd=bare)
    git(["gc", "-q", "--prune=now"], cwd=bare)
    left = git(
        ["for-each-ref", "--format=%(refname)", "refs/heads/bench-*"], cwd=bare
    ).stdout.decode().split()
    if left:
        raise RuntimeError(f"bench refs survived cleanup: {left[:5]}")

def fresh(path: Path) -> Path:
    if path.exists():
        shutil.rmtree(path)
    return path


def bench_case(fn, runs: int, warmup: int):
    times, rss = [], 0
    for i in range(warmup + runs):
        ms, r = fn(i)
        if i >= warmup:
            times.append(ms)
            rss = max(rss, r)
    times.sort()
    median = times[len(times) // 2] if len(times) % 2 else sum(times) / len(times)
    return {
        "median_ms": round(median, 2),
        "min_ms": round(min(times), 2),
        "max_ms": round(max(times), 2),
        "runs_ms": [round(t, 2) for t in times],
        "peak_rss_mib": round(rss / (1024 * 1024), 1),
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--runs", type=int, default=5)
    ap.add_argument("--warmup", type=int, default=1)
    ap.add_argument("--json", default=str(RESULTS / "baseline-stock-git.json"))
    args = ap.parse_args()

    repos = setup()
    small, medium, bare = repos["small"], repos["medium"], repos["medium_bare"]
    cases = {}

    # 1. Fresh init + add + commit (small and medium).
    def case_init(spec):
        files, size = spec

        def fn(i):
            d = fresh(WORK / f"tmp-init-{files}-{i}")
            d.mkdir(parents=True)
            rng = random.Random(0xABCD + files)
            for k in range(files):
                p = d / f"d{k % 10}/f{k:05d}.txt"
                p.parent.mkdir(parents=True, exist_ok=True)
                p.write_bytes(gen_text(rng, size))
            total_ms, peak = 0.0, 0
            for c in (
                [GIT, "init", "-q", "-b", "main"],
                [GIT, "add", "-A"],
                [GIT, "commit", "-qm", "initial"],
            ):
                ms, r = timed(c, cwd=d)
                total_ms += ms
                peak = max(peak, r)
            shutil.rmtree(d)
            return total_ms, peak

        return fn

    cases["init_add_commit_small_200x4K"] = bench_case(
        case_init((200, 4 * 1024)), args.runs, args.warmup
    )
    cases["init_add_commit_medium_2000x8K"] = bench_case(
        case_init((2000, 8 * 1024)), args.runs, args.warmup
    )

    # 2. status (clean).
    cases["status_clean_medium"] = bench_case(
        lambda i: timed([GIT, "status", "--porcelain"], cwd=medium), args.runs, args.warmup
    )

    # 3. status (dirty: 1 modified + 1 untracked). Prepare a scratch copy.
    dirty = WORK / "dirty-medium"
    if not dirty.exists():
        run([GIT, "clone", "-q", str(medium), str(dirty)])
    target = sorted(p for p in (dirty / "dir0").glob("*.txt"))[0]

    def dirty_status(i):
        target.write_bytes(target.read_bytes() + b"\n# dirty\n")
        wt = dirty / "untracked.txt"
        wt.write_bytes(b"x" * 64)
        try:
            return timed([GIT, "status", "--porcelain"], cwd=dirty)
        finally:
            run([GIT, "checkout", "-q", "--", str(target)], cwd=dirty)
            wt.unlink(missing_ok=True)

    cases["status_dirty_medium"] = bench_case(dirty_status, args.runs, args.warmup)

    # 4. log walk.
    cases["log_walk_medium"] = bench_case(
        lambda i: timed([GIT, "log", "--format=%H %T", "--all"], cwd=medium),
        args.runs,
        args.warmup,
    )

    # 5. cat-file --batch-check all objects.
    cases["cat_file_check_all_medium"] = bench_case(
        lambda i: timed(
            [GIT, "cat-file", "--batch-all-objects", "--batch-check"], cwd=medium
        ),
        args.runs,
        args.warmup,
    )

    # 6. cat-file --batch (full inflate of every object).
    def full_read(i):
        t0 = time.perf_counter()
        p = subprocess.run(
            [TIME_BIN, "-l", GIT, "cat-file", "--batch-all-objects", "--batch"],
            cwd=medium,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.PIPE,
            env=ENV,
        )
        ms = (time.perf_counter() - t0) * 1000.0
        if p.returncode != 0:
            err = p.stderr.decode(errors="replace").strip().splitlines()
            raise RuntimeError("cat-file failed: " + " | ".join(err[:6]))
        rss_re = re.search(r"(\d+)\s+maximum resident set size", p.stderr.decode())
        return ms, int(rss_re.group(1)) if rss_re else 0

    cases["cat_file_full_inflate_all_medium"] = bench_case(
        full_read, args.runs, args.warmup
    )

    # 7. repack -adq on a copy of the bare repo.
    rp = WORK / "repack.git"

    def repack(i):
        fresh(rp)
        shutil.copytree(bare, rp)
        return timed([GIT, "repack", "-adq"], cwd=rp)

    cases["repack_all_medium"] = bench_case(repack, args.runs, args.warmup)

    # 8. clone --no-local from disk.
    def clone_local(i):
        d = fresh(WORK / f"tmp-clone-local-{i}")
        ms, r = timed([GIT, "clone", "-q", "--no-local", str(bare), str(d)])
        shutil.rmtree(d)
        return ms, r

    cases["clone_local_medium"] = bench_case(clone_local, args.runs, args.warmup)

    # 9. clone over git:// (smart protocol, git daemon).
    sock = socket.socket()
    sock.bind(("127.0.0.1", 0))
    port = sock.getsockname()[1]
    sock.close()
    daemon = subprocess.Popen(
        [
            GIT,
            "daemon",
            "--reuseaddr",
            "--listen=127.0.0.1",
            f"--port={port}",
            "--export-all",
            f"--base-path={WORK / 'repos'}",
            str(WORK / "repos"),
        ],
        env=ENV,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    try:
        time.sleep(0.5)
        url = f"git://127.0.0.1:{port}/medium.git"

        def clone_daemon(i):
            d = fresh(WORK / f"tmp-clone-daemon-{i}")
            ms, r = timed([GIT, "clone", "-q", url, str(d)])
            shutil.rmtree(d)
            return ms, r

        cases["clone_git_daemon_medium"] = bench_case(
            clone_daemon, args.runs, args.warmup
        )

        # 10. fetch (no-op) over git:// from an existing clone.
        fetcher = WORK / "fetcher"
        if not fetcher.exists():
            run([GIT, "clone", "-q", url, str(fetcher)])
        git(["remote", "set-url", "origin", url], cwd=fetcher)
        cases["fetch_uptodate_daemon_medium"] = bench_case(
            lambda i: timed([GIT, "fetch", "-q", "origin"], cwd=fetcher),
            args.runs,
            args.warmup,
        )
    finally:
        daemon.terminate()
        daemon.wait(timeout=5)

    # 11. push one small commit to bare (local transport).
    pusher = WORK / "pusher"
    if not pusher.exists():
        run([GIT, "clone", "-q", str(bare), str(pusher)])
    git(["remote", "set-url", "origin", str(bare)], cwd=pusher)
    drop_bench_refs(bare)
    counter = {"n": int(time.time()) % 1000000}

    def push(i):
        counter["n"] += 1
        n = counter["n"]
        p = pusher / "dir0" / "file00000.txt"
        p.write_bytes(p.read_bytes() + f"\n# push {n}\n".encode())
        git(["add", "-A"], cwd=pusher)
        git(["commit", "-qm", f"push {n}"], cwd=pusher)
        return timed([GIT, "push", "-q", "origin", f"HEAD:refs/heads/bench-{n}"], cwd=pusher)

    cases["push_one_commit_bare"] = bench_case(push, args.runs, args.warmup)

    # 12. hash-object (no write) over all medium files.
    allfiles = sorted(p for p in medium.rglob("*") if p.is_file() and ".git" not in p.parts)
    listing = ("\n".join(str(p) for p in allfiles) + "\n").encode()

    def hash_only(i):
        t0 = time.perf_counter()
        p = subprocess.run(
            [TIME_BIN, "-l", GIT, "hash-object", "--stdin-paths"],
            cwd=medium,
            input=listing,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.PIPE,
            env=ENV,
        )
        ms = (time.perf_counter() - t0) * 1000.0
        if p.returncode != 0:
            err = p.stderr.decode(errors="replace").strip().splitlines()
            raise RuntimeError("hash-object failed: " + " | ".join(err[:6]))
        m = re.search(r"(\d+)\s+maximum resident set size", p.stderr.decode())
        return ms, int(m.group(1)) if m else 0

    cases["hash_object_all_medium"] = bench_case(hash_only, args.runs, args.warmup)

    # Sizes / facts. Drop this run's pushed refs and prune their objects so the
    # measured repository is the same 25-commit medium history every time.
    drop_bench_refs(bare)
    obj_total = git(
        ["cat-file", "--batch-all-objects", "--batch-check=%(objectsize)"], cwd=bare
    )
    raw_bytes = sum(int(x) for x in obj_total.stdout.split())
    git_dir = bare / "objects"
    pack_bytes = sum(p.stat().st_size for p in git_dir.rglob("*.pack"))
    facts = {
        "git_version": git(["--version"]).stdout.decode().strip(),
        "git_binary_bytes": Path("/opt/homebrew/opt/git/bin/git").resolve().stat().st_size,
        "git_exec_dir_bytes": int(
            subprocess.run(["du", "-sk", "/opt/homebrew/opt/git/libexec/git-core"],
                           capture_output=True, text=True).stdout.split()[0]
        ) * 1024,
        "host": platform.platform(),
        "cpu": subprocess.run(["sysctl", "-n", "machdep.cpu.brand_string"],
                              capture_output=True, text=True).stdout.strip(),
        "runs": args.runs,
        "warmup": args.warmup,
        "medium_source_files": len(allfiles),
        "medium_source_bytes": sum(p.stat().st_size for p in allfiles),
        "medium_objects": len(obj_total.stdout.splitlines()),
        "medium_raw_object_bytes": raw_bytes,
        "medium_pack_bytes": pack_bytes,
    }

    out = {"facts": facts, "cases": cases}
    Path(args.json).parent.mkdir(parents=True, exist_ok=True)
    Path(args.json).write_text(json.dumps(out, indent=2) + "\n")

    # Markdown table to stdout.
    print(f"git {facts['git_version']} on {facts['cpu']}")
    print(f"raw object bytes {raw_bytes:,} -> pack {pack_bytes:,} "
          f"({pack_bytes / raw_bytes * 100:.1f}%)")
    print()
    print("| Case | median ms | min ms | max ms | peak RSS MiB |")
    print("|---|---:|---:|---:|---:|")
    for k, v in cases.items():
        print(f"| {k} | {v['median_ms']:.2f} | {v['min_ms']:.2f} | "
              f"{v['max_ms']:.2f} | {v['peak_rss_mib']:.1f} |")
    print(f"\nwrote {args.json}")


if __name__ == "__main__":
    try:
        main()
    except subprocess.CalledProcessError as e:
        print(e.stderr.decode(), file=sys.stderr)
        raise
