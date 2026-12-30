#!/usr/bin/env python3
"""Shared benchmark fixtures and measurement helpers.

Both stock git and the Blood binary use this module, so every case, fixture,
and environment pin is identical across implementations.
"""
from __future__ import annotations

import os
import platform
import random
import re
import shutil
import socket
import subprocess
import threading
import time
import http.server
import socketserver
from urllib.parse import urlsplit
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable, Mapping, Sequence

ROOT = Path(__file__).resolve().parent
WORK = ROOT / "work"
RESULTS = ROOT / "results"
TIME_BIN = "/usr/bin/time"
STOCK_GIT = (
    os.environ.get("STOCK_GIT_BIN")
    or ("/opt/homebrew/bin/git" if os.access("/opt/homebrew/bin/git", os.X_OK) else None)
    or shutil.which("git")
    or "/usr/bin/git"
)

SIZES = {
    "small": dict(files=200, size=4 * 1024, commits=1),
    "medium": dict(files=2000, size=8 * 1024, commits=25),
}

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

@dataclass(frozen=True)
class CaseSpec:
    measure: Callable[["Context", int], tuple[float, int]]
    check: Callable[["Context"], None]


def run(
    cmd: Sequence[str],
    cwd: Path | None = None,
    input_bytes: bytes | None = None,
    check: bool = True,
) -> subprocess.CompletedProcess[bytes]:
    return subprocess.run(
        list(cmd),
        cwd=cwd,
        input=input_bytes,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        env=ENV,
        check=check,
    )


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


def _fixture_names(files: int) -> list[str]:
    return [f"dir{i % 10}/file{i:05d}.txt" for i in range(files)]


def build_repo(dest: Path, binary: str, files: int, size: int, commits: int) -> Path:
    """Create a deterministic repo with `commits` commits using `binary`.

    Matches bench/baseline.py's generator exactly, including keeping one RNG
    stream from initial file generation through every mutation.
    """
    if dest.exists():
        return dest
    dest.mkdir(parents=True)
    rng = random.Random(0xC0FFEE + files)
    run([binary, "init", "-q", "-b", "main"], cwd=dest)
    names = _fixture_names(files)
    for name in names:
        path = dest / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(gen_text(rng, size))
    run([binary, "add", "-A"], cwd=dest)
    run([binary, "commit", "-qm", "initial"], cwd=dest)
    for c in range(1, commits):
        for _ in range(5):
            name = names[rng.randrange(len(names))]
            (dest / name).write_bytes(gen_text(rng, size, mutate=True))
        run([binary, "add", "-A"], cwd=dest)
        run([binary, "commit", "-qm", f"change {c}"], cwd=dest)
    return dest


def parse_time_output(text: str) -> int:
    """Parse peak RSS bytes from macOS `time -l` or GNU `time -v` output."""
    mac = re.search(r"(\d+)\s+maximum resident set size", text)
    if mac:
        return int(mac.group(1))
    gnu = re.search(r"Maximum resident set size \(kbytes\):\s*(\d+)", text)
    if gnu:
        return int(gnu.group(1)) * 1024
    return 0


TIME_FLAG = "-l" if platform.system() == "Darwin" else "-v"


def timed(
    cmd: Sequence[str],
    cwd: Path | None = None,
    stdout: int | None = subprocess.DEVNULL,
) -> tuple[float, int]:
    """Run cmd under /usr/bin/time, returning (wall_ms, peak_rss_bytes)."""
    t0 = time.perf_counter()
    proc = subprocess.run(
        [TIME_BIN, TIME_FLAG, *cmd],
        cwd=cwd,
        stdout=stdout,
        stderr=subprocess.PIPE,
        env=ENV,
    )
    ms = (time.perf_counter() - t0) * 1000.0
    if proc.returncode != 0:
        err = proc.stderr.decode(errors="replace").strip().splitlines()
        raise RuntimeError(f"{list(cmd)} failed: " + " | ".join(err[:6]))
    return ms, parse_time_output(proc.stderr.decode(errors="replace"))


def timed_with_input(
    cmd: Sequence[str],
    cwd: Path,
    input_bytes: bytes,
) -> tuple[float, int]:
    """Like timed(), forwarding stdin and discarding stdout."""
    t0 = time.perf_counter()
    proc = subprocess.run(
        [TIME_BIN, TIME_FLAG, *cmd],
        cwd=cwd,
        input=input_bytes,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.PIPE,
        env=ENV,
    )
    ms = (time.perf_counter() - t0) * 1000.0
    if proc.returncode != 0:
        err = proc.stderr.decode(errors="replace").strip().splitlines()
        raise RuntimeError(f"{list(cmd)} failed: " + " | ".join(err[:6]))
    return ms, parse_time_output(proc.stderr.decode(errors="replace"))


def fresh(path: Path) -> Path:
    if path.exists():
        shutil.rmtree(path)
    return path


def drop_bench_refs(binary: str, bare: Path) -> None:
    """Delete refs/heads/bench-* and prune objects.

    for-each-ref treats a pattern without a glob as exact, so the trailing
    wildcard is required.
    """
    pattern = "refs/heads/bench-*"
    refs = run(
        [binary, "for-each-ref", "--format=%(refname)", pattern], cwd=bare
    ).stdout.decode().split()
    for ref in refs:
        run([binary, "update-ref", "-d", ref], cwd=bare)
    run([binary, "gc", "-q", "--prune=now"], cwd=bare)
    left = run(
        [binary, "for-each-ref", "--format=%(refname)", pattern], cwd=bare
    ).stdout.decode().split()
    if left:
        raise RuntimeError(f"bench refs survived cleanup: {left[:5]}")


def bench_case(
    fn: Callable[[int], tuple[float, int]], runs: int, warmup: int
) -> dict[str, object]:
    times: list[float] = []
    peak_rss = 0
    for i in range(warmup + runs):
        ms, rss = fn(i)
        if i >= warmup:
            times.append(ms)
            peak_rss = max(peak_rss, rss)
    ordered = sorted(times)
    median = (
        ordered[len(ordered) // 2]
        if len(ordered) % 2
        else sum(ordered[len(ordered) // 2 - 1 : len(ordered) // 2 + 1]) / 2
    )
    return {
        "median_ms": round(median, 2),
        "min_ms": round(min(times), 2),
        "max_ms": round(max(times), 2),
        "runs_ms": [round(t, 2) for t in ordered],
        "peak_rss_mib": round(peak_rss / (1024 * 1024), 1),
    }


class Fixtures:
    """Canonical stock-created repositories shared by every implementation.

    Built once from the pinned environment; implementations only read them.
    """

    def __init__(
        self,
        root: Path,
        reference_git: str = STOCK_GIT,
        sizes: Mapping[str, dict[str, int]] = SIZES,
    ) -> None:
        self.root = root
        self.reference_git = reference_git
        self.sizes = dict(sizes)
        self._repos: dict[str, Path] = {}

    def repo(self, name: str) -> Path:
        if name not in self._repos:
            self.root.mkdir(parents=True, exist_ok=True)
            spec = self.sizes[name]
            dest = self.root / f"src-{name}"
            self._repos[name] = build_repo(
                dest,
                self.reference_git,
                files=spec["files"],
                size=spec["size"],
                commits=spec["commits"],
            )
        return self._repos[name]

    def medium(self) -> Path:
        return self.repo("medium")

    def small(self) -> Path:
        return self.repo("small")

    def medium_bare(self) -> Path:
        if "medium_bare" not in self._repos:
            bare = self.root / "repos" / "medium.git"
            if not bare.exists():
                bare.parent.mkdir(parents=True, exist_ok=True)
                run(
                    [
                        self.reference_git,
                        "clone",
                        "-q",
                        "--bare",
                        str(self.medium()),
                        str(bare),
                    ]
                )
                run(
                    [self.reference_git, "gc", "-q", "--prune=now"],
                    cwd=bare,
                )
            self._repos["medium_bare"] = bare
        return self._repos["medium_bare"]

    def medium_files(self) -> list[Path]:
        medium = self.medium()
        return sorted(
            p for p in medium.rglob("*") if p.is_file() and ".git" not in p.parts
        )


@dataclass
class Context:
    impl: str
    binary: str
    server_binary: str
    reference_git: str
    work: Path
    fixtures: Fixtures
    _dirty: Path | None = field(default=None, init=False, repr=False)
    _refs_medium: Path | None = field(default=None, init=False, repr=False)
    _push_bare: Path | None = field(default=None, init=False, repr=False)
    _pusher: Path | None = field(default=None, init=False, repr=False)
    _fetcher: Path | None = field(default=None, init=False, repr=False)
    _listing: bytes | None = field(default=None, init=False, repr=False)
    _daemon_port: int = field(default=0, init=False, repr=False)
    _daemon_proc: subprocess.Popen[bytes] | None = field(default=None, init=False, repr=False)
    _push_counter: int = field(default=0, init=False, repr=False)
    _http_server: object | None = field(default=None, init=False, repr=False)
    _http_root: Path | None = field(default=None, init=False, repr=False)

    def ensure_work(self) -> None:
        self.work.mkdir(parents=True, exist_ok=True)

    def run(
        self,
        args: Sequence[str],
        cwd: Path | None = None,
        input_bytes: bytes | None = None,
        check: bool = True,
    ) -> subprocess.CompletedProcess[bytes]:
        return run([self.binary, *args], cwd=cwd, input_bytes=input_bytes, check=check)

    def ref(
        self,
        args: Sequence[str],
        cwd: Path | None = None,
        input_bytes: bytes | None = None,
        check: bool = True,
    ) -> subprocess.CompletedProcess[bytes]:
        return run(
            [self.reference_git, *args],
            cwd=cwd,
            input_bytes=input_bytes,
            check=check,
        )

    def timed(
        self, args: Sequence[str], cwd: Path | None = None
    ) -> tuple[float, int]:
        return timed([self.binary, *args], cwd=cwd)

    def assert_parity(
        self,
        args: Sequence[str],
        cwd: Path,
        input_bytes: bytes | None = None,
        label: str = "",
    ) -> None:
        """Assert tested output matches stock byte-for-byte."""
        got = self.run(args, cwd=cwd, input_bytes=input_bytes, check=False)
        want = self.ref(args, cwd=cwd, input_bytes=input_bytes, check=False)
        if got.returncode != want.returncode:
            raise AssertionError(
                f"{self.impl} {list(args)} exit {got.returncode} != stock "
                f"{want.returncode}"
            )
        if got.stdout != want.stdout:
            raise AssertionError(f"{self.impl} {list(args)} stdout differs from stock")
        if got.stderr != want.stderr:
            raise AssertionError(
                f"{self.impl} {label or list(args)} stderr differs from stock"
            )

    def dirty_repo(self) -> Path:
        if self._dirty is None:
            self.ensure_work()
            dirty = fresh(self.work / "dirty-medium")
            run(
                [
                    self.reference_git,
                    "clone",
                    "-q",
                    str(self.fixtures.medium()),
                    str(dirty),
                ]
            )
            self._dirty = dirty
        return self._dirty

    def refs_medium(self) -> Path:
        """Copy of medium with 500 loose refs and 1000 config entries."""
        if self._refs_medium is None:
            self.ensure_work()
            repo = fresh(self.work / "refs-config-medium")
            shutil.copytree(self.fixtures.medium(), repo)
            head = run(
                [self.reference_git, "rev-parse", "HEAD"], cwd=repo
            ).stdout.decode().strip()
            updates = "".join(
                f"create refs/heads/bench-{i:04d} {head}\n" for i in range(500)
            ).encode()
            run(
                [self.reference_git, "update-ref", "--stdin"],
                cwd=repo,
                input_bytes=updates,
            )
            with (repo / ".git" / "config").open("a", encoding="utf-8") as handle:
                handle.write("\n[bench]\n")
                for i in range(1000):
                    handle.write(f"\tkey{i:04d} = value-{i:04d}\n")
            self._refs_medium = repo
        return self._refs_medium

    def dirty_target(self) -> tuple[Path, Path]:
        dirty = self.dirty_repo()
        target = sorted(p for p in (dirty / "dir0").glob("*.txt"))[0]
        return dirty, target

    def medium_listing(self) -> bytes:
        if self._listing is None:
            files = self.fixtures.medium_files()
            self._listing = ("\n".join(str(p) for p in files) + "\n").encode()
        return self._listing

    def push_bare(self) -> Path:
        if self._push_bare is None:
            self.ensure_work()
            bear = fresh(self.work / "push-bare.git")
            shutil.copytree(self.fixtures.medium_bare(), bear)
            drop_bench_refs(self.reference_git, bear)
            self._push_bare = bear
        return self._push_bare

    def pusher(self) -> Path:
        if self._pusher is None:
            bare = self.push_bare()
            pusher = fresh(self.work / "pusher")
            run([self.reference_git, "clone", "-q", str(bare), str(pusher)])
            run(
                [
                    self.reference_git,
                    "remote",
                    "set-url",
                    "origin",
                    str(bare),
                ],
                cwd=pusher,
            )
            self._pusher = pusher
        return self._pusher

    def prepare_push_commit(self) -> tuple[Path, int]:
        """Advance a local commit on the pusher using stock git for setup."""
        pusher = self.pusher()
        self._push_counter += 1
        n = self._push_counter
        path = pusher / "dir0" / "file00000.txt"
        path.write_bytes(path.read_bytes() + f"\n# push {n}\n".encode())
        self.ref(["add", "-A"], cwd=pusher)
        self.ref(["commit", "-qm", f"push {n}"], cwd=pusher)
        return pusher, n

    def fetcher(self, url: str) -> Path:
        fetcher = self._fetcher
        if fetcher is None:
            self.ensure_work()
            fetcher = fresh(self.work / "fetcher")
            run([self.binary, "clone", "-q", url, str(fetcher)])
            run([self.reference_git, "remote", "set-url", "origin", url], cwd=fetcher)
            self._fetcher = fetcher
        else:
            run([self.reference_git, "remote", "set-url", "origin", url], cwd=fetcher)
        return fetcher

    def free_port(self) -> int:
        sock = socket.socket()
        sock.bind(("127.0.0.1", 0))
        port = sock.getsockname()[1]
        sock.close()
        return port

    def ensure_daemon_url(self) -> str:
        if self._daemon_proc is None:
            port = self.free_port()
            self._daemon_port = port
            proc = subprocess.Popen(
                [
                    self.server_binary,
                    "daemon",
                    "--reuseaddr",
                    "--listen=127.0.0.1",
                    f"--port={port}",
                    "--export-all",
                    f"--base-path={self.fixtures.root / 'repos'}",
                    str(self.fixtures.root / "repos"),
                ],
                env=ENV,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            )
            time.sleep(0.5)
            if proc.poll() is not None:
                raise RuntimeError(
                    f"daemon failed to start (exit {proc.returncode}): "
                    f"{self.server_binary}"
                )
            self._daemon_proc = proc
        elif self._daemon_proc.poll() is not None:
            raise RuntimeError("daemon exited before serving")
        return f"git://127.0.0.1:{self._daemon_port}/medium.git"


    def ensure_http_root(self) -> Path:
        if self._http_root is None:
            self.ensure_work()
            root = fresh(self.work / "http-repos")
            root.mkdir(parents=True)
            bare = root / "medium.git"
            self.ensure_work()
            shutil.copytree(self.fixtures.medium_bare(), bare)
            run([self.reference_git, "config", "http.receivepack", "true"], cwd=bare)
            self._http_root = root
        return self._http_root

    def ensure_http_url(self) -> str:
        if self._http_server is None:
            root = self.ensure_http_root()
            binary = self.server_binary
            env_base = dict(ENV)
            env_base["GIT_PROJECT_ROOT"] = str(root)
            env_base["GIT_HTTP_EXPORT_ALL"] = "1"
            class Handler(http.server.BaseHTTPRequestHandler):
                def log_message(self, format: str, *args: object) -> None:
                    return
                def _cgi(self, method: str, body: bytes) -> None:
                    parsed = urlsplit(self.path)
                    cenv = dict(env_base)
                    cenv.update({
                        "REQUEST_METHOD": method,
                        "PATH_INFO": parsed.path,
                        "QUERY_STRING": parsed.query,
                        "CONTENT_TYPE": self.headers.get("Content-Type", ""),
                        "CONTENT_LENGTH": str(len(body)),
                        "REMOTE_ADDR": "127.0.0.1",
                        "REMOTE_USER": "bench",
                    })
                    proto = self.headers.get("Git-Protocol")
                    if proto:
                        cenv["HTTP_GIT_PROTOCOL"] = proto
                    enc = self.headers.get("Content-Encoding")
                    if enc:
                        cenv["HTTP_CONTENT_ENCODING"] = enc
                    proc = subprocess.run(
                        [binary, "http-backend"],
                        input=body,
                        stdout=subprocess.PIPE,
                        stderr=subprocess.PIPE,
                        env=cenv,
                    )
                    data = proc.stdout
                    head, sep, rest = data.partition(b"\r\n\r\n")
                    if not sep:
                        self.send_response(500)
                        self.send_header("Content-Length", "0")
                        self.end_headers()
                        return
                    status = 200
                    headers: list[tuple[str, str]] = []
                    for line in head.split(b"\r\n"):
                        if b":" not in line:
                            continue
                        key, _, value = line.partition(b":")
                        ks = key.decode(errors="replace").strip()
                        vs = value.decode(errors="replace").strip()
                        if ks.lower() == "status":
                            status = int(vs.split()[0])
                        else:
                            headers.append((ks, vs))
                    self.send_response(status)
                    for key, value in headers:
                        self.send_header(key, value)
                    self.send_header("Content-Length", str(len(rest)))
                    self.end_headers()
                    self.wfile.write(rest)
                def do_GET(self) -> None:
                    self._cgi("GET", b"")
                def do_POST(self) -> None:
                    length = int(self.headers.get("Content-Length", "0"))
                    self._cgi("POST", self.rfile.read(length))
            class Server(socketserver.ThreadingMixIn, http.server.HTTPServer):
                daemon_threads = True
            srv = Server(("127.0.0.1", 0), Handler)
            threading.Thread(target=srv.serve_forever, daemon=True).start()
            self._http_server = srv
        port = self._http_server.server_address[1]
        return f"http://127.0.0.1:{port}/medium.git"

    def cleanup(self) -> None:
        srv = self._http_server
        if srv is not None:
            self._http_server = None
            try:
                srv.shutdown()
                srv.server_close()
            except Exception:
                pass
        proc = self._daemon_proc
        if proc is None:
            return
        self._daemon_proc = None
        if proc.poll() is None:
            proc.terminate()
            try:
                proc.wait(timeout=5)
            except subprocess.TimeoutExpired:
                proc.kill()
                proc.wait(timeout=5)


def binary_version(binary: str) -> str:
    proc = run([binary, "--version"], check=False)
    return proc.stdout.decode(errors="replace").strip()


def compare_results(
    cases: Mapping[str, Mapping[str, object]],
    baseline: Mapping[str, object],
) -> list[str]:
    """Return gate failures for median wall time and peak RSS vs baseline."""
    baseline_cases = baseline.get("cases")
    if not isinstance(baseline_cases, Mapping):
        raise ValueError("baseline JSON is missing a cases object")
    failures: list[str] = []
    for name, result in cases.items():
        if name not in baseline_cases:
            failures.append(f"{name}: missing from baseline")
            continue
        base = baseline_cases[name]
        assert isinstance(base, Mapping)
        if float(result["median_ms"]) > float(base["median_ms"]):
            failures.append(
                f"{name}: median {float(result['median_ms']):.2f} ms > "
                f"baseline {float(base['median_ms']):.2f} ms"
            )
        if float(result["peak_rss_mib"]) > float(base["peak_rss_mib"]):
            failures.append(
                f"{name}: peak RSS {float(result['peak_rss_mib']):.1f} MiB > "
                f"baseline {float(base['peak_rss_mib']):.1f} MiB"
            )
    return failures


def print_comparison(
    cases: Mapping[str, Mapping[str, object]],
    baseline: Mapping[str, object],
) -> None:
    baseline_cases = baseline.get("cases") or {}
    print("| Case | median ms | baseline ms | peak RSS MiB | baseline MiB |")
    print("|---|---:|---:|---:|---:|")
    for name, result in cases.items():
        base = baseline_cases.get(name, {})
        print(
            f"| {name} | {float(result['median_ms']):.2f} | "
            f"{float(base.get('median_ms', 0)):.2f} | "
            f"{float(result['peak_rss_mib']):.1f} | "
            f"{float(base.get('peak_rss_mib', 0)):.1f} |"
        )


def host_facts() -> dict[str, object]:
    cpu = run(["sysctl", "-n", "machdep.cpu.brand_string"], check=False)
    return {
        "host": platform.platform(),
        "cpu": cpu.stdout.decode(errors="replace").strip(),
    }


def ref_reachable_objects(ctx: Context, repo: Path) -> list[str]:
    out = ctx.ref(["rev-list", "--objects", "--all"], cwd=repo).stdout.decode()
    return sorted(line.strip() for line in out.splitlines() if line.strip())



def verify_pack_layout(
    ctx: Context, repo: Path, expected_objects: set[str] | None = None
) -> None:
    """Verify every idx with stock verify-pack and assert no duplicate objects."""
    git_dir = repo if (repo / "objects").is_dir() else repo / ".git"
    pack_dir = git_dir / "objects" / "pack"
    idxs = sorted(pack_dir.glob("*.idx")) if pack_dir.is_dir() else []
    packs = sorted(pack_dir.glob("*.pack")) if pack_dir.is_dir() else []
    if len(idxs) != len(packs) or not idxs:
        raise AssertionError(
            f"expected matching non-empty pack/idx sets, got {len(packs)} packs and {len(idxs)} idxs"
        )
    seen: set[str] = set()
    for idx in idxs:
        out = ctx.ref(["verify-pack", "-v", str(idx)], cwd=repo).stdout.decode()
        for line in out.splitlines():
            parts = line.split()
            if (
                len(parts) < 5
                or len(parts[0]) != 40
                or any(c not in "0123456789abcdef" for c in parts[0])
                or parts[1] not in {"commit", "tree", "blob", "tag"}
            ):
                continue
            oid = parts[0]
            if oid in seen:
                raise AssertionError(f"duplicate packed object across packs: {oid}")
            seen.add(oid)
    if expected_objects is not None and seen != expected_objects:
        raise AssertionError(
            f"packed object set differs ({len(seen)} packed vs {len(expected_objects)} reachable)"
        )

def ref_refs(ctx: Context, repo: Path, prefix: str = "refs/heads/") -> set[str]:
    out = ctx.ref(["for-each-ref", "--format=%(refname) %(objectname)", prefix], cwd=repo)
    return set(out.stdout.decode().splitlines())


def verify_repo_matches(ctx: Context, source: Path, dest: Path) -> None:
    """Assert dest passed through stock fsck and holds source's reachable state."""
    ctx.ref(["fsck", "--full", "--strict"], cwd=dest)
    source_head = ctx.ref(["rev-parse", "--verify", "HEAD"], cwd=source).stdout
    dest_head = ctx.ref(["rev-parse", "--verify", "HEAD"], cwd=dest).stdout
    if source_head != dest_head:
        raise AssertionError("HEAD mismatch against source repository")
    source_objects = ref_reachable_objects(ctx, source)
    dest_objects = ref_reachable_objects(ctx, dest)
    if source_objects != dest_objects:
        raise AssertionError(
            f"reachable object set differs ({len(source_objects)} vs {len(dest_objects)})"
        )
    source_refs = ref_refs(ctx, source)
    dest_refs = ref_refs(ctx, dest)
    missing = source_refs - dest_refs
    if missing:
        raise AssertionError(f"missing refs after operation: {sorted(missing)}")
