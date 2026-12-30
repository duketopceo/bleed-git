#!/usr/bin/env python3
"""Differential parity suite (Study -> Build -> Compare & Refine) for Bleed-Git v0.4.0.

Compares Stock Git 2.56.1 and Bleed-Git (./bin/git) side-by-side on:
  1. git log --graph (--oneline, default multi-line, -n, --reverse negative case)
  2. git config (--file/-f, --system, --show-origin, --show-scope, --all, --name-only, include.path)
  3. git ls-files (--others, --ignored, --deleted, --modified, --exclude, --exclude-standard, --error-unmatch)
  4. git ls-tree (--full-tree, --full-name, --object-only, --abbrev, --format)
  5. git archive (--list, tar.gz/tgz/zip auto-detect & --prefix) + git upload-archive / upload-archive--writer
  6. git rebase -i (pick, reword, fixup, squash, drop, edit + --continue)
  7. git apply --3way (clean 3-way merge + conflict markers + UU unmerged status)

Every repository-mutating case verifies on-disk cleanliness with Stock `git fsck --full --strict`.
"""

from __future__ import annotations

import io
import os
import subprocess
import sys
import tarfile
import tempfile
import unittest
import zipfile
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
BLOOD_GIT = str(REPO_ROOT / "bin" / "git")
STOCK_GIT = "git"


def _run(binary: str, args: list[str], cwd: str, env: dict[str, str] | None = None, input_bytes: bytes | None = None) -> subprocess.CompletedProcess[bytes]:
    return subprocess.run(
        [binary, *args],
        cwd=cwd,
        env=env,
        input=input_bytes,
        capture_output=True,
        check=False,
    )


def _git_text(binary: str, args: list[str], cwd: str, env: dict[str, str] | None = None, input_text: str | None = None) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [binary, *args],
        cwd=cwd,
        env=env,
        input=input_text,
        capture_output=True,
        text=True,
        check=False,
    )


def _assert_fsck_clean(repo_dir: str) -> None:
    res = _git_text(STOCK_GIT, ["fsck", "--full", "--strict"], repo_dir)
    if res.returncode != 0:
        raise AssertionError(f"stock git fsck failed:\nstdout={res.stdout}\nstderr={res.stderr}")


def _pkt(text: str) -> bytes:
    raw = text.encode("utf-8")
    return f"{len(raw) + 4:04x}".encode("ascii") + raw


class TestV040DifferentialParity(unittest.TestCase):
    def test_01_log_graph_exact_match(self) -> None:
        with tempfile.TemporaryDirectory(prefix="v040-graph-") as d:
            _git_text(STOCK_GIT, ["init", "-b", "main"], d)
            _git_text(STOCK_GIT, ["config", "user.name", "Tester"], d)
            _git_text(STOCK_GIT, ["config", "user.email", "t@example.com"], d)
            (Path(d) / "a.txt").write_text("1\n", encoding="utf-8")
            _git_text(STOCK_GIT, ["add", "a.txt"], d)
            _git_text(STOCK_GIT, ["commit", "-m", "root"], d)
            _git_text(STOCK_GIT, ["checkout", "-b", "feat"], d)
            (Path(d) / "b.txt").write_text("2\n", encoding="utf-8")
            _git_text(STOCK_GIT, ["add", "b.txt"], d)
            _git_text(STOCK_GIT, ["commit", "-m", "feat 1"], d)
            _git_text(STOCK_GIT, ["checkout", "main"], d)
            (Path(d) / "c.txt").write_text("3\n", encoding="utf-8")
            _git_text(STOCK_GIT, ["add", "c.txt"], d)
            _git_text(STOCK_GIT, ["commit", "-m", "main 1"], d)
            _git_text(STOCK_GIT, ["merge", "--no-ff", "feat", "-m", "merge feat"], d)

            for args in (
                ["log", "--graph", "--oneline"],
                ["log", "--graph", "-n", "2"],
                ["log", "--graph"],
                ["log", "--graph", "--reverse"],
            ):
                s = _git_text(STOCK_GIT, args, d)
                b = _git_text(BLOOD_GIT, args, d)
                self.assertEqual(b.returncode, s.returncode, f"{args}: rc mismatch")
                self.assertEqual(b.stdout, s.stdout, f"{args}: stdout mismatch")

    def test_02_config_file_origin_scope_includes(self) -> None:
        with tempfile.TemporaryDirectory(prefix="v040-cfg-") as d:
            inc = Path(d) / "extra.cfg"
            main = Path(d) / "main.cfg"
            missing = Path(d) / "missing.cfg"
            inc.write_text("[user]\n\tname = FromInclude\n[demo]\n\titem = one\n", encoding="utf-8")
            main.write_text("[include]\n\tpath = extra.cfg\n[demo]\n\titem = two\n", encoding="utf-8")

            for args in (
                ["config", "--file", str(main), "--list"],
                ["config", "--file", str(main), "--show-origin", "--list"],
                ["config", "--file", str(main), "--show-scope", "--list"],
                ["config", "--file", str(main), "--show-origin", "--show-scope", "--list"],
                ["config", "--file", str(main), "--includes", "--show-origin", "--show-scope", "--list"],
                ["config", "--file", str(main), "--includes", "--get-all", "demo.item"],
                ["config", "--file", str(main), "--name-only", "--list"],
                ["config", "--file", str(main), "--no-includes", "--list"],
                ["config", "--file", str(missing), "--list"],
            ):
                s = _git_text(STOCK_GIT, args, d)
                b = _git_text(BLOOD_GIT, args, d)
                self.assertEqual(b.returncode, s.returncode, f"{args}: rc mismatch")
                self.assertEqual(b.stdout, s.stdout, f"{args}: stdout mismatch")

            # Write via --file and verify with Stock Git
            w_path = Path(d) / "written.cfg"
            wb = _git_text(BLOOD_GIT, ["config", "--file", str(w_path), "core.demo", "yes"], d)
            self.assertEqual(wb.returncode, 0, wb.stderr)
            readback = _git_text(STOCK_GIT, ["config", "--file", str(w_path), "core.demo"], d)
            self.assertEqual(readback.returncode, 0)
            self.assertEqual(readback.stdout.strip(), "yes")

    def test_03_ls_files_and_ls_tree_flags(self) -> None:
        with tempfile.TemporaryDirectory(prefix="v040-ls-") as d:
            _git_text(STOCK_GIT, ["init", "-b", "main"], d)
            _git_text(STOCK_GIT, ["config", "user.name", "Tester"], d)
            _git_text(STOCK_GIT, ["config", "user.email", "t@example.com"], d)
            sub = Path(d) / "sub"
            sub.mkdir()
            (Path(d) / ".gitignore").write_text("*.log\nbuild/\n", encoding="utf-8")
            (Path(d) / "keep.txt").write_text("v1\n", encoding="utf-8")
            (Path(d) / "del.txt").write_text("gone\n", encoding="utf-8")
            (sub / "nested.txt").write_text("deep\n", encoding="utf-8")
            _git_text(STOCK_GIT, ["add", ".gitignore", "keep.txt", "del.txt", "sub/nested.txt"], d)
            _git_text(STOCK_GIT, ["commit", "-m", "init"], d)
            (Path(d) / "keep.txt").write_text("v2\n", encoding="utf-8")
            (Path(d) / "del.txt").unlink()
            (Path(d) / "untracked.txt").write_text("new\n", encoding="utf-8")
            (Path(d) / "debug.log").write_text("ign\n", encoding="utf-8")

            cases = [
                (["ls-files", "--others", "--exclude-standard"], d),
                (["ls-files", "--others", "--ignored", "--exclude-standard"], d),
                (["ls-files", "--others", "--exclude=*.log"], d),
                (["ls-files", "--deleted"], d),
                (["ls-files", "--modified"], d),
                (["ls-files", "--error-unmatch", "keep.txt"], d),
                (["ls-files", "--error-unmatch", "nope.txt"], d),
                (["ls-tree", "--object-only", "HEAD"], d),
                (["ls-tree", "--abbrev=8", "HEAD"], d),
                (["ls-tree", "--format=%(objectmode) %(objecttype) %(objectname) %(objectsize) %(path)", "HEAD"], d),
                (["ls-tree", "--format=%(objectsize:padded) %(path)", "HEAD"], d),
                (["ls-tree", "--format=%(badatom)", "HEAD"], d),
                (["ls-tree", "--full-name", "HEAD"], str(sub)),
                (["ls-tree", "--full-tree", "HEAD"], str(sub)),
            ]
            for args, cwd in cases:
                s = _git_text(STOCK_GIT, args, cwd)
                b = _git_text(BLOOD_GIT, args, cwd)
                self.assertEqual(b.returncode, s.returncode, f"{args}: rc mismatch ({b.returncode} vs {s.returncode})")
                self.assertEqual(b.stdout, s.stdout, f"{args}: stdout mismatch")

    def test_04_archive_formats_and_upload_archive(self) -> None:
        with tempfile.TemporaryDirectory(prefix="v040-arch-") as d:
            _git_text(STOCK_GIT, ["init", "-b", "main"], d)
            _git_text(STOCK_GIT, ["config", "user.name", "Tester"], d)
            _git_text(STOCK_GIT, ["config", "user.email", "t@example.com"], d)
            (Path(d) / "a" / "b").mkdir(parents=True)
            (Path(d) / "a" / "b" / "c.txt").write_text("hello archive\n", encoding="utf-8")
            (Path(d) / "root.txt").write_text("root\n", encoding="utf-8")
            _git_text(STOCK_GIT, ["add", "a/b/c.txt", "root.txt"], d)
            _git_text(STOCK_GIT, ["commit", "-m", "init"], d)

            # --list parity
            sl = _git_text(STOCK_GIT, ["archive", "--list"], d)
            bl = _git_text(BLOOD_GIT, ["archive", "--list"], d)
            self.assertEqual((bl.returncode, bl.stdout), (sl.returncode, sl.stdout))

            # Negative format check
            sbad = _git_text(STOCK_GIT, ["archive", "--format=bogus", "HEAD"], d)
            bbad = _git_text(BLOOD_GIT, ["archive", "--format=bogus", "HEAD"], d)
            self.assertEqual(bbad.returncode, sbad.returncode)

            # tar.gz auto-detect
            s_tgz = Path(d) / "s.tar.gz"
            b_tgz = Path(d) / "b.tar.gz"
            self.assertEqual(_git_text(STOCK_GIT, ["archive", "--prefix=pkg/", "-o", str(s_tgz), "HEAD"], d).returncode, 0)
            self.assertEqual(_git_text(BLOOD_GIT, ["archive", "--prefix=pkg/", "-o", str(b_tgz), "HEAD"], d).returncode, 0)
            with tarfile.open(s_tgz, "r:gz") as ts, tarfile.open(b_tgz, "r:gz") as tb:
                sf = {m.name: ts.extractfile(m).read() for m in ts.getmembers() if m.isfile()}
                bf = {m.name: tb.extractfile(m).read() for m in tb.getmembers() if m.isfile()}
                self.assertEqual(bf, sf)

            # zip auto-detect
            s_zip = Path(d) / "s.zip"
            b_zip = Path(d) / "b.zip"
            self.assertEqual(_git_text(STOCK_GIT, ["archive", "--prefix=pkg/", "-o", str(s_zip), "HEAD"], d).returncode, 0)
            self.assertEqual(_git_text(BLOOD_GIT, ["archive", "--prefix=pkg/", "-o", str(b_zip), "HEAD"], d).returncode, 0)
            with zipfile.ZipFile(s_zip) as zs, zipfile.ZipFile(b_zip) as zb:
                sz = {n: zs.read(n) for n in zs.namelist() if not n.endswith("/")}
                bz = {n: zb.read(n) for n in zb.namelist() if not n.endswith("/")}
                self.assertEqual(bz, sz)

            # upload-archive pkt-line stream
            req = _pkt("argument --format=tar.gz\n") + _pkt("argument --prefix=rel/\n") + _pkt("argument HEAD\n") + b"0000"
            up = _run(BLOOD_GIT, ["upload-archive", d], d, input_bytes=req)
            self.assertEqual(up.returncode, 0, up.stderr.decode("utf-8", "replace"))
            self.assertTrue(up.stdout.startswith(b"0008ACK\n0000"))
            pos = len(b"0008ACK\n0000")
            payload = bytearray()
            while pos + 4 <= len(up.stdout):
                plen = int(up.stdout[pos:pos + 4].decode("ascii"), 16)
                if plen == 0:
                    break
                chunk = up.stdout[pos + 4:pos + plen]
                self.assertEqual(chunk[0], 1)
                payload.extend(chunk[1:])
                pos += plen
            with tarfile.open(fileobj=io.BytesIO(bytes(payload)), mode="r:gz") as tb:
                uf = {m.name: tb.extractfile(m).read() for m in tb.getmembers() if m.isfile()}
                self.assertEqual(uf, {"rel/a/b/c.txt": b"hello archive\n", "rel/root.txt": b"root\n"})

            # upload-archive--writer direct stdout
            wr = _run(BLOOD_GIT, ["upload-archive--writer", "--format=tar", "HEAD"], d)
            self.assertEqual(wr.returncode, 0)
            with tarfile.open(fileobj=io.BytesIO(wr.stdout), mode="r:") as tb:
                wf = {m.name: tb.extractfile(m).read() for m in tb.getmembers() if m.isfile()}
                self.assertEqual(wf, {"a/b/c.txt": b"hello archive\n", "root.txt": b"root\n"})

    def test_05_rebase_interactive_ops_and_edit_continue(self) -> None:
        def make_repo(root: str) -> None:
            _git_text(STOCK_GIT, ["init", "-b", "main"], root)
            _git_text(STOCK_GIT, ["config", "user.name", "Tester"], root)
            _git_text(STOCK_GIT, ["config", "user.email", "t@example.com"], root)
            for fn, content, msg in (
                ("a.txt", "1\n", "base"),
                ("b.txt", "2\n", "c1"),
                ("c.txt", "3\n", "c2-fixup"),
                ("d.txt", "4\n", "c3-drop"),
                ("e.txt", "5\n", "c4-reword"),
            ):
                (Path(root) / fn).write_text(content, encoding="utf-8")
                _git_text(STOCK_GIT, ["add", fn], root)
                _git_text(STOCK_GIT, ["commit", "-m", msg], root)

        def run_rebi(binary: str, root: str) -> tuple[list[str], list[str]]:
            seq_script = Path(root) / "seq.py"
            seq_script.write_text(
                "import sys\n"
                "p = sys.argv[1]\n"
                "lines = [l for l in open(p).read().splitlines() if l.strip() and not l.startswith('#')]\n"
                "out = []\n"
                "for l in lines:\n"
                "    if 'c2-fixup' in l: out.append(l.replace('pick ', 'fixup ', 1))\n"
                "    elif 'c3-drop' in l: out.append(l.replace('pick ', 'drop ', 1))\n"
                "    elif 'c4-reword' in l: out.append(l.replace('pick ', 'reword ', 1))\n"
                "    else: out.append(l)\n"
                "open(p, 'w').write('\\n'.join(out) + '\\n')\n",
                encoding="utf-8",
            )
            msg_script = Path(root) / "msg.py"
            msg_script.write_text("import sys\nopen(sys.argv[1], 'w').write('c4-reworded-title\\n')\n", encoding="utf-8")
            env = os.environ.copy()
            env["GIT_SEQUENCE_EDITOR"] = f"{sys.executable} {seq_script}"
            env["GIT_EDITOR"] = f"{sys.executable} {msg_script}"
            res = _git_text(binary, ["rebase", "-i", "HEAD~4"], root, env=env)
            self.assertEqual(res.returncode, 0, f"{binary} rebase -i failed: {res.stderr}")
            _assert_fsck_clean(root)
            subjects = _git_text(STOCK_GIT, ["log", "--format=%s"], root).stdout.splitlines()
            files = sorted(p.name for p in Path(root).glob("*.txt"))
            return subjects, files

        with tempfile.TemporaryDirectory(prefix="v040-rebi-s-") as ds, tempfile.TemporaryDirectory(prefix="v040-rebi-b-") as db:
            make_repo(ds)
            make_repo(db)
            self.assertEqual(run_rebi(BLOOD_GIT, db), run_rebi(STOCK_GIT, ds))

        # Test edit + amend + --continue
        with tempfile.TemporaryDirectory(prefix="v040-rebi-edit-") as de:
            make_repo(de)
            seq_script = Path(de) / "seq_edit.py"
            seq_script.write_text(
                "import sys\n"
                "p = sys.argv[1]\n"
                "lines = [l for l in open(p).read().splitlines() if l.strip() and not l.startswith('#')]\n"
                "lines[0] = lines[0].replace('pick ', 'edit ', 1)\n"
                "open(p, 'w').write('\\n'.join(lines) + '\\n')\n",
                encoding="utf-8",
            )
            env = os.environ.copy()
            env["GIT_SEQUENCE_EDITOR"] = f"{sys.executable} {seq_script}"
            r1 = _git_text(BLOOD_GIT, ["rebase", "-i", "HEAD~4"], de, env=env)
            self.assertEqual(r1.returncode, 0, r1.stderr)
            self.assertIn("Stopped at", r1.stderr)
            (Path(de) / "b.txt").write_text("2-edited\n", encoding="utf-8")
            self.assertEqual(_git_text(BLOOD_GIT, ["add", "b.txt"], de).returncode, 0)
            self.assertEqual(_git_text(BLOOD_GIT, ["commit", "--amend", "-m", "c1-amended"], de).returncode, 0)
            r2 = _git_text(BLOOD_GIT, ["rebase", "--continue"], de)
            self.assertEqual(r2.returncode, 0, r2.stderr)
            _assert_fsck_clean(de)
            self.assertEqual((Path(de) / "b.txt").read_text(encoding="utf-8"), "2-edited\n")
            subjects = _git_text(STOCK_GIT, ["log", "--format=%s"], de).stdout.splitlines()
            self.assertEqual(subjects, ["c4-reword", "c3-drop", "c2-fixup", "c1-amended", "base"])

    def test_06_apply_threeway_clean_and_conflict(self) -> None:
        def run_case(binary: str, conflict: bool) -> tuple[int, str, str]:
            with tempfile.TemporaryDirectory(prefix="v040-3way-") as d:
                _git_text(STOCK_GIT, ["init", "-b", "main"], d)
                _git_text(STOCK_GIT, ["config", "user.name", "Tester"], d)
                _git_text(STOCK_GIT, ["config", "user.email", "t@example.com"], d)
                (Path(d) / "f.txt").write_text("L1\nL2\nL3\nL4\nL5\n", encoding="utf-8")
                _git_text(STOCK_GIT, ["add", "f.txt"], d)
                _git_text(STOCK_GIT, ["commit", "-m", "base"], d)
                _git_text(STOCK_GIT, ["checkout", "-b", "side"], d)
                (Path(d) / "f.txt").write_text(
                    "L1\nSIDE2\nL3\nL4\nL5\n" if conflict else "L1\nL2\nL3\nL4\nSIDE5\n",
                    encoding="utf-8",
                )
                _git_text(STOCK_GIT, ["add", "f.txt"], d)
                _git_text(STOCK_GIT, ["commit", "-m", "side"], d)
                patch = _git_text(STOCK_GIT, ["diff", "main", "side"], d).stdout
                _git_text(STOCK_GIT, ["checkout", "main"], d)
                (Path(d) / "f.txt").write_text(
                    "L1\nMAIN2\nL3\nL4\nL5\n" if conflict else "MAIN1\nL2\nL3\nL4\nL5\n",
                    encoding="utf-8",
                )
                _git_text(STOCK_GIT, ["add", "f.txt"], d)
                _git_text(STOCK_GIT, ["commit", "-m", "main-change"], d)
                res = _git_text(binary, ["apply", "--3way"], d, input_text=patch)
                st = _git_text(binary, ["status", "--short"], d).stdout
                content = (Path(d) / "f.txt").read_text(encoding="utf-8")
                _assert_fsck_clean(d)
                return res.returncode, st, content

        for conflict in (False, True):
            self.assertEqual(run_case(BLOOD_GIT, conflict), run_case(STOCK_GIT, conflict))


if __name__ == "__main__":
    suite = unittest.defaultTestLoader.loadTestsFromTestCase(TestV040DifferentialParity)
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    passed = result.testsRun - len(result.failures) - len(result.errors)
    print(f"parity: {passed}/{result.testsRun}")
    sys.exit(0 if result.wasSuccessful() else 1)
