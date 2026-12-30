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

Source lives in `showcase/film/build_x_video.py`. The rendered 22 s 1080p60 MP4
and poster are in `showcase/assets/bleed-git-x.mp4` and
`showcase/assets/bleed-git-x-poster.jpg`.

```sh
uv run --with skia-python --with numpy python3 showcase/film/build_x_video.py
```

## Notes

- Fonts in `showcase/assets/fonts/` are OFL-licensed (license files included).
- `blood lint` exits 0 with zero warnings; HTTPS clone remains refused until Blood
  adds TLS 1.3. Do not change gate labels without new command output.
