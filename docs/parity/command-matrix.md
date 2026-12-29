# Command matrix

Stock Git 2.56.1 parity target: 149 builtins plus `submodule`, `daemon`, and `http-backend` (152 names).

Status reflects the current committed unit (U3). Unimplemented commands and flags exit 129.

## Summary

| Command | Status | Notes |
|---|---|---|
| `add` | Deferred | Not implemented in U3; exits 129. |
| `am` | Deferred | Not implemented in U3; exits 129. |
| `annotate` | Deferred | Not implemented in U3; exits 129. |
| `apply` | Deferred | Not implemented in U3; exits 129. |
| `archive` | Deferred | Not implemented in U3; exits 129. |
| `backfill` | Deferred | Not implemented in U3; exits 129. |
| `bisect` | Deferred | Not implemented in U3; exits 129. |
| `blame` | Deferred | Not implemented in U3; exits 129. |
| `branch` | Deferred | Not implemented in U3; exits 129. |
| `bugreport` | Deferred | Not implemented in U3; exits 129. |
| `bundle` | Deferred | Not implemented in U3; exits 129. |
| `cat-file` | Implemented | Implemented in U3. Packed object access is deferred to U8 and exits 128. |
| `check-attr` | Deferred | Not implemented in U3; exits 129. |
| `check-ignore` | Deferred | Not implemented in U3; exits 129. |
| `check-mailmap` | Deferred | Not implemented in U3; exits 129. |
| `check-ref-format` | Deferred | Not implemented in U3; exits 129. |
| `checkout` | Deferred | Not implemented in U3; exits 129. |
| `checkout--worker` | Deferred | Not implemented in U3; exits 129. |
| `checkout-index` | Deferred | Not implemented in U3; exits 129. |
| `cherry` | Deferred | Not implemented in U3; exits 129. |
| `cherry-pick` | Deferred | Not implemented in U3; exits 129. |
| `clean` | Deferred | Not implemented in U3; exits 129. |
| `clone` | Deferred | Not implemented in U3; exits 129. |
| `column` | Deferred | Not implemented in U3; exits 129. |
| `commit` | Deferred | Not implemented in U3; exits 129. |
| `commit-graph` | Deferred | Not implemented in U3; exits 129. |
| `commit-tree` | Deferred | Not implemented in U3; exits 129. |
| `config` | Deferred | Not implemented in U3; exits 129. |
| `count-objects` | Deferred | Not implemented in U3; exits 129. |
| `credential` | Deferred | Not implemented in U3; exits 129. |
| `credential-cache` | Deferred | Not implemented in U3; exits 129. |
| `credential-cache--daemon` | Deferred | Not implemented in U3; exits 129. |
| `credential-store` | Deferred | Not implemented in U3; exits 129. |
| `daemon` | Deferred | Not implemented in U3; exits 129. |
| `describe` | Deferred | Not implemented in U3; exits 129. |
| `diagnose` | Deferred | Not implemented in U3; exits 129. |
| `diff` | Deferred | Not implemented in U3; exits 129. |
| `diff-files` | Deferred | Not implemented in U3; exits 129. |
| `diff-index` | Deferred | Not implemented in U3; exits 129. |
| `diff-pairs` | Deferred | Not implemented in U3; exits 129. |
| `diff-tree` | Deferred | Not implemented in U3; exits 129. |
| `difftool` | Deferred | Not implemented in U3; exits 129. |
| `fast-export` | Deferred | Not implemented in U3; exits 129. |
| `fast-import` | Deferred | Not implemented in U3; exits 129. |
| `fetch` | Deferred | Not implemented in U3; exits 129. |
| `fetch-pack` | Deferred | Not implemented in U3; exits 129. |
| `fmt-merge-msg` | Deferred | Not implemented in U3; exits 129. |
| `for-each-ref` | Deferred | Not implemented in U3; exits 129. |
| `for-each-repo` | Deferred | Not implemented in U3; exits 129. |
| `format-patch` | Deferred | Not implemented in U3; exits 129. |
| `format-rev` | Deferred | Not implemented in U3; exits 129. |
| `fsck` | Deferred | Not implemented in U3; exits 129. |
| `fsck-objects` | Deferred | Not implemented in U3; exits 129. |
| `fsmonitor--daemon` | Deferred | Not implemented in U3; exits 129. |
| `gc` | Deferred | Not implemented in U3; exits 129. |
| `get-tar-commit-id` | Deferred | Not implemented in U3; exits 129. |
| `grep` | Deferred | Not implemented in U3; exits 129. |
| `hash-object` | Implemented | Implemented in U3. |
| `help` | Deferred | Not implemented in U3; exits 129. |
| `history` | Deferred | Not implemented in U3; exits 129. |
| `hook` | Deferred | Not implemented in U3; exits 129. |
| `http-backend` | Deferred | Not implemented in U3; exits 129. |
| `index-pack` | Deferred | Not implemented in U3; exits 129. |
| `init` | Deferred | Not implemented in U3; exits 129. |
| `init-db` | Deferred | Not implemented in U3; exits 129. |
| `interpret-trailers` | Deferred | Not implemented in U3; exits 129. |
| `last-modified` | Deferred | Not implemented in U3; exits 129. |
| `log` | Deferred | Not implemented in U3; exits 129. |
| `ls-files` | Deferred | Not implemented in U3; exits 129. |
| `ls-remote` | Deferred | Not implemented in U3; exits 129. |
| `ls-tree` | Deferred | Not implemented in U3; exits 129. |
| `mailinfo` | Deferred | Not implemented in U3; exits 129. |
| `mailsplit` | Deferred | Not implemented in U3; exits 129. |
| `maintenance` | Deferred | Not implemented in U3; exits 129. |
| `merge` | Deferred | Not implemented in U3; exits 129. |
| `merge-base` | Deferred | Not implemented in U3; exits 129. |
| `merge-file` | Deferred | Not implemented in U3; exits 129. |
| `merge-index` | Deferred | Not implemented in U3; exits 129. |
| `merge-ours` | Deferred | Not implemented in U3; exits 129. |
| `merge-recursive` | Deferred | Not implemented in U3; exits 129. |
| `merge-recursive-ours` | Deferred | Not implemented in U3; exits 129. |
| `merge-recursive-theirs` | Deferred | Not implemented in U3; exits 129. |
| `merge-subtree` | Deferred | Not implemented in U3; exits 129. |
| `merge-tree` | Deferred | Not implemented in U3; exits 129. |
| `mktag` | Deferred | Not implemented in U3; exits 129. |
| `mktree` | Deferred | Not implemented in U3; exits 129. |
| `multi-pack-index` | Deferred | Not implemented in U3; exits 129. |
| `mv` | Deferred | Not implemented in U3; exits 129. |
| `name-rev` | Deferred | Not implemented in U3; exits 129. |
| `notes` | Deferred | Not implemented in U3; exits 129. |
| `pack-objects` | Deferred | Not implemented in U3; exits 129. |
| `pack-redundant` | Deferred | Not implemented in U3; exits 129. |
| `pack-refs` | Deferred | Not implemented in U3; exits 129. |
| `patch-id` | Deferred | Not implemented in U3; exits 129. |
| `pickaxe` | Deferred | Not implemented in U3; exits 129. |
| `prune` | Deferred | Not implemented in U3; exits 129. |
| `prune-packed` | Deferred | Not implemented in U3; exits 129. |
| `pull` | Deferred | Not implemented in U3; exits 129. |
| `push` | Deferred | Not implemented in U3; exits 129. |
| `range-diff` | Deferred | Not implemented in U3; exits 129. |
| `read-tree` | Deferred | Not implemented in U3; exits 129. |
| `rebase` | Deferred | Not implemented in U3; exits 129. |
| `receive-pack` | Deferred | Not implemented in U3; exits 129. |
| `reflog` | Deferred | Not implemented in U3; exits 129. |
| `refs` | Deferred | Not implemented in U3; exits 129. |
| `remote` | Deferred | Not implemented in U3; exits 129. |
| `remote-ext` | Deferred | Not implemented in U3; exits 129. |
| `remote-fd` | Deferred | Not implemented in U3; exits 129. |
| `repack` | Deferred | Not implemented in U3; exits 129. |
| `replace` | Deferred | Not implemented in U3; exits 129. |
| `replay` | Deferred | Not implemented in U3; exits 129. |
| `repo` | Deferred | Not implemented in U3; exits 129. |
| `rerere` | Deferred | Not implemented in U3; exits 129. |
| `reset` | Deferred | Not implemented in U3; exits 129. |
| `restore` | Deferred | Not implemented in U3; exits 129. |
| `rev-list` | Deferred | Not implemented in U3; exits 129. |
| `rev-parse` | Deferred | Not implemented in U3; exits 129. |
| `revert` | Deferred | Not implemented in U3; exits 129. |
| `rm` | Deferred | Not implemented in U3; exits 129. |
| `send-pack` | Deferred | Not implemented in U3; exits 129. |
| `shortlog` | Deferred | Not implemented in U3; exits 129. |
| `show` | Deferred | Not implemented in U3; exits 129. |
| `show-branch` | Deferred | Not implemented in U3; exits 129. |
| `show-index` | Deferred | Not implemented in U3; exits 129. |
| `show-ref` | Deferred | Not implemented in U3; exits 129. |
| `sparse-checkout` | Deferred | Not implemented in U3; exits 129. |
| `stage` | Deferred | Not implemented in U3; exits 129. |
| `stash` | Deferred | Not implemented in U3; exits 129. |
| `status` | Deferred | Not implemented in U3; exits 129. |
| `stripspace` | Deferred | Not implemented in U3; exits 129. |
| `submodule` | Deferred | Not implemented in U3; exits 129. |
| `submodule--helper` | Deferred | Not implemented in U3; exits 129. |
| `switch` | Deferred | Not implemented in U3; exits 129. |
| `symbolic-ref` | Deferred | Not implemented in U3; exits 129. |
| `tag` | Deferred | Not implemented in U3; exits 129. |
| `unpack-file` | Implemented | Implemented in U3. |
| `unpack-objects` | Deferred | Not implemented in U3; exits 129. |
| `update-index` | Deferred | Not implemented in U3; exits 129. |
| `update-ref` | Deferred | Not implemented in U3; exits 129. |
| `update-server-info` | Deferred | Not implemented in U3; exits 129. |
| `upload-archive` | Deferred | Not implemented in U3; exits 129. |
| `upload-archive--writer` | Deferred | Not implemented in U3; exits 129. |
| `upload-pack` | Deferred | Not implemented in U3; exits 129. |
| `url-parse` | Deferred | Not implemented in U3; exits 129. |
| `var` | Deferred | Not implemented in U3; exits 129. |
| `verify-commit` | Deferred | Not implemented in U3; exits 129. |
| `verify-pack` | Deferred | Not implemented in U3; exits 129. |
| `verify-tag` | Deferred | Not implemented in U3; exits 129. |
| `version` | Deferred | Not implemented in U3; exits 129. |
| `whatchanged` | Deferred | Not implemented in U3; exits 129. |
| `worktree` | Deferred | Not implemented in U3; exits 129. |
| `write-tree` | Deferred | Not implemented in U3; exits 129. |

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
