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
      "blood": 3881168,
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
        "blood_ms": 20.24,
        "stock_ms": 58.42,
        "blood_min_ms": 19.99,
        "blood_max_ms": 20.98,
        "blood_rss": 5.2,
        "stock_rss": 20.0,
        "speedup": 2.8863636363636367,
        "rss_margin": 14.8
      },
      {
        "id": "push_one_commit_bare",
        "blood_ms": 33.47,
        "stock_ms": 76.04,
        "blood_min_ms": 33.25,
        "blood_max_ms": 34.69,
        "blood_rss": 6.0,
        "stock_rss": 8.9,
        "speedup": 2.2718852703913957,
        "rss_margin": 2.9000000000000004
      },
      {
        "id": "clone_local_medium",
        "blood_ms": 222.73,
        "stock_ms": 438.04,
        "blood_min_ms": 216.41,
        "blood_max_ms": 236.89,
        "blood_rss": 7.7,
        "stock_rss": 17.7,
        "speedup": 1.9666861222107486,
        "rss_margin": 10.0
      },
      {
        "id": "fetch_uptodate_daemon_medium",
        "blood_ms": 24.15,
        "stock_ms": 46.17,
        "blood_min_ms": 24.14,
        "blood_max_ms": 24.84,
        "blood_rss": 3.5,
        "stock_rss": 8.6,
        "speedup": 1.911801242236025,
        "rss_margin": 5.1
      },
      {
        "id": "init_add_commit_small_200x4K",
        "blood_ms": 108.58,
        "stock_ms": 181.11,
        "blood_min_ms": 101.56,
        "blood_max_ms": 112.39,
        "blood_rss": 4.7,
        "stock_rss": 8.6,
        "speedup": 1.6679867378891142,
        "rss_margin": 3.8999999999999995
      },
      {
        "id": "init_add_commit_medium_2000x8K",
        "blood_ms": 879.32,
        "stock_ms": 1452.05,
        "blood_min_ms": 862.32,
        "blood_max_ms": 1014.79,
        "blood_rss": 6.2,
        "stock_rss": 9.1,
        "speedup": 1.651332848109903,
        "rss_margin": 2.8999999999999995
      },
      {
        "id": "cat_file_full_inflate_all_medium",
        "blood_ms": 172.0,
        "stock_ms": 273.88,
        "blood_min_ms": 170.34,
        "blood_max_ms": 183.92,
        "blood_rss": 3.8,
        "stock_rss": 7.7,
        "speedup": 1.5923255813953487,
        "rss_margin": 3.9000000000000004
      },
      {
        "id": "clone_http_local",
        "blood_ms": 393.78,
        "stock_ms": 555.14,
        "blood_min_ms": 385.65,
        "blood_max_ms": 491.91,
        "blood_rss": 16.2,
        "stock_rss": 17.7,
        "speedup": 1.4097719538828788,
        "rss_margin": 1.5
      },
      {
        "id": "blame_medium",
        "blood_ms": 12.78,
        "stock_ms": 17.8,
        "blood_min_ms": 11.91,
        "blood_max_ms": 16.21,
        "blood_rss": 3.8,
        "stock_rss": 8.7,
        "speedup": 1.3928012519561817,
        "rss_margin": 4.8999999999999995
      },
      {
        "id": "merge_clean_medium",
        "blood_ms": 29.49,
        "stock_ms": 40.73,
        "blood_min_ms": 27.23,
        "blood_max_ms": 31.97,
        "blood_rss": 7.7,
        "stock_rss": 9.7,
        "speedup": 1.3811461512377077,
        "rss_margin": 1.9999999999999991
      },
      {
        "id": "clone_git_daemon_medium",
        "blood_ms": 313.98,
        "stock_ms": 432.99,
        "blood_min_ms": 306.53,
        "blood_max_ms": 326.58,
        "blood_rss": 16.7,
        "stock_rss": 17.7,
        "speedup": 1.379036881330021,
        "rss_margin": 1.0
      },
      {
        "id": "log_walk_medium",
        "blood_ms": 10.11,
        "stock_ms": 13.81,
        "blood_min_ms": 9.88,
        "blood_max_ms": 21.11,
        "blood_rss": 3.4,
        "stock_rss": 7.9,
        "speedup": 1.3659742828882295,
        "rss_margin": 4.5
      },
      {
        "id": "status_dirty_medium",
        "blood_ms": 15.47,
        "stock_ms": 18.22,
        "blood_min_ms": 15.14,
        "blood_max_ms": 16.49,
        "blood_rss": 4.2,
        "stock_rss": 8.9,
        "speedup": 1.1777634130575305,
        "rss_margin": 4.7
      },
      {
        "id": "status_clean_medium",
        "blood_ms": 13.34,
        "stock_ms": 15.55,
        "blood_min_ms": 13.23,
        "blood_max_ms": 14.83,
        "blood_rss": 4.2,
        "stock_rss": 8.7,
        "speedup": 1.1656671664167917,
        "rss_margin": 4.499999999999999
      },
      {
        "id": "rebase_chain_medium",
        "blood_ms": 73.84,
        "stock_ms": 85.89,
        "blood_min_ms": 63.39,
        "blood_max_ms": 75.22,
        "blood_rss": 8.0,
        "stock_rss": 10.4,
        "speedup": 1.1631906825568796,
        "rss_margin": 2.4000000000000004
      },
      {
        "id": "config_read_medium",
        "blood_ms": 10.02,
        "stock_ms": 11.55,
        "blood_min_ms": 9.81,
        "blood_max_ms": 10.52,
        "blood_rss": 3.1,
        "stock_rss": 7.6,
        "speedup": 1.1526946107784433,
        "rss_margin": 4.5
      },
      {
        "id": "push_http_local",
        "blood_ms": 126.07,
        "stock_ms": 140.2,
        "blood_min_ms": 121.26,
        "blood_max_ms": 129.78,
        "blood_rss": 5.9,
        "stock_rss": 9.2,
        "speedup": 1.1120805901483302,
        "rss_margin": 3.299999999999999
      },
      {
        "id": "hash_object_all_medium",
        "blood_ms": 90.21,
        "stock_ms": 99.72,
        "blood_min_ms": 89.86,
        "blood_max_ms": 95.48,
        "blood_rss": 3.6,
        "stock_rss": 7.2,
        "speedup": 1.1054206850681743,
        "rss_margin": 3.6
      },
      {
        "id": "cat_file_check_all_medium",
        "blood_ms": 121.53,
        "stock_ms": 130.28,
        "blood_min_ms": 117.34,
        "blood_max_ms": 121.62,
        "blood_rss": 3.4,
        "stock_rss": 7.7,
        "speedup": 1.0719986834526454,
        "rss_margin": 4.300000000000001
      },
      {
        "id": "grep_medium",
        "blood_ms": 32.74,
        "stock_ms": 34.57,
        "blood_min_ms": 31.45,
        "blood_max_ms": 34.15,
        "blood_rss": 4.7,
        "stock_rss": 8.6,
        "speedup": 1.0558949297495417,
        "rss_margin": 3.8999999999999995
      },
      {
        "id": "refs_read_medium",
        "blood_ms": 33.74,
        "stock_ms": 34.28,
        "blood_min_ms": 33.64,
        "blood_max_ms": 35.98,
        "blood_rss": 3.9,
        "stock_rss": 8.2,
        "speedup": 1.016004742145821,
        "rss_margin": 4.299999999999999
      }
    ],
    "summary": {
      "count": 21,
      "total_blood_ms": 2737.59,
      "total_stock_ms": 4156.44,
      "aggregate_ratio": 1.5183,
      "geomean_speedup": 1.4137,
      "min_speedup": {
        "id": "refs_read_medium",
        "value": 1.016
      },
      "max_speedup": {
        "id": "repack_all_medium",
        "value": 2.8864
      },
      "max_blood_rss": 16.7,
      "min_rss_margin": {
        "id": "clone_git_daemon_medium",
        "value": 1.0
      },
      "all_wall_win": true,
      "all_rss_win": true
    }
  },
  "commands": {
    "total": 152,
    "implemented": 146,
    "partial": [
      {
        "name": "rebase",
        "note": "Non-interactive merge backend with --onto, --keep-base, --root, positional <branch>, dirty-worktree guard, progress, --continue, --abort, and --skip. Interactive rebase (-i) remains deferred."
      },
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
      },
      {
        "name": "upload-archive",
        "note": "Explicitly unsupported; prints an error and exits 128."
      },
      {
        "name": "upload-archive--writer",
        "note": "Routes to the unsupported upload-archive handler and exits 128."
      }
    ],
    "counts": {
      "implemented": 146,
      "partial": 2,
      "deferred": 4
    }
  },
  "source": {
    "files": 202,
    "lines": 48139,
    "package_count": 3,
    "packages": {
      "git_cli": {
        "files": 129,
        "lines": 33443
      },
      "git_core": {
        "files": 70,
        "lines": 14667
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
        "outcome": "exit 0 · 4.32 MB single binary including TLS 1.3 + X.509 (git version 2.56.1 · blood 0.0.23)"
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
        "id": "ci",
        "label": "Remote CI",
        "status": "pass",
        "command": ".github/workflows/ci.yml (run 52739371799)",
        "outcome": "PASS on macos-15 (2m22s) and ubuntu-24.04 (1m15s)"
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
        "title": "Two commands are partial.",
        "body": "Non-interactive rebase, octopus merge, criss-cross bases, cherry-pick/revert -m & ranges are shipped. Interactive rebase (-i) and submodule--helper remain partial."
      },
      {
        "label": "FORMATS",
        "title": "Tar only. No graph view.",
        "body": "archive writes tar, fast-import covers a practical subset, and log --graph remains deferred."
      }
    ],
    "release": {
      "target": "v0.3.0 · pure-Blood TLS 1.3 HTTPS · MIT",
      "ready": [
        "O9 pure-Blood RFC 8446 TLS 1.3 + X.509 v3 HTTPS transport (zero FFI, zero OpenSSL) — verified live on GitHub, GitLab, and Codeberg",
        "O10 partial-command closure: 146 implemented, 2 partial, 4 deferred (cherry-pick/revert -m & ranges, octopus/criss-cross/squash merge, rebase --onto/--keep-base/--root, local & file:// fetch/pull)",
        "Built-in pure-Blood bleed-git install, bleed-git doctor [--json], and curl-pipeable scripts/install.sh with SHA256SUMS verification",
        "All 12 local release gates green via scripts/release-check.py --with-r12 (182 Blood tests, 0 lint warnings, G8c TLS 1.3 suite, 21/21 R12 pass)",
        "GitHub Actions CI passing on macos-15 and ubuntu-24.04 (run 52739371799)",
        "Public MIT repo & v0.3.0 GitHub Release live at github.com/duketopceo/bleed-git",
        "22 s Transfuse-style 1080p60 launch explainer film ready for X"
      ],
      "before": [
        "v0.1.0, v0.2.0, and v0.3.0 tagged and published with source archive, darwin-arm64 binary, and SHA256SUMS"
      ],
      "after": [
        "SSH transport (once Blood std.sys.Process adds streaming child pipes)",
        "Interactive rebase (-i) and submodule--helper completion",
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
    "pass": 11,
    "open": 0,
    "not_run": 0,
    "total": 11
  },
  "snapshots": [
    "data/LICENSE.txt",
    "data/baseline-stock-git.json",
    "data/command-matrix.md",
    "data/parity-blood.json",
    "data/release-plan.md"
  ]
};
