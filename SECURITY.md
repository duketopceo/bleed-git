# Security Policy

## Scope and Experimental Status

Bleed-Git v0.1.0 is an **experimental developer preview**. Do not rely on it for security-critical production repositories yet.

Specifically:

- **HTTPS is intentionally disabled.** Bleed-Git refuses `https://` URLs with an error rather than implementing unaudited TLS or skipping certificate verification (`docs/blood-gaps.md`).
- **Cryptographic primitives:** SHA-1 and SHA-256 object hashing and zlib decompression are implemented in pure Blood without an independent third-party security audit.
- **Process execution:** Only `packages/git_ext` spawns subprocesses, strictly for user-configured hooks, credential helpers, and external difftools. Running `bleed-git` inside an untrusted repository can execute repository-configured hooks, matching stock Git's threat model.
- **Path safety:** `git add` rejects `.git` path components and `..` traversal; ref updates validate refnames and reject `..` traversal.

## Reporting a Vulnerability

Do not open a public GitHub issue for security vulnerabilities (such as path traversal, arbitrary file overwrite, hook injection, or pack-parser memory corruption).

Email **kimballluke@gmail.com** with:

- A minimal reproduction script or fixture.
- The exact Bleed-Git commit hash and `./bin/git --version` output.
- Expected vs actual behavior.

You will receive an acknowledgment within 72 hours. Fixes will be verified with a regression test in `bench/test_safety.py` before public disclosure.
