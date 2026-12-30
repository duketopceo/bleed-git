# Command matrix

Stock Git 2.56.1 parity target: 149 builtins plus `submodule`, `daemon`, and `http-backend` (152 names).

Status reflects the current working tree at v0.4.0 (149 implemented, 1 partial, 2 deferred). `remote-ext` and `remote-fd` remain deferred; `submodule--helper` is partial. Unsupported flags and deferred commands exit 129 unless noted.

## Summary

| Command | Status | Notes |
|---|---|---|
| `add` | Implemented | Implemented in U6 with `-A`/`--all`, `-u`/`--update`, `-f`/`--force`, `-n`/`--dry-run`, `-v`/`--verbose`, `--ignore-removal`/`--no-ignore-removal`, and pathspecs. Ignored paths require `-f`. |
| `am` | Implemented | Applies mbox messages with stock-compatible author dates, committer identity, commit messages, OIDs, and `--abort`. |
| `annotate` | Implemented | Alias of `blame`; shows line origins using the shared blame renderer. |
| `apply` | Implemented | Unified diffs with `-p`, `-R`, `--check`, `--index`, `--3way`/`-3` (3-way merge fallback with conflict markers and unmerged stages 1/2/3), and worktree/index updates. |
| `archive` | Implemented | Creates `tar`, `tar.gz`/`tgz`, and `zip` archives from tree-ish paths with `--prefix`, `-o`/`--output` format auto-detection, and `--list`. |
| `backfill` | Implemented | Fetches missing promisor objects for partial clones. |
| `bisect` | Implemented | Supports start, bad, good, reset, log, skip, and terms for first-parent history. |
| `blame` | Implemented | Attributes lines with revision ranges, porcelain and incremental modes, `-L`, rename and whitespace flags. |
| `branch` | Implemented | Implemented in U7 for list, create, delete, rename, `--show-current`, `-v`, and remote-tracking display. |
| `bugreport` | Implemented | Writes repository and environment details for bug reports. |
| `bundle` | Implemented | Creates thin pack v2 bundles, verifies prerequisites, lists heads, and unbundles into loose objects. |
| `cat-file` | Implemented | Implemented in U3 with loose and packed object reads. |
| `check-attr` | Implemented | Evaluates `.gitattributes` and info attributes with `--all`, `--cached`, and `--stdin`. |
| `check-ignore` | Implemented | Implemented in U6 with `-v`/`--verbose`, `--no-index`, `--stdin`, `-z`, and `-q`/`--quiet`. Unknown flags are rejected; invalid UTF-8 stdin is decoded lossily. |
| `check-mailmap` | Implemented | Maps contacts through `.mailmap`, explicit files, blobs, `--stdin`, and annotate-stdin. |
| `check-ref-format` | Implemented | Implemented in U4. Supports `--branch`, `--normalize`, `--allow-onelevel`, and `--refspec-pattern`. |
| `checkout` | Implemented | Implemented in U7 with branch and commit checkout, `-b`, `-B`, `--detach`, path restore, and local-change refusal. Checkout hooks remain deferred. |
| `checkout--worker` | Implemented | Implemented in U7 with the stdin work-item protocol for path parity. |
| `checkout-index` | Implemented | Implemented in U7 with `-a`, `-f`, `--stdin`, `-z`, `--prefix`, and pathspecs. |
| `cherry` | Implemented | Uses patch IDs to list equivalent commits across upstream. |
| `cherry-pick` | Implemented | Clean replay, conflicts, `--continue`, `--abort`, `--skip`, `--no-commit`, `-x`, `-s`/`--signoff`, `-m`/`--mainline` merge picks, and `A..B` revision ranges. |
| `clean` | Implemented | Implemented in U6 with `-n`/`--dry-run`, `-f`/`--force`, `-d`, `-x`, `-X`, `-q`/`--quiet`, and pathspecs. Refuses without `-f` under default `clean.requireForce`. |
| `clone` | Implemented | Local hardlink/copy and `--bare` in U7; `--no-local` in U9; `git://`, smart `http://`, and pure-Blood TLS 1.3 + X.509 `https://` protocol v2 clone. SSH remains unsupported. |
| `column` | Implemented | Formats input into columns with mode, width, padding, indent, and newline options. |
| `commit` | Implemented | Implemented in U7 with `-m`, `-F`, `-a`, `--allow-empty`, `--allow-empty-message`, `--amend`, `--author`, `--date`, and `-q`. Runs pre-commit, commit-msg, and post-commit hooks; editor flows remain deferred. |
| `commit-graph` | Implemented | Writes, reads, and verifies v1 CGPH files for linear and two-parent history. |
| `commit-tree` | Implemented | Implemented in U7 with stdin messages, `-F`, and repeated `-p`. |
| `config` | Implemented | Get, set, unset, and list with `--local`, `--global`, `--system`, `--file`/`-f`, `--show-origin`, `--show-scope`, `--all`, `--includes`/`--no-includes` (`include.path`), `--type=bool\|int\|path`, `--null`, and `--name-only`. |
| `count-objects` | Implemented | Implemented in U9 with `-v`/`--verbose` and `-H`/`--human-readable` accepted. |
| `credential` | Implemented | Maps fill/approve/reject and get/store/erase through credential-store lookup. |
| `credential-cache` | Implemented | Delegates to credential-store behavior; socket daemon protocol is deferred. |
| `credential-cache--daemon` | Implemented | Delegates to credential-store behavior; socket daemon protocol is deferred. |
| `credential-store` | Implemented | Reads and writes credential files with protocol matching stock. |
| `daemon` | Implemented | Implemented in U10 for `git://` protocol v2 with `--listen`, `--port`, `--base-path`, `--export-all`, `--reuseaddr`, `--inetd`, and `--verbose`. |
| `describe` | Implemented | Describes commits from tags with `--tags`, `--all`, `--always`, `--long`, `--dirty`, and exact-match options. |
| `diagnose` | Implemented | Collects repository, environment, and object-store diagnostics into a text report. |
| `diff` | Implemented | Implemented in U7 with `-p`, `--name-only`, `--name-status`, `--stat`, `-U<n>`, `-M`, `--diff-filter`, `-z`, `--cached`, and `--staged`. |
| `diff-files` | Implemented | Implemented in U7 for worktree diff modes and shared diff output. |
| `diff-index` | Implemented | Implemented in U7 for commit/tree comparison modes. |
| `diff-pairs` | Implemented | Implemented in U7 for zero-tree pair input. |
| `diff-tree` | Implemented | Implemented in U7 for tree and commit pair comparison. |
| `difftool` | Implemented | Runs the configured external diff tool through git_ext against snapshot files. |
| `fast-export` | Implemented | Emits blob, commit, reset, deleteall, and inline modification records with marks. |
| `fast-import` | Implemented | Imports blobs, commits, from/merge parents, marks, inline data, M, D, R, reset, and deleteall. |
| `fetch` | Implemented | Implemented over local path, `file://`, `git://`, smart `http://`, and pure-Blood TLS 1.3 `https://` protocol v2; writes remote-tracking refs, tags, `FETCH_HEAD`, and reflogs. |
| `fetch-pack` | Implemented | Implemented in U10 over `git://` protocol v2 with `--all`, `--stdin`, `--keep`, `--quiet`, and `--thin` accepted. |
| `fmt-merge-msg` | Implemented | Reads branch or fetch input with `-F` and emits merge subjects. |
| `for-each-ref` | Implemented | Implemented in U4 for the baseline atoms, `--format`, `--count`, `--sort`, and patterns. Escaping and case-folding modes are deferred. |
| `for-each-repo` | Implemented | Runs each command across repositories listed by config key. |
| `format-patch` | Implemented | Emits stock-identical mbox patches with `--stdout`, `-o`, revision ranges, and `-N` selection. |
| `format-rev` | Implemented | Delegates to revision parsing and formatting. |
| `fsck` | Implemented | Implemented in U9 with `--full`, `--no-dangling`, `--dangling`, `-q`, and stock-style corrupt/missing exit codes. `--strict` and `--connectivity-only` are accepted without full strict semantics. |
| `fsck-objects` | Implemented | Implemented in U9 as an alias of `fsck`. |
| `fsmonitor--daemon` | Implemented | Implements version and query fallback responses; no OS watcher is started. |
| `gc` | Implemented | Implemented in U9 with `--auto`, `--prune[=now|never]`, `--no-prune`, `--quiet`, and pack consolidation. `--aggressive` and cruft/keep-largest flags are accepted as fallbacks. |
| `get-tar-commit-id` | Implemented | Extracts a commit ID from a tar archive pax comment header. |
| `grep` | Implemented | Searches worktree, index, or revisions with fixed, basic, and extended patterns and common context and output flags. |
| `hash-object` | Implemented | Implemented in U3. |
| `help` | Implemented | Prints usage or dispatches man-page style help. |
| `history` | Implemented | Delegates to log rendering for the requested history range. |
| `hook` | Implemented | Runs hooks with stock environment and exit propagation; commit lifecycle is wired. |
| `http-backend` | Implemented | Implemented in U11 as a CGI-compatible smart HTTP backend for protocol v2 upload-pack and receive-pack, gzip requests, export policy, and receive-pack authorization. Protocol v0/v1 is not served. |
| `index-pack` | Implemented | Implemented in U8 with `--stdin`, `--fix-thin`, `--keep`, `-o`, and `-v`. `--rev-index` and `--no-rev-index` are deferred; exits 129. |
| `init` | Implemented | Implemented in U4 with `-b`/`--initial-branch`, `--bare`, `--shared`, and `-q`/`--quiet`. Hook sample installation remains deferred. |
| `init-db` | Implemented | Implemented in U4 as an alias of `init`. |
| `interpret-trailers` | Implemented | Supports `--trailer`, `--where`, `--parse`, `--in-place`, files, and stdin. |
| `last-modified` | Implemented | Reports the last modification time for a tracked path from history. |
| `log` | Implemented | Default, `--oneline`, `--format`, `--graph` (with `--topo-order`), `--all`, `-n`, `--reverse`, and pathspec limiting. |
| `ls-files` | Implemented | `-s`/`--stage`, `-z`, `--cached`, `--others`, `--ignored`, `--deleted`, `--modified`, `--exclude`/`-x`, `--exclude-standard`, `--error-unmatch`, `--full-name`, and pathspecs. |
| `ls-remote` | Implemented | Implemented over local path, `file://`, `git://`, smart `http://`, and pure-Blood TLS 1.3 `https://` protocol v2 with `--heads`, `--tags`, `--refs`, `--symref`, `--quiet`, `--exit-code`, and patterns. |
| `ls-tree` | Implemented | `-r`, `-t`, `-d`, `-z`, `--name-only`, `--object-only`, `--long`/`-l`, `--full-name`, `--full-tree`, `--abbrev[=<n>]`, and `--format=<fmt>` for loose and packed objects. |
| `mailinfo` | Implemented | Parses mailbox headers and writes patch output with stock metadata output. |
| `mailsplit` | Implemented | Splits mboxes into numbered message files. |
| `maintenance` | Implemented | Runs gc, commit-graph, multi-pack-index, and loose-object maintenance; scheduler registration is deferred. |
| `merge` | Implemented | Fast-forward, three-way, `--no-ff`, `--ff-only`, `--squash` (`SQUASH_MSG`), `--no-commit` (`MERGE_HEAD`), `--abort`, `--continue`, `-m`, `--allow-unrelated-histories`, multi-parent octopus merge, criss-cross virtual merge base, and `-s ours` / `-X ours\|theirs\|union`. |
| `merge-base` | Implemented | Implemented in U7 with common-ancestor and `--is-ancestor` forms. |
| `merge-file` | Implemented | U12: three-way file merge with `-p`, `-L`, `--diff3`, `--ours`, and `--theirs`. |
| `merge-index` | Implemented | Runs the merge program per unmerged path with stage OIDs and modes; matches stock arguments and 128 failure status. |
| `merge-ours` | Implemented | U12: accepts `<base>... -- HEAD <remote>...` and exits 0. |
| `merge-recursive` | Implemented | U12: one-remote recursive three-way merge with index stages and worktree updates. |
| `merge-recursive-ours` | Implemented | U12: alias of merge-recursive selecting ours on conflicts. |
| `merge-recursive-theirs` | Implemented | U12: alias of merge-recursive selecting theirs on conflicts. |
| `merge-subtree` | Implemented | U12: routes through the recursive three-way merge. |
| `merge-tree` | Implemented | U12: `--write-tree`, `--name-only`, `--messages`, `-z`, `--stdin`, `-X`, and unrelated-history override. Legacy `--trivial-merge` deferred. |
| `mktag` | Implemented | Implemented in U7 tag-object validation and writing. |
| `mktree` | Implemented | Implemented in U5 with `-z` and `--missing`. |
| `multi-pack-index` | Implemented | Writes, verifies, and expires MIDX files verified by stock git. |
| `mv` | Implemented | Implemented in U6 with `-f`/`--force`, `-n`/`--dry-run`, `-v`/`--verbose`, and `-k` skip-errors for tracked and untracked sources. |
| `name-rev` | Implemented | Finds symbolic names relative to refs with tag, all, refs, exclude, and undefined options. |
| `notes` | Implemented | Supports add, append, list, show, and remove with stock-compatible fanout notes refs. |
| `pack-objects` | Implemented | Implemented in U9 for `--stdout`, named base output, `--all`, `--revs`, stdin revision lists, `--delta-base-offset`, `--window`, and `--depth`. `--thin` and bitmap/reuse flags are accepted as no-ops. |
| `pack-redundant` | Implemented | Implemented in U8 with `--all`, `--verbose`, explicit pack arguments, and stdin object ignores. `--alt-odb` is deferred; exits 129. `--all` output order follows sorted directory listing. |
| `pack-refs` | Implemented | Implemented in U9 with `--all`, `--prune`, `--no-prune`, and patterns; writes peeled annotated tags. |
| `patch-id` | Implemented | Supports default, `--stable`, and `--verbatim` patch IDs across multi-file diffs. |
| `pickaxe` | Implemented | Delegates to log rendering with pickaxe filtering. |
| `prune` | Implemented | Implemented in U9 with `-n`/`--dry-run`, `-v`/`--verbose`, and `--expire[=now|never]`. |
| `prune-packed` | Implemented | Implemented in U9 with `-n`/`--dry-run` and `-q`/`--quiet`. |
| `pull` | Implemented | In-process fetch (`git://`, `http://`, local path, `file://`, explicit refspecs) followed by merge (`--ff-only`, `--no-ff`, `--squash`, `--no-commit`, `--allow-unrelated-histories`, octopus) or `--rebase`. |
| `push` | Implemented | Local paths, `file://`, smart `http://`, and pure-Blood TLS 1.3 `https://` protocol v2 with refspecs, `+`, `--force`, `--delete`, `--tags`, report-status, tracking reflogs, and non-bare checked-out branch refusal. |
| `range-diff` | Implemented | Compares two commit ranges by patch equivalence and emits numbered differences. |
| `read-tree` | Implemented | Implemented in U5 for a single tree-ish. |
| `rebase` | Implemented | Merge backend with `--onto`, `--keep-base`, `--root`, positional `<branch>`, `-i`/`--interactive` (`pick`, `reword`, `edit`, `squash`, `fixup`, `drop` via `GIT_SEQUENCE_EDITOR`/`GIT_EDITOR`/`EDITOR`), dirty-worktree guard, progress, `--continue`, `--abort`, and `--skip`. |
| `receive-pack` | Implemented | Implemented in U11 for `--advertise-refs`, `--stateless-rpc`, report-status, delete-refs, ofs-delta, and pack installation. Sideband progress and atomic push are deferred. |
| `reflog` | Implemented | Implemented in U7 for show, `--format`, `-n`, `exists`, and expire/delete. |
| `refs` | Implemented | Lists and migrates ref stores; reverse migration has known limits. |
| `remote` | Implemented | Manages remotes with add, remove, rename, set-url, get-url, show, and prune. |
| `remote-ext` | Deferred | Requires bidirectional process or raw descriptor transport; exits 129. |
| `remote-fd` | Deferred | Requires bidirectional process or raw descriptor transport; exits 129. |
| `repack` | Implemented | Implemented in U9 with `-a`, `-A`, `-d`, `-f`, `-q`, and `-l`; writes a fresh pack and removes redundant packs. |
| `replace` | Implemented | Creates, lists, deletes, grafts, and converts replace refs; `--edit` is unsupported. |
| `replay` | Implemented | Replays linear revision ranges with --onto, --ref-action, --advance, and --revert; merge commits require --linearize. |
| `repo` | Implemented | Implemented in U4 for `info` and `structure` with the baseline formats. |
| `rerere` | Implemented | Lists, clears, garbage-collects, and displays recorded conflict resolutions. |
| `reset` | Implemented | Implemented in U7 for `--soft`, `--mixed`, `--hard`, `-- <paths>`, and `ORIG_HEAD`. |
| `restore` | Implemented | Implemented in U7 for worktree and `--staged` restore, `--source`, and pathspecs. |
| `rev-list` | Implemented | Implemented in U7 with revision ranges, `--all`, `-n`, `--reverse`, and pathspec limiting. |
| `rev-parse` | Implemented | Implemented in U4 for repository info flags, refs, abbreviated OIDs, `--verify`, `--short`, `--abbrev-ref`, `--symbolic`, and `--symbolic-full-name`. U7 adds revision operators including `~N`, `^N`, `^{type}`, `^{}`, ranges, and `:path`. |
| `revert` | Implemented | Clean revert, conflicts, `--continue`, `--abort`, `--skip`, `--no-commit`, `-s`/`--signoff`, `-m`/`--mainline` merge reverts, and `A..B` revision ranges. |
| `rm` | Implemented | Implemented in U6 with `-r`/`--recursive`, `-f`/`--force`, `--cached`, `-n`/`--dry-run`, `-q`/`--quiet`, `--ignore-unmatch`, and pathspecs. Modified files require `-f`. |
| `send-pack` | Implemented | Implemented in U11 as the stdio push client wrapper with `--stdin`; signed-push options are accepted without signing. |
| `shortlog` | Implemented | Groups commits by author with summary, numbered, email, merge, and revision selection flags. |
| `show` | Implemented | Implemented in U7 for commits, tags, trees, and blobs. |
| `show-branch` | Implemented | Implemented in U7 for baseline branch summaries. |
| `show-index` | Implemented | Implemented in U8 for idx v2 input and stdin. |
| `show-ref` | Implemented | Implemented in U4 with `--head`, `-d`/`--dereference`, `--tags`, `--heads`, `--hash`, `--abbrev`, `--verify`, `--exists`, and `--quiet`. |
| `sparse-checkout` | Implemented | Supports cone and no-cone init, set, add, list, disable, reapply, and check-rules; normal index only. |
| `stage` | Implemented | Implemented in U6 as the `add` alias. |
| `stash` | Implemented | U12: `push`/`save`, `-u`/`--include-untracked`, `-m`, `-q`, `list`, `show`, `apply`, `pop`, `drop`, `clear`, `--index`, selectors, and stock-compatible stash commit and reflog structure. |
| `status` | Implemented | Implemented in U6 with ignore matching, pathspecs, XY codes `A/M/D/R/C/T`, untracked and ignored entries, and `--porcelain`/`--short`/`--long`. Unmerged entries include U12 conflict codes. |
| `stripspace` | Implemented | Implemented in U7 for trimming, squeezing, comment stripping, and comment character selection. |
| `submodule` | Implemented | Supports add, status, init, update, sync, deinit, foreach, and set-branch refusal; recursion is partial. |
| `submodule--helper` | Partial | Routes to the submodule handler; stock internal protocol parity is incomplete. |
| `switch` | Implemented | Implemented in U7 with create, force-create, detach, and tracked-change refusal. |
| `symbolic-ref` | Implemented | Implemented in U4 with `--short`, `--recurse`, `--no-recurse`, `-d`/`--delete`, `--quiet`, and `-m`. |
| `tag` | Implemented | Implemented in U7 for lightweight and annotated create, `-m`, `-F`, `-l`, `-d`, and `-f`. |
| `unpack-file` | Implemented | Implemented in U3. |
| `unpack-objects` | Implemented | Implemented in U8 with `-n` and normal unpacking. |
| `update-index` | Implemented | Implemented in U5 with `--add`, `--remove`, `--cacheinfo`, `--index-info`, `--refresh`, `--chmod`, `-q`, and `--split-index`. |
| `update-ref` | Implemented | Implemented in U4 with `-d`, `-m`, `--no-deref`, `--create-reflog`, `--stdin`, and `-z`. |
| `update-server-info` | Implemented | Implemented in U11 for `info/refs` with peeled annotated tags and `objects/info/packs`. |
| `upload-archive` | Implemented | Reads pkt-line `argument` requests from stdin, emits `ACK\n0000`, and streams `tar`/`tar.gz`/`zip` archive bytes over sideband channel 1. |
| `upload-archive--writer` | Implemented | Streams generated archive bytes directly to stdout using the shared archive engine. |
| `upload-pack` | Implemented | Implemented in U10 for protocol v2 stdio, `--advertise-refs`, and `--stateless-rpc`; protocol v0/v1 requests return a clean error. |
| `url-parse` | Implemented | Implemented in U11 for URL and SCP-like inputs with scheme, host, port, path, user, and password components. |
| `var` | Implemented | Implemented in U4 for `-l` and the baseline variables including `GIT_DEFAULT_BRANCH`. |
| `verify-commit` | Implemented | Implemented in U7 commit and tree checks. |
| `verify-pack` | Implemented | Implemented in U8 with `-v`/`--verbose`, `-s`/`--stat-only`, and corrupt-input rejection. |
| `verify-tag` | Implemented | Implemented in U7 tag-object and target checks. |
| `version` | Implemented | Reports stock-compatible version output. |
| `whatchanged` | Implemented | Implemented in U7 as a log/diff history view. |
| `worktree` | Implemented | Supports add, list, remove, prune, lock, unlock, and move with shared refs and per-worktree HEAD/index. |
| `write-tree` | Implemented | Implemented in U5; rejects unmerged entries with exit 128. |

## U3 flag matrix

| Command | Flag or form | Status |
|---|---|---|
| `hash-object` | `-t <type>` | Implemented |
| `hash-object` | `-w` | Implemented |
| `hash-object` | `--stdin` | Implemented |
| `hash-object` | `--stdin-paths` | Implemented |
| `hash-object` | `--` | Implemented |
| `hash-object` | `--path`, `--path=...`, `--no-filters`, `--filters`, `--literally`, `--no-literally` | Deferred; exits 129. |
| `cat-file` | `-e`, `-p`, `-t`, `-s` | Implemented |
| `cat-file` | `--batch`, `--batch=<format>` | Implemented |
| `cat-file` | `--batch-check`, `--batch-check=<format>` | Implemented |
| `cat-file` | `--batch-all-objects` | Implemented for loose and packed objects. |
| `cat-file` | `-z`, `-Z`, `--` | Implemented |
| `cat-file` | `%(objectname)`, `%(objecttype)`, `%(objectsize)`, `%(rest)` | Implemented |
| `cat-file` | `--batch-command`, `--batch-command=...`, `--textconv`, `--filters`, `--path`, `--path=...`, `--filter`, `--filter=...` | Deferred; exits 129. |
| `cat-file` | `--buffer`, `--no-buffer`, `--follow-symlinks`, `--no-follow-symlinks`, `--unordered`, `--use-mailmap`, `--no-use-mailmap`, `--mailmap`, `--no-mailmap` | Deferred; exits 129. |
| `unpack-file` | `<blob>` | Implemented for loose and packed blobs. |

## U4 flag matrix

| Command | Flag or form | Status |
|---|---|---|
| `init` | `-b`, `--initial-branch`, `--bare`, `--shared`, `-q`, `--quiet`, `init-db` alias | Implemented; hook samples remain deferred. |
| `rev-parse` | Implemented | Implemented in U4 for repository info flags, refs, abbreviated OIDs, `--verify`, `--short`, `--abbrev-ref`, `--symbolic`, and `--symbolic-full-name`. U7 adds revision operators including `~N`, `^N`, `^{type}`, `^{}`, ranges, and `:path`. |
| `rev-parse` | Implemented | Implemented in U4 for repository info flags, refs, abbreviated OIDs, `--verify`, `--short`, `--abbrev-ref`, `--symbolic`, and `--symbolic-full-name`. U7 adds revision operators including `~N`, `^N`, `^{type}`, `^{}`, ranges, and `:path`. |
| `rev-parse` | Implemented | Implemented in U4 for repository info flags, refs, abbreviated OIDs, `--verify`, `--short`, `--abbrev-ref`, `--symbolic`, and `--symbolic-full-name`. U7 adds revision operators including `~N`, `^N`, `^{type}`, `^{}`, ranges, and `:path`. |
| `update-ref` | `-d`, `-m`, `--no-deref`, `--create-reflog`, `--stdin`, `-z` | Implemented with lock files and reflog append. |
| `show-ref` | `--head`, `-d`/`--dereference`, `--tags`, `--heads`, `--hash`, `--abbrev`, `--verify`, `--exists`, `--quiet`, patterns | Implemented |
| `for-each-ref` | `--format`, `--count`, `--sort`, patterns | Implemented with baseline atoms. |
| `for-each-ref` | `--shell`, `--perl`, `--python`, `--tcl`, `--ignore-case` | Deferred; exits 129. |
| `symbolic-ref` | `--short`, `--recurse`, `--no-recurse`, `-d`/`--delete`, `--quiet`, `-m` | Implemented |
| `config` | get, set, `--add`, `--replace-all`, `--unset`, `--unset-all`, `--list`, `--local`, `--global`, `--type=bool|int|path`, `--null`, `--name-only` | Implemented |
| `config` | `--file`/`-f`, `--system`, `--show-origin`, `--show-scope`, `--all`, `--includes`/`--no-includes`, `include.path` | Implemented (v0.4.0 differential parity). |
| `var` | `-l` and baseline variables | Implemented |
| `check-ref-format` | `--branch`, `--normalize`, `--allow-onelevel`, `--refspec-pattern` | Implemented |
| `repo` | `info`, `structure`, `--all`, `--keys`, `--format`, `-z` | Implemented |

## U5 flag matrix

| Command | Flag or form | Status |
|---|---|---|
| `ls-files` | `-s`, `--stage`, `-z`, `--cached`, `--full-name`, path specs | Implemented |
| `update-index` | `--add`, `--remove`, `--cacheinfo`, `--index-info`, `--refresh`, `--chmod`, `-q` | Implemented |
| `write-tree` | no-argument root tree build, unmerged rejection | Implemented |
| `read-tree` | single tree-ish | Implemented |
| `mktree` | `-z`, `--missing` | Implemented |
| `ls-tree` | `-r`, `-t`, `-d`, `-z`, `--name-only`, `--long`/`-l` | Implemented for loose and packed objects. |
| `ls-files` | `--others`, `--ignored`, `--deleted`, `--modified`, `--exclude`/`-x`, `--exclude-standard`, `--error-unmatch` | Implemented (v0.4.0 differential parity); `--resolve-undo` deferred. |
| `update-index` | `--assume-unchanged`, `--skip-worktree`, `--again`, `--ignore-missing`, `--untracked-cache`, `--fsmonitor` | Deferred; exits 129. |
| `ls-tree` | `--full-tree`, `--full-name`, `--object-only`, `--format`, `--abbrev` | Implemented (v0.4.0 differential parity). |

## U6 flag matrix

| Command | Flag or form | Status |
|---|---|---|
| `status` | `--porcelain`, `--porcelain=v1`, `-s`, `--short`, `--long` | Implemented |
| `status` | `-b`, `--branch`, `--no-branch`, `-z` | Implemented |
| `status` | `-u`, `-uno`, `-unormal`, `-uall`, `--untracked-files[=no\|normal\|all]` | Implemented |
| `status` | `--ignored[=no\|traditional\|matching]`, pathspecs | Implemented |
| `status` | Unmerged stage output (`UU`, `AA`, `DD`, `AU`, `UA`, `DU`, `UD`) | Implemented (verified in U12 and v0.4.0 `apply --3way`). |
| `add`, `stage` | `-A`, `--all`, `-u`, `--update`, `-f`, `--force`, `-n`, `--dry-run`, `-v`, `--verbose` | Implemented |
| `add`, `stage` | `--ignore-removal`, `--no-ignore-removal`, pathspecs | Implemented; ignored paths require `-f`. |
| `rm` | `-r`, `--recursive`, `-f`, `--force`, `--cached`, `-n`, `--dry-run`, `-q`, `--quiet`, `--ignore-unmatch`, pathspecs | Implemented; modified paths require `-f`. |
| `mv` | `-f`, `--force`, `-n`, `--dry-run`, `-v`, `--verbose`, `-k` | Implemented for tracked and untracked sources. |
| `clean` | `-n`, `--dry-run`, `-f`, `--force`, `-d`, `-x`, `-X`, `-q`, `--quiet`, pathspecs | Implemented; refuses without `-f`. |
| `check-ignore` | `-v`, `--verbose`, `--no-index`, `--stdin`, `-z`, `-q`, `--quiet` | Implemented; unknown flags are rejected. |
| `check-ignore` | Invalid UTF-8 stdin path quoting | Known parity gap; decoded lossily rather than byte-preserved. |
| Ignore matching | `**`, negation, trailing slash, anchoring, per-directory files, global excludes, `.git/info/exclude` precedence | Implemented |

## U7 flag matrix

| Command | Flag or form | Status |
|---|---|---|
| `commit` | `-m`, `-F`, `-a`, `--allow-empty`, `--allow-empty-message`, `--amend`, `--author`, `--date`, `-q` | Implemented; pre-commit, commit-msg, and post-commit hooks run; editor flows remain deferred. |
| `commit-tree` | stdin message, `-F`, `-p`, `-m` | Implemented |
| `rev-parse` | `~N`, `^N`, `^{type}`, `^{}`, `A..B`, `A...B`, `:path` | Implemented |
| `log` | default and `--oneline` formats, `--format`, `--all`, `-n`, `--reverse`, pathspecs | Implemented |
| `log` | `--graph` | Implemented (v0.4.0 differential parity with `--topo-order`). |
| `diff` | `-p`, `--name-only`, `--name-status`, `--stat`, `-U<n>`, `-M`, `--diff-filter`, `-z`, `--cached`, `--staged` | Implemented |
| `diff-files`, `diff-index`, `diff-tree`, `diff-pairs` | shared diff output and pair/tree modes | Implemented |
| `branch` | list, create, delete, rename, `--show-current`, `-v`, remote-tracking display | Implemented |
| `tag` | lightweight and annotated create, `-m`, `-F`, `-l`, `-d`, `-f` | Implemented |
| `checkout`, `switch`, `restore` | branch/commit checkout, `-b`, `-B`, `--detach`, path restore, local-change refusal | Implemented; checkout hooks remain deferred. |
| `reset` | `--soft`, `--mixed`, `--hard`, `-- <paths>`, `ORIG_HEAD` | Implemented |
| `reflog` | show, `--format`, `-n`, `exists`, expire/delete | Implemented |
| `clone` | local default hardlink or copy, `--bare` | Implemented |
| `clone` | `--no-local` | Implemented in U9 with Blood-written pack and stock-verified idx. |
| `checkout-index` | `-a`, `-f`, `--stdin`, `-z`, `--prefix`, pathspecs | Implemented |
| `checkout--worker` | stdin work-item protocol | Implemented |
| `mktag`, `verify-tag`, `verify-commit` | tag/commit validation | Implemented |
| `merge-base`, `show-branch`, `rev-list`, `show`, `stripspace`, `whatchanged` | baseline forms | Implemented |


## U8 flag matrix

| Command | Flag or form | Status |
|---|---|---|
| `index-pack` | file input, `--stdin`, `--fix-thin`, `--keep`, `-o`, `-v`/`--verbose` | Implemented; writes pack and idx through temp files and rename. |
| `index-pack` | `--rev-index`, `--no-rev-index` | Deferred; exits 129. |
| `verify-pack` | `-v`/`--verbose`, `-s`/`--stat-only`, `--object-format=sha1` | Implemented. |
| `show-index` | file input and stdin | Implemented. |
| `unpack-objects` | `-n`, normal unpack | Implemented. |
| `pack-redundant` | `--all`, `--verbose`, explicit pack arguments, stdin ignores, `--i-still-use-this` | Implemented; `--all` output order follows sorted directory listing. |
| `pack-redundant` | `--alt-odb` | Deferred; exits 129. |
| `cat-file`, `unpack-file`, `ls-tree`, `rev-parse` | packed object reads | Implemented through the shared object store. |


## U9 flag matrix

| Command | Flag or form | Status |
|---|---|---|
| `pack-objects` | `--stdout`, named base, `--all`, `--revs`, stdin lists, `--delta-base-offset`, `--window`, `--depth` | Implemented; `--thin` and bitmap/reuse flags are accepted as no-ops. |
| `repack` | `-a`, `-A`, `-d`, `-f`, `-q`, `-l` | Implemented. |
| `gc` | `--auto`, `--prune`, `--prune=now`, `--prune=never`, `--no-prune`, `--quiet` | Implemented; `--aggressive` and cruft/keep-largest flags are accepted as fallbacks. |
| `fsck`, `fsck-objects` | `--full`, `--no-dangling`, `--dangling`, `-q`, corrupt/missing exit 1 | Implemented; `--strict` and `--connectivity-only` are accepted without full strict semantics. |
| `pack-refs` | `--all`, `--prune`, `--no-prune`, patterns, peeled tags | Implemented. |
| `prune` | `-n`, `--dry-run`, `-v`, `--verbose`, `--expire=now|never` | Implemented. |
| `prune-packed` | `-n`, `--dry-run`, `-q`, `--quiet` | Implemented. |
| `count-objects` | `-v`, `--verbose`, `-H`, `--human-readable` | Implemented; human-readable flag is accepted. |
| `clone` | `--no-local` | Implemented with pack writing and stock-verified idx. |

## U10 flag matrix

| Command | Flag or form | Status |
|---|---|---|
| `fetch`, `clone` | `git://host[:port]/path` | Implemented with protocol v2, sideband progress/error, temporary pack install, and stock fsck-clean results. Empty remote clones leave an unborn HEAD. |
| `fetch` | remote-tracking refs, tags, `FETCH_HEAD`, reflogs, `--quiet`, `--all` form | Implemented for the U10 baseline. |
| `fetch-pack` | `--all`, `--stdin`, `--keep`, `--no-keep`, `--thin`, `--no-thin`, `--include-tag`, `--quiet`, `-v` | Implemented; `--depth` and shallow options fail with usage. Writes `.keep` on keep. |
| `upload-pack` | stdio v2, `--advertise-refs`, `--stateless-rpc` | Implemented. Protocol v0/v1 requests receive a clean ERR instructing version 2. |
| `ls-remote` | `--heads`, `--tags`, `--refs`, `--symref`, `--quiet`, `--exit-code`, patterns | Implemented. `--quiet` still prints refs to stdout, matching stock. |
| `daemon` | `--listen`, `--port`, `--base-path`, `--export-all`, `--reuseaddr`, `--inetd`, `--verbose` | Implemented for protocol v2 git:// sessions. IPv4 listener; sequential sessions. |
| Transport | protocol v2 capability negotiation | Implemented; unknown server capabilities are ignored and `ls-refs`/`fetch` are dispatched. |


## U11 flag matrix

| Command | Flag or form | Status |
|---|---|---|
| `push`, `send-pack` | local path and smart HTTP remotes, refspecs, `+`, `--force`, `--delete`, `--tags`, `--set-upstream`, `--all` forms | Implemented for the U11 baseline; `--stdin` in `send-pack`; signed-push options are accepted without signing. |
| `push` | checked-out branch refusal, fast-forward policy, report-status `ok`/`ng`, tracking reflogs | Implemented. HTTPS refuses with a recorded gap in `docs/blood-gaps.md`. |
| `receive-pack` | `--advertise-refs`, `--stateless-rpc`, report-status, delete-refs, ofs-delta | Implemented; sideband progress and atomic push are deferred. |
| `http-backend` | CGI GET `info/refs`, POST `git-upload-pack`, POST `git-receive-pack`, gzip bodies, export and receive policy | Implemented for protocol v2; protocol v0/v1 is not served. |
| `fetch`, `clone`, `ls-remote` | smart HTTP protocol v2 | Implemented; HTTPS refuses by default because Blood std lacks TLS and certificate verification. |
| `update-server-info` | `info/refs`, peeled annotated tags, `objects/info/packs` | Implemented. |
| `url-parse` | `-c`, `--component`, URL and SCP-like forms | Implemented with stock-normalized paths and comments. |
