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

No gaps recorded.

U2 uses a virtual working-directory context instead of process chdir. `-C` paths
are validated with `std.sys.Fs.stat` and composed with `std.path.join` and
`std.path.normalize`. Later units must resolve repository paths through this
context, not the process working directory.
