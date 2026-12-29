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

### HTTPS transport requires TLS and certificate verification

- **Gap:** Smart HTTP ships over plain HTTP. HTTPS URLs refuse by default with an explicit error. The product cannot clone, fetch, or push over HTTPS.
- **Std evidence:** Blood 0.0.23 std has TCP sockets plus X25519, HKDF, AES-GCM, SHA-1, and ChaCha20-Poly1305. It has no TLS 1.3 record layer, X.509 parser, trust-store loader, or RSA-PSS/ECDSA P-256/P-384 signature verification. KTD15 forbids silently skipping certificate verification.
- **Affected units:** U11 and every later unit that uses smart HTTP with an HTTPS remote. Plain HTTP smart transport is implemented and tested in both directions.
- **Unblock condition:** A Blood-native TLS 1.3 client with certificate-chain and hostname verification, either in std or verified as a standalone package. Allowing an insecure skip-verify fallback would require an explicit plan exception.

U2 uses a virtual working-directory context instead of process chdir. `-C` paths
are validated with `std.sys.Fs.stat` and composed with `std.path.join` and
`std.path.normalize`. Later units must resolve repository paths through this
context, not the process working directory.
