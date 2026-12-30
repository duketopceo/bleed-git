#!/usr/bin/env python3
"""Deterministic release verification entry point for Bleed-Git (O2 / R9).

Runs mandatory Phase 0 gates:
  G1  blood build
  G0  ./bin/git --version
  G2  blood check
  G3  blood test
  G5  blood lint (exit 0 required)
  G4  bench/test_parity.py
  G8  bench/test_safety.py (lockfiles, concurrency, destructive flows, stock fsck)
  G6  bench/parity.py --check (all 21 cases)
  G10 docs, licenses, showcase refs, and artifact checks
  G7  (optional, --with-r12) full R12 wall-time and peak-RSS comparison
"""

from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
BLOOD_BIN = Path(os.environ.get("BLOOD_BIN", str(Path.home() / ".blood" / "bin" / "blood")))

REQUIRED_DOCS = [
    "LICENSE",
    "README.md",
    "PARITY-STATUS.md",
    "CHANGELOG.md",
    "CONTRIBUTING.md",
    "SECURITY.md",
    "THIRD-PARTY-NOTICES.md",
    "blood-lint.json",
    "docs/install.md",
    "docs/compatibility.md",
    "docs/architecture.md",
    "docs/benchmark-method.md",
    "docs/blood-gaps.md",
    "docs/release-notes-v0.1.0.md",
    "docs/release-review.md",
    "docs/parity/command-matrix.md",
    "scripts/install.sh",
    ".github/workflows/ci.yml",
    "showcase/index.html",
    "showcase/data.js",
    "showcase/assets/fonts/BodoniModa-OFL.txt",
    "showcase/assets/fonts/IBMPlexSans-OFL.txt",
    "showcase/assets/fonts/IBMPlexMono-OFL.txt",
]


def _run_step(name: str, cmd: list[str]) -> dict[str, object]:
    t0 = time.monotonic()
    proc = subprocess.run(
        cmd,
        cwd=str(REPO_ROOT),
        capture_output=True,
        text=True,
        check=False,
    )
    dt = round(time.monotonic() - t0, 2)
    summary = (proc.stdout.strip() or proc.stderr.strip()).splitlines()
    tail = summary[-1] if summary else ""
    return {
        "gate": name,
        "command": " ".join(cmd),
        "exit_code": proc.returncode,
        "passed": proc.returncode == 0,
        "seconds": dt,
        "tail": tail,
        "stderr": proc.stderr[-800:] if proc.returncode != 0 else "",
    }


def _check_artifacts() -> dict[str, object]:
    t0 = time.monotonic()
    problems: list[str] = []
    for rel in REQUIRED_DOCS:
        if not (REPO_ROOT / rel).exists():
            problems.append(f"missing required file: {rel}")

    html_path = REPO_ROOT / "showcase" / "index.html"
    if html_path.exists():
        html = html_path.read_text(encoding="utf-8")
        for ref in re.findall(r'(?:href|src)="([^"#]+)"', html):
            if ref.startswith(("http:", "https:", "mailto:")):
                continue
            if not (REPO_ROOT / "showcase" / ref).exists():
                problems.append(f"broken showcase ref: {ref}")

    readme = (REPO_ROOT / "README.md").read_text(encoding="utf-8") if (REPO_ROOT / "README.md").exists() else ""
    for phrase in ("experimental developer preview", "HTTPS", "MIT", "0.0.23"):
        if phrase.lower() not in readme.lower():
            problems.append(f"README.md missing required disclosure: {phrase}")

    dt = round(time.monotonic() - t0, 2)
    return {
        "gate": "G10 artifacts & claims",
        "command": "internal artifact/license/ref check",
        "exit_code": 0 if not problems else 1,
        "passed": not problems,
        "seconds": dt,
        "tail": f"{len(REQUIRED_DOCS)} required files + showcase refs OK" if not problems else "; ".join(problems),
        "stderr": "\n".join(problems),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Run Bleed-Git v0.1.0 release checks.")
    parser.add_argument("--with-r12", action="store_true", help="Also run the full 21-case R12 benchmark comparison.")
    parser.add_argument("--json", action="store_true", help="Emit JSON report.")
    args = parser.parse_args()

    blood = str(BLOOD_BIN)
    steps: list[tuple[str, list[str]]] = [
        ("G1 build", [blood, "build", "packages/git_cli/main.blood", "-o", "bin/git"]),
        ("G0 version", ["./bin/git", "--version"]),
        ("G2 check", [blood, "check"]),
        ("G3 Blood tests", [blood, "test"]),
        ("G5 Blood lint", [blood, "lint"]),
        ("G4 Python harness", [sys.executable, "-m", "unittest", "bench/test_parity.py"]),
        ("G8 safety & concurrency", [sys.executable, "-m", "unittest", "bench/test_safety.py"]),
        ("G8b O10 partial-command closure", [sys.executable, "-m", "unittest", "bench/test_o10.py"]),
        ("G8c O9 pure-Blood TLS 1.3 HTTPS", [sys.executable, "-m", "unittest", "bench/test_https.py"]),
        ("G8d v0.4.0 differential parity", [sys.executable, "-m", "unittest", "bench/test_v040_diff.py"]),
        ("G6 functional parity (21 cases)", [sys.executable, "bench/parity.py", "--impl", "blood", "--binary", "./bin/git", "--check"]),
    ]
    if args.with_r12:
        steps.append(
            (
                "G7 R12 benchmark",
                [
                    sys.executable,
                    "bench/parity.py",
                    "--impl",
                    "blood",
                    "--binary",
                    "./bin/git",
                    "--compare",
                    "bench/results/baseline-stock-git.json",
                ],
            )
        )

    results: list[dict[str, object]] = []
    for name, cmd in steps:
        res = _run_step(name, cmd)
        if name == "G0 version" and res["passed"]:
            if res["tail"] != "git version 2.56.1 (blood 0.0.23)":
                res["passed"] = False
                res["exit_code"] = 1
                res["stderr"] = f"unexpected version string: {res['tail']}"
        results.append(res)
        if not args.json:
            status = "PASS" if res["passed"] else "FAIL"
            print(f"[{status}] {name:34s} ({res['seconds']:5.2f}s)  {res['tail']}")
            if not res["passed"] and res["stderr"]:
                print(res["stderr"], file=sys.stderr)

    art = _check_artifacts()
    results.append(art)
    if not args.json:
        status = "PASS" if art["passed"] else "FAIL"
        print(f"[{status}] {art['gate']:34s} ({art['seconds']:5.2f}s)  {art['tail']}")

    all_ok = all(bool(r["passed"]) for r in results)
    if args.json:
        print(json.dumps({"passed": all_ok, "gates": results}, indent=2))
    else:
        print("\nRESULT:", "PASS (all gates green)" if all_ok else "FAIL")
    return 0 if all_ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
