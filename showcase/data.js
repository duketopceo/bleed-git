window.BLEED_GIT_DATA = {
  "generated_at": "2026-12-30",
  "benchmark": {
    "host": "Apple M1 Max",
    "os": "macOS-27.0-arm64-arm-64bit-Mach-O",
    "blood_version": "git version 2.56.1 (blood 0.0.23)",
    "stock_version": "git version 2.56.1",
    "runs": 5,
    "warmup": 1,
    "binary_bytes": {
      "blood": 4626512,
      "stock": 3759072,
      "stock_exec_dir": 18341888
    },
    "fixture": {
      "source_files": 2000,
      "source_bytes": 16384000,
      "objects": 2280,
      "raw_object_bytes": 18282131,
      "pack_bytes": 9348011
    },
    "cases": [
      {
        "id": "repack_all_medium",
        "blood_ms": 17.0,
        "stock_ms": 58.42,
        "blood_min_ms": 16.61,
        "blood_max_ms": 18.14,
        "blood_rss": 4.9,
        "stock_rss": 20.0,
        "speedup": 3.436470588235294,
        "rss_margin": 15.1
      },
      {
        "id": "push_one_commit_bare",
        "blood_ms": 30.3,
        "stock_ms": 76.04,
        "blood_min_ms": 28.35,
        "blood_max_ms": 50.65,
        "blood_rss": 6.0,
        "stock_rss": 8.9,
        "speedup": 2.50957095709571,
        "rss_margin": 2.9000000000000004
      },
      {
        "id": "fetch_uptodate_daemon_medium",
        "blood_ms": 19.83,
        "stock_ms": 46.17,
        "blood_min_ms": 19.08,
        "blood_max_ms": 19.99,
        "blood_rss": 3.6,
        "stock_rss": 8.6,
        "speedup": 2.3282904689863844,
        "rss_margin": 5.0
      },
      {
        "id": "clone_local_medium",
        "blood_ms": 221.53,
        "stock_ms": 438.04,
        "blood_min_ms": 206.03,
        "blood_max_ms": 241.55,
        "blood_rss": 7.2,
        "stock_rss": 17.7,
        "speedup": 1.9773394122692187,
        "rss_margin": 10.5
      },
      {
        "id": "init_add_commit_small_200x4K",
        "blood_ms": 91.99,
        "stock_ms": 181.11,
        "blood_min_ms": 86.66,
        "blood_max_ms": 105.31,
        "blood_rss": 4.5,
        "stock_rss": 8.6,
        "speedup": 1.9688009566257205,
        "rss_margin": 4.1
      },
      {
        "id": "init_add_commit_medium_2000x8K",
        "blood_ms": 751.09,
        "stock_ms": 1452.05,
        "blood_min_ms": 713.32,
        "blood_max_ms": 757.52,
        "blood_rss": 6.5,
        "stock_rss": 9.1,
        "speedup": 1.933256999826918,
        "rss_margin": 2.5999999999999996
      },
      {
        "id": "cat_file_full_inflate_all_medium",
        "blood_ms": 151.59,
        "stock_ms": 273.88,
        "blood_min_ms": 146.56,
        "blood_max_ms": 152.09,
        "blood_rss": 3.8,
        "stock_rss": 7.7,
        "speedup": 1.8067154825516194,
        "rss_margin": 3.9000000000000004
      },
      {
        "id": "merge_clean_medium",
        "blood_ms": 24.22,
        "stock_ms": 40.73,
        "blood_min_ms": 23.3,
        "blood_max_ms": 26.05,
        "blood_rss": 6.7,
        "stock_rss": 9.7,
        "speedup": 1.6816680429397193,
        "rss_margin": 2.999999999999999
      },
      {
        "id": "log_walk_medium",
        "blood_ms": 8.31,
        "stock_ms": 13.81,
        "blood_min_ms": 8.27,
        "blood_max_ms": 8.92,
        "blood_rss": 3.4,
        "stock_rss": 7.9,
        "speedup": 1.6618531889290011,
        "rss_margin": 4.5
      },
      {
        "id": "blame_medium",
        "blood_ms": 10.73,
        "stock_ms": 17.8,
        "blood_min_ms": 10.49,
        "blood_max_ms": 11.12,
        "blood_rss": 3.8,
        "stock_rss": 8.7,
        "speedup": 1.6589002795899348,
        "rss_margin": 4.8999999999999995
      },
      {
        "id": "clone_http_local",
        "blood_ms": 338.73,
        "stock_ms": 555.14,
        "blood_min_ms": 324.92,
        "blood_max_ms": 351.82,
        "blood_rss": 16.5,
        "stock_rss": 17.7,
        "speedup": 1.6388864287190386,
        "rss_margin": 1.1999999999999993
      },
      {
        "id": "clone_git_daemon_medium",
        "blood_ms": 283.69,
        "stock_ms": 432.99,
        "blood_min_ms": 262.5,
        "blood_max_ms": 297.33,
        "blood_rss": 16.8,
        "stock_rss": 17.7,
        "speedup": 1.5262786844795375,
        "rss_margin": 0.8999999999999986
      },
      {
        "id": "rebase_chain_medium",
        "blood_ms": 57.44,
        "stock_ms": 85.89,
        "blood_min_ms": 54.79,
        "blood_max_ms": 59.7,
        "blood_rss": 7.8,
        "stock_rss": 10.4,
        "speedup": 1.495299442896936,
        "rss_margin": 2.6000000000000005
      },
      {
        "id": "config_read_medium",
        "blood_ms": 7.91,
        "stock_ms": 11.55,
        "blood_min_ms": 7.68,
        "blood_max_ms": 8.32,
        "blood_rss": 3.5,
        "stock_rss": 7.6,
        "speedup": 1.4601769911504425,
        "rss_margin": 4.1
      },
      {
        "id": "cat_file_check_all_medium",
        "blood_ms": 95.57,
        "stock_ms": 130.28,
        "blood_min_ms": 94.42,
        "blood_max_ms": 96.99,
        "blood_rss": 3.4,
        "stock_rss": 7.7,
        "speedup": 1.3631892853405883,
        "rss_margin": 4.300000000000001
      },
      {
        "id": "refs_read_medium",
        "blood_ms": 25.34,
        "stock_ms": 34.28,
        "blood_min_ms": 25.0,
        "blood_max_ms": 33.15,
        "blood_rss": 3.8,
        "stock_rss": 8.2,
        "speedup": 1.3528018942383584,
        "rss_margin": 4.3999999999999995
      },
      {
        "id": "status_dirty_medium",
        "blood_ms": 13.47,
        "stock_ms": 18.22,
        "blood_min_ms": 12.81,
        "blood_max_ms": 14.28,
        "blood_rss": 4.4,
        "stock_rss": 8.9,
        "speedup": 1.3526354862657757,
        "rss_margin": 4.5
      },
      {
        "id": "hash_object_all_medium",
        "blood_ms": 74.86,
        "stock_ms": 99.72,
        "blood_min_ms": 73.59,
        "blood_max_ms": 77.92,
        "blood_rss": 3.5,
        "stock_rss": 7.2,
        "speedup": 1.332086561581619,
        "rss_margin": 3.7
      },
      {
        "id": "push_http_local",
        "blood_ms": 115.52,
        "stock_ms": 140.2,
        "blood_min_ms": 106.8,
        "blood_max_ms": 132.1,
        "blood_rss": 6.0,
        "stock_rss": 9.2,
        "speedup": 1.2136426592797784,
        "rss_margin": 3.1999999999999993
      },
      {
        "id": "grep_medium",
        "blood_ms": 30.64,
        "stock_ms": 34.57,
        "blood_min_ms": 25.04,
        "blood_max_ms": 32.19,
        "blood_rss": 4.7,
        "stock_rss": 8.6,
        "speedup": 1.1282637075718016,
        "rss_margin": 3.8999999999999995
      },
      {
        "id": "status_clean_medium",
        "blood_ms": 14.0,
        "stock_ms": 15.55,
        "blood_min_ms": 13.25,
        "blood_max_ms": 15.1,
        "blood_rss": 4.3,
        "stock_rss": 8.7,
        "speedup": 1.1107142857142858,
        "rss_margin": 4.3999999999999995
      }
    ],
    "summary": {
      "count": 21,
      "total_blood_ms": 2383.76,
      "total_stock_ms": 4156.44,
      "aggregate_ratio": 1.7436,
      "geomean_speedup": 1.6457,
      "min_speedup": {
        "id": "status_clean_medium",
        "value": 1.1107
      },
      "max_speedup": {
        "id": "repack_all_medium",
        "value": 3.4365
      },
      "max_blood_rss": 16.8,
      "min_rss_margin": {
        "id": "clone_git_daemon_medium",
        "value": 0.9
      },
      "all_wall_win": true,
      "all_rss_win": true
    }
  },
  "commands": {
    "total": 152,
    "implemented": 149,
    "partial": [
      {
        "name": "submodule--helper",
        "note": "Routes to the submodule handler; stock internal protocol parity is incomplete."
      }
    ],
    "deferred": [
      {
        "name": "remote-ext",
        "note": "Requires bidirectional process or raw descriptor transport; exits 129."
      },
      {
        "name": "remote-fd",
        "note": "Requires bidirectional process or raw descriptor transport; exits 129."
      }
    ],
    "counts": {
      "implemented": 149,
      "partial": 1,
      "deferred": 2
    }
  },
  "source": {
    "files": 202,
    "lines": 49465,
    "package_count": 3,
    "packages": {
      "git_cli": {
        "files": 129,
        "lines": 34765
      },
      "git_core": {
        "files": 70,
        "lines": 14671
      },
      "git_ext": {
        "files": 2,
        "lines": 25
      },
      "workspace": {
        "files": 1,
        "lines": 4
      }
    },
    "package_names": [
      "git_core",
      "git_cli",
      "git_ext"
    ]
  },
  "units": [
    {
      "id": "U1",
      "number": 1,
      "title": "Parity benchmark harness",
      "depends": "none"
    },
    {
      "id": "U2",
      "number": 2,
      "title": "Blood workspace and CLI skeleton",
      "depends": "U1"
    },
    {
      "id": "U3",
      "number": 3,
      "title": "Object store",
      "depends": "U2"
    },
    {
      "id": "U4",
      "number": 4,
      "title": "Layout, config, refs",
      "depends": "U3"
    },
    {
      "id": "U5",
      "number": 5,
      "title": "Index v2 and trees",
      "depends": "U4"
    },
    {
      "id": "U6",
      "number": 6,
      "title": "Worktree porcelain",
      "depends": "U5"
    },
    {
      "id": "U7",
      "number": 7,
      "title": "Commit, history, diff, branches",
      "depends": "U6"
    },
    {
      "id": "U8",
      "number": 8,
      "title": "Pack reader and index-pack",
      "depends": "U4"
    },
    {
      "id": "U9",
      "number": 9,
      "title": "Pack writer and maintenance",
      "depends": "U7, U8"
    },
    {
      "id": "U10",
      "number": 10,
      "title": "git:// protocol v2 and daemon",
      "depends": "U7, U9"
    },
    {
      "id": "U11",
      "number": 11,
      "title": "Push, receive-pack, smart HTTP(S)",
      "depends": "U10, U9"
    },
    {
      "id": "U12",
      "number": 12,
      "title": "Merge family and patch flow",
      "depends": "U7, U8"
    },
    {
      "id": "U13",
      "number": 13,
      "title": "Extended formats and ref backends",
      "depends": "U9, U12"
    },
    {
      "id": "U14",
      "number": 14,
      "title": "Submodules, worktrees, sparse checkout",
      "depends": "U12, U9"
    },
    {
      "id": "U15",
      "number": 15,
      "title": "Process integrations",
      "depends": "U13, U14"
    },
    {
      "id": "U16",
      "number": 16,
      "title": "Remaining command sweep",
      "depends": "U15"
    }
  ],
  "verification": {
    "captured": "2026-12-30",
    "host": "Apple M1 Max",
    "gates": [
      {
        "id": "build",
        "label": "Blood build",
        "status": "pass",
        "command": "~/.blood/bin/blood build packages/git_cli/main.blood -o bin/git",
        "outcome": "exit 0 · 4.63 MB (4,518 KiB) single binary including TLS 1.3 + X.509 (git version 2.56.1 · blood 0.0.23)"
      },
      {
        "id": "version",
        "label": "Version pin",
        "status": "pass",
        "command": "./bin/git --version",
        "outcome": "git version 2.56.1 (blood 0.0.23)"
      },
      {
        "id": "check",
        "label": "Workspace check",
        "status": "pass",
        "command": "~/.blood/bin/blood check",
        "outcome": "exit 0 · ok: check"
      },
      {
        "id": "blood_tests",
        "label": "Blood test suite",
        "status": "pass",
        "command": "~/.blood/bin/blood test",
        "outcome": "182 passed · 0 failed · 0 skipped"
      },
      {
        "id": "lint",
        "label": "Blood lint",
        "status": "pass",
        "command": "~/.blood/bin/blood lint",
        "outcome": "exit 0 · 0 warnings · narrow blood-lint.json policy"
      },
      {
        "id": "python_tests",
        "label": "Benchmark harness tests",
        "status": "pass",
        "command": "python3 -m unittest bench/test_parity.py",
        "outcome": "12 tests · OK"
      },
      {
        "id": "safety",
        "label": "Safety & concurrency suite",
        "status": "pass",
        "command": "python3 -m unittest bench/test_safety.py",
        "outcome": "10 tests · OK · KTD15 TLS refusal + stock git fsck --full --strict clean"
      },
      {
        "id": "o10",
        "label": "O10 partial-command & CLI suite",
        "status": "pass",
        "command": "python3 -m unittest bench/test_o10.py",
        "outcome": "12 tests · OK · merge/rebase/cherry-pick/revert/pull/install/doctor"
      },
      {
        "id": "https_tls13",
        "label": "O9 pure-Blood TLS 1.3 HTTPS",
        "status": "pass",
        "command": "python3 -m unittest bench/test_https.py",
        "outcome": "7 tests · OK · P-256, P-384, RSA-2048/PSS, redirects, untrusted/wrong-host/expired rejections + live GitHub/GitLab/Codeberg"
      },
      {
        "id": "v040_diff",
        "label": "v0.4.0 differential parity",
        "status": "pass",
        "command": "python3 bench/test_v040_diff.py",
        "outcome": "parity: 6/6 · log --graph, config --file/origin/scope/include.path, ls-files, ls-tree, archive/upload-archive, rebase -i, apply --3way"
      },
      {
        "id": "parity",
        "label": "Functional parity",
        "status": "pass",
        "command": "python3 bench/parity.py --impl blood --binary ./bin/git --check",
        "outcome": "21 of 21 cases ok · exit 0"
      },
      {
        "id": "r12",
        "label": "R12 benchmark gate",
        "status": "pass",
        "command": "python3 bench/parity.py --impl blood --binary ./bin/git --compare bench/results/baseline-stock-git.json",
        "outcome": "21 of 21 cases at or below stock median wall time and peak RSS (0 waivers)"
      },
      {
        "id": "artifacts",
        "label": "Artifacts & claims",
        "status": "pass",
        "command": "scripts/release-check.py (G10)",
        "outcome": "23 required files + showcase refs OK"
      },
      {
        "id": "ci",
        "label": "Remote CI",
        "status": "pass",
        "command": ".github/workflows/ci.yml (run 52850538680)",
        "outcome": "PASS on macos-15 (2m30s) and ubuntu-24.04 (1m21s)"
      }
    ],
    "limits": [
      {
        "label": "SSH",
        "title": "SSH remotes remain unsupported.",
        "body": "Blood 0.0.23 std.sys.Process lacks streaming child stdin/stdout pipes. Local, file://, git://, http://, and pure-Blood TLS 1.3 https:// work end to end."
      },
      {
        "label": "TLS / PROTO",
        "title": "TLS 1.3 & Protocol v2 only.",
        "body": "HTTPS negotiates RFC 8446 TLS 1.3 with full X.509 verification (no TLS 1.2 fallback, no skip-verify). git:// and smart HTTP/HTTPS speak protocol v2."
      },
      {
        "label": "COMMANDS",
        "title": "One command is partial.",
        "body": "149 of 152 commands are implemented, including interactive rebase (-i), log --graph, apply --3way, upload-archive, config --file/include.path, and ls-files/ls-tree flags. Only submodule--helper remains partial and remote-ext/remote-fd remain deferred."
      },
      {
        "label": "DEFERRED",
        "title": "Bitmaps & Windows deferred.",
        "body": "Rename/modify-delete merge conflicts, pack bitmaps, reverse reftable migration, and Windows builds remain deferred. See PARITY-STATUS.md."
      }
    ],
    "release": {
      "target": "v0.4.0 · differential parity loop · MIT",
      "ready": [
        "v0.4.0 differential parity loop vs Stock Git 2.56.1: log --graph (--topo-order), config --file/--system/--show-origin/--show-scope/--all/include.path, ls-files/ls-tree flags, archive tar.gz/tgz/zip + upload-archive, interactive rebase -i, and apply --3way (gate G8d, parity: 6/6)",
        "O9 pure-Blood RFC 8446 TLS 1.3 + X.509 v3 HTTPS transport (zero FFI, zero OpenSSL) — verified live on GitHub, GitLab, and Codeberg",
        "149 implemented, 1 partial (submodule--helper), 2 deferred (remote-ext, remote-fd) with formal claim boundary in PARITY-STATUS.md",
        "Built-in pure-Blood bleed-git install, bleed-git doctor [--json], and curl-pipeable scripts/install.sh with SHA256SUMS verification",
        "All 13 local release gates green via scripts/release-check.py --with-r12 (182 Blood tests, 0 lint warnings, 21/21 R12 pass), plus GitHub Actions CI run 52850538680 passing on macos-15 and ubuntu-24.04",
        "Public MIT repo live at github.com/duketopceo/bleed-git"
      ],
      "before": [
        "v0.1.0, v0.2.0, and v0.3.0 tagged and published; v0.4.0 ready for tag & release after push"
      ],
      "after": [
        "v0.5.0: Pure-Blood SSHv2 transport (ssh:// and git@host:path)",
        "submodule--helper full internal protocol parity and rename/modify-delete merge conflicts",
        "Linux x86_64 prebuilt release binaries alongside darwin-arm64"
      ]
    },
    "film": {
      "duration": "22.0 s",
      "frames": 1320,
      "resolution": "1920 × 1080",
      "fps": "60 fps",
      "audio": "AAC stereo · 48 kHz",
      "score": "Original score · −14 LUFS",
      "renderer": "Skia 60fps · Blood explainer",
      "src": "assets/bleed-git-x.mp4",
      "poster": "assets/bleed-git-x-poster.jpg"
    }
  },
  "gate_summary": {
    "pass": 14,
    "open": 0,
    "not_run": 0,
    "total": 14
  },
  "snapshots": [
    "data/LICENSE.txt",
    "data/baseline-stock-git.json",
    "data/command-matrix.md",
    "data/parity-blood.json",
    "data/release-plan.md"
  ]
};
