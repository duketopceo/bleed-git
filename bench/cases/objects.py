#!/usr/bin/env python3
"""Object database cases: hashing and packed/loose object reads."""
from __future__ import annotations

from bench.fixtures import CaseSpec, Context, timed_with_input


def measure_hash_object_all_medium(ctx: Context, i: int) -> tuple[float, int]:
    return timed_with_input(
        [ctx.binary, "hash-object", "--stdin-paths"],
        cwd=ctx.fixtures.medium(),
        input_bytes=ctx.medium_listing(),
    )


def check_hash_object_all_medium(ctx: Context) -> None:
    ctx.assert_parity(
        ["hash-object", "--stdin-paths"],
        cwd=ctx.fixtures.medium(),
        input_bytes=ctx.medium_listing(),
    )


def measure_cat_file_check_all_medium(ctx: Context, i: int) -> tuple[float, int]:
    return ctx.timed(
        ["cat-file", "--batch-all-objects", "--batch-check"],
        cwd=ctx.fixtures.medium(),
    )


def check_cat_file_check_all_medium(ctx: Context) -> None:
    ctx.assert_parity(
        ["cat-file", "--batch-all-objects", "--batch-check"],
        cwd=ctx.fixtures.medium(),
    )


def measure_cat_file_full_inflate_all_medium(
    ctx: Context, i: int
) -> tuple[float, int]:
    return ctx.timed(
        ["cat-file", "--batch-all-objects", "--batch"],
        cwd=ctx.fixtures.medium(),
    )


def check_cat_file_full_inflate_all_medium(ctx: Context) -> None:
    ctx.assert_parity(
        ["cat-file", "--batch-all-objects", "--batch"],
        cwd=ctx.fixtures.medium(),
    )


CASES = {
    "hash_object_all_medium": CaseSpec(
        measure=measure_hash_object_all_medium,
        check=check_hash_object_all_medium,
    ),
    "cat_file_check_all_medium": CaseSpec(
        measure=measure_cat_file_check_all_medium,
        check=check_cat_file_check_all_medium,
    ),
    "cat_file_full_inflate_all_medium": CaseSpec(
        measure=measure_cat_file_full_inflate_all_medium,
        check=check_cat_file_full_inflate_all_medium,
    ),
}
