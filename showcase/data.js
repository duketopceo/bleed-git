window.BLEED_GIT_DATA = {
  "generated_at": "2026-12-29",
  "benchmark": {
    "host": "Apple M1 Max",
    "os": "macOS-27.0-arm64-arm-64bit-Mach-O",
    "blood_version": "git version 2.56.1 (blood 0.0.23)",
    "stock_version": "git version 2.56.1",
    "runs": 5,
    "warmup": 1,
    "binary_bytes": {
      "blood": 4096112,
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
        "blood_ms": 19.22,
        "stock_ms": 58.42,
        "blood_min_ms": 18.94,
        "blood_max_ms": 19.35,
        "blood_rss": 5.0,
        "stock_rss": 20.0,
        "speedup": 3.0395421436004164,
        "rss_margin": 15.0
      },
      {
        "id": "push_one_commit_bare",
        "blood_ms": 30.54,
        "stock_ms": 76.04,
        "blood_min_ms": 30.33,
        "blood_max_ms": 31.67,
        "blood_rss": 5.6,
        "stock_rss": 8.9,
        "speedup": 2.489849377865095,
        "rss_margin": 3.3000000000000007
      },
      {
        "id": "fetch_uptodate_daemon_medium",
        "blood_ms": 22.26,
        "stock_ms": 46.17,
        "blood_min_ms": 21.8,
        "blood_max_ms": 22.78,
        "blood_rss": 3.5,
        "stock_rss": 8.6,
        "speedup": 2.0741239892183287,
        "rss_margin": 5.1
      },
      {
        "id": "clone_local_medium",
        "blood_ms": 212.68,
        "stock_ms": 438.04,
        "blood_min_ms": 209.78,
        "blood_max_ms": 216.58,
        "blood_rss": 6.8,
        "stock_rss": 17.7,
        "speedup": 2.059620086514952,
        "rss_margin": 10.899999999999999
      },
      {
        "id": "init_add_commit_small_200x4K",
        "blood_ms": 99.85,
        "stock_ms": 181.11,
        "blood_min_ms": 98.62,
        "blood_max_ms": 106.48,
        "blood_rss": 4.4,
        "stock_rss": 8.6,
        "speedup": 1.8138207310966452,
        "rss_margin": 4.199999999999999
      },
      {
        "id": "init_add_commit_medium_2000x8K",
        "blood_ms": 833.14,
        "stock_ms": 1452.05,
        "blood_min_ms": 828.98,
        "blood_max_ms": 852.37,
        "blood_rss": 6.2,
        "stock_rss": 9.1,
        "speedup": 1.7428643445279304,
        "rss_margin": 2.8999999999999995
      },
      {
        "id": "log_walk_medium",
        "blood_ms": 7.98,
        "stock_ms": 13.81,
        "blood_min_ms": 7.94,
        "blood_max_ms": 8.28,
        "blood_rss": 3.5,
        "stock_rss": 7.9,
        "speedup": 1.7305764411027569,
        "rss_margin": 4.4
      },
      {
        "id": "cat_file_full_inflate_all_medium",
        "blood_ms": 169.36,
        "stock_ms": 273.88,
        "blood_min_ms": 168.55,
        "blood_max_ms": 172.77,
        "blood_rss": 3.8,
        "stock_rss": 7.7,
        "speedup": 1.617146905999055,
        "rss_margin": 3.9000000000000004
      },
      {
        "id": "blame_medium",
        "blood_ms": 11.4,
        "stock_ms": 17.8,
        "blood_min_ms": 11.22,
        "blood_max_ms": 11.73,
        "blood_rss": 3.8,
        "stock_rss": 8.7,
        "speedup": 1.5614035087719298,
        "rss_margin": 4.8999999999999995
      },
      {
        "id": "grep_medium",
        "blood_ms": 22.94,
        "stock_ms": 34.57,
        "blood_min_ms": 22.78,
        "blood_max_ms": 23.54,
        "blood_rss": 4.7,
        "stock_rss": 8.6,
        "speedup": 1.506974716652136,
        "rss_margin": 3.8999999999999995
      },
      {
        "id": "clone_http_local",
        "blood_ms": 370.22,
        "stock_ms": 555.14,
        "blood_min_ms": 367.64,
        "blood_max_ms": 377.91,
        "blood_rss": 16.0,
        "stock_rss": 17.7,
        "speedup": 1.4994867916374046,
        "rss_margin": 1.6999999999999993
      },
      {
        "id": "merge_clean_medium",
        "blood_ms": 28.94,
        "stock_ms": 40.73,
        "blood_min_ms": 28.45,
        "blood_max_ms": 31.32,
        "blood_rss": 6.8,
        "stock_rss": 9.7,
        "speedup": 1.407394609536973,
        "rss_margin": 2.8999999999999995
      },
      {
        "id": "clone_git_daemon_medium",
        "blood_ms": 309.89,
        "stock_ms": 432.99,
        "blood_min_ms": 306.0,
        "blood_max_ms": 347.14,
        "blood_rss": 16.3,
        "stock_rss": 17.7,
        "speedup": 1.3972377295169254,
        "rss_margin": 1.3999999999999986
      },
      {
        "id": "rebase_chain_medium",
        "blood_ms": 62.55,
        "stock_ms": 85.89,
        "blood_min_ms": 61.74,
        "blood_max_ms": 72.22,
        "blood_rss": 6.5,
        "stock_rss": 10.4,
        "speedup": 1.3731414868105516,
        "rss_margin": 3.9000000000000004
      },
      {
        "id": "status_dirty_medium",
        "blood_ms": 13.98,
        "stock_ms": 18.22,
        "blood_min_ms": 13.82,
        "blood_max_ms": 14.12,
        "blood_rss": 4.4,
        "stock_rss": 8.9,
        "speedup": 1.3032904148783977,
        "rss_margin": 4.5
      },
      {
        "id": "config_read_medium",
        "blood_ms": 9.12,
        "stock_ms": 11.55,
        "blood_min_ms": 9.01,
        "blood_max_ms": 9.32,
        "blood_rss": 3.2,
        "stock_rss": 7.6,
        "speedup": 1.2664473684210529,
        "rss_margin": 4.3999999999999995
      },
      {
        "id": "push_http_local",
        "blood_ms": 115.9,
        "stock_ms": 140.2,
        "blood_min_ms": 114.64,
        "blood_max_ms": 115.92,
        "blood_rss": 6.1,
        "stock_rss": 9.2,
        "speedup": 1.2096635030198446,
        "rss_margin": 3.0999999999999996
      },
      {
        "id": "refs_read_medium",
        "blood_ms": 29.88,
        "stock_ms": 34.28,
        "blood_min_ms": 29.68,
        "blood_max_ms": 31.39,
        "blood_rss": 3.9,
        "stock_rss": 8.2,
        "speedup": 1.1472556894243642,
        "rss_margin": 4.299999999999999
      },
      {
        "id": "hash_object_all_medium",
        "blood_ms": 89.55,
        "stock_ms": 99.72,
        "blood_min_ms": 89.24,
        "blood_max_ms": 92.72,
        "blood_rss": 3.6,
        "stock_rss": 7.2,
        "speedup": 1.11356783919598,
        "rss_margin": 3.6
      },
      {
        "id": "cat_file_check_all_medium",
        "blood_ms": 118.0,
        "stock_ms": 130.28,
        "blood_min_ms": 117.02,
        "blood_max_ms": 119.6,
        "blood_rss": 3.5,
        "stock_rss": 7.7,
        "speedup": 1.1040677966101695,
        "rss_margin": 4.2
      },
      {
        "id": "status_clean_medium",
        "blood_ms": 14.95,
        "stock_ms": 15.55,
        "blood_min_ms": 13.68,
        "blood_max_ms": 15.45,
        "blood_rss": 4.3,
        "stock_rss": 8.7,
        "speedup": 1.0401337792642142,
        "rss_margin": 4.3999999999999995
      }
    ],
    "summary": {
      "count": 21,
      "total_blood_ms": 2592.35,
      "total_stock_ms": 4156.44,
      "aggregate_ratio": 1.6033,
      "geomean_speedup": 1.534,
      "min_speedup": {
        "id": "status_clean_medium",
        "value": 1.0401
      },
      "max_speedup": {
        "id": "repack_all_medium",
        "value": 3.0395
      },
      "max_blood_rss": 16.3,
      "min_rss_margin": {
        "id": "clone_git_daemon_medium",
        "value": 1.4
      },
      "all_wall_win": true,
      "all_rss_win": true
    }
  },
  "commands": {
    "total": 152,
    "implemented": 142,
    "partial": [
      {
        "name": "cherry-pick",
        "note": "U12 core: clean replay, conflicts, --continue, --abort, --skip, --no-commit, and -x. Multi-commit editing options remain deferred."
      },
      {
        "name": "merge",
        "note": "U12 core: fast-forward, clean three-way, --no-ff, --squash, --no-commit, --abort, --continue, -m, and conflict state. Octopus, recursive criss-cross, and full strategy matrix remain deferred."
      },
      {
        "name": "pull",
        "note": "In-process fetch then merge or rebase. Local-path fetch remains unsupported."
      },
      {
        "name": "rebase",
        "note": "U12 core: non-interactive merge backend with --onto, pinned replay OIDs, progress, --continue, --abort, and --skip. Positional branch selection and advanced rewrite modes remain deferred."
      },
      {
        "name": "revert",
        "note": "U12 core: clean revert, conflicts, --continue, --abort, --skip, and --no-commit. Merge mainline selection remains deferred."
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
      "implemented": 142,
      "partial": 6,
      "deferred": 4
    }
  },
  "source": {
    "files": 196,
    "lines": 44423,
    "package_count": 3,
    "packages": {
      "git_cli": {
        "files": 123,
        "lines": 29748
      },
      "git_core": {
        "files": 70,
        "lines": 14646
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
    "captured": "2026-12-29",
    "host": "Apple M1 Max",
    "gates": [
      {
        "id": "build",
        "label": "Blood build",
        "status": "pass",
        "command": "~/.blood/bin/blood build packages/git_cli/main.blood -o bin/git",
        "outcome": "exit 0 · ok: built git_cli.main -> bin/git"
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
        "outcome": "174 passed · 0 failed · 0 skipped"
      },
      {
        "id": "python_tests",
        "label": "Benchmark harness tests",
        "status": "pass",
        "command": "python3 -m unittest bench/test_parity.py",
        "outcome": "12 tests · OK"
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
        "outcome": "21 of 21 cases at or below stock median wall time and peak RSS"
      },
      {
        "id": "lint",
        "label": "Blood lint",
        "status": "open",
        "command": "~/.blood/bin/blood lint",
        "outcome": "exit 1 · 3,132 lines of warnings and advice"
      },
      {
        "id": "ci",
        "label": "Remote CI",
        "status": "not_run",
        "command": "GitHub Actions workflow",
        "outcome": "not configured · no remote"
      }
    ],
    "limits": [
      {
        "label": "HTTPS",
        "title": "HTTPS refuses by default.",
        "body": "Blood std lacks TLS 1.3 and X.509 verification. Plain HTTP smart transport works end to end."
      },
      {
        "label": "TRANSPORT",
        "title": "Protocol v2 only.",
        "body": "git:// and smart HTTP speak v2. The daemon is IPv4 and serves sessions sequentially."
      },
      {
        "label": "COMMANDS",
        "title": "Six commands are partial.",
        "body": "Merge and replay edge cases remain deferred. Octopus merges, rename conflicts, and interactive rebase are not implemented."
      },
      {
        "label": "FORMATS",
        "title": "Tar only. No graph view.",
        "body": "archive writes tar, fast-import covers a practical subset, and log --graph remains deferred."
      }
    ],
    "release": {
      "target": "v0.1.0 · experimental developer preview · MIT",
      "ready": [
        "MIT license in the repository",
        "U1–U16 implementation complete",
        "21 of 21 functional parity cases",
        "21 of 21 R12 benchmark cases",
        "174 Blood tests and 12 Python tests",
        "Launch film, poster, and local showcase",
        "Open-source release plan written"
      ],
      "before": [
        "Close blood lint: currently exit 1",
        "Install, compatibility, architecture, and benchmark docs",
        "Release-check runner and CI workflow",
        "Destructive and concurrency safety suite",
        "Source archive, checksums, and release notes",
        "Claims and asset-license audit",
        "Human approval for public remote and tag"
      ],
      "after": [
        "HTTPS via Blood-native TLS 1.3 and X.509 verification",
        "Finish partial commands: six remaining surfaces",
        "SSH transport, cross-platform CI, and packaged binaries"
      ]
    },
    "film": {
      "duration": "16.8 s",
      "frames": 1008,
      "resolution": "1920 × 1080",
      "fps": "60 fps",
      "audio": "AAC stereo · 48 kHz",
      "score": "Original score · −14.5 LUFS",
      "renderer": "Bloodshot 0.1.1",
      "src": "assets/bleed-git-launch.mp4",
      "poster": "assets/launch-poster.jpg"
    }
  },
  "gate_summary": {
    "pass": 6,
    "open": 1,
    "not_run": 1,
    "total": 8
  },
  "snapshots": [
    "data/LICENSE.txt",
    "data/baseline-stock-git.json",
    "data/command-matrix.md",
    "data/parity-blood.json",
    "data/release-plan.md"
  ]
};
