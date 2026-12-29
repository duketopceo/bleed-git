# Command matrix

Stock Git 2.56.1 parity target: 149 builtins plus `submodule`, `daemon`, and `http-backend` (152 names).

Status reflects the current committed unit (U6). Unimplemented commands and flags exit 129.

## Summary

| Command | Status | Notes |
|---|---|---|
| `add` | Implemented | Implemented in U6 with `-A`/`--all`, `-u`/`--update`, `-f`/`--force`, `-n`/`--dry-run`, `-v`/`--verbose`, `--ignore-removal`/`--no-ignore-removal`, and pathspecs. Ignored paths require `-f`. |
| `am` | Deferred | Not implemented in U6; exits 129. |
| `annotate` | Deferred | Not implemented in U6; exits 129. |
| `apply` | Deferred | Not implemented in U6; exits 129. |
| `archive` | Deferred | Not implemented in U6; exits 129. |
| `backfill` | Deferred | Not implemented in U6; exits 129. |
| `bisect` | Deferred | Not implemented in U6; exits 129. |
| `blame` | Deferred | Not implemented in U6; exits 129. |
| `branch` | Deferred | Not implemented in U6; exits 129. |
| `bugreport` | Deferred | Not implemented in U6; exits 129. |
| `bundle` | Deferred | Not implemented in U6; exits 129. |
| `cat-file` | Implemented | Implemented in U3. Packed object access is deferred to U8 and exits 128. |
| `check-attr` | Deferred | Not implemented in U6; exits 129. |
| `check-ignore` | Implemented | Implemented in U6 with `-v`/`--verbose`, `--no-index`, `--stdin`, `-z`, and `-q`/`--quiet`. Unknown flags are rejected; invalid UTF-8 stdin is decoded lossily. |
| `check-mailmap` | Deferred | Not implemented in U6; exits 129. |
| `check-ref-format` | Implemented | Implemented in U4. Supports `--branch`, `--normalize`, `--allow-onelevel`, and `--refspec-pattern`. |
| `checkout` | Deferred | Not implemented in U6; exits 129. |
| `checkout--worker` | Deferred | Not implemented in U6; exits 129. |
| `checkout-index` | Deferred | Not implemented in U6; exits 129. |
| `cherry` | Deferred | Not implemented in U6; exits 129. |
| `cherry-pick` | Deferred | Not implemented in U6; exits 129. |
| `clean` | Implemented | Implemented in U6 with `-n`/`--dry-run`, `-f`/`--force`, `-d`, `-x`, `-X`, `-q`/`--quiet`, and pathspecs. Refuses without `-f` under default `clean.requireForce`. |
| `clone` | Deferred | Not implemented in U6; exits 129. |
| `column` | Deferred | Not implemented in U6; exits 129. |
| `commit` | Deferred | Not implemented in U6; exits 129. |
| `commit-graph` | Deferred | Not implemented in U6; exits 129. |
| `commit-tree` | Deferred | Not implemented in U6; exits 129. |
| `config` | Implemented | Implemented in U4 for get, set, unset, and list with `--local`, `--global`, `--type=bool|int|path`, `--null`, and `--name-only`. `--file`, `--system`, `--show-origin`, `--show-scope`, `--all`, and `include.path` are deferred. |
| `count-objects` | Deferred | Not implemented in U6; exits 129. |
| `credential` | Deferred | Not implemented in U6; exits 129. |
| `credential-cache` | Deferred | Not implemented in U6; exits 129. |
| `credential-cache--daemon` | Deferred | Not implemented in U6; exits 129. |
| `credential-store` | Deferred | Not implemented in U6; exits 129. |
| `daemon` | Deferred | Not implemented in U6; exits 129. |
| `describe` | Deferred | Not implemented in U6; exits 129. |
| `diagnose` | Deferred | Not implemented in U6; exits 129. |
| `diff` | Deferred | Not implemented in U6; exits 129. |
| `diff-files` | Deferred | Not implemented in U6; exits 129. |
| `diff-index` | Deferred | Not implemented in U6; exits 129. |
| `diff-pairs` | Deferred | Not implemented in U6; exits 129. |
| `diff-tree` | Deferred | Not implemented in U6; exits 129. |
| `difftool` | Deferred | Not implemented in U6; exits 129. |
| `fast-export` | Deferred | Not implemented in U6; exits 129. |
| `fast-import` | Deferred | Not implemented in U6; exits 129. |
| `fetch` | Deferred | Not implemented in U6; exits 129. |
| `fetch-pack` | Deferred | Not implemented in U6; exits 129. |
| `fmt-merge-msg` | Deferred | Not implemented in U6; exits 129. |
| `for-each-ref` | Implemented | Implemented in U4 for the baseline atoms, `--format`, `--count`, `--sort`, and patterns. Escaping and case-folding modes are deferred. |
| `for-each-repo` | Deferred | Not implemented in U6; exits 129. |
| `format-patch` | Deferred | Not implemented in U6; exits 129. |
| `format-rev` | Deferred | Not implemented in U6; exits 129. |
| `fsck` | Deferred | Not implemented in U6; exits 129. |
| `fsck-objects` | Deferred | Not implemented in U6; exits 129. |
| `fsmonitor--daemon` | Deferred | Not implemented in U6; exits 129. |
| `gc` | Deferred | Not implemented in U6; exits 129. |
| `get-tar-commit-id` | Deferred | Not implemented in U6; exits 129. |
| `grep` | Deferred | Not implemented in U6; exits 129. |
| `hash-object` | Implemented | Implemented in U3. |
| `help` | Deferred | Not implemented in U6; exits 129. |
| `history` | Deferred | Not implemented in U6; exits 129. |
| `hook` | Deferred | Not implemented in U6; exits 129. |
| `http-backend` | Deferred | Not implemented in U6; exits 129. |
| `index-pack` | Deferred | Not implemented in U6; exits 129. |
| `init` | Implemented | Implemented in U4 with `-b`/`--initial-branch`, `--bare`, `--shared`, and `-q`/`--quiet`. Hook samples are deferred to U15. |
| `init-db` | Implemented | Implemented in U4 as an alias of `init`. |
| `interpret-trailers` | Deferred | Not implemented in U6; exits 129. |
| `last-modified` | Deferred | Not implemented in U6; exits 129. |
| `log` | Deferred | Not implemented in U6; exits 129. |
| `ls-files` | Implemented | Implemented in U5 with `-s`/`--stage`, `-z`, `--cached`, `--full-name`, and path specs. |
| `ls-remote` | Deferred | Not implemented in U6; exits 129. |
| `ls-tree` | Implemented | Implemented in U5 with `-r`, `-t`, `-d`, `-z`, `--name-only`, and `--long` for loose objects. |
| `mailinfo` | Deferred | Not implemented in U6; exits 129. |
| `mailsplit` | Deferred | Not implemented in U6; exits 129. |
| `maintenance` | Deferred | Not implemented in U6; exits 129. |
| `merge` | Deferred | Not implemented in U6; exits 129. |
| `merge-base` | Deferred | Not implemented in U6; exits 129. |
| `merge-file` | Deferred | Not implemented in U6; exits 129. |
| `merge-index` | Deferred | Not implemented in U6; exits 129. |
| `merge-ours` | Deferred | Not implemented in U6; exits 129. |
| `merge-recursive` | Deferred | Not implemented in U6; exits 129. |
| `merge-recursive-ours` | Deferred | Not implemented in U6; exits 129. |
| `merge-recursive-theirs` | Deferred | Not implemented in U6; exits 129. |
| `merge-subtree` | Deferred | Not implemented in U6; exits 129. |
| `merge-tree` | Deferred | Not implemented in U6; exits 129. |
| `mktag` | Deferred | Not implemented in U6; exits 129. |
| `mktree` | Implemented | Implemented in U5 with `-z` and `--missing`. |
| `multi-pack-index` | Deferred | Not implemented in U6; exits 129. |
| `mv` | Implemented | Implemented in U6 with `-f`/`--force`, `-n`/`--dry-run`, `-v`/`--verbose`, and `-k` skip-errors for tracked and untracked sources. |
| `name-rev` | Deferred | Not implemented in U6; exits 129. |
| `notes` | Deferred | Not implemented in U6; exits 129. |
| `pack-objects` | Deferred | Not implemented in U6; exits 129. |
| `pack-redundant` | Deferred | Not implemented in U6; exits 129. |
| `pack-refs` | Deferred | Not implemented in U6; exits 129. |
| `patch-id` | Deferred | Not implemented in U6; exits 129. |
| `pickaxe` | Deferred | Not implemented in U6; exits 129. |
| `prune` | Deferred | Not implemented in U6; exits 129. |
| `prune-packed` | Deferred | Not implemented in U6; exits 129. |
| `pull` | Deferred | Not implemented in U6; exits 129. |
| `push` | Deferred | Not implemented in U6; exits 129. |
| `range-diff` | Deferred | Not implemented in U6; exits 129. |
| `read-tree` | Implemented | Implemented in U5 for a single tree-ish. |
| `rebase` | Deferred | Not implemented in U6; exits 129. |
| `receive-pack` | Deferred | Not implemented in U6; exits 129. |
| `reflog` | Deferred | Not implemented in U6; exits 129. |
| `refs` | Deferred | Not implemented in U6; exits 129. |
| `remote` | Deferred | Not implemented in U6; exits 129. |
| `remote-ext` | Deferred | Not implemented in U6; exits 129. |
| `remote-fd` | Deferred | Not implemented in U6; exits 129. |
| `repack` | Deferred | Not implemented in U6; exits 129. |
| `replace` | Deferred | Not implemented in U6; exits 129. |
| `replay` | Deferred | Not implemented in U6; exits 129. |
| `repo` | Implemented | Implemented in U4 for `info` and `structure` with the baseline formats. |
| `rerere` | Deferred | Not implemented in U6; exits 129. |
| `reset` | Deferred | Not implemented in U6; exits 129. |
| `restore` | Deferred | Not implemented in U6; exits 129. |
| `rev-list` | Deferred | Not implemented in U6; exits 129. |
| `rev-parse` | Implemented | Implemented in U4 for repository info flags, refs, abbreviated OIDs, `--verify`, `--short`, `--abbrev-ref`, `--symbolic`, and `--symbolic-full-name`. Revision operators wait for U7. |
| `revert` | Deferred | Not implemented in U6; exits 129. |
| `rm` | Implemented | Implemented in U6 with `-r`/`--recursive`, `-f`/`--force`, `--cached`, `-n`/`--dry-run`, `-q`/`--quiet`, `--ignore-unmatch`, and pathspecs. Modified files require `-f`. |
| `send-pack` | Deferred | Not implemented in U6; exits 129. |
| `shortlog` | Deferred | Not implemented in U6; exits 129. |
| `show` | Deferred | Not implemented in U6; exits 129. |
| `show-branch` | Deferred | Not implemented in U6; exits 129. |
| `show-index` | Deferred | Not implemented in U6; exits 129. |
| `show-ref` | Implemented | Implemented in U4 with `--head`, `-d`/`--dereference`, `--tags`, `--heads`, `--hash`, `--abbrev`, `--verify`, `--exists`, and `--quiet`. |
| `sparse-checkout` | Deferred | Not implemented in U6; exits 129. |
| `stage` | Implemented | Implemented in U6 as the `add` alias. |
| `stash` | Deferred | Not implemented in U6; exits 129. |
| `status` | Implemented | Implemented in U6 with ignore matching, pathspecs, XY codes `A/M/D/R/C/T`, untracked and ignored entries, and `--porcelain`/`--short`/`--long`. Unmerged index stages wait for U12. |
| `stripspace` | Deferred | Not implemented in U6; exits 129. |
| `submodule` | Deferred | Not implemented in U6; exits 129. |
| `submodule--helper` | Deferred | Not implemented in U6; exits 129. |
| `switch` | Deferred | Not implemented in U6; exits 129. |
| `symbolic-ref` | Implemented | Implemented in U4 with `--short`, `--recurse`, `--no-recurse`, `-d`/`--delete`, `--quiet`, and `-m`. |
| `tag` | Deferred | Not implemented in U6; exits 129. |
| `unpack-file` | Implemented | Implemented in U3. |
| `unpack-objects` | Deferred | Not implemented in U6; exits 129. |
| `update-index` | Implemented | Implemented in U5 with `--add`, `--remove`, `--cacheinfo`, `--index-info`, `--refresh`, `--chmod`, and `-q`. |
| `update-ref` | Implemented | Implemented in U4 with `-d`, `-m`, `--no-deref`, `--create-reflog`, `--stdin`, and `-z`. |
| `update-server-info` | Deferred | Not implemented in U6; exits 129. |
| `upload-archive` | Deferred | Not implemented in U6; exits 129. |
| `upload-archive--writer` | Deferred | Not implemented in U6; exits 129. |
| `upload-pack` | Deferred | Not implemented in U6; exits 129. |
| `url-parse` | Deferred | Not implemented in U6; exits 129. |
| `var` | Implemented | Implemented in U4 for `-l` and the baseline variables including `GIT_DEFAULT_BRANCH`. |
| `verify-commit` | Deferred | Not implemented in U6; exits 129. |
| `verify-pack` | Deferred | Not implemented in U6; exits 129. |
| `verify-tag` | Deferred | Not implemented in U6; exits 129. |
| `version` | Deferred | Not implemented in U6; exits 129. |
| `whatchanged` | Deferred | Not implemented in U6; exits 129. |
| `worktree` | Deferred | Not implemented in U6; exits 129. |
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
| `cat-file` | `--batch-all-objects` | Implemented for loose objects; packed objects pending U8. |
| `cat-file` | `-z`, `-Z`, `--` | Implemented |
| `cat-file` | `%(objectname)`, `%(objecttype)`, `%(objectsize)`, `%(rest)` | Implemented |
| `cat-file` | `--batch-command`, `--batch-command=...`, `--textconv`, `--filters`, `--path`, `--path=...`, `--filter`, `--filter=...` | Deferred; exits 129. |
| `cat-file` | `--buffer`, `--no-buffer`, `--follow-symlinks`, `--no-follow-symlinks`, `--unordered`, `--use-mailmap`, `--no-use-mailmap`, `--mailmap`, `--no-mailmap` | Deferred; exits 129. |
| `unpack-file` | `<blob>` | Implemented for loose blobs; packed blobs pending U8. |

## U4 flag matrix

| Command | Flag or form | Status |
|---|---|---|
| `init` | `-b`, `--initial-branch`, `--bare`, `--shared`, `-q`, `--quiet`, `init-db` alias | Implemented; hook samples deferred to U15. |
| `rev-parse` | `--git-dir`, `--git-common-dir`, `--absolute-git-dir`, `--show-toplevel`, `--show-prefix`, `--show-cdup`, `--is-inside-work-tree`, `--is-inside-git-dir`, `--is-bare-repository`, `--is-shallow-repository`, `--show-superproject-working-tree` | Implemented |
| `rev-parse` | refs, abbreviated OIDs, `--verify`, `--quiet`, `--short`, `--abbrev-ref`, `--symbolic`, `--symbolic-full-name` | Implemented |
| `rev-parse` | revision operators such as `^{commit}` and `:path` | Deferred to U7. |
| `update-ref` | `-d`, `-m`, `--no-deref`, `--create-reflog`, `--stdin`, `-z` | Implemented with lock files and reflog append. |
| `show-ref` | `--head`, `-d`/`--dereference`, `--tags`, `--heads`, `--hash`, `--abbrev`, `--verify`, `--exists`, `--quiet`, patterns | Implemented |
| `for-each-ref` | `--format`, `--count`, `--sort`, patterns | Implemented with baseline atoms. |
| `for-each-ref` | `--shell`, `--perl`, `--python`, `--tcl`, `--ignore-case` | Deferred; exits 129. |
| `symbolic-ref` | `--short`, `--recurse`, `--no-recurse`, `-d`/`--delete`, `--quiet`, `-m` | Implemented |
| `config` | get, set, `--add`, `--replace-all`, `--unset`, `--unset-all`, `--list`, `--local`, `--global`, `--type=bool|int|path`, `--null`, `--name-only` | Implemented |
| `config` | `--file`, `--system`, `--show-origin`, `--show-scope`, `--all`, `include.path` | Deferred; unsupported forms exit 129 or are recorded as deferred. |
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
| `ls-tree` | `-r`, `-t`, `-d`, `-z`, `--name-only`, `--long`/`-l` | Implemented for loose objects. Packed object reads wait for U8. |
| `ls-files` | `--others`, `--ignored`, `--deleted`, `--modified`, `--exclude`, `--error-unmatch`, `--resolve-undo` | Deferred; exits 129. |
| `update-index` | `--assume-unchanged`, `--skip-worktree`, `--again`, `--ignore-missing`, `--split-index`, `--untracked-cache`, `--fsmonitor` | Deferred; exits 129. |
| `ls-tree` | `--full-tree`, `--full-name`, `--object-only`, `--format`, `--abbrev` | Deferred; exits 129. |

## U6 flag matrix

| Command | Flag or form | Status |
|---|---|---|
| `status` | `--porcelain`, `--porcelain=v1`, `-s`, `--short`, `--long` | Implemented |
| `status` | `-b`, `--branch`, `--no-branch`, `-z` | Implemented |
| `status` | `-u`, `-uno`, `-unormal`, `-uall`, `--untracked-files[=no\|normal\|all]` | Implemented |
| `status` | `--ignored[=no\|traditional\|matching]`, pathspecs | Implemented |
| `status` | Unmerged stage output (`UU`, `AA`, `DD`, `AU`, `UA`, `DU`, `UD`) | Deferred to U12. |
| `add`, `stage` | `-A`, `--all`, `-u`, `--update`, `-f`, `--force`, `-n`, `--dry-run`, `-v`, `--verbose` | Implemented |
| `add`, `stage` | `--ignore-removal`, `--no-ignore-removal`, pathspecs | Implemented; ignored paths require `-f`. |
| `rm` | `-r`, `--recursive`, `-f`, `--force`, `--cached`, `-n`, `--dry-run`, `-q`, `--quiet`, `--ignore-unmatch`, pathspecs | Implemented; modified paths require `-f`. |
| `mv` | `-f`, `--force`, `-n`, `--dry-run`, `-v`, `--verbose`, `-k` | Implemented for tracked and untracked sources. |
| `clean` | `-n`, `--dry-run`, `-f`, `--force`, `-d`, `-x`, `-X`, `-q`, `--quiet`, pathspecs | Implemented; refuses without `-f`. |
| `check-ignore` | `-v`, `--verbose`, `--no-index`, `--stdin`, `-z`, `-q`, `--quiet` | Implemented; unknown flags are rejected. |
| `check-ignore` | Invalid UTF-8 stdin path quoting | Known parity gap; decoded lossily rather than byte-preserved. |
| Ignore matching | `**`, negation, trailing slash, anchoring, per-directory files, global excludes, `.git/info/exclude` precedence | Implemented |
