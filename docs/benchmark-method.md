# Benchmark Method

All performance claims in Bleed-Git come from `bench/parity.py` comparing `./bin/git` against Stock Git 2.56.1 on the same machine under identical fixtures and environment sanitization.

## Environment Sanitization

Every benchmark and functional check runs with:

- Stripped environment (`env -i` equivalent) with fixed `PATH` and temporary `HOME`.
- `GIT_CONFIG_NOSYSTEM=1` and `GIT_TERMINAL_PROMPT=0`.
- Fixed author/committer name, email, and timestamps (`1700000000 +0000`) for deterministic commit OIDs.

## Fixture Specifications

Committed medium fixture parameters (`bench/results/parity-blood.json` and `bench/results/baseline-stock-git.json`):

- **Source tree:** 2,000 files, 16,384,000 bytes.
- **Object graph:** 2,280 objects, 18,282,131 raw object bytes, 9,348,011 pack bytes.
- **Sampling:** 1 warmup run followed by 5 measured runs per case.
- **Metrics:** Median wall-clock time (ms) and peak resident set size (`ru_maxrss`, MiB).

## R12 Gate Rule

Every one of the 21 benchmark cases must satisfy BOTH:

1. `blood.median_ms <= stock.median_ms`
2. `blood.peak_rss_mib <= stock.peak_rss_mib`

No case waivers are permitted.

## Reproducing Locally

Record a fresh stock baseline on your own machine, then compare Bleed-Git against it:

```sh
python3 bench/parity.py --impl stock --json /tmp/my-stock.json
python3 bench/parity.py --impl blood --binary ./bin/git --compare /tmp/my-stock.json --json /tmp/my-blood.json
```

Do not compare JSON files captured on different hardware, OS versions, or background loads.
