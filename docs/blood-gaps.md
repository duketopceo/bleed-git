# Blood std gaps

Gaps found while implementing git in Blood 0.0.23 under R6 and R7 of
[the plan](plans/2026-12-29-001-feat-git-in-blood-plan.md).

## Gap format

Each entry records:

- **Gap:** the missing primitive and the product behavior it blocks.
- **Std evidence:** the std signatures checked and why they do not cover it.
- **Affected units:** the directly blocked unit and every unit that inherits the behavior.
- **Unblock condition:** what must exist in Blood std before the unit resumes.

## Current gaps

### SSH transport requires streaming child-process pipes

- **Gap:** `ssh://` and SCP-style `git@host:path` remotes are unsupported.
- **Std evidence:** Blood 0.0.23 `std.sys.Process` only exposes blocking `run_status(cmd)` returning captured `Output`; it has no streaming child stdin/stdout pipes for interactive `ssh` protocol v2 sessions.
- **Affected units:** U11 SSH transport (`clone`, `fetch`, `pull`, `ls-remote`, `push` over `ssh://`).
- **Unblock condition:** Streaming child-process pipe support in `std.sys.Process` (or a pure-Blood SSHv2 client).

## Resolved gaps

### HTTPS transport (TLS 1.3 + X.509) — resolved in v0.3.0 (O9)

- **Resolution:** Implemented a pure-Blood RFC 8446 TLS 1.3 client and X.509 v3 certificate verifier in `packages/git_cli/net/` (`tls_bigint.blood`, `tls_sig.blood`, `tls_x509.blood`, `tls13.blood`) built directly on Blood 0.0.23's `std.crypto` (X25519, HKDF-SHA256/384, HMAC-SHA256/384, AES-128/256-GCM, ChaCha20-Poly1305, Ed25519), `std.sys.Random`, `std.sys.Dns`, and `std.sys.TlsRoots` — with zero FFI and zero C shims.
- **Security (KTD15):** Every HTTPS connection verifies the X.509 chain against OS root CAs (`std.sys.TlsRoots` / `GIT_SSL_CAINFO` / `SSL_CERT_FILE`), certificate validity (`notBefore`/`notAfter`), RFC 6125 DNS/IP SAN hostname matching, TLS 1.3 `CertificateVerify` signature (ECDSA P-256/P-384, RSA-PSS, RSA PKCS#1 v1.5, Ed25519), and server `Finished` MAC. Untrusted, mismatched, or expired certificates fail explicitly with no skip-verify fallback (`bench/test_https.py`, gate `G8c`).

U2 uses a virtual working-directory context instead of process chdir. `-C` paths
are validated with `std.sys.Fs.stat` and composed with `std.path.join` and
`std.path.normalize`. Later units must resolve repository paths through this
context, not the process working directory.
