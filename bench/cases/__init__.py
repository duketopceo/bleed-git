"""Case registry shared by the parity and benchmark harnesses."""
from __future__ import annotations

from typing import Dict

from bench.cases import core, maintenance, objects, packs, porcelain, refs, transport, workflows
from bench.fixtures import CaseSpec, Context

_MODULES = (core, objects, porcelain, packs, maintenance, transport, refs, workflows)

CASES: Dict[str, CaseSpec] = {}
for _module in _MODULES:
    for _name, _spec in _module.CASES.items():
        if _name in CASES:
            raise RuntimeError(f"duplicate benchmark case: {_name}")
        CASES[_name] = _spec


def select_cases(names: list[str] | None) -> Dict[str, CaseSpec]:
    if not names:
        return dict(CASES)
    missing = [name for name in names if name not in CASES]
    if missing:
        raise KeyError(f"unknown case(s): {', '.join(missing)}")
    return {name: CASES[name] for name in names}
