#!/usr/bin/env python3
"""End-to-end git:// interop tests between Blood and stock git.

Run after building ./bin/git:
  python3 -m unittest bench/test_transport_interop.py
"""
from __future__ import annotations

import os
import shutil
import socket
import subprocess
import tempfile
import time
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
STOCK_GIT = (
    os.environ.get("STOCK_GIT_BIN")
    or ("/opt/homebrew/bin/git" if os.access("/opt/homebrew/bin/git", os.X_OK) else None)
    or shutil.which("git")
    or "/usr/bin/git"
)
BLOOD_GIT = REPO_ROOT / "bin" / "git"


def clean_env(home: Path) -> dict[str, str]:
    return {
        "HOME": str(home),
        "PATH": "/opt/homebrew/bin:/usr/local/bin:/usr/bin:/bin:/usr/sbin:/sbin",
        "LANG": "C",
        "LC_ALL": "C",
        "GIT_CONFIG_NOSYSTEM": "1",
        "GIT_CONFIG_GLOBAL": "/dev/null",
        "GIT_AUTHOR_NAME": "bench",
        "GIT_AUTHOR_EMAIL": "bench@example.invalid",
        "GIT_COMMITTER_NAME": "bench",
        "GIT_COMMITTER_EMAIL": "bench@example.invalid",
        "GIT_AUTHOR_DATE": "2026-01-01T00:00:00+0000",
        "GIT_COMMITTER_DATE": "2026-01-01T00:00:00+0000",
    }


def run(
    binary: str | Path,
    args: list[str],
    cwd: Path,
    env: dict[str, str],
    stdin: bytes | None = None,
    check: bool = True,
) -> subprocess.CompletedProcess[bytes]:
    return subprocess.run(
        [str(binary), *args],
        cwd=cwd,
        env=env,
        input=stdin,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        check=check,
    )


def free_port() -> int:
    sock = socket.socket()
    sock.bind(("127.0.0.1", 0))
    port = sock.getsockname()[1]
    sock.close()
    return port


def pkt(payload: bytes) -> bytes:
    return f"{len(payload) + 4:04x}".encode() + payload


def pkt_flush() -> bytes:
    return b"0000"


def pkt_text(raw: bytes) -> str:
    assert len(raw) >= 4
    size = int(raw[:4], 16)
    if size == 0:
        return ""
    return raw[4:size].decode("utf-8", errors="replace")


def read_pkt(sock: socket.socket, buffer: bytearray) -> bytes:
    while len(buffer) < 4:
        chunk = sock.recv(4096)
        if not chunk:
            return b""
        buffer.extend(chunk)
    size = int(buffer[:4], 16)
    if size == 0:
        del buffer[:4]
        return b"0000"
    while len(buffer) < size:
        chunk = sock.recv(4096)
        if not chunk:
            raise AssertionError("connection closed inside pkt-line")
        buffer.extend(chunk)
    packet = bytes(buffer[:size])
    del buffer[:size]
    return packet


class Daemon:
    def __init__(
        self,
        binary: str | Path,
        repos_root: Path,
        env: dict[str, str],
        verbose: bool = False,
    ) -> None:
        self.port = free_port()
        args = [
            "daemon",
            "--reuseaddr",
            "--listen=127.0.0.1",
            f"--port={self.port}",
            "--export-all",
            f"--base-path={repos_root}",
        ]
        if verbose:
            args.append("--verbose")
        args.append(str(repos_root))
        self.proc = subprocess.Popen(
            [str(binary), *args],
            env=env,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        )
        deadline = time.time() + 5.0
        while time.time() < deadline:
            if self.proc.poll() is not None:
                out, err = self.proc.communicate()
                raise RuntimeError(
                    f"daemon failed to start ({self.proc.returncode}): "
                    f"{err.decode(errors='replace')}"
                )
            try:
                probe = socket.create_connection(("127.0.0.1", self.port), 0.1)
                probe.close()
                return
            except OSError:
                time.sleep(0.02)
        self.stop()
        raise RuntimeError("daemon did not start listening")

    def url(self, name: str) -> str:
        return f"git://127.0.0.1:{self.port}/{name}"

    def stop(self) -> tuple[str, str]:
        if self.proc.poll() is None:
            self.proc.terminate()
            try:
                self.proc.wait(timeout=5)
            except subprocess.TimeoutExpired:
                self.proc.kill()
                self.proc.wait(timeout=5)
        out, err = self.proc.communicate()
        return out.decode(errors="replace"), err.decode(errors="replace")


@unittest.skipUnless(BLOOD_GIT.is_file(), "build ./bin/git before running interop tests")
class TransportInteropTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.home = self.root / "home"
        self.home.mkdir()
        self.env = clean_env(self.home)
        self.repos = self.root / "repos"
        self.repos.mkdir()
        self.dev = self.root / "dev"
        run(STOCK_GIT, ["init", "-q", "-b", "main", str(self.dev)], self.root, self.env)
        self.write_commit("one\n", "one")
        run(STOCK_GIT, ["tag", "light"], self.dev, self.env)
        run(STOCK_GIT, ["tag", "-a", "v1", "-m", "tag one"], self.dev, self.env)
        self.write_commit("two\n", "two")
        self.tip = self.rev(self.dev, "HEAD")
        self.bare = self.repos / "sample.git"
        run(
            STOCK_GIT,
            ["clone", "-q", "--bare", str(self.dev), str(self.bare)],
            self.root,
            self.env,
        )
        self.daemons: list[Daemon] = []

    def tearDown(self) -> None:
        for daemon in self.daemons:
            daemon.stop()
        self.tmp.cleanup()

    def write_commit(self, content: str, message: str) -> None:
        (self.dev / "file.txt").write_text(content)
        run(STOCK_GIT, ["add", "-A"], self.dev, self.env)
        run(STOCK_GIT, ["commit", "-qm", message], self.dev, self.env)

    def rev(self, repo: Path, ref: str) -> str:
        return run(
            STOCK_GIT, ["rev-parse", ref], repo, self.env
        ).stdout.decode().strip()

    def start_daemon(
        self, binary: str | Path, verbose: bool = False
    ) -> Daemon:
        daemon = Daemon(binary, self.repos, self.env, verbose=verbose)
        self.daemons.append(daemon)
        return daemon

    def test_blood_client_clone_fetch_and_fsck_against_stock_daemon(self) -> None:
        daemon = self.start_daemon(STOCK_GIT)
        url = daemon.url("sample.git")
        dest = self.root / "clone-blood"
        run(BLOOD_GIT, ["clone", "-q", url, str(dest)], self.root, self.env)
        self.assertEqual((dest / "file.txt").read_text(), "two\n")
        self.assertEqual(self.rev(dest, "HEAD"), self.tip)
        self.assertEqual(self.rev(dest, "refs/remotes/origin/main"), self.tip)
        self.assertEqual(
            (dest / ".git" / "HEAD").read_text(), "ref: refs/heads/main\n"
        )
        run(STOCK_GIT, ["fsck", "--full", "--strict"], dest, self.env)

        stock_clone = self.root / "clone-stock"
        run(STOCK_GIT, ["clone", "-q", url, str(stock_clone)], self.root, self.env)
        self.write_commit("three\n", "three")
        run(STOCK_GIT, ["push", "-q", str(self.bare), "main"], self.dev, self.env)
        new_tip = self.rev(self.dev, "HEAD")
        run(BLOOD_GIT, ["fetch", "-q", "origin"], dest, self.env)
        run(STOCK_GIT, ["fetch", "-q", "origin"], stock_clone, self.env)
        self.assertEqual(self.rev(dest, "refs/remotes/origin/main"), new_tip)
        self.assertEqual(self.rev(stock_clone, "refs/remotes/origin/main"), new_tip)
        blood_fetch_head = (dest / ".git" / "FETCH_HEAD").read_text()
        stock_fetch_head = (stock_clone / ".git" / "FETCH_HEAD").read_text()
        self.assertTrue(blood_fetch_head.startswith(new_tip))
        self.assertIn("branch 'main' of", blood_fetch_head)
        self.assertEqual(
            blood_fetch_head.splitlines()[0].split("\t")[0],
            stock_fetch_head.splitlines()[0].split("\t")[0],
        )
        run(STOCK_GIT, ["fsck", "--full", "--strict"], dest, self.env)

    def test_stock_client_clones_from_blood_daemon_and_passes_fsck(self) -> None:
        daemon = self.start_daemon(BLOOD_GIT)
        url = daemon.url("sample.git")
        dest = self.root / "clone-from-blood-daemon"
        run(STOCK_GIT, ["clone", "-q", url, str(dest)], self.root, self.env)
        self.assertEqual((dest / "file.txt").read_text(), "two\n")
        self.assertEqual(self.rev(dest, "HEAD"), self.tip)
        self.assertEqual(self.rev(dest, "refs/tags/v1"), self.rev(self.dev, "refs/tags/v1"))
        run(STOCK_GIT, ["fsck", "--full", "--strict"], dest, self.env)

        self.write_commit("four\n", "four")
        run(STOCK_GIT, ["push", "-q", str(self.bare), "main"], self.dev, self.env)
        new_tip = self.rev(self.dev, "HEAD")
        run(STOCK_GIT, ["fetch", "-q", "origin"], dest, self.env)
        self.assertEqual(self.rev(dest, "refs/remotes/origin/main"), new_tip)
        run(STOCK_GIT, ["fsck", "--full", "--strict"], dest, self.env)

    def test_fetch_pack_both_directions_and_stdin(self) -> None:
        stock_daemon = self.start_daemon(STOCK_GIT)
        blood_dest = self.root / "fp-blood"
        run(BLOOD_GIT, ["init", str(blood_dest)], self.root, self.env)
        got = run(
            BLOOD_GIT,
            ["fetch-pack", "--quiet", stock_daemon.url("sample.git"), "refs/heads/main"],
            blood_dest,
            self.env,
        )
        out = got.stdout.decode()
        self.assertIn(" refs/heads/main\n", out)
        self.assertIn(f"keep\t", out)
        run(STOCK_GIT, ["fsck", "--full", "--strict"], blood_dest, self.env)

        blood_daemon = self.start_daemon(BLOOD_GIT)
        stock_dest = self.root / "fp-stock"
        run(STOCK_GIT, ["init", "-q", str(stock_dest)], self.root, self.env)
        got = run(
            STOCK_GIT,
            [
                "fetch-pack",
                "--quiet",
                "--no-progress",
                blood_daemon.url("sample.git"),
                "refs/heads/main",
            ],
            stock_dest,
            self.env,
        )
        self.assertIn("refs/heads/main", got.stdout.decode())
        run(STOCK_GIT, ["fsck", "--full", "--strict"], stock_dest, self.env)

        stdin_dest = self.root / "fp-stdin"
        run(BLOOD_GIT, ["init", str(stdin_dest)], self.root, self.env)
        got = run(
            BLOOD_GIT,
            ["fetch-pack", "--stdin", "--quiet", stock_daemon.url("sample.git")],
            stdin_dest,
            self.env,
            stdin=b"refs/heads/main\n",
        )
        self.assertIn("refs/heads/main", got.stdout.decode())
        run(STOCK_GIT, ["fsck", "--full", "--strict"], stdin_dest, self.env)

    def test_empty_remote_clone_leaves_unborn_head(self) -> None:
        empty = self.repos / "empty.git"
        run(STOCK_GIT, ["init", "-q", "--bare", "-b", "main", str(empty)], self.root, self.env)
        for server_name, server in (("stock", STOCK_GIT), ("blood", BLOOD_GIT)):
            daemon = self.start_daemon(server)
            for client_name, client in (("stock", STOCK_GIT), ("blood", BLOOD_GIT)):
                dest = self.root / f"empty-{server_name}-{client_name}"
                got = run(
                    client,
                    ["clone", "-q", daemon.url("empty.git"), str(dest)],
                    self.root,
                    self.env,
                    check=False,
                )
                self.assertEqual(
                    got.returncode,
                    0,
                    f"{server_name}/{client_name}: {got.stderr.decode()}",
                )
                self.assertEqual(
                    (dest / ".git" / "HEAD").read_text(), "ref: refs/heads/main\n"
                )

    def test_ls_remote_options_tags_patterns_and_exit_code_parity(self) -> None:
        daemon = self.start_daemon(STOCK_GIT)
        url = daemon.url("sample.git")
        variants = [
            [url],
            ["--heads", url],
            ["--tags", url],
            ["--heads", "--tags", url],
            ["--symref", url],
            ["--refs", url],
            ["--quiet", url],
            [url, "refs/heads/main"],
            [url, "main"],
            [url, "refs/tags/*"],
            ["--exit-code", url, "no-such-ref"],
        ]
        for args in variants:
            with self.subTest(args=args):
                blood = run(BLOOD_GIT, ["ls-remote", *args], self.root, self.env, check=False)
                stock = run(STOCK_GIT, ["ls-remote", *args], self.root, self.env, check=False)
                self.assertEqual(blood.returncode, stock.returncode, args)
                self.assertEqual(blood.stdout, stock.stdout, args)

        blood_daemon = self.start_daemon(BLOOD_GIT)
        blood_url = blood_daemon.url("sample.git")
        for args in variants:
            with self.subTest(server="blood", args=args):
                blood_args = [arg.replace(url, blood_url) for arg in args]
                blood = run(BLOOD_GIT, ["ls-remote", *args], self.root, self.env, check=False)
                served = run(
                    BLOOD_GIT,
                    ["ls-remote", *blood_args],
                    self.root,
                    self.env,
                    check=False,
                )
                self.assertEqual(served.returncode, blood.returncode)
                self.assertEqual(served.stdout, blood.stdout)

    def test_protocol_v0_receives_clean_error(self) -> None:
        daemon = self.start_daemon(BLOOD_GIT)
        with socket.create_connection(("127.0.0.1", daemon.port), timeout=5) as sock:
            request = b"git-upload-pack /sample.git\x00host=127.0.0.1\x00"
            sock.sendall(pkt(request))
            buffer = bytearray()
            reply = read_pkt(sock, buffer)
        text = pkt_text(reply)
        self.assertTrue(text.startswith("ERR "), text)
        self.assertIn("protocol version 0", text)
        self.assertIn("version 2", text)

    def test_unknown_v2_capability_is_ignored(self) -> None:
        listener = socket.socket()
        listener.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        listener.bind(("127.0.0.1", 0))
        listener.listen(1)
        port = listener.getsockname()[1]
        seen: list[bytes] = []

        def serve() -> None:
            conn, _ = listener.accept()
            with conn:
                buffer = bytearray()
                read_pkt(conn, buffer)
                conn.sendall(
                    pkt(b"version 2\n")
                    + pkt(b"agent=test-server/1\n")
                    + pkt(b"ls-refs=unborn\n")
                    + pkt(b"fetch=ofs-delta\n")
                    + pkt(b"unknown-capability=please-ignore\n")
                    + pkt(b"object-format=sha1\n")
                    + pkt_flush()
                )
                req = bytearray()
                while True:
                    part = conn.recv(1)
                    if not part:
                        break
                    req.extend(part)
                    if req.endswith(b"0000"):
                        break
                seen.append(bytes(req))
                conn.sendall(pkt_flush())

        import threading

        thread = threading.Thread(target=serve, daemon=True)
        thread.start()
        got = run(
            BLOOD_GIT,
            ["ls-remote", f"git://127.0.0.1:{port}/sample.git"],
            self.root,
            self.env,
            check=False,
        )
        thread.join(timeout=5)
        listener.close()
        self.assertEqual(got.returncode, 0, got.stderr.decode())
        self.assertEqual(got.stdout, b"")
        self.assertTrue(seen)
        self.assertIn(b"command=ls-refs", seen[0])

    def test_upload_pack_stdio_and_daemon_inetd_and_verbose(self) -> None:
        adv = run(
            BLOOD_GIT,
            ["upload-pack", "--advertise-refs", str(self.bare)],
            self.root,
            self.env,
        ).stdout
        text = adv.decode()
        self.assertIn("version 2\n", text)
        self.assertIn("ls-refs=unborn\n", text)
        self.assertTrue(adv.endswith(b"0000"))

        ls_refs = (
            pkt(b"command=ls-refs\n")
            + b"0001"
            + pkt(b"peel\n")
            + pkt(b"symrefs\n")
            + pkt_flush()
        )
        stateless = run(
            BLOOD_GIT,
            ["upload-pack", "--stateless-rpc", str(self.bare)],
            self.root,
            self.env,
            stdin=ls_refs,
        ).stdout.decode()
        self.assertIn(f"{self.tip} HEAD symref-target:refs/heads/main\n", stateless)
        self.assertIn(f"{self.tip} refs/heads/main\n", stateless)

        request = pkt(
            b"git-upload-pack /sample.git\x00host=127.0.0.1\x00\x00version=2\x00"
        )
        inetd = run(
            BLOOD_GIT,
            ["daemon", "--inetd", f"--base-path={self.repos}"],
            self.root,
            self.env,
            stdin=request,
        ).stdout.decode()
        self.assertIn("version 2\n", inetd)
        self.assertIn("fetch=ofs-delta\n", inetd)

        verbose = self.start_daemon(BLOOD_GIT, verbose=True)
        run(
            STOCK_GIT,
            ["ls-remote", verbose.url("sample.git")],
            self.root,
            self.env,
        )
        _out, err = verbose.stop()
        self.assertIn("daemon: listening on 127.0.0.1:", err)


if __name__ == "__main__":
    unittest.main()
