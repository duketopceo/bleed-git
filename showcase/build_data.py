#!/usr/bin/env python3
"""Build showcase/data.js and provenance snapshots from repository evidence."""

from __future__ import annotations

import json
import math
import re
import shutil
import sys
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

SHOWCASE = Path(__file__).resolve().parent
ROOT = SHOWCASE.parent
BLOOD_RESULTS = ROOT / "bench" / "results" / "parity-blood.json"
STOCK_RESULTS = ROOT / "bench" / "results" / "baseline-stock-git.json"
COMMAND_MATRIX = ROOT / "docs" / "parity" / "command-matrix.md"
UNIT_PLAN = ROOT / "docs" / "plans" / "2026-12-29-001-feat-git-in-blood-plan.md"
RELEASE_PLAN = ROOT / "docs" / "plans" / "2026-12-29-002-oss-release-plan.md"
VERIFICATION = SHOWCASE / "verification.json"
LICENSE = ROOT / "LICENSE"

DATA_DIR = SHOWCASE / "data"
DATA_JS = SHOWCASE / "data.js"

SNAPSHOTS: list[tuple[Path, Path]] = [
    (BLOOD_RESULTS, DATA_DIR / "parity-blood.json"),
    (STOCK_RESULTS, DATA_DIR / "baseline-stock-git.json"),
    (COMMAND_MATRIX, DATA_DIR / "command-matrix.md"),
    (RELEASE_PLAN, DATA_DIR / "release-plan.md"),
    (LICENSE, DATA_DIR / "LICENSE.txt"),
]


def load_json(path: Path) -> dict[str, Any]:
    with path.open(encoding="utf-8") as handle:
        value = json.load(handle)
    if not isinstance(value, dict):
        raise ValueError(f"Expected JSON object in {path}")
    return value


def clean_md(text: str) -> str:
    return text.replace("`", "").strip()


def parse_commands(text: str) -> dict[str, Any]:
    if "## Summary" not in text:
        raise ValueError("command-matrix.md has no Summary section")
    summary = text.split("## Summary", 1)[1].split("\n## ", 1)[0]
    pattern = re.compile(r"^\|\s*`([^`]+)`\s*\|\s*(Implemented|Partial|Deferred)\s*\|\s*(.*?)\s*\|\s*$")
    rows: list[dict[str, str]] = []
    for line in summary.splitlines():
        match = pattern.match(line)
        if not match:
            continue
        name, status, note = match.groups()
        rows.append({"name": name, "status": status, "note": clean_md(note)})
    counts = Counter(row["status"] for row in rows)
    if len(rows) != 152 or counts["Implemented"] != 146 or counts["Partial"] != 2 or counts["Deferred"] != 4:
        raise ValueError(f"Command matrix changed: total={len(rows)} counts={dict(counts)}")
    return {
        "total": len(rows),
        "implemented": counts["Implemented"],
        "partial": [{"name": r["name"], "note": r["note"]} for r in rows if r["status"] == "Partial"],
        "deferred": [{"name": r["name"], "note": r["note"]} for r in rows if r["status"] == "Deferred"],
        "counts": {
            "implemented": counts["Implemented"],
            "partial": counts["Partial"],
            "deferred": counts["Deferred"],
        },
    }


def parse_units(text: str) -> list[dict[str, Any]]:
    section = text.split("## Implementation Units", 1)[1].split("\n## ", 1)[0]
    pattern = re.compile(r"^\|\s*(U\d+)\s*\|\s*([^|]+?)\s*\|\s*([^|]+?)\s*\|\s*([^|]+?)\s*\|$")
    units: list[dict[str, Any]] = []
    for line in section.splitlines():
        match = pattern.match(line)
        if not match:
            continue
        unit_id, title, _files, depends = match.groups()
        if not title or title.lower() == "title":
            continue
        units.append(
            {
                "id": unit_id,
                "number": int(unit_id[1:]),
                "title": clean_md(title),
                "depends": clean_md(depends),
            }
        )
    if len(units) != 16:
        raise ValueError(f"Expected 16 implementation units, found {len(units)}")
    return units


def source_stats() -> dict[str, Any]:
    files = [ROOT / "workspace.blood", *sorted((ROOT / "packages").rglob("*.blood"))]
    packages: dict[str, dict[str, int]] = defaultdict(lambda: {"files": 0, "lines": 0})
    total_lines = 0
    for path in files:
        if not path.is_file():
            raise FileNotFoundError(path)
        with path.open("rb") as handle:
            lines = sum(1 for _ in handle)
        total_lines += lines
        relative = path.relative_to(ROOT)
        first = relative.parts[0]
        package = relative.parts[1] if first == "packages" and len(relative.parts) > 1 else "workspace"
        if package not in {"git_core", "git_cli", "git_ext"}:
            package = "workspace"
        packages[package]["files"] += 1
        packages[package]["lines"] += lines
    return {
        "files": len(files),
        "lines": total_lines,
        "package_count": 3,
        "packages": dict(sorted(packages.items())),
        "package_names": ["git_core", "git_cli", "git_ext"],
    }


def build_benchmark() -> dict[str, Any]:
    blood = load_json(BLOOD_RESULTS)
    stock = load_json(STOCK_RESULTS)
    blood_cases = blood["cases"]
    stock_cases = stock["cases"]
    if set(blood_cases) != set(stock_cases):
        raise ValueError("Benchmark case sets do not match")
    cases: list[dict[str, Any]] = []
    for case_id in blood_cases:
        b = blood_cases[case_id]
        s = stock_cases[case_id]
        blood_ms = float(b["median_ms"])
        stock_ms = float(s["median_ms"])
        blood_rss = float(b["peak_rss_mib"])
        stock_rss = float(s["peak_rss_mib"])
        cases.append(
            {
                "id": case_id,
                "blood_ms": blood_ms,
                "stock_ms": stock_ms,
                "blood_min_ms": b.get("min_ms"),
                "blood_max_ms": b.get("max_ms"),
                "blood_rss": blood_rss,
                "stock_rss": stock_rss,
                "speedup": stock_ms / blood_ms,
                "rss_margin": stock_rss - blood_rss,
            }
        )
    cases.sort(key=lambda row: (-row["speedup"], row["id"]))
    total_blood = sum(row["blood_ms"] for row in cases)
    total_stock = sum(row["stock_ms"] for row in cases)
    geomean = math.exp(sum(math.log(row["speedup"]) for row in cases) / len(cases))
    weakest = min(cases, key=lambda row: row["speedup"])
    fastest = max(cases, key=lambda row: row["speedup"])
    min_rss = min(cases, key=lambda row: row["rss_margin"])
    max_blood_rss = max(row["blood_rss"] for row in cases)
    all_wall_win = all(row["blood_ms"] <= row["stock_ms"] for row in cases)
    all_rss_win = all(row["blood_rss"] <= row["stock_rss"] for row in cases)
    facts = blood["facts"]
    return {
        "host": facts.get("cpu", "Apple M1 Max"),
        "os": facts.get("host", ""),
        "blood_version": facts.get("git_version", ""),
        "stock_version": facts.get("reference_git_version", ""),
        "runs": int(facts.get("runs", 5)),
        "warmup": int(facts.get("warmup", 1)),
        "binary_bytes": {
            "blood": facts.get("git_binary_bytes"),
            "stock": stock["facts"].get("git_binary_bytes"),
            "stock_exec_dir": stock["facts"].get("git_exec_dir_bytes"),
        },
        "fixture": {
            "source_files": facts.get("medium_source_files"),
            "source_bytes": facts.get("medium_source_bytes"),
            "objects": facts.get("medium_objects"),
            "raw_object_bytes": facts.get("medium_raw_object_bytes"),
            "pack_bytes": facts.get("medium_pack_bytes"),
        },
        "cases": cases,
        "summary": {
            "count": len(cases),
            "total_blood_ms": round(total_blood, 2),
            "total_stock_ms": round(total_stock, 2),
            "aggregate_ratio": round(total_stock / total_blood, 4),
            "geomean_speedup": round(geomean, 4),
            "min_speedup": {"id": weakest["id"], "value": round(weakest["speedup"], 4)},
            "max_speedup": {"id": fastest["id"], "value": round(fastest["speedup"], 4)},
            "max_blood_rss": round(max_blood_rss, 2),
            "min_rss_margin": {"id": min_rss["id"], "value": round(min_rss["rss_margin"], 2)},
            "all_wall_win": all_wall_win,
            "all_rss_win": all_rss_win,
        },
    }


def copy_snapshots() -> list[str]:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    names: list[str] = []
    for source, target in SNAPSHOTS:
        if not source.is_file():
            raise FileNotFoundError(source)
        shutil.copy2(source, target)
        names.append(str(target.relative_to(SHOWCASE)))
    return sorted(names)


def main() -> int:
    verification = load_json(VERIFICATION)
    commands = parse_commands(COMMAND_MATRIX.read_text(encoding="utf-8"))
    units = parse_units(UNIT_PLAN.read_text(encoding="utf-8"))
    source = source_stats()
    benchmark = build_benchmark()
    snapshots = copy_snapshots()
    statuses = Counter(gate["status"] for gate in verification["gates"])
    payload: dict[str, Any] = {
        "generated_at": verification.get("captured"),
        "benchmark": benchmark,
        "commands": commands,
        "source": source,
        "units": units,
        "verification": verification,
        "gate_summary": {
            "pass": statuses["pass"],
            "open": statuses["open"],
            "not_run": statuses["not_run"],
            "total": len(verification["gates"]),
        },
        "snapshots": snapshots,
    }
    DATA_JS.write_text(
        "window.BLEED_GIT_DATA = " + json.dumps(payload, ensure_ascii=False, indent=2) + ";\n",
        encoding="utf-8",
    )
    print(f"wrote {DATA_JS.relative_to(ROOT)}")
    print(
        "benchmark: "
        f"{benchmark['summary']['count']} cases, "
        f"geomean {benchmark['summary']['geomean_speedup']}x, "
        f"aggregate {benchmark['summary']['aggregate_ratio']}x, "
        f"R12 wall={benchmark['summary']['all_wall_win']} rss={benchmark['summary']['all_rss_win']}"
    )
    print(
        "commands: "
        f"{commands['total']} total, {commands['implemented']} implemented, "
        f"{commands['counts']['partial']} partial, {commands['counts']['deferred']} deferred"
    )
    print(f"source: {source['files']} files, {source['lines']} lines, {source['package_count']} packages")
    print(f"units: {len(units)}; snapshots: {len(snapshots)}")
    print(
        "gates: "
        f"{statuses['pass']} pass, {statuses['open']} open, {statuses['not_run']} not run"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
