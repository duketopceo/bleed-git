"""O10 partial-command closure verification suite.

Tests cherry-pick/revert (-m mainline, -s/-x, A..B ranges, multi-commit --skip/--continue),
rebase (<branch>, --keep-base, --root, --onto ancestor safety, dirty worktree guard),
merge (--allow-unrelated-histories, --squash state, --no-commit + git commit, octopus merge,
criss-cross virtual merge base), and local-path / file:// fetch + pull.

Every test runs Bleed-Git (./bin/git) in a sanitized environment and verifies repository
integrity with stock Git (`git fsck --full --strict`).
"""

from __future__ import annotations

import json
import os
import shutil
import stat
import subprocess
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
BLOOD_BIN = Path(os.environ.get("BLEED_GIT_BIN", str(REPO_ROOT / "bin" / "git")))
STOCK_BIN = Path(os.environ.get("STOCK_GIT_BIN", shutil.which("git") or "/opt/homebrew/bin/git"))


def _clean_env(home_dir: Path, tick: int = 0) -> dict[str, str]:
    ts = str(1700000000 + tick)
    return {
        "PATH": "/opt/homebrew/bin:/usr/local/bin:/usr/bin:/bin",
        "HOME": str(home_dir),
        "GIT_CONFIG_NOSYSTEM": "1",
        "GIT_TERMINAL_PROMPT": "0",
        "GIT_AUTHOR_NAME": "O10 Tester",
        "GIT_AUTHOR_EMAIL": "o10@example.com",
        "GIT_AUTHOR_DATE": f"{ts} +0000",
        "GIT_COMMITTER_NAME": "O10 Tester",
        "GIT_COMMITTER_EMAIL": "o10@example.com",
        "GIT_COMMITTER_DATE": f"{ts} +0000",
    }


def _run(
    binary: Path,
    args: list[str],
    cwd: Path,
    home_dir: Path,
    tick: int = 0,
) -> subprocess.CompletedProcess[bytes]:
    return subprocess.run(
        [str(binary), *args],
        cwd=str(cwd),
        env=_clean_env(home_dir, tick),
        capture_output=True,
        timeout=30,
        check=False,
    )


class O10PartialCommandTests(unittest.TestCase):
    def setUp(self) -> None:
        if not BLOOD_BIN.exists():
            self.fail(f"Bleed-Git binary missing at {BLOOD_BIN}; build it first.")
        self.tmp = Path(tempfile.mkdtemp(prefix="bleed-o10-"))
        self.home = self.tmp / "home"
        self.home.mkdir()
        self.repo = self.tmp / "repo"
        self.repo.mkdir()
        self._tick = 0
        res = self._git("init", "-q", "-b", "main")
        self.assertEqual(res.returncode, 0, res.stderr.decode(errors="replace"))

    def tearDown(self) -> None:
        shutil.rmtree(self.tmp, ignore_errors=True)

    def _git(self, *args: str, cwd: Path | None = None, stock: bool = False) -> subprocess.CompletedProcess[bytes]:
        self._tick += 1
        return _run(STOCK_BIN if stock else BLOOD_BIN, list(args), cwd or self.repo, self.home, self._tick)

    def _commit(self, rel: str, content: str, msg: str, cwd: Path | None = None) -> str:
        target = cwd or self.repo
        p = target / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(content, encoding="utf-8")
        r1 = self._git("add", rel, cwd=target)
        self.assertEqual(r1.returncode, 0, r1.stderr.decode(errors="replace"))
        r2 = self._git("commit", "-qm", msg, cwd=target)
        self.assertEqual(r2.returncode, 0, r2.stderr.decode(errors="replace"))
        r3 = self._git("rev-parse", "HEAD", cwd=target)
        self.assertEqual(r3.returncode, 0, r3.stderr.decode(errors="replace"))
        return r3.stdout.decode().strip()

    def _parents(self, rev: str = "HEAD", cwd: Path | None = None) -> list[str]:
        res = self._git("cat-file", "-p", rev, cwd=cwd, stock=True)
        self.assertEqual(res.returncode, 0, res.stderr.decode(errors="replace"))
        return [
            line.split(" ", 1)[1].strip()
            for line in res.stdout.decode().splitlines()
            if line.startswith("parent ")
        ]

    def _assert_fsck_clean(self, repo_path: Path | None = None) -> None:
        res = self._git("fsck", "--full", "--strict", cwd=repo_path or self.repo, stock=True)
        self.assertEqual(
            res.returncode,
            0,
            f"stock git fsck failed:\nstdout={res.stdout.decode(errors='replace')}\n"
            f"stderr={res.stderr.decode(errors='replace')}",
        )

    # ---- cherry-pick & revert ----

    def test_revert_merge_mainline_m1_and_m2(self) -> None:
        self._commit("base.txt", "base\n", "base")
        self.assertEqual(self._git("checkout", "-qb", "feat").returncode, 0)
        self._commit("feat.txt", "from feat\n", "add feat")
        self.assertEqual(self._git("checkout", "-q", "main").returncode, 0)
        self._commit("main.txt", "from main\n", "add main")
        m_res = self._git("merge", "--no-ff", "-m", "merge feat", "feat")
        self.assertEqual(m_res.returncode, 0, m_res.stderr.decode(errors="replace"))
        merge_oid = self._git("rev-parse", "HEAD").stdout.decode().strip()

        # Without -m must fail with 128
        no_m = self._git("revert", merge_oid)
        self.assertEqual(no_m.returncode, 128)
        self.assertIn("no -m option", no_m.stderr.decode(errors="replace"))

        # Out-of-range -m 3 must fail with 128
        bad_m = self._git("revert", "-m", "3", merge_oid)
        self.assertEqual(bad_m.returncode, 128)

        # -m on non-merge commit must fail with 128
        base_oid = self._git("rev-parse", "HEAD~2").stdout.decode().strip()
        non_merge = self._git("revert", "-m", "1", base_oid)
        self.assertEqual(non_merge.returncode, 128)

        # -m 1 keeps main.txt and removes feat.txt
        r1 = self._git("revert", "-m", "1", merge_oid)
        self.assertEqual(r1.returncode, 0, r1.stderr.decode(errors="replace"))
        self.assertTrue((self.repo / "main.txt").exists())
        self.assertFalse((self.repo / "feat.txt").exists())

        # Reset back to merge commit and test -m 2 (keeps feat.txt, removes main.txt)
        self.assertEqual(self._git("reset", "--hard", merge_oid).returncode, 0)
        r2 = self._git("revert", "--mainline=2", merge_oid)
        self.assertEqual(r2.returncode, 0, r2.stderr.decode(errors="replace"))
        self.assertFalse((self.repo / "main.txt").exists())
        self.assertTrue((self.repo / "feat.txt").exists())
        self._assert_fsck_clean()

    def test_cherry_pick_merge_mainline_signoff_and_x(self) -> None:
        base = self._commit("base.txt", "base\n", "base")
        self.assertEqual(self._git("checkout", "-qb", "feat").returncode, 0)
        self._commit("feat.txt", "feat payload\n", "add feat")
        self.assertEqual(self._git("checkout", "-q", "main").returncode, 0)
        self._commit("main.txt", "main payload\n", "add main")
        self.assertEqual(self._git("merge", "--no-ff", "-m", "merge feat", "feat").returncode, 0)
        merge_oid = self._git("rev-parse", "HEAD").stdout.decode().strip()

        self.assertEqual(self._git("checkout", "-qb", "release", base).returncode, 0)
        # Missing -m fails
        self.assertEqual(self._git("cherry-pick", merge_oid).returncode, 128)
        # -m 1 -x -s applies feat.txt and adds both trailers
        cp = self._git("cherry-pick", "-m", "1", "-x", "-s", merge_oid)
        self.assertEqual(cp.returncode, 0, cp.stderr.decode(errors="replace"))
        self.assertTrue((self.repo / "feat.txt").exists())
        self.assertFalse((self.repo / "main.txt").exists())
        msg = self._git("log", "-1", "--format=%B", stock=True).stdout.decode()
        self.assertIn(f"(cherry picked from commit {merge_oid})", msg)
        self.assertIn("Signed-off-by: O10 Tester <o10@example.com>", msg)
        self._assert_fsck_clean()

    def test_cherry_pick_and_revert_revision_range(self) -> None:
        base = self._commit("a.txt", "v0\n", "v0")
        self.assertEqual(self._git("checkout", "-qb", "topic").returncode, 0)
        self._commit("b.txt", "b1\n", "c1")
        self._commit("c.txt", "c2\n", "c2")
        self._commit("d.txt", "d3\n", "c3")
        self.assertEqual(self._git("checkout", "-q", "main").returncode, 0)

        cp = self._git("cherry-pick", f"{base}..topic")
        self.assertEqual(cp.returncode, 0, cp.stderr.decode(errors="replace"))
        self.assertEqual((self.repo / "b.txt").read_text(), "b1\n")
        self.assertEqual((self.repo / "c.txt").read_text(), "c2\n")
        self.assertEqual((self.repo / "d.txt").read_text(), "d3\n")

        # Revert range base..HEAD should undo all three commits cleanly
        rv = self._git("revert", f"{base}..HEAD")
        self.assertEqual(rv.returncode, 0, rv.stderr.decode(errors="replace"))
        self.assertFalse((self.repo / "b.txt").exists())
        self.assertFalse((self.repo / "c.txt").exists())
        self.assertFalse((self.repo / "d.txt").exists())
        self._assert_fsck_clean()

    def test_cherry_pick_multi_commit_conflict_skip_and_continue(self) -> None:
        base = self._commit("shared.txt", "line1\n", "base")
        self.assertEqual(self._git("checkout", "-qb", "side").returncode, 0)
        c1 = self._commit("shared.txt", "side-v1\n", "side conflict 1")
        c2 = self._commit("clean.txt", "clean\n", "side clean 2")
        c3 = self._commit("shared.txt", "side-v3\n", "side conflict 3")
        self.assertEqual(self._git("checkout", "-q", "main").returncode, 0)
        self._commit("shared.txt", "main-v1\n", "main edit")

        # Start multi-commit cherry-pick: c1 conflicts
        r = self._git("cherry-pick", c1, c2, c3)
        self.assertEqual(r.returncode, 1)
        self.assertTrue((self.repo / ".git" / "CHERRY_PICK_HEAD").exists())

        # Skip c1 -> c2 should apply cleanly, then c3 conflicts
        sk = self._git("cherry-pick", "--skip")
        self.assertEqual(sk.returncode, 1, sk.stderr.decode(errors="replace"))
        self.assertTrue((self.repo / "clean.txt").exists())
        self.assertTrue((self.repo / ".git" / "CHERRY_PICK_HEAD").exists())

        # Resolve c3 and --continue
        (self.repo / "shared.txt").write_text("resolved-v3\n", encoding="utf-8")
        self.assertEqual(self._git("add", "shared.txt").returncode, 0)
        cont = self._git("cherry-pick", "--continue")
        self.assertEqual(cont.returncode, 0, cont.stderr.decode(errors="replace"))
        self.assertFalse((self.repo / ".git" / "CHERRY_PICK_HEAD").exists())
        self.assertFalse((self.repo / ".git" / "sequencer" / "todo").exists())
        self.assertEqual((self.repo / "shared.txt").read_text(), "resolved-v3\n")
        self.assertEqual((self.repo / "clean.txt").read_text(), "clean\n")
        self._assert_fsck_clean()

    # ---- rebase ----

    def test_rebase_positional_branch(self) -> None:
        self._commit("base.txt", "base\n", "base")
        self.assertEqual(self._git("checkout", "-qb", "feat").returncode, 0)
        self._commit("feat.txt", "f1\n", "f1")
        self.assertEqual(self._git("checkout", "-q", "main").returncode, 0)
        main_tip = self._commit("main.txt", "m1\n", "m1")

        # While still on main, rebase feat onto main
        rb = self._git("rebase", "main", "feat")
        self.assertEqual(rb.returncode, 0, rb.stderr.decode(errors="replace"))
        head_sym = (self.repo / ".git" / "HEAD").read_text().strip()
        self.assertEqual(head_sym, "ref: refs/heads/feat")
        self.assertEqual(self._git("rev-parse", "main").stdout.decode().strip(), main_tip)
        self.assertEqual(self._parents("HEAD"), [main_tip])
        self.assertTrue((self.repo / "main.txt").exists())
        self.assertTrue((self.repo / "feat.txt").exists())
        self._assert_fsck_clean()

    def test_rebase_keep_base_and_onto_safety(self) -> None:
        base = self._commit("base.txt", "base\n", "base")
        self.assertEqual(self._git("checkout", "-qb", "topic").returncode, 0)
        self._commit("t1.txt", "t1\n", "t1")
        self.assertEqual(self._git("checkout", "-q", "main").returncode, 0)
        self._commit("m1.txt", "m1\n", "m1")
        self.assertEqual(self._git("checkout", "-q", "topic").returncode, 0)

        # --onto + --keep-base must be rejected
        bad = self._git("rebase", "--onto", base, "--keep-base", "main")
        self.assertEqual(bad.returncode, 129)

        # --keep-base replays onto merge-base (base), NOT onto main tip
        kb = self._git("rebase", "--keep-base", "main")
        self.assertEqual(kb.returncode, 0, kb.stderr.decode(errors="replace"))
        self.assertEqual(self._parents("HEAD"), [base])
        self.assertFalse((self.repo / "m1.txt").exists())
        self.assertTrue((self.repo / "t1.txt").exists())

        # --onto when upstream has advanced must NOT fast-forward to upstream
        self.assertEqual(self._git("checkout", "-qb", "sub", "main").returncode, 0)
        self._commit("sub.txt", "s\n", "sub")
        onto_res = self._git("rebase", "--onto", base, "main", "sub")
        self.assertEqual(onto_res.returncode, 0, onto_res.stderr.decode(errors="replace"))
        self.assertEqual(self._parents("HEAD"), [base])
        self.assertFalse((self.repo / "m1.txt").exists())
        self.assertTrue((self.repo / "sub.txt").exists())
        self._assert_fsck_clean()

    def test_rebase_root_and_dirty_guard(self) -> None:
        self._commit("r1.txt", "r1\n", "root1")
        self._commit("r2.txt", "r2\n", "root2")
        # Create an orphan target branch
        self.assertEqual(self._git("checkout", "--orphan", "other").returncode, 0)
        self._git("rm", "-rf", "--cached", ".")
        for f in ("r1.txt", "r2.txt"):
            (self.repo / f).unlink(missing_ok=True)
        other_tip = self._commit("other.txt", "o\n", "other root")

        # Dirty worktree guard
        (self.repo / "other.txt").write_text("dirty\n", encoding="utf-8")
        dirty = self._git("rebase", "--root", "--onto", other_tip, "main")
        self.assertEqual(dirty.returncode, 128)
        (self.repo / "other.txt").write_text("o\n", encoding="utf-8")

        # Rebase main from root onto other_tip
        rb = self._git("rebase", "--root", "--onto", other_tip, "main")
        self.assertEqual(rb.returncode, 0, rb.stderr.decode(errors="replace"))
        self.assertTrue((self.repo / "other.txt").exists())
        self.assertTrue((self.repo / "r1.txt").exists())
        self.assertTrue((self.repo / "r2.txt").exists())
        self._assert_fsck_clean()

    # ---- merge ----

    def test_merge_allow_unrelated_histories(self) -> None:
        self._commit("main.txt", "main\n", "main init")
        self.assertEqual(self._git("checkout", "--orphan", "orphan").returncode, 0)
        self._git("rm", "-rf", "--cached", ".")
        (self.repo / "main.txt").unlink(missing_ok=True)
        self._commit("orphan.txt", "orphan\n", "orphan init")
        self.assertEqual(self._git("checkout", "-q", "main").returncode, 0)

        denied = self._git("merge", "orphan")
        self.assertEqual(denied.returncode, 128)
        self.assertIn("unrelated histories", denied.stderr.decode(errors="replace"))

        ok = self._git("merge", "--allow-unrelated-histories", "-m", "join unrelated", "orphan")
        self.assertEqual(ok.returncode, 0, ok.stderr.decode(errors="replace"))
        self.assertEqual(len(self._parents("HEAD")), 2)
        self.assertTrue((self.repo / "main.txt").exists())
        self.assertTrue((self.repo / "orphan.txt").exists())
        self._assert_fsck_clean()

    def test_merge_squash_and_no_commit_follow_up_commit(self) -> None:
        self._commit("base.txt", "base\n", "base")
        self.assertEqual(self._git("checkout", "-qb", "feat").returncode, 0)
        self._commit("f1.txt", "f1\n", "feat 1")
        self._commit("f2.txt", "f2\n", "feat 2")
        self.assertEqual(self._git("checkout", "-q", "main").returncode, 0)
        self._commit("m1.txt", "m1\n", "main 1")

        # --squash must NOT leave MERGE_HEAD and must produce 1-parent commit
        sq = self._git("merge", "--squash", "feat")
        self.assertEqual(sq.returncode, 0, sq.stderr.decode(errors="replace"))
        self.assertFalse((self.repo / ".git" / "MERGE_HEAD").exists())
        self.assertTrue((self.repo / ".git" / "SQUASH_MSG").exists())
        cm = self._git("commit", "--no-edit")
        self.assertEqual(cm.returncode, 0, cm.stderr.decode(errors="replace"))
        self.assertEqual(len(self._parents("HEAD")), 1)
        self.assertFalse((self.repo / ".git" / "SQUASH_MSG").exists())

        # --no-commit --no-ff MUST write MERGE_HEAD and follow-up git commit creates 2-parent merge
        self.assertEqual(self._git("checkout", "-qb", "feat2", "HEAD~1").returncode, 0)
        self._commit("f3.txt", "f3\n", "feat2")
        self.assertEqual(self._git("checkout", "-q", "main").returncode, 0)
        nc = self._git("merge", "--no-commit", "--no-ff", "feat2")
        self.assertEqual(nc.returncode, 0, nc.stderr.decode(errors="replace"))
        self.assertTrue((self.repo / ".git" / "MERGE_HEAD").exists())
        cm2 = self._git("commit", "--no-edit")
        self.assertEqual(cm2.returncode, 0, cm2.stderr.decode(errors="replace"))
        self.assertEqual(len(self._parents("HEAD")), 2)
        self.assertFalse((self.repo / ".git" / "MERGE_HEAD").exists())
        self._assert_fsck_clean()

    def test_merge_octopus_clean_and_conflict_refusal(self) -> None:
        base = self._commit("base.txt", "base\n", "base")
        for idx in (1, 2, 3):
            self.assertEqual(self._git("checkout", "-qb", f"b{idx}", base).returncode, 0)
            self._commit(f"f{idx}.txt", f"content {idx}\n", f"add f{idx}")
        self.assertEqual(self._git("checkout", "-q", "main").returncode, 0)
        main_before = self._commit("main.txt", "main\n", "main change")

        octo = self._git("merge", "b1", "b2", "b3")
        self.assertEqual(octo.returncode, 0, octo.stderr.decode(errors="replace"))
        parents = self._parents("HEAD")
        self.assertEqual(len(parents), 4)
        self.assertEqual(parents[0], main_before)
        for idx in (1, 2, 3):
            self.assertEqual((self.repo / f"f{idx}.txt").read_text(), f"content {idx}\n")

        # Octopus conflict refusal: two branches touching same file must exit 2 and leave HEAD untouched
        head_clean = self._git("rev-parse", "HEAD").stdout.decode().strip()
        self.assertEqual(self._git("checkout", "-qb", "c1", head_clean).returncode, 0)
        self._commit("base.txt", "c1 edit\n", "c1")
        self.assertEqual(self._git("checkout", "-qb", "c2", head_clean).returncode, 0)
        self._commit("base.txt", "c2 edit\n", "c2")
        self.assertEqual(self._git("checkout", "-q", "main").returncode, 0)
        bad = self._git("merge", "c1", "c2")
        self.assertEqual(bad.returncode, 2)
        self.assertEqual(self._git("rev-parse", "HEAD").stdout.decode().strip(), head_clean)
        self.assertEqual((self.repo / "base.txt").read_text(), "base\n")
        self._assert_fsck_clean()

    def test_merge_crisscross_virtual_merge_base(self) -> None:
        # Build classic criss-cross graph:
        #   A -> B1, B2
        #   C1 = merge(B1, B2) + edit x.txt
        #   C2 = merge(B2, B1) + edit y.txt
        #   merge_bases(C1, C2) == {B1, B2}
        a = self._commit("base.txt", "line0\n", "A")
        self.assertEqual(self._git("checkout", "-qb", "b1", a).returncode, 0)
        b1 = self._commit("b1.txt", "b1\n", "B1")
        self.assertEqual(self._git("checkout", "-qb", "b2", a).returncode, 0)
        b2 = self._commit("b2.txt", "b2\n", "B2")

        self.assertEqual(self._git("checkout", "-qb", "c1", b1).returncode, 0)
        self.assertEqual(self._git("merge", "--no-ff", "-m", "m1", b2).returncode, 0)
        self._commit("x.txt", "x\n", "C1")

        self.assertEqual(self._git("checkout", "-qb", "c2", b2).returncode, 0)
        self.assertEqual(self._git("merge", "--no-ff", "-m", "m2", b1).returncode, 0)
        self._commit("y.txt", "y\n", "C2")

        self.assertEqual(self._git("checkout", "-q", "c1").returncode, 0)
        res = self._git("merge", "-m", "criss-cross merge", "c2")
        self.assertEqual(res.returncode, 0, res.stderr.decode(errors="replace"))
        self.assertEqual(len(self._parents("HEAD")), 2)
        for name in ("base.txt", "b1.txt", "b2.txt", "x.txt", "y.txt"):
            self.assertTrue((self.repo / name).exists(), f"missing {name}")
        self._assert_fsck_clean()

    # ---- local & file:// fetch + pull ----

    def test_fetch_and_pull_local_path_and_file_url(self) -> None:
        upstream = self.tmp / "upstream"
        upstream.mkdir()
        self.assertEqual(self._git("init", "-q", "-b", "main", cwd=upstream).returncode, 0)
        self._commit("README.md", "v1\n", "initial", cwd=upstream)

        clone_dir = self.tmp / "clone"
        cl = self._git("clone", str(upstream), str(clone_dir), cwd=self.tmp)
        self.assertEqual(cl.returncode, 0, cl.stderr.decode(errors="replace"))

        # Advance upstream with a new commit and annotated/lightweight tag
        u2 = self._commit("README.md", "v2\n", "upstream v2", cwd=upstream)
        self.assertEqual(self._git("tag", "v2.0", cwd=upstream).returncode, 0)

        # git fetch from configured local-path remote
        ft = self._git("fetch", cwd=clone_dir)
        self.assertEqual(ft.returncode, 0, ft.stderr.decode(errors="replace"))
        self.assertEqual(
            self._git("rev-parse", "refs/remotes/origin/main", cwd=clone_dir).stdout.decode().strip(),
            u2,
        )
        self.assertEqual(
            self._git("rev-parse", "refs/tags/v2.0", cwd=clone_dir).stdout.decode().strip(),
            u2,
        )
        self.assertEqual(
            self._git("rev-parse", "FETCH_HEAD", cwd=clone_dir).stdout.decode().strip(),
            u2,
        )

        # git pull fast-forward
        pl_ff = self._git("pull", cwd=clone_dir)
        self.assertEqual(pl_ff.returncode, 0, pl_ff.stderr.decode(errors="replace"))
        self.assertEqual((clone_dir / "README.md").read_text(), "v2\n")
        self.assertEqual(self._git("rev-parse", "HEAD", cwd=clone_dir).stdout.decode().strip(), u2)

        # Diverged history: --ff-only refuses, --rebase succeeds
        self._commit("upstream_only.txt", "u\n", "u3", cwd=upstream)
        self._commit("local_only.txt", "l\n", "l3", cwd=clone_dir)

        pl_ff_only = self._git("pull", "--ff-only", cwd=clone_dir)
        self.assertEqual(pl_ff_only.returncode, 128)

        pl_rb = self._git("pull", "--rebase", cwd=clone_dir)
        self.assertEqual(pl_rb.returncode, 0, pl_rb.stderr.decode(errors="replace"))
        self.assertTrue((clone_dir / "upstream_only.txt").exists())
        self.assertTrue((clone_dir / "local_only.txt").exists())
        self.assertEqual(len(self._parents("HEAD", cwd=clone_dir)), 1)

        # Diverged history: 3-way merge pull via file:// URL and explicit branch refspec
        self.assertEqual(self._git("checkout", "-qb", "extra", cwd=upstream).returncode, 0)
        self._commit("extra.txt", "extra\n", "extra branch", cwd=upstream)
        file_url = f"file://{upstream}"
        pl_file = self._git("pull", "--no-ff", file_url, "extra", cwd=clone_dir)
        self.assertEqual(pl_file.returncode, 0, pl_file.stderr.decode(errors="replace"))
        self.assertTrue((clone_dir / "extra.txt").exists())
        self.assertEqual(len(self._parents("HEAD", cwd=clone_dir)), 2)

        self._assert_fsck_clean(upstream)
        self._assert_fsck_clean(clone_dir)

    def test_rebase_root_without_onto_and_cherry_pick_abort(self) -> None:
        c1 = self._commit("a.txt", "one\n", "c1")
        c2 = self._commit("b.txt", "two\n", "c2")
        rb = self._git("rebase", "--root")
        self.assertEqual(rb.returncode, 0, rb.stderr.decode(errors="replace"))
        self.assertEqual((self.repo / "a.txt").read_text(), "one\n")
        self.assertEqual((self.repo / "b.txt").read_text(), "two\n")
        # Root commit must still have 0 parents
        root_oid = self._git("rev-list", "--max-parents=0", "HEAD", stock=True).stdout.decode().strip()
        self.assertEqual(self._parents(root_oid), [])

        # Multi-commit cherry-pick --abort restores original HEAD and cleans sequencer/
        self.assertEqual(self._git("checkout", "-qb", "side", root_oid).returncode, 0)
        s1 = self._commit("a.txt", "side-conflict\n", "s1")
        s2 = self._commit("c.txt", "side-c\n", "s2")
        self.assertEqual(self._git("checkout", "-q", "main").returncode, 0)
        self._commit("a.txt", "main-conflict\n", "m-conflict")
        head_before = self._git("rev-parse", "HEAD").stdout.decode().strip()
        self.assertEqual(self._git("cherry-pick", s1, s2).returncode, 1)
        ab = self._git("cherry-pick", "--abort")
        self.assertEqual(ab.returncode, 0, ab.stderr.decode(errors="replace"))
        self.assertEqual(self._git("rev-parse", "HEAD").stdout.decode().strip(), head_before)
        self.assertEqual((self.repo / "a.txt").read_text(), "main-conflict\n")
        self.assertFalse((self.repo / ".git" / "CHERRY_PICK_HEAD").exists())
        self.assertFalse((self.repo / ".git" / "sequencer" / "todo").exists())
        self._assert_fsck_clean()

    def test_octopus_no_commit_and_pull_squash_and_file_clone(self) -> None:
        base = self._commit("base.txt", "base\n", "base")
        self.assertEqual(self._git("checkout", "-qb", "o1", base).returncode, 0)
        self._commit("o1.txt", "1\n", "o1")
        self.assertEqual(self._git("checkout", "-qb", "o2", base).returncode, 0)
        self._commit("o2.txt", "2\n", "o2")
        self.assertEqual(self._git("checkout", "-q", "main").returncode, 0)
        self._commit("m.txt", "m\n", "m")
        nc = self._git("merge", "--no-commit", "o1", "o2")
        self.assertEqual(nc.returncode, 0, nc.stderr.decode(errors="replace"))
        cm = self._git("commit", "--no-edit")
        self.assertEqual(cm.returncode, 0, cm.stderr.decode(errors="replace"))
        self.assertEqual(len(self._parents("HEAD")), 3)

        # file:// clone + pull --squash
        clone2 = self.tmp / "clone2"
        cl = self._git("clone", f"file://{self.repo}", str(clone2), cwd=self.tmp)
        self.assertEqual(cl.returncode, 0, cl.stderr.decode(errors="replace"))
        self._commit("up.txt", "up\n", "upstream commit")
        ps = self._git("pull", "--squash", cwd=clone2)
        self.assertEqual(ps.returncode, 0, ps.stderr.decode(errors="replace"))
        self.assertFalse((clone2 / ".git" / "MERGE_HEAD").exists())
        self.assertTrue((clone2 / ".git" / "SQUASH_MSG").exists())
        cm2 = self._git("commit", "--no-edit", cwd=clone2)
        self.assertEqual(cm2.returncode, 0, cm2.stderr.decode(errors="replace"))
        self.assertEqual(len(self._parents("HEAD", cwd=clone2)), 1)
        self._assert_fsck_clean(self.repo)
        self._assert_fsck_clean(clone2)

    def test_stock_git_tree_oid_parity_for_octopus_and_revert_mainline(self) -> None:
        # Build identical repos using Stock Git and Bleed-Git and verify identical HEAD^{tree} OIDs.
        trees: dict[str, tuple[str, str]] = {}
        for label, use_stock in (("stock", True), ("blood", False)):
            d = self.tmp / f"parity-{label}"
            d.mkdir()
            self._tick = 0
            self.assertEqual(self._git("init", "-q", "-b", "main", cwd=d, stock=use_stock).returncode, 0)
            def cmt(rel: str, txt: str, msg: str) -> str:
                p = d / rel
                p.write_text(txt, encoding="utf-8")
                self.assertEqual(self._git("add", rel, cwd=d, stock=use_stock).returncode, 0)
                self.assertEqual(self._git("commit", "-qm", msg, cwd=d, stock=use_stock).returncode, 0)
                return self._git("rev-parse", "HEAD", cwd=d, stock=use_stock).stdout.decode().strip()

            base = cmt("base.txt", "base\n", "base")
            self.assertEqual(self._git("checkout", "-qb", "b1", base, cwd=d, stock=use_stock).returncode, 0)
            cmt("b1.txt", "b1\n", "b1")
            self.assertEqual(self._git("checkout", "-qb", "b2", base, cwd=d, stock=use_stock).returncode, 0)
            cmt("b2.txt", "b2\n", "b2")
            self.assertEqual(self._git("checkout", "-q", "main", cwd=d, stock=use_stock).returncode, 0)
            cmt("m.txt", "m\n", "m")
            self.assertEqual(self._git("merge", "-m", "octo", "b1", "b2", cwd=d, stock=use_stock).returncode, 0)
            octo_tree = self._git("rev-parse", "HEAD^{tree}", cwd=d, stock=True).stdout.decode().strip()
            self.assertEqual(self._git("revert", "--no-edit", "-m", "1", "HEAD", cwd=d, stock=use_stock).returncode, 0)
            rev_tree = self._git("rev-parse", "HEAD^{tree}", cwd=d, stock=True).stdout.decode().strip()
            trees[label] = (octo_tree, rev_tree)
        self.assertEqual(trees["blood"], trees["stock"])

    # ---- doctor & install CLI ----

    def test_doctor_text_json_and_stale_lock_detection(self) -> None:
        self._commit("hello.txt", "hi\n", "init")
        res = self._git("doctor")
        self.assertEqual(res.returncode, 0, res.stderr.decode(errors="replace"))
        out = res.stdout.decode()
        self.assertIn("Bleed-Git Doctor", out)
        self.assertIn("Result: healthy", out)

        jres = self._git("doctor", "--json")
        self.assertEqual(jres.returncode, 0, jres.stderr.decode(errors="replace"))
        payload = json.loads(jres.stdout.decode())
        self.assertTrue(payload["healthy"])
        self.assertTrue(payload["repo"]["detected"])
        self.assertEqual(payload["repo"]["object_format"], "sha1")
        self.assertEqual(payload["repo"]["stale_locks"], 0)

        # Stale index.lock must be flagged and return exit 1
        lock = self.repo / ".git" / "index.lock"
        lock.write_text("stale", encoding="utf-8")
        bad = self._git("doctor", "--json")
        self.assertEqual(bad.returncode, 1)
        bad_payload = json.loads(bad.stdout.decode())
        self.assertFalse(bad_payload["healthy"])
        self.assertEqual(bad_payload["repo"]["stale_locks"], 1)
        lock.unlink()

    def test_cli_install_as_git_and_uninstall(self) -> None:
        prefix = self.tmp / "bin"
        inst = self._git("install", "--prefix", str(prefix), "--as-git")
        self.assertEqual(inst.returncode, 0, inst.stderr.decode(errors="replace"))
        installed = prefix / "bleed-git"
        git_link = prefix / "git"
        self.assertTrue(installed.exists())
        self.assertTrue(git_link.is_symlink())
        self.assertTrue(bool(installed.stat().st_mode & stat.S_IXUSR))

        # Run the freshly installed binary directly
        ver = _run(installed, ["--version"], self.repo, self.home)
        self.assertEqual(ver.returncode, 0)
        self.assertIn("git version 2.56.1 (blood 0.0.23)", ver.stdout.decode())

        doc = _run(installed, ["doctor"], self.repo, self.home)
        self.assertEqual(doc.returncode, 0, doc.stderr.decode(errors="replace"))

        # Uninstall cleans both bleed-git and the git symlink
        un = self._git("install", "--prefix", str(prefix), "--uninstall")
        self.assertEqual(un.returncode, 0, un.stderr.decode(errors="replace"))
        self.assertFalse(installed.exists())
        self.assertFalse(git_link.exists())


if __name__ == "__main__":
    unittest.main()
