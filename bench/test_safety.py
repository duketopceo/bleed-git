"""O4 safety, locking, concurrency, and destructive-flow verification suite.

Every test runs Bleed-Git (./bin/git) in a sanitized environment and verifies
repository integrity with stock Git (`git fsck --full --strict`).
"""

from __future__ import annotations

import concurrent.futures
import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
BLOOD_BIN = Path(os.environ.get("BLEED_GIT_BIN", str(REPO_ROOT / "bin" / "git")))
STOCK_BIN = Path(os.environ.get("STOCK_GIT_BIN", shutil.which("git") or "/opt/homebrew/bin/git"))


def _clean_env(home_dir: Path) -> dict[str, str]:
    return {
        "PATH": "/opt/homebrew/bin:/usr/local/bin:/usr/bin:/bin",
        "HOME": str(home_dir),
        "GIT_CONFIG_NOSYSTEM": "1",
        "GIT_TERMINAL_PROMPT": "0",
        "GIT_AUTHOR_NAME": "Safety Tester",
        "GIT_AUTHOR_EMAIL": "safety@example.com",
        "GIT_AUTHOR_DATE": "1700000000 +0000",
        "GIT_COMMITTER_NAME": "Safety Tester",
        "GIT_COMMITTER_EMAIL": "safety@example.com",
        "GIT_COMMITTER_DATE": "1700000000 +0000",
    }


def _run(
    binary: Path,
    args: list[str],
    cwd: Path,
    home_dir: Path,
    input_bytes: bytes | None = None,
    extra_env: dict[str, str] | None = None,
) -> subprocess.CompletedProcess[bytes]:
    env = _clean_env(home_dir)
    if extra_env:
        env.update(extra_env)
    return subprocess.run(
        [str(binary), *args],
        cwd=str(cwd),
        env=env,
        input=input_bytes,
        capture_output=True,
        timeout=30,
        check=False,
    )


class SafetyAndConcurrencyTests(unittest.TestCase):
    def setUp(self) -> None:
        if not BLOOD_BIN.exists():
            self.fail(f"Bleed-Git binary missing at {BLOOD_BIN}; build it first.")
        self.tmp = Path(tempfile.mkdtemp(prefix="bleed-safety-"))
        self.home = self.tmp / "home"
        self.home.mkdir()
        self.repo = self.tmp / "repo"
        self.repo.mkdir()
        res = _run(BLOOD_BIN, ["init", "-q", "-b", "main"], self.repo, self.home)
        self.assertEqual(res.returncode, 0, res.stderr.decode(errors="replace"))

    def tearDown(self) -> None:
        shutil.rmtree(self.tmp, ignore_errors=True)

    def _assert_stock_fsck_clean(self, repo_path: Path | None = None) -> None:
        target = repo_path or self.repo
        res = _run(STOCK_BIN, ["fsck", "--full", "--strict"], target, self.home)
        self.assertEqual(
            res.returncode,
            0,
            f"stock git fsck failed:\nstdout={res.stdout.decode(errors='replace')}\n"
            f"stderr={res.stderr.decode(errors='replace')}",
        )

    def _commit_file(self, rel: str, content: str, msg: str) -> str:
        p = self.repo / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(content, encoding="utf-8")
        r1 = _run(BLOOD_BIN, ["add", rel], self.repo, self.home)
        self.assertEqual(r1.returncode, 0, r1.stderr.decode(errors="replace"))
        r2 = _run(BLOOD_BIN, ["commit", "-qm", msg], self.repo, self.home)
        self.assertEqual(r2.returncode, 0, r2.stderr.decode(errors="replace"))
        r3 = _run(BLOOD_BIN, ["rev-parse", "HEAD"], self.repo, self.home)
        self.assertEqual(r3.returncode, 0, r3.stderr.decode(errors="replace"))
        return r3.stdout.decode().strip()

    def test_index_lock_refuses_clobber_and_preserves_index(self) -> None:
        self._commit_file("a.txt", "v1\n", "init")
        index_bytes_before = (self.repo / ".git" / "index").read_bytes()
        lock = self.repo / ".git" / "index.lock"
        lock.write_bytes(b"held")

        (self.repo / "b.txt").write_text("v2\n", encoding="utf-8")
        res = _run(BLOOD_BIN, ["add", "b.txt"], self.repo, self.home)
        self.assertNotEqual(res.returncode, 0, "add must fail while index.lock exists")
        self.assertTrue(lock.exists(), "existing index.lock must not be deleted")
        self.assertEqual((self.repo / ".git" / "index").read_bytes(), index_bytes_before)

        lock.unlink()
        res2 = _run(BLOOD_BIN, ["add", "b.txt"], self.repo, self.home)
        self.assertEqual(res2.returncode, 0, res2.stderr.decode(errors="replace"))
        self.assertFalse(lock.exists(), "index.lock must be cleaned up after write")
        self._assert_stock_fsck_clean()

    def test_ref_lock_refuses_clobber_and_preserves_ref(self) -> None:
        c1 = self._commit_file("a.txt", "one\n", "c1")
        c2 = self._commit_file("a.txt", "two\n", "c2")
        lock = self.repo / ".git" / "refs" / "heads" / "main.lock"
        lock.write_bytes(b"held")

        res = _run(BLOOD_BIN, ["update-ref", "refs/heads/main", c1], self.repo, self.home)
        self.assertNotEqual(res.returncode, 0, "update-ref must fail when ref lock exists")
        self.assertTrue(lock.exists(), "existing ref lock must not be removed")
        cur = _run(BLOOD_BIN, ["rev-parse", "refs/heads/main"], self.repo, self.home).stdout.decode().strip()
        self.assertEqual(cur, c2)

        lock.unlink()
        self._assert_stock_fsck_clean()

    def test_concurrent_branch_ref_updates_no_corruption(self) -> None:
        base = self._commit_file("base.txt", "hello\n", "base")

        def worker(idx: int) -> tuple[int, str]:
            r = _run(
                BLOOD_BIN,
                ["update-ref", f"refs/heads/worker-{idx}", base],
                self.repo,
                self.home,
            )
            return (r.returncode, r.stderr.decode(errors="replace"))

        with concurrent.futures.ThreadPoolExecutor(max_workers=8) as pool:
            results = list(pool.map(worker, range(16)))
        for code, err in results:
            self.assertEqual(code, 0, f"concurrent distinct ref update failed: {err}")

        # Contended updates on a single ref: every worker either succeeds atomically or fails cleanly on lock.
        c2 = self._commit_file("next.txt", "world\n", "c2")

        def contend(idx: int) -> tuple[int, str]:
            target = c2 if idx % 2 == 0 else base
            r = _run(
                BLOOD_BIN,
                ["update-ref", "refs/heads/contended", target],
                self.repo,
                self.home,
            )
            return (r.returncode, r.stderr.decode(errors="replace"))

        with concurrent.futures.ThreadPoolExecutor(max_workers=8) as pool:
            c_results = list(pool.map(contend, range(16)))
        self.assertTrue(any(code == 0 for code, _ in c_results), f"all contended updates failed: {c_results}")
        final_ref = _run(BLOOD_BIN, ["rev-parse", "refs/heads/contended"], self.repo, self.home)
        self.assertEqual(final_ref.returncode, 0)
        self.assertIn(final_ref.stdout.decode().strip(), {base, c2})
        self.assertFalse((self.repo / ".git" / "refs" / "heads" / "contended.lock").exists())
        self._assert_stock_fsck_clean()

    def test_concurrent_hash_object_writes_same_blob_clean(self) -> None:
        payload = b"concurrent blob payload " * 200

        def write_blob(_: int) -> tuple[int, str]:
            r = _run(BLOOD_BIN, ["hash-object", "-w", "--stdin"], self.repo, self.home, input_bytes=payload)
            return (r.returncode, r.stdout.decode().strip())

        with concurrent.futures.ThreadPoolExecutor(max_workers=8) as pool:
            results = list(pool.map(write_blob, range(16)))
        oids = {oid for code, oid in results if code == 0}
        self.assertEqual(len(oids), 1, f"expected 1 identical oid, got {results}")
        self.assertTrue(all(code == 0 for code, _ in results), f"hash-object failed under concurrency: {results}")
        self._assert_stock_fsck_clean()

    def test_destructive_reset_hard_clean_and_repack_leave_stock_clean(self) -> None:
        c1 = self._commit_file("keep.txt", "v1\n", "c1")
        self._commit_file("keep.txt", "v2\n", "c2")
        (self.repo / "keep.txt").write_text("dirty\n", encoding="utf-8")
        (self.repo / "untracked.tmp").write_text("trash\n", encoding="utf-8")
        (self.repo / "sub").mkdir()
        (self.repo / "sub" / "junk.tmp").write_text("junk\n", encoding="utf-8")

        # clean without -f must refuse
        r_refuse = _run(BLOOD_BIN, ["clean"], self.repo, self.home)
        self.assertNotEqual(r_refuse.returncode, 0, "clean without -f must refuse")
        self.assertTrue((self.repo / "untracked.tmp").exists())

        # reset --hard to c1 restores keep.txt and leaves untracked intact
        r_reset = _run(BLOOD_BIN, ["reset", "--hard", c1], self.repo, self.home)
        self.assertEqual(r_reset.returncode, 0, r_reset.stderr.decode(errors="replace"))
        self.assertEqual((self.repo / "keep.txt").read_text(encoding="utf-8"), "v1\n")
        self.assertTrue((self.repo / "untracked.tmp").exists())

        # clean -fd removes untracked files and directories, keeps tracked files
        r_clean = _run(BLOOD_BIN, ["clean", "-fd"], self.repo, self.home)
        self.assertEqual(r_clean.returncode, 0, r_clean.stderr.decode(errors="replace"))
        self.assertFalse((self.repo / "untracked.tmp").exists())
        self.assertFalse((self.repo / "sub").exists())
        self.assertTrue((self.repo / "keep.txt").exists())

        # repack -a -d and gc keep repo stock-clean
        r_repack = _run(BLOOD_BIN, ["repack", "-a", "-d"], self.repo, self.home)
        self.assertEqual(r_repack.returncode, 0, r_repack.stderr.decode(errors="replace"))
        r_gc = _run(BLOOD_BIN, ["gc"], self.repo, self.home)
        self.assertEqual(r_gc.returncode, 0, r_gc.stderr.decode(errors="replace"))
        self._assert_stock_fsck_clean()

    def test_stash_push_pop_and_drop_preserve_integrity(self) -> None:
        self._commit_file("file.txt", "base\n", "base")
        (self.repo / "file.txt").write_text("wip\n", encoding="utf-8")

        r_push = _run(BLOOD_BIN, ["stash", "push", "-m", "wip-test"], self.repo, self.home)
        self.assertEqual(r_push.returncode, 0, r_push.stderr.decode(errors="replace"))
        self.assertEqual((self.repo / "file.txt").read_text(encoding="utf-8"), "base\n")
        self._assert_stock_fsck_clean()

        r_pop = _run(BLOOD_BIN, ["stash", "pop"], self.repo, self.home)
        self.assertEqual(r_pop.returncode, 0, r_pop.stderr.decode(errors="replace"))
        self.assertEqual((self.repo / "file.txt").read_text(encoding="utf-8"), "wip\n")
        self._assert_stock_fsck_clean()

    def test_cherry_limit_argument_excludes_ancestor_commits(self) -> None:
        c1 = self._commit_file("a.txt", "1\n", "c1")
        r_br = _run(BLOOD_BIN, ["checkout", "-qb", "topic"], self.repo, self.home)
        self.assertEqual(r_br.returncode, 0, r_br.stderr.decode(errors="replace"))
        c2 = self._commit_file("b.txt", "2\n", "c2")
        c3 = self._commit_file("c.txt", "3\n", "c3")

        r_all = _run(BLOOD_BIN, ["cherry", "main", "topic"], self.repo, self.home)
        self.assertEqual(r_all.returncode, 0, r_all.stderr.decode(errors="replace"))
        lines_all = [l.strip() for l in r_all.stdout.decode().splitlines() if l.strip()]
        self.assertEqual(lines_all, [f"+ {c2}", f"+ {c3}"])

        r_lim = _run(BLOOD_BIN, ["cherry", "main", "topic", c2], self.repo, self.home)
        self.assertEqual(r_lim.returncode, 0, r_lim.stderr.decode(errors="replace"))
        lines_lim = [l.strip() for l in r_lim.stdout.decode().splitlines() if l.strip()]
        self.assertEqual(lines_lim, [f"+ {c3}"])
        self._assert_stock_fsck_clean()

    def test_https_refuses_untrusted_cert_without_silent_fallback(self) -> None:
        from bench.test_https import SmartGitHttpsServer, gen_ca_and_leaf

        _ca, leaf, key = gen_ca_and_leaf(self.tmp / "untrusted-ca", "p256")
        other_ca, _, _ = gen_ca_and_leaf(self.tmp / "other-ca", "p256")
        srv_root = self.tmp / "srv"
        srv_root.mkdir()
        dest = self.tmp / "https-clone"
        with SmartGitHttpsServer(srv_root, leaf, key) as srv:
            res = _run(
                BLOOD_BIN,
                ["clone", f"https://localhost:{srv.port}/repo.git", str(dest)],
                self.tmp,
                self.home,
                extra_env={"GIT_SSL_CAINFO": str(other_ca)},
            )
        self.assertNotEqual(res.returncode, 0)
        stderr = res.stderr.decode(errors="replace").lower()
        self.assertTrue("tls" in stderr or "certificate" in stderr or "https" in stderr, f"expected explicit TLS error, got: {stderr}")
        self.assertFalse(dest.exists())

    def test_rejects_dotgit_and_parent_traversal_paths(self) -> None:
        self._commit_file("safe.txt", "ok\n", "base")
        r_dotgit = _run(BLOOD_BIN, ["add", ".git/config"], self.repo, self.home)
        self.assertNotEqual(r_dotgit.returncode, 0, "adding .git/config must fail")
        r_parent = _run(BLOOD_BIN, ["add", "../outside.txt"], self.repo, self.home)
        self.assertNotEqual(r_parent.returncode, 0, "adding ../outside.txt must fail")
        r_badref = _run(BLOOD_BIN, ["update-ref", "refs/heads/../../evil", "HEAD"], self.repo, self.home)
        self.assertNotEqual(r_badref.returncode, 0, "traversal ref name must fail")
        self._assert_stock_fsck_clean()

    def test_merge_conflict_status_has_no_spurious_untracked_and_abort_is_clean(self) -> None:
        self._commit_file("x.txt", "base\n", "base")
        r1 = _run(BLOOD_BIN, ["checkout", "-qb", "feat"], self.repo, self.home)
        self.assertEqual(r1.returncode, 0, r1.stderr.decode(errors="replace"))
        self._commit_file("x.txt", "feat\n", "feat")
        r2 = _run(BLOOD_BIN, ["checkout", "-q", "main"], self.repo, self.home)
        self.assertEqual(r2.returncode, 0, r2.stderr.decode(errors="replace"))
        self._commit_file("x.txt", "main\n", "main")

        r_merge = _run(BLOOD_BIN, ["merge", "feat"], self.repo, self.home)
        self.assertNotEqual(r_merge.returncode, 0)
        r_st = _run(BLOOD_BIN, ["status", "--porcelain"], self.repo, self.home)
        self.assertEqual(r_st.returncode, 0)
        self.assertEqual(r_st.stdout.decode().strip(), "UU x.txt")

        r_abort = _run(BLOOD_BIN, ["merge", "--abort"], self.repo, self.home)
        self.assertEqual(r_abort.returncode, 0, r_abort.stderr.decode(errors="replace"))
        self.assertEqual((self.repo / "x.txt").read_text(encoding="utf-8"), "main\n")
        self._assert_stock_fsck_clean()


if __name__ == "__main__":
    unittest.main()
