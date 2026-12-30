#!/usr/bin/env python3
"""Deterministic offline end-to-end TLS 1.3 HTTPS transport tests for Bleed-Git (O9).

Verifies pure-Blood TLS 1.3 + X.509 chain/hostname/validity verification across:
- ECDSA P-256 CA + leaf (clone, ls-remote, fetch, pull, push + 0755 mode + Stock fsck)
- RSA-2048 CA + leaf (RSA PKCS#1 v1.5 cert signature + RSA-PSS CertificateVerify)
- ECDSA P-384 CA + leaf
- HTTP 301 redirect over HTTPS
- Negative security tests (KTD15): untrusted CA, hostname mismatch, expired cert

Run after building ./bin/git:
  python3 -m unittest bench/test_https.py
"""
from __future__ import annotations

import http.server
import os
import shutil
import socketserver
import ssl
import stat
import subprocess
import tempfile
import threading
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
OPENSSL_BIN = shutil.which("openssl") or "/usr/bin/openssl"


def clean_env(home: Path, ca_file: Path | None = None) -> dict[str, str]:
    env = {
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
    if ca_file is not None:
        env["GIT_SSL_CAINFO"] = str(ca_file)
    return env


def run(
    binary: str | Path,
    args: list[str],
    cwd: Path,
    env: dict[str, str],
    check: bool = True,
) -> subprocess.CompletedProcess[bytes]:
    return subprocess.run(
        [str(binary), *args],
        cwd=cwd,
        env=env,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        check=check,
    )


def gen_ca_and_leaf(
    out_dir: Path,
    key_type: str,
    san_ext: str = "DNS:localhost,IP:127.0.0.1",
    expired: bool = False,
) -> tuple[Path, Path, Path]:
    """Generate a CA cert + leaf cert signed by that CA using openssl."""
    out_dir.mkdir(parents=True, exist_ok=True)
    ca_key = out_dir / "ca.key"
    ca_crt = out_dir / "ca.crt"
    leaf_key = out_dir / "leaf.key"
    leaf_csr = out_dir / "leaf.csr"
    leaf_crt = out_dir / "leaf.crt"
    ext_cfg = out_dir / "ext.cnf"

    def _gen_key(out_path: Path) -> None:
        if key_type == "p256":
            cmd = [OPENSSL_BIN, "ecparam", "-name", "prime256v1", "-genkey", "-noout", "-out", str(out_path)]
        elif key_type == "p384":
            cmd = [OPENSSL_BIN, "ecparam", "-name", "secp384r1", "-genkey", "-noout", "-out", str(out_path)]
        elif key_type == "rsa2048":
            cmd = [OPENSSL_BIN, "genrsa", "-out", str(out_path), "2048"]
        else:
            raise ValueError(f"unknown key_type {key_type}")
        subprocess.run(cmd, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)

    _gen_key(ca_key)
    subprocess.run(
        [
            OPENSSL_BIN,
            "req",
            "-x509",
            "-new",
            "-key",
            str(ca_key),
            "-sha256",
            "-days",
            "30",
            "-subj",
            f"/CN=Bleed-Git Test CA ({key_type})",
            "-addext",
            "basicConstraints=critical,CA:TRUE",
            "-addext",
            "keyUsage=critical,keyCertSign,cRLSign",
            "-out",
            str(ca_crt),
        ],
        check=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
    )

    _gen_key(leaf_key)
    subprocess.run(
        [
            OPENSSL_BIN,
            "req",
            "-new",
            "-key",
            str(leaf_key),
            "-subj",
            "/CN=localhost",
            "-out",
            str(leaf_csr),
        ],
        check=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
    )

    if expired:
        ca_dir = out_dir / "cadb"
        (ca_dir / "newcerts").mkdir(parents=True, exist_ok=True)
        (ca_dir / "index.txt").write_text("", encoding="utf-8")
        (ca_dir / "serial").write_text("01\n", encoding="utf-8")
        ca_cnf = out_dir / "ca.cnf"
        ca_cnf.write_text(
            f"[ca]\n"
            f"default_ca = CA_default\n\n"
            f"[CA_default]\n"
            f"dir = {ca_dir}\n"
            f"database = $dir/index.txt\n"
            f"new_certs_dir = $dir/newcerts\n"
            f"serial = $dir/serial\n"
            f"private_key = {ca_key}\n"
            f"certificate = {ca_crt}\n"
            f"default_md = sha256\n"
            f"policy = policy_any\n"
            f"x509_extensions = v3_leaf\n\n"
            f"[policy_any]\n"
            f"commonName = supplied\n\n"
            f"[v3_leaf]\n"
            f"basicConstraints = CA:FALSE\n"
            f"subjectAltName = {san_ext}\n",
            encoding="utf-8",
        )
        subprocess.run(
            [
                OPENSSL_BIN,
                "ca",
                "-batch",
                "-config",
                str(ca_cnf),
                "-startdate",
                "20200101000000Z",
                "-enddate",
                "20200102000000Z",
                "-in",
                str(leaf_csr),
                "-out",
                str(leaf_crt),
            ],
            check=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        )
    else:
        ext_cfg.write_text(
            f"basicConstraints=CA:FALSE\nsubjectAltName={san_ext}\n",
            encoding="utf-8",
        )
        subprocess.run(
            [
                OPENSSL_BIN,
                "x509",
                "-req",
                "-in",
                str(leaf_csr),
                "-CA",
                str(ca_crt),
                "-CAkey",
                str(ca_key),
                "-CAcreateserial",
                "-sha256",
                "-days",
                "30",
                "-extfile",
                str(ext_cfg),
                "-out",
                str(leaf_crt),
            ],
            check=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        )

    return ca_crt, leaf_crt, leaf_key


class SmartGitHttpsServer:
    """Threaded TLS 1.3 smart-HTTP server backed by `git http-backend`."""

    def __init__(
        self,
        project_root: Path,
        certfile: Path,
        keyfile: Path,
        redirect_prefix: tuple[str, str] | None = None,
    ) -> None:
        self.project_root = project_root
        self.redirect_prefix = redirect_prefix

        class Handler(http.server.BaseHTTPRequestHandler):
            def log_message(self, format: str, *args: object) -> None:
                return

            def _handle_cgi(self) -> None:
                path_part, _, query = self.path.partition("?")
                if redirect_prefix is not None:
                    old_p, new_p = redirect_prefix
                    if path_part.startswith(old_p):
                        new_loc = new_p + path_part[len(old_p):]
                        if query:
                            new_loc = f"{new_loc}?{query}"
                        host = self.headers.get("Host", f"localhost:{self.server.server_port}")
                        self.send_response(301)
                        self.send_header("Location", f"https://{host}{new_loc}")
                        self.send_header("Content-Length", "0")
                        self.end_headers()
                        return

                length = int(self.headers.get("Content-Length", "0"))
                body = self.rfile.read(length) if length > 0 else b""
                cgi_env = {
                    "PATH": "/opt/homebrew/bin:/usr/local/bin:/usr/bin:/bin",
                    "GIT_PROJECT_ROOT": str(project_root),
                    "GIT_HTTP_EXPORT_ALL": "1",
                    "REQUEST_METHOD": self.command,
                    "PATH_INFO": path_part,
                    "QUERY_STRING": query,
                    "CONTENT_TYPE": self.headers.get("Content-Type", ""),
                    "CONTENT_LENGTH": str(len(body)),
                    "REMOTE_USER": "bench",
                }
                if "Git-Protocol" in self.headers:
                    cgi_env["HTTP_GIT_PROTOCOL"] = self.headers["Git-Protocol"]
                if "Content-Encoding" in self.headers:
                    cgi_env["HTTP_CONTENT_ENCODING"] = self.headers["Content-Encoding"]

                proc = subprocess.run(
                    [STOCK_GIT, "http-backend"],
                    input=body,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE,
                    env=cgi_env,
                    check=False,
                )
                raw = proc.stdout
                sep = b"\r\n\r\n" if b"\r\n\r\n" in raw else b"\n\n"
                if sep not in raw:
                    self.send_response(500)
                    self.end_headers()
                    return
                head_raw, payload = raw.split(sep, 1)
                status = 200
                hdrs: list[tuple[str, str]] = []
                for line in head_raw.decode("utf-8", errors="replace").splitlines():
                    if ":" not in line:
                        continue
                    k, v = line.split(":", 1)
                    if k.lower() == "status":
                        status = int(v.strip().split()[0])
                    else:
                        hdrs.append((k.strip(), v.strip()))
                self.send_response(status)
                for k, v in hdrs:
                    self.send_header(k, v)
                self.send_header("Content-Length", str(len(payload)))
                self.end_headers()
                self.wfile.write(payload)

            def do_GET(self) -> None:
                self._handle_cgi()

            def do_POST(self) -> None:
                self._handle_cgi()

        class ThreadedServer(socketserver.ThreadingMixIn, http.server.HTTPServer):
            daemon_threads = True
            allow_reuse_address = True

        self._server = ThreadedServer(("127.0.0.1", 0), Handler)
        ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
        ctx.minimum_version = ssl.TLSVersion.TLSv1_3
        ctx.maximum_version = ssl.TLSVersion.TLSv1_3
        ctx.load_cert_chain(certfile=str(certfile), keyfile=str(keyfile))
        self._server.socket = ctx.wrap_socket(self._server.socket, server_side=True)
        self.port: int = self._server.server_address[1]
        self._thread = threading.Thread(target=self._server.serve_forever, daemon=True)

    def __enter__(self) -> "SmartGitHttpsServer":
        self._thread.start()
        return self

    def __exit__(self, *exc: object) -> None:
        self._server.shutdown()
        self._server.server_close()
        self._thread.join(timeout=5)


class TestHttpsTls13(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = Path(tempfile.mkdtemp(prefix="bleed-https-"))
        self.home = self.tmp / "home"
        self.home.mkdir()
        self.srv_root = self.tmp / "srv"
        self.srv_root.mkdir()
        self.bare = self.srv_root / "repo.git"
        env = clean_env(self.home)
        run(STOCK_GIT, ["init", "--bare", "-b", "main", str(self.bare)], self.tmp, env)
        run(STOCK_GIT, ["-C", str(self.bare), "config", "http.receivepack", "true"], self.tmp, env)

        seed = self.tmp / "seed"
        run(STOCK_GIT, ["init", "-b", "main", str(seed)], self.tmp, env)
        (seed / "README.md").write_text("hello over pure-blood tls 1.3\n", encoding="utf-8")
        tool = seed / "run.sh"
        tool.write_text("#!/bin/sh\necho ok\n", encoding="utf-8")
        tool.chmod(0o755)
        run(STOCK_GIT, ["-C", str(seed), "add", "-A"], self.tmp, env)
        run(STOCK_GIT, ["-C", str(seed), "commit", "-m", "initial"], self.tmp, env)
        run(STOCK_GIT, ["-C", str(seed), "push", str(self.bare), "main"], self.tmp, env)
        self.seed = seed

    def tearDown(self) -> None:
        shutil.rmtree(self.tmp, ignore_errors=True)

    def _assert_clone_and_fsck(self, url: str, ca: Path, name: str) -> Path:
        env = clean_env(self.home, ca_file=ca)
        dest = self.tmp / name
        ls_res = run(BLOOD_GIT, ["ls-remote", url], self.tmp, env)
        self.assertIn(b"refs/heads/main", ls_res.stdout)

        cl_res = run(BLOOD_GIT, ["clone", url, str(dest)], self.tmp, env)
        self.assertEqual(cl_res.returncode, 0, cl_res.stderr.decode(errors="replace"))
        self.assertEqual((dest / "README.md").read_text(encoding="utf-8"), "hello over pure-blood tls 1.3\n")
        mode = stat.S_IMODE((dest / "run.sh").stat().st_mode)
        self.assertTrue(bool(mode & 0o111), f"expected executable mode on run.sh, got {oct(mode)}")

        fsck = run(STOCK_GIT, ["-C", str(dest), "fsck", "--full", "--strict"], self.tmp, env)
        self.assertEqual(fsck.returncode, 0, fsck.stderr.decode(errors="replace"))
        st = run(STOCK_GIT, ["-C", str(dest), "status", "--porcelain"], self.tmp, env)
        self.assertEqual(st.stdout.decode().strip(), "", f"dirty status after HTTPS clone: {st.stdout.decode()}")
        return dest

    def test_p256_full_lifecycle_clone_fetch_pull_push(self) -> None:
        ca, leaf, key = gen_ca_and_leaf(self.tmp / "certs-p256", "p256")
        with SmartGitHttpsServer(self.srv_root, leaf, key) as srv:
            url = f"https://localhost:{srv.port}/repo.git"
            env = clean_env(self.home, ca_file=ca)
            dest = self._assert_clone_and_fsck(url, ca, "clone-p256")

            # Push a new commit from Bleed-Git over HTTPS TLS 1.3
            (dest / "pushed.txt").write_text("from bleed-git https push\n", encoding="utf-8")
            run(BLOOD_GIT, ["-C", str(dest), "add", "pushed.txt"], self.tmp, env)
            run(BLOOD_GIT, ["-C", str(dest), "commit", "-m", "push over tls13"], self.tmp, env)
            push_res = run(BLOOD_GIT, ["-C", str(dest), "push", "origin", "main"], self.tmp, env)
            self.assertEqual(push_res.returncode, 0, push_res.stderr.decode(errors="replace"))

            # Verify bare repo with Stock Git fsck
            run(STOCK_GIT, ["-C", str(self.bare), "fsck", "--full", "--strict"], self.tmp, env)

            # Advance bare repo from seed and test Bleed-Git HTTPS fetch + pull
            run(STOCK_GIT, ["-C", str(self.seed), "pull", "--ff-only", str(self.bare), "main"], self.tmp, env)
            (self.seed / "upstream.txt").write_text("upstream over tls13\n", encoding="utf-8")
            run(STOCK_GIT, ["-C", str(self.seed), "add", "upstream.txt"], self.tmp, env)
            run(STOCK_GIT, ["-C", str(self.seed), "commit", "-m", "upstream commit"], self.tmp, env)
            run(STOCK_GIT, ["-C", str(self.seed), "push", str(self.bare), "main"], self.tmp, env)

            run(BLOOD_GIT, ["-C", str(dest), "fetch", "origin"], self.tmp, env)
            run(BLOOD_GIT, ["-C", str(dest), "pull", "origin", "main"], self.tmp, env)
            self.assertEqual((dest / "upstream.txt").read_text(encoding="utf-8"), "upstream over tls13\n")
            run(STOCK_GIT, ["-C", str(dest), "fsck", "--full", "--strict"], self.tmp, env)

    def test_rsa2048_cert_and_rsapss_certificate_verify(self) -> None:
        ca, leaf, key = gen_ca_and_leaf(self.tmp / "certs-rsa", "rsa2048")
        with SmartGitHttpsServer(self.srv_root, leaf, key) as srv:
            self._assert_clone_and_fsck(f"https://127.0.0.1:{srv.port}/repo.git", ca, "clone-rsa")

    def test_p384_cert_chain(self) -> None:
        ca, leaf, key = gen_ca_and_leaf(self.tmp / "certs-p384", "p384")
        with SmartGitHttpsServer(self.srv_root, leaf, key) as srv:
            self._assert_clone_and_fsck(f"https://localhost:{srv.port}/repo.git", ca, "clone-p384")

    def test_https_redirect_301(self) -> None:
        ca, leaf, key = gen_ca_and_leaf(self.tmp / "certs-redir", "p256")
        with SmartGitHttpsServer(self.srv_root, leaf, key, redirect_prefix=("/old-name", "/repo.git")) as srv:
            self._assert_clone_and_fsck(f"https://localhost:{srv.port}/old-name", ca, "clone-redir")

    def test_security_rejects_untrusted_ca(self) -> None:
        _ca, leaf, key = gen_ca_and_leaf(self.tmp / "certs-untrusted", "p256")
        other_ca, _, _ = gen_ca_and_leaf(self.tmp / "certs-other", "p256")
        with SmartGitHttpsServer(self.srv_root, leaf, key) as srv:
            env = clean_env(self.home, ca_file=other_ca)
            dest = self.tmp / "should-not-exist-untrusted"
            res = run(BLOOD_GIT, ["clone", f"https://localhost:{srv.port}/repo.git", str(dest)], self.tmp, env, check=False)
            self.assertNotEqual(res.returncode, 0, "untrusted CA must fail")
            err = res.stderr.decode(errors="replace").lower()
            self.assertTrue("tls" in err or "certificate" in err or "ca" in err, f"expected TLS cert error, got: {err}")
            self.assertFalse(dest.exists())

    def test_security_rejects_hostname_mismatch(self) -> None:
        ca, leaf, key = gen_ca_and_leaf(self.tmp / "certs-wronghost", "p256", san_ext="DNS:other.example.com")
        with SmartGitHttpsServer(self.srv_root, leaf, key) as srv:
            env = clean_env(self.home, ca_file=ca)
            dest = self.tmp / "should-not-exist-wronghost"
            res = run(BLOOD_GIT, ["clone", f"https://localhost:{srv.port}/repo.git", str(dest)], self.tmp, env, check=False)
            self.assertNotEqual(res.returncode, 0, "hostname mismatch must fail")
            err = res.stderr.decode(errors="replace").lower()
            self.assertTrue("hostname" in err or "match" in err or "tls" in err, f"expected hostname error, got: {err}")
            self.assertFalse(dest.exists())

    def test_security_rejects_expired_cert(self) -> None:
        ca, leaf, key = gen_ca_and_leaf(self.tmp / "certs-expired", "p256", expired=True)
        with SmartGitHttpsServer(self.srv_root, leaf, key) as srv:
            env = clean_env(self.home, ca_file=ca)
            dest = self.tmp / "should-not-exist-expired"
            res = run(BLOOD_GIT, ["clone", f"https://localhost:{srv.port}/repo.git", str(dest)], self.tmp, env, check=False)
            self.assertNotEqual(res.returncode, 0, "expired cert must fail")
            err = res.stderr.decode(errors="replace").lower()
            self.assertTrue("expired" in err or "tls" in err or "certificate" in err, f"expected expiry error, got: {err}")
            self.assertFalse(dest.exists())


if __name__ == "__main__":
    unittest.main()
