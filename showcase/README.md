# Bleed-Git showcase

Static showcase for Bleed-Git: benchmark evidence, verification gates, command
surface, implementation map, release status, and the launch film.

## Serve locally

```sh
python3 -m http.server 8765 --directory showcase
```

Open `http://127.0.0.1:8765/`.

## Regenerate data

`showcase/data.js` is generated from repository evidence:

- `bench/results/parity-blood.json` and `baseline-stock-git.json`
- `docs/parity/command-matrix.md`
- `docs/plans/2026-12-29-001-feat-git-in-blood-plan.md`
- `docs/plans/2026-12-29-002-oss-release-plan.md`
- `showcase/verification.json`

```sh
python3 showcase/build_data.py
```

The generator copies source snapshots into `showcase/data/` and rewrites
`showcase/data.js` (`window.BLEED_GIT_DATA`). It asserts the 152-command surface
split (142 implemented, 6 partial, 4 deferred) and the 16 implementation units.

## Film

Sources live in `showcase/film/` (`build_launch.py`, `bleed-git-launch.json`,
`launch-audio.wav`). The rendered film and poster are in `showcase/assets/`.
Build output is produced with Bloodshot 0.1.1; see
`docs/plans/2026-12-29-002-oss-release-plan.md` for release gates and known
limits.

## Notes

- Fonts in `showcase/assets/fonts/` are OFL-licensed (license files included).
- HTTPS, CI, and Blood lint are reported as open or not run, matching verified
  state. Do not change those labels without new command output.
