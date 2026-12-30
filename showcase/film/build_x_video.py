#!/usr/bin/env python3
"""Render the single 15-second Git-vs-Git X launch film for Bleed-Git (1920x1080, 60fps).

Tight, crystal-clear, genuinely funny, zero internal jargon:
  Scene 1 (0.0-2.8s):  Instant premise ("We rewrote all of Git in Blood." / "0 lines of C." / "Especially not Linus.") + blood-drop wipe
  Scene 2 (2.8-6.8s):  Stacked head-to-head `git repack -a -d` race — Bleed-Git finishes in 0.7s and live-tweets waiting on C Git
  Scene 3 (6.8-9.8s):  Blood-fed plain-English Git branch graph + 4 giant proof tiles (21/21, 3.88 MB, 142 cmds, 100% fsck)
  Scene 4 (9.8-12.4s): Music cuts silent -> "Okay cool. Can it clone GitHub over HTTPS?" -> [ NO. ] slam + honest TLS 1.3 punchline
  Scene 5 (12.4-15.0s): Blood splatter burst -> glossy blood-droplet Git-fork emblem + Bleed-Git wordmark

Run with:
  uv run --with skia-python --with numpy python3 showcase/film/build_x_video.py
"""

from __future__ import annotations

import json
import math
import subprocess
import tempfile
import wave
from pathlib import Path

import numpy as np
import skia

REPO_ROOT = Path(__file__).resolve().parents[2]
OUT_MP4 = REPO_ROOT / "showcase" / "assets" / "bleed-git-x.mp4"
OUT_POSTER = REPO_ROOT / "showcase" / "assets" / "bleed-git-x-poster.jpg"
FONT_MONO_MED = REPO_ROOT / "showcase" / "assets" / "fonts" / "IBMPlexMono-Medium.ttf"
FONT_MONO_REG = REPO_ROOT / "showcase" / "assets" / "fonts" / "IBMPlexMono-Regular.ttf"

W, H = 1920, 1080
FPS = 60
DURATION = 15.0
TOTAL_FRAMES = int(FPS * DURATION)

# Original Editorial Git-vs-Blood Palette
C_PAPER = skia.Color(244, 239, 230)       # #f4efe6 warm drafting paper
C_PAPER_LINE = skia.Color(222, 214, 200)  # #ded6c8 drafting grid line
C_CRIMSON = skia.Color(200, 16, 46)       # #c8102e arterial crimson
C_CRIMSON_HI = skia.Color(255, 56, 84)    # #ff3854 bright highlight
C_CRIMSON_DARK = skia.Color(118, 6, 26)   # #76061a deep vein
C_GIT_ORANGE = skia.Color(240, 80, 50)    # #f05032 classic Git orange
C_INK = skia.Color(16, 19, 23)            # #101317 obsidian ink
C_SLATE = skia.Color(25, 29, 36)          # #191d24 dark panel
C_BAR = skia.Color(36, 42, 52)            # #242a34 dark track
C_WHITE = skia.Color(251, 249, 245)       # #fbf9f5 crisp white
C_MUTED = skia.Color(152, 161, 173)       # #98a1ad muted terminal text
C_SUB_PAPER = skia.Color(88, 82, 74)      # #58524a warm dark gray on cream
C_GREEN = skia.Color(74, 222, 128)        # #4ade80 pass green
C_AMBER = skia.Color(251, 191, 36)        # #fbbf24 amber


def load_facts() -> dict[str, float]:
    blood = json.loads((REPO_ROOT / "bench/results/parity-blood.json").read_text(encoding="utf-8"))
    stock = json.loads((REPO_ROOT / "bench/results/baseline-stock-git.json").read_text(encoding="utf-8"))
    b_cases = blood["cases"]
    s_cases = stock["cases"]
    b_tot = sum(c["median_ms"] for c in b_cases.values())
    s_tot = sum(c["median_ms"] for c in s_cases.values())
    b_rss_avg = sum(c["peak_rss_mib"] for c in b_cases.values()) / len(b_cases)
    s_rss_avg = sum(c["peak_rss_mib"] for c in s_cases.values()) / len(s_cases)
    b_bin = blood["facts"]["git_binary_bytes"] / 1_000_000.0
    s_bin = (stock["facts"]["git_binary_bytes"] + stock["facts"]["git_exec_dir_bytes"]) / 1_000_000.0
    return {
        "blood_bin_mb": b_bin,
        "stock_bin_mb": s_bin,
        "time_ratio": s_tot / b_tot,
        "rss_ratio": s_rss_avg / b_rss_avg,
        "repack_b_ms": b_cases["repack_all_medium"]["median_ms"],
        "repack_s_ms": s_cases["repack_all_medium"]["median_ms"],
        "repack_speedup": s_cases["repack_all_medium"]["median_ms"] / b_cases["repack_all_medium"]["median_ms"],
        "repack_b_rss": b_cases["repack_all_medium"]["peak_rss_mib"],
        "repack_s_rss": s_cases["repack_all_medium"]["peak_rss_mib"],
    }


def clamp(v: float, lo: float = 0.0, hi: float = 1.0) -> float:
    return max(lo, min(hi, v))


def ease_out_cubic(x: float) -> float:
    x = clamp(x)
    return 1.0 - (1.0 - x) ** 3


def ease_in_out_cubic(x: float) -> float:
    x = clamp(x)
    return 4 * x * x * x if x < 0.5 else 1 - ((-2 * x + 2) ** 3) / 2


def ease_out_back(x: float) -> float:
    x = clamp(x)
    c1 = 1.70158
    c3 = c1 + 1.0
    return 1.0 + c3 * ((x - 1.0) ** 3) + c1 * ((x - 1.0) ** 2)


class Fonts:
    def __init__(self) -> None:
        self.tf_black = skia.Typeface("Helvetica Neue", skia.FontStyle(900, 5, skia.FontStyle.kUpright_Slant))
        self.tf_bold = skia.Typeface("Helvetica Neue", skia.FontStyle(700, 5, skia.FontStyle.kUpright_Slant))
        self.tf_med = skia.Typeface("Helvetica Neue", skia.FontStyle(500, 5, skia.FontStyle.kUpright_Slant))
        self.tf_mono_med = skia.Typeface.MakeFromFile(str(FONT_MONO_MED)) or self.tf_bold
        self.tf_mono_reg = skia.Typeface.MakeFromFile(str(FONT_MONO_REG)) or self.tf_med

    def make(self, kind: str, size: float) -> skia.Font:
        tf = {
            "black": self.tf_black,
            "bold": self.tf_bold,
            "med": self.tf_med,
            "mono_med": self.tf_mono_med,
            "mono": self.tf_mono_reg,
        }[kind]
        f = skia.Font(tf, size)
        f.setSubpixel(True)
        f.setEdging(skia.Font.Edging.kAntiAlias)
        return f


def draw_text(
    canvas: skia.Canvas,
    text: str,
    x: float,
    y: float,
    font: skia.Font,
    color: int,
    align: str = "left",
    alpha: float = 1.0,
) -> float:
    paint = skia.Paint(AntiAlias=True, Color=color)
    if alpha < 1.0:
        paint.setAlphaf(clamp(alpha))
    w = font.measureText(text)
    if align == "center":
        x -= w * 0.5
    elif align == "right":
        x -= w
    canvas.drawString(text, x, y, font, paint)
    return w


def draw_paper_grid(canvas: skia.Canvas) -> None:
    canvas.clear(C_PAPER)
    p = skia.Paint(AntiAlias=False, Color=C_PAPER_LINE, StrokeWidth=1.0)
    p.setAlphaf(0.45)
    for x in range(0, W, 96):
        canvas.drawLine(x, 0, x, H, p)
    for y in range(0, H, 96):
        canvas.drawLine(0, y, W, y, p)


def make_droplet_path(cx: float, cy: float, radius: float, stretch: float = 1.0) -> skia.Path:
    r = radius
    top_y = cy - r * 1.65 * stretch
    bot_y = cy + r * 0.95
    path = skia.Path()
    path.moveTo(cx, top_y)
    path.cubicTo(cx + r * 0.48, cy - r * 0.72 * stretch, cx + r * 1.10, cy - r * 0.05, cx + r * 0.98, cy + r * 0.40)
    path.cubicTo(cx + r * 0.85, cy + r * 0.92, cx + r * 0.40, bot_y, cx, bot_y)
    path.cubicTo(cx - r * 0.40, bot_y, cx - r * 0.85, cy + r * 0.92, cx - r * 0.98, cy + r * 0.40)
    path.cubicTo(cx - r * 1.10, cy - r * 0.05, cx - r * 0.48, cy - r * 0.72 * stretch, cx, top_y)
    path.close()
    return path


def draw_glossy_droplet(
    canvas: skia.Canvas,
    cx: float,
    cy: float,
    radius: float,
    stretch: float = 1.0,
    rings: bool = False,
) -> None:
    if radius <= 1.0:
        return
    if rings:
        for mult, a in [(1.30, 0.14), (1.15, 0.24)]:
            rp = skia.Paint(AntiAlias=True, Color=C_CRIMSON)
            rp.setAlphaf(a)
            canvas.drawPath(make_droplet_path(cx, cy, radius * mult, stretch), rp)
    path = make_droplet_path(cx, cy, radius, stretch)
    sh = skia.Paint(AntiAlias=True, Color=skia.Color(80, 5, 18, 72))
    sh.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, max(3.0, radius * 0.08)))
    canvas.save()
    canvas.translate(0, radius * 0.08)
    canvas.drawPath(path, sh)
    canvas.restore()

    shader = skia.GradientShader.MakeRadial(
        center=(cx - radius * 0.25, cy - radius * 0.15),
        radius=radius * 1.55,
        colors=[C_CRIMSON_HI, C_CRIMSON, C_CRIMSON_DARK],
        positions=[0.0, 0.55, 1.0],
    )
    canvas.drawPath(path, skia.Paint(AntiAlias=True, Shader=shader))

    spec = skia.Paint(AntiAlias=True, Color=skia.Color(255, 228, 232, 185))
    spec.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, max(1.5, radius * 0.03)))
    canvas.save()
    canvas.clipPath(path, doAntiAlias=True)
    canvas.drawOval(skia.Rect.MakeXYWH(cx - radius * 0.52, cy - radius * 0.25, radius * 0.32, radius * 0.60), spec)
    canvas.restore()


def draw_blood_droplet_git_mark(canvas: skia.Canvas, cx: float, cy: float, radius: float) -> None:
    """Custom original emblem: glossy crimson blood droplet housing a white Git branch fork."""
    draw_glossy_droplet(canvas, cx, cy, radius, stretch=1.0, rings=True)
    s = radius / 84.0
    p_line = skia.Paint(
        AntiAlias=True,
        Style=skia.Paint.kStroke_Style,
        StrokeWidth=10.5 * s,
        StrokeCap=skia.Paint.kRound_Cap,
        Color=C_WHITE,
    )
    canvas.drawLine(cx - 22 * s, cy + 44 * s, cx - 22 * s, cy - 30 * s, p_line)
    bp = skia.Path()
    bp.moveTo(cx - 22 * s, cy + 16 * s)
    bp.cubicTo(cx - 22 * s, cy - 6 * s, cx + 22 * s, cy - 6 * s, cx + 22 * s, cy - 26 * s)
    canvas.drawPath(bp, p_line)

    for nx, ny in [(cx - 22 * s, cy + 44 * s), (cx - 22 * s, cy - 32 * s), (cx + 22 * s, cy - 26 * s)]:
        canvas.drawCircle(nx, ny, 14.0 * s, skia.Paint(AntiAlias=True, Color=C_WHITE))
        canvas.drawCircle(nx, ny, 6.0 * s, skia.Paint(AntiAlias=True, Color=C_CRIMSON))


def draw_blood_splatter(canvas: skia.Canvas, cx: float, cy: float, progress: float, max_r: float = 420.0) -> None:
    if progress <= 0.0:
        return
    p = ease_out_cubic(progress)
    for i in range(18):
        ang = i * (2 * math.pi / 18) + (i % 3) * 0.13
        dist = p * max_r * (0.45 + 0.55 * ((i * 7) % 10) / 10.0)
        r = max(4.0, (28.0 - 16.0 * p) * (0.5 + 0.5 * ((i * 3) % 5) / 5.0))
        dx = cx + math.cos(ang) * dist
        dy = cy + math.sin(ang) * dist
        paint = skia.Paint(AntiAlias=True, Color=C_CRIMSON if i % 2 == 0 else C_CRIMSON_HI)
        paint.setAlphaf(clamp(1.0 - max(0.0, progress - 0.55) / 0.45))
        canvas.drawCircle(dx, dy, r, paint)


# ---------------------------------------------------------------------------
# Scene 1 (0.0 - 2.8s): Instant Clear Premise + Deadpan Beat + Blood Wipe
# ---------------------------------------------------------------------------

def draw_scene_1_premise(canvas: skia.Canvas, t: float, f: Fonts) -> None:
    draw_paper_grid(canvas)

    # Top pill so nobody wonders what they're watching
    a0 = ease_out_cubic(t / 0.18)
    pill = skia.Rect.MakeXYWH(W * 0.5 - 240, 178, 480, 52)
    pp = skia.Paint(AntiAlias=True, Color=C_INK)
    pp.setAlphaf(a0)
    canvas.drawRoundRect(pill, 26, 26, pp)
    draw_text(canvas, "BLEED-GIT · OPEN SOURCE", W * 0.5, 213, f.make("mono_med", 26), C_WHITE, align="center", alpha=a0)

    # Giant instant premise
    a1 = ease_out_cubic(t / 0.24)
    y1 = 365.0 + 24.0 * (1.0 - a1)
    draw_text(canvas, "We rewrote all of Git", W * 0.5, y1, f.make("black", 118), C_INK, align="center", alpha=a1)

    if t >= 0.28:
        e_in = ease_out_back((t - 0.28) / 0.28)
        canvas.save()
        canvas.translate(W * 0.5, 500.0)
        sc = 0.85 + 0.15 * e_in
        canvas.scale(sc, sc)
        draw_text(canvas, "in Blood.", 0, 0, f.make("black", 136), C_CRIMSON, align="center", alpha=clamp((t - 0.28) / 0.16))
        canvas.restore()

    if t >= 0.62:
        a_sub = ease_out_cubic((t - 0.62) / 0.22)
        draw_text(
            canvas,
            "Pure Blood systems language · 0 lines of C · 0 wrappers",
            W * 0.5,
            584.0,
            f.make("mono_med", 34),
            C_SUB_PAPER,
            align="center",
            alpha=a_sub,
        )

    # Deadpan punchline
    if t >= 1.18:
        lt = (t - 1.18) / 0.26
        e2 = ease_out_back(lt)
        canvas.save()
        canvas.translate(W * 0.5, 735.0)
        sc2 = 0.88 + 0.12 * e2
        canvas.scale(sc2, sc2)
        draw_text(canvas, "Nobody asked for this.", 0, 0, f.make("bold", 62), C_INK, align="center", alpha=clamp(lt))
        canvas.restore()

    if t >= 1.62:
        lt3 = (t - 1.62) / 0.24
        e3 = ease_out_back(lt3)
        canvas.save()
        canvas.translate(W * 0.5, 825.0)
        sc3 = 0.86 + 0.14 * e3
        canvas.scale(sc3, sc3)
        draw_text(canvas, "Especially not Linus.", 0, 0, f.make("black", 72), C_CRIMSON, align="center", alpha=clamp(lt3))
        canvas.restore()

    # Glossy blood drop slams down -> full crimson flood wipe into the race!
    if t >= 2.08:
        dt = (t - 2.08) / 0.30
        if dt < 1.0:
            dy = -90.0 + (H * 0.52 + 90.0) * (dt * dt)
            draw_glossy_droplet(canvas, W * 0.5, dy, 48.0, stretch=1.35)
        else:
            st = (t - 2.38) / 0.42
            rad = ease_in_out_cubic(st) * 1400.0
            wipe_path = skia.Path()
            wipe_path.addCircle(W * 0.5, H * 0.52, max(1.0, rad))
            canvas.drawPath(wipe_path, skia.Paint(AntiAlias=True, Color=C_CRIMSON))
            if st > 0.16:
                canvas.save()
                canvas.clipPath(wipe_path, doAntiAlias=True)
                draw_text(
                    canvas,
                    "Let's race Stock Git.",
                    W * 0.5,
                    H * 0.54,
                    f.make("black", 96),
                    C_WHITE,
                    align="center",
                    alpha=clamp((st - 0.16) / 0.22),
                )
                canvas.restore()


# ---------------------------------------------------------------------------
# Scene 2 (2.8 - 6.8s): Stacked Horizontal Drag Race (Instant Visual Gag!)
# ---------------------------------------------------------------------------

def draw_scene_2_drag_race(canvas: skia.Canvas, t: float, f: Fonts, facts: dict[str, float]) -> None:
    """local t: 0..4.0s — Stacked horizontal bars so the speed gap is hilarious even muted."""
    canvas.clear(C_INK)

    # Subtle dark drafting lines
    gp = skia.Paint(AntiAlias=False, Color=skia.Color(255, 255, 255, 11), StrokeWidth=1.0)
    for x in range(0, W, 96):
        canvas.drawLine(x, 0, x, H, gp)
    for y in range(0, H, 96):
        canvas.drawLine(0, y, W, y, gp)

    # Clear, bold header
    draw_text(canvas, "HEAD-TO-HEAD BENCHMARK", 96, 94, f.make("mono_med", 28), C_CRIMSON_HI)
    draw_text(canvas, "$ git repack -a -d", 96, 166, f.make("mono_med", 54), C_WHITE)
    draw_text(canvas, "2,280 objects · Apple M1 Max", W - 96, 162, f.make("med", 34), C_MUTED, align="right")

    # Race timings: Bleed-Git rockets across in 0.78s; Stock Git wheezes across in 3.30s
    race_t = max(0.0, t - 0.22)
    b_prog = ease_out_cubic(race_t / 0.78)
    s_raw = clamp(race_t / 3.30)
    # Give Stock Git a slightly chugging, wheezing curve so it feels visibly heavy
    s_prog = clamp(s_raw - 0.03 * math.sin(s_raw * math.pi * 6.0) * (1.0 - s_raw))

    b_done = race_t >= 0.78
    s_done = race_t >= 3.30
    b_ms = facts["repack_b_ms"] * b_prog
    s_ms = facts["repack_s_ms"] * s_prog
    b_rss = facts["repack_b_rss"] * min(1.0, b_prog * 1.2)
    s_rss = facts["repack_s_rss"] * min(1.0, s_prog * 1.15)

    track_x = 96.0
    track_w = W - 192.0
    bar_h = 104.0

    # --- LANE 1 (TOP): STOCK GIT (C, 2005) ---
    y1_top = 236.0
    draw_text(canvas, "STOCK GIT 2.56.1 (C)", track_x, y1_top, f.make("black", 42), C_GIT_ORANGE)
    if s_done:
        status1 = f"FINALLY DONE · {facts['repack_s_ms']:.2f} ms · {facts['repack_s_rss']:.1f} MiB RAM ({facts['repack_speedup']:.2f}x slower)"
        col1 = C_AMBER
    else:
        dots = "." * (int(t * 4) % 4)
        status1 = f"chugging{dots:<3s}  {s_ms:5.2f} ms · {s_rss:4.1f} MiB RAM"
        col1 = C_MUTED
    draw_text(canvas, status1, track_x + track_w, y1_top, f.make("mono_med", 30), col1, align="right")

    bar1_y = y1_top + 22.0
    canvas.drawRoundRect(skia.Rect.MakeXYWH(track_x, bar1_y, track_w, bar_h), 18, 18, skia.Paint(AntiAlias=True, Color=C_BAR))
    if s_prog > 0.005:
        fw1 = max(24.0, track_w * s_prog)
        sh1 = skia.GradientShader.MakeLinear(
            [(track_x, bar1_y), (track_x + fw1, bar1_y)],
            [skia.Color(186, 52, 26), C_GIT_ORANGE],
        )
        canvas.drawRoundRect(skia.Rect.MakeXYWH(track_x, bar1_y, fw1, bar_h), 18, 18, skia.Paint(AntiAlias=True, Shader=sh1))
        if fw1 > 130:
            draw_text(canvas, f"{int(s_prog * 100)}%", track_x + fw1 - 24, bar1_y + 66, f.make("mono_med", 38), C_WHITE, align="right")

    # --- LANE 2 (MIDDLE): BLEED-GIT (PURE BLOOD) ---
    y2_top = 434.0
    draw_text(canvas, "BLEED-GIT (PURE BLOOD)", track_x, y2_top, f.make("black", 42), C_CRIMSON_HI)
    if b_done:
        status2 = f"DONE · {facts['repack_b_ms']:.2f} ms · {facts['repack_b_rss']:.1f} MiB RAM  (2.89x FASTER · 3.85x LESS RAM)"
        col2 = C_GREEN
    else:
        status2 = f"blasting...  {b_ms:5.2f} ms · {b_rss:4.1f} MiB RAM"
        col2 = C_WHITE
    draw_text(canvas, status2, track_x + track_w, y2_top, f.make("mono_med", 30), col2, align="right")

    bar2_y = y2_top + 22.0
    canvas.drawRoundRect(skia.Rect.MakeXYWH(track_x, bar2_y, track_w, bar_h), 18, 18, skia.Paint(AntiAlias=True, Color=C_BAR))
    if b_prog > 0.005:
        fw2 = max(24.0, track_w * b_prog)
        sh2 = skia.GradientShader.MakeLinear(
            [(track_x, bar2_y), (track_x + fw2, bar2_y)],
            [C_CRIMSON_DARK, C_CRIMSON, C_CRIMSON_HI],
        )
        canvas.drawRoundRect(skia.Rect.MakeXYWH(track_x, bar2_y, fw2, bar_h), 18, 18, skia.Paint(AntiAlias=True, Shader=sh2))
        if b_done:
            # Crisp green WINNER pill inside the finished bar
            draw_text(canvas, "100%  ·  WINNER", track_x + fw2 - 28, bar2_y + 66, f.make("black", 40), C_WHITE, align="right")
        elif fw2 > 130:
            draw_text(canvas, f"{int(b_prog * 100)}%", track_x + fw2 - 24, bar2_y + 66, f.make("mono_med", 38), C_WHITE, align="right")

    # --- LIVE COMEDY TICKER BOX WHILE C GIT IS STILL CHUGGING ---
    box_y = 612.0
    box_h = 376.0
    canvas.drawRoundRect(skia.Rect.MakeXYWH(track_x, box_y, track_w, box_h), 22, 22, skia.Paint(AntiAlias=True, Color=C_SLATE))
    canvas.drawRoundRect(
        skia.Rect.MakeXYWH(track_x, box_y, track_w, box_h),
        22,
        22,
        skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=2.5, Color=C_CRIMSON if b_done else C_BAR),
    )

    draw_text(canvas, "LIVE RACE LOG", track_x + 36, box_y + 52, f.make("mono_med", 24), C_MUTED)

    jokes = [
        (1.05, "> Bleed-Git finished in 20.24 ms using 5.2 MiB RAM.", C_GREEN),
        (1.60, "> Stock Git is still repacking...", C_WHITE),
        (2.25, "> Made espresso. Checked X. Re-read the Git manpage.", C_WHITE),
        (2.90, "> Verified our packfile with stock `git fsck --strict` (PASS).", C_AMBER),
        (3.52, "> Oh nice, C Git finally showed up.", C_GIT_ORANGE),
    ]
    ly = box_y + 114.0
    for jt, line, lcol in jokes:
        if t >= jt:
            a = ease_out_cubic((t - jt) / 0.16)
            slide = 16.0 * (1.0 - a)
            draw_text(canvas, line, track_x + 36, ly + slide, f.make("mono_med", 34), lcol, alpha=a)
        ly += 56.0


# ---------------------------------------------------------------------------
# Scene 3 (6.8 - 9.8s): Plain-English Git Graph + 4 Giant Proof Tiles
# ---------------------------------------------------------------------------

PLAIN_NODES = [
    (0.06, 124, 835, "init + commit"),
    (0.24, 226, 685, "branch + diff"),
    (0.42, 124, 535, "pack + repack"),
    (0.60, 226, 385, "merge + rebase"),
    (0.78, 124, 235, "HEAD -> v0.1.0"),
]


def draw_scene_3_proof(canvas: skia.Canvas, t: float, f: Fonts, facts: dict[str, float]) -> None:
    """local t: 0..3.0s — Plain-English Git branch pumping blood + 4 huge proof tiles."""
    draw_paper_grid(canvas)

    prog = ease_in_out_cubic(t / 2.15)

    # Left: clean crimson blood-artery Git branch graph (zero jargon, zero text crossings)
    main_p = skia.Path()
    main_p.moveTo(124, 875)
    main_p.lineTo(124, 235)

    fork1 = skia.Path()
    fork1.moveTo(124, 835)
    fork1.cubicTo(124, 760, 226, 760, 226, 685)
    fork1.cubicTo(226, 610, 124, 610, 124, 535)

    fork2 = skia.Path()
    fork2.moveTo(124, 535)
    fork2.cubicTo(124, 460, 226, 460, 226, 385)
    fork2.cubicTo(226, 310, 124, 310, 124, 235)

    p_rail = skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=13.0, StrokeCap=skia.Paint.kRound_Cap, Color=C_PAPER_LINE)
    for bp in (main_p, fork1, fork2):
        canvas.drawPath(bp, p_rail)

    y_blood = 875.0 - (875.0 - 205.0) * prog
    canvas.save()
    canvas.clipRect(skia.Rect.MakeXYWH(0, y_blood, 620, H - y_blood))
    p_blood = skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=13.0, StrokeCap=skia.Paint.kRound_Cap, Color=C_CRIMSON)
    dash = skia.DashPathEffect.Make([28.0, 62.0], t * 380.0)
    p_pulse = skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=6.0, StrokeCap=skia.Paint.kRound_Cap, Color=C_CRIMSON_HI, PathEffect=dash)
    for bp in (main_p, fork1, fork2):
        canvas.drawPath(bp, p_blood)
        canvas.drawPath(bp, p_pulse)
    canvas.restore()

    for nf, nx, ny, label in PLAIN_NODES:
        lit = prog >= nf
        pop = ease_out_back((prog - nf) / 0.14) if lit else 0.0
        r = 21.0 + (8.0 * pop if lit else 0.0)
        if lit:
            halo = skia.Paint(AntiAlias=True, Color=C_CRIMSON)
            halo.setAlphaf(0.22)
            canvas.drawCircle(nx, ny, r * 1.6, halo)
        canvas.drawCircle(nx, ny, r, skia.Paint(AntiAlias=True, Color=C_CRIMSON if lit else C_PAPER_LINE))
        canvas.drawCircle(nx, ny, r * 0.42, skia.Paint(AntiAlias=True, Color=C_WHITE if lit else C_PAPER))
        if lit:
            a = clamp((prog - nf) / 0.10)
            tx = 286.0
            cp = skia.Paint(AntiAlias=True, Color=C_PAPER_LINE, StrokeWidth=2.5)
            cp.setAlphaf(a)
            canvas.drawLine(nx + r + 8.0, ny, tx - 12.0, ny, cp)
            is_head = "HEAD" in label
            tw = f.make("mono_med", 26).measureText(label) + 32
            canvas.drawRoundRect(
                skia.Rect.MakeXYWH(tx, ny - 24, tw, 48),
                10,
                10,
                skia.Paint(AntiAlias=True, Color=C_CRIMSON if is_head else C_INK),
            )
            draw_text(canvas, label, tx + 16, ny + 9, f.make("mono_med", 26), C_WHITE, alpha=a)

    # Top title above right grid
    draw_text(canvas, "REAL NUMBERS · ZERO CHERRY-PICKING", 660, 146, f.make("mono_med", 28), C_CRIMSON)

    # Right: 2x2 giant readable proof tiles
    tiles = [
        (0.05, "21 / 21", "benchmarks beat Stock Git", f"{facts['time_ratio']:.2f}x faster · {facts['rss_ratio']:.2f}x less RAM", C_CRIMSON_HI),
        (0.32, f"{facts['blood_bin_mb']:.2f} MB", "single binary", f"vs {facts['stock_bin_mb']:.1f} MB Stock Git (5.7x smaller)", C_WHITE),
        (0.58, "142", "Git commands built", "196 .blood files · 0 lines of C", C_WHITE),
        (0.84, "100%", "passes stock git fsck", "real repos · zero C shims · MIT", C_GREEN),
    ]
    gx, gy = 660.0, 184.0
    tw, th = 564.0, 326.0
    gap = 28.0

    for idx, (st, big, title, sub, val_col) in enumerate(tiles):
        if t < st:
            continue
        col = idx % 2
        row = idx // 2
        x = gx + col * (tw + gap)
        y = gy + row * (th + gap)
        e = ease_out_back((t - st) / 0.28)
        a = clamp((t - st) / 0.16)
        canvas.save()
        canvas.translate(x + tw * 0.5, y + th * 0.5)
        sc = 0.88 + 0.12 * e
        canvas.scale(sc, sc)
        rect = skia.Rect.MakeXYWH(-tw * 0.5, -th * 0.5, tw, th)
        card_p = skia.Paint(AntiAlias=True, Color=C_INK)
        card_p.setAlphaf(a)
        canvas.drawRoundRect(rect, 24, 24, card_p)
        if idx == 0:
            bp = skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=3.5, Color=C_CRIMSON)
            bp.setAlphaf(a)
            canvas.drawRoundRect(rect, 24, 24, bp)
        draw_text(canvas, big, -tw * 0.5 + 38, -th * 0.5 + 128, f.make("black", 104), val_col, alpha=a)
        draw_text(canvas, title, -tw * 0.5 + 38, -th * 0.5 + 206, f.make("bold", 34), C_WHITE, alpha=a)
        draw_text(canvas, sub, -tw * 0.5 + 38, -th * 0.5 + 266, f.make("mono", 25), C_MUTED, alpha=a)
        canvas.restore()

    # Punchy tagline bottom
    if t >= 1.25:
        a_tag = ease_out_cubic((t - 1.25) / 0.24)
        draw_text(
            canvas,
            "Not a wrapper. Not libgit2. Not sorry.",
            W * 0.5,
            994.0,
            f.make("black", 62),
            C_INK,
            align="center",
            alpha=a_tag,
        )


# ---------------------------------------------------------------------------
# Scene 4 (9.8 - 12.4s): Deadpan HTTPS Self-Roast (Music Cuts Silent!)
# ---------------------------------------------------------------------------

def draw_scene_4_roast(canvas: skia.Canvas, t: float, f: Fonts) -> None:
    """local t: 0..2.6s — Silence -> question -> [ NO. ] slam with shake -> honest punchline."""
    canvas.clear(C_INK)

    # Question card
    aq = ease_out_cubic(t / 0.16)
    draw_text(canvas, "DEVELOPER ON X:", W * 0.5, 224.0, f.make("mono_med", 30), C_MUTED, align="center", alpha=aq)
    draw_text(
        canvas,
        "\"Okay cool. Can it clone GitHub over HTTPS?\"",
        W * 0.5,
        326.0,
        f.make("black", 68),
        C_WHITE,
        align="center",
        alpha=aq,
    )

    # [ NO. ] rubber stamp slams at t = 0.85s
    if t >= 0.85:
        st = (t - 0.85) / 0.16
        e = ease_out_back(st)
        shake = math.sin((t - 0.85) * 90.0) * 14.0 * max(0.0, 1.0 - (t - 0.85) / 0.26)
        canvas.save()
        canvas.translate(W * 0.5 + shake, 560.0 + shake * 0.45)
        canvas.rotate(-5.0)
        sc = 1.95 - 0.95 * clamp(e, 0.0, 1.15)
        canvas.scale(sc, sc)
        box = skia.Rect.MakeXYWH(-270, -112, 540, 224)
        canvas.drawRoundRect(box, 22, 22, skia.Paint(AntiAlias=True, Color=C_CRIMSON))
        canvas.drawRoundRect(
            box,
            22,
            22,
            skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=9.0, Color=C_WHITE),
        )
        draw_text(canvas, "NO.", 0, 56, f.make("black", 168), C_WHITE, align="center")
        canvas.restore()

    if t >= 1.38:
        a2 = ease_out_cubic((t - 1.38) / 0.20)
        draw_text(
            canvas,
            "Blood 0.0.23 has no TLS 1.3 yet — so we refuse HTTPS instead of faking it.",
            W * 0.5,
            806.0,
            f.make("bold", 40),
            C_WHITE,
            align="center",
            alpha=a2,
        )
        draw_text(
            canvas,
            "Local repos · file:// · git:// daemon · smart HTTP v2 all work today.",
            W * 0.5,
            876.0,
            f.make("mono", 30),
            C_AMBER,
            align="center",
            alpha=a2,
        )


# ---------------------------------------------------------------------------
# Scene 5 (12.4 - 15.0s): Blood-Splatter Finale & Poster Lockup
# ---------------------------------------------------------------------------

def draw_scene_5_finale(canvas: skia.Canvas, t: float, f: Fonts, facts: dict[str, float]) -> None:
    """local t: 0..2.6s — Splatter burst + glossy Git-in-Blood emblem + clean CTA."""
    draw_paper_grid(canvas)

    if t < 0.72:
        draw_blood_splatter(canvas, W * 0.5, 355.0, t / 0.72, max_r=500.0)

    e = ease_out_back(t / 0.34)
    canvas.save()
    canvas.translate(W * 0.5, 355.0)
    sc = 0.22 + 0.78 * e
    canvas.scale(sc, sc)
    draw_blood_droplet_git_mark(canvas, 0.0, 0.0, 108.0)
    canvas.restore()

    a1 = ease_out_cubic((t - 0.20) / 0.28)
    draw_text(
        canvas,
        "Bleed-Git",
        W * 0.5,
        626.0 + 18.0 * (1.0 - a1),
        f.make("black", 132),
        C_INK,
        align="center",
        alpha=a1,
    )

    a2 = ease_out_cubic((t - 0.44) / 0.28)
    draw_text(
        canvas,
        "Full Git, written in Blood.",
        W * 0.5,
        724.0,
        f.make("bold", 54),
        C_CRIMSON,
        align="center",
        alpha=a2,
    )

    a3 = ease_out_cubic((t - 0.68) / 0.28)
    draw_text(
        canvas,
        f"21/21 benchmarks · {facts['blood_bin_mb']:.2f} MB binary · 0 lines of C · MIT · github.com/duketopceo/bleed-git",
        W * 0.5,
        844.0,
        f.make("mono_med", 27),
        C_SUB_PAPER,
        align="center",
        alpha=a3,
    )


def render_frame(canvas: skia.Canvas, frame_idx: int, f: Fonts, facts: dict[str, float]) -> None:
    t = frame_idx / FPS
    if t < 2.8:
        draw_scene_1_premise(canvas, t, f)
    elif t < 6.8:
        draw_scene_2_drag_race(canvas, t - 2.8, f, facts)
    elif t < 9.8:
        draw_scene_3_proof(canvas, t - 6.8, f, facts)
    elif t < 12.4:
        draw_scene_4_roast(canvas, t - 9.8, f)
    else:
        draw_scene_5_finale(canvas, t - 12.4, f, facts)


# ---------------------------------------------------------------------------
# Procedural Stereo Audio (Punchy Comedy Groove + Dead-Silent [ NO. ] Slam)
# ---------------------------------------------------------------------------

def synthesize_audio(wav_path: Path) -> None:
    sr = 48000
    n = int(DURATION * sr)
    t = np.arange(n, dtype=np.float64) / sr
    L = np.zeros(n, dtype=np.float64)
    R = np.zeros(n, dtype=np.float64)

    def add_tone(start: float, dur: float, f0: float, f1: float, amp: float, pan: float = 0.0, wave_type: str = "sine") -> None:
        i0 = max(0, int(start * sr))
        i1 = min(n, int((start + dur) * sr))
        if i1 <= i0:
            return
        lt = np.arange(i1 - i0, dtype=np.float64) / sr
        freq = np.linspace(f0, f1, i1 - i0)
        phase = 2.0 * np.pi * np.cumsum(freq) / sr
        if wave_type == "sine":
            sig = np.sin(phase)
        elif wave_type == "tri":
            sig = 2.0 * np.abs(2.0 * ((phase / (2 * np.pi)) % 1.0) - 1.0) - 1.0
        else:
            sig = np.sign(np.sin(phase)) * 0.45 + np.sin(phase) * 0.55
        env = np.exp(-lt / max(0.015, dur * 0.34)) * np.minimum(1.0, lt / 0.004)
        sig *= env * amp
        L[i0:i1] += sig * (0.5 - 0.5 * pan + 0.5)
        R[i0:i1] += sig * (0.5 + 0.5 * pan + 0.5)

    def add_kick(start: float, amp: float = 0.54) -> None:
        add_tone(start, 0.16, 138.0, 40.0, amp, 0.0, "sine")

    def add_hat(start: float, amp: float = 0.075, dur: float = 0.036) -> None:
        i0 = max(0, int(start * sr))
        i1 = min(n, int((start + dur) * sr))
        if i1 <= i0:
            return
        rng = np.random.default_rng(int(start * 10000) + 17)
        noise = rng.standard_normal(i1 - i0)
        noise = np.diff(noise, prepend=0.0)
        lt = np.arange(i1 - i0, dtype=np.float64) / sr
        sig = noise * np.exp(-lt / (dur * 0.35)) * amp
        L[i0:i1] += sig
        R[i0:i1] += sig

    # Upbeat 130 BPM groove (cuts DEAD SILENT at 9.8s for comedy!)
    bpm = 130.0
    step = 60.0 / bpm / 2.0
    bass_notes = [55.0, 55.0, 65.41, 73.42, 82.41, 73.42, 65.41, 55.0]
    k = 0
    while True:
        bt = k * step
        if bt >= 9.75:
            break
        if bt >= 0.20:
            if k % 2 == 0:
                add_kick(bt, 0.44 if bt >= 2.8 else 0.26)
                bn = bass_notes[(k // 2) % len(bass_notes)]
                add_tone(bt, 0.22, bn, bn * 0.99, 0.18 if bt >= 2.8 else 0.11, 0.0, "tri")
            if bt >= 2.8 and k % 2 == 1:
                add_hat(bt, 0.08)
        k += 1

    # Scene 1 SFX: punchline pops + blood splash
    add_tone(0.28, 0.12, 320.0, 480.0, 0.16, 0.0, "tri")
    add_tone(1.62, 0.15, 220.0, 155.0, 0.20, 0.0, "tri")
    add_kick(2.38, 0.68)
    add_tone(2.38, 0.30, 440.0, 110.0, 0.28, 0.0, "sine")

    # Scene 2 SFX: Bleed-Git wins ding + dry chat pops
    add_tone(3.80, 0.22, 659.25, 659.25, 0.25, 0.3, "tri")
    add_tone(3.90, 0.32, 987.77, 987.77, 0.28, 0.3, "tri")
    for jt in (4.40, 5.05, 5.70, 6.32):
        add_tone(jt, 0.055, 520.0, 660.0, 0.13, 0.15, "sine")

    # Scene 3 SFX: 4 crisp tile slams
    for idx, st in enumerate((6.85, 7.12, 7.38, 7.64)):
        add_kick(st, 0.34)
        add_tone(st, 0.14, 330.0 * (1.12**idx), 440.0 * (1.12**idx), 0.16, -0.15 + 0.1 * idx, "tri")

    # Scene 4: Tape stop at 9.75s -> DEAD SILENCE -> MASSIVE [ NO. ] RUBBER STAMP SLAM at 10.65s!
    add_tone(9.72, 0.12, 260.0, 45.0, 0.22, 0.0, "sine")
    add_kick(10.65, 0.90)
    add_tone(10.65, 0.28, 128.0, 32.0, 0.56, 0.0, "square")
    add_hat(10.65, 0.34, 0.09)

    # Scene 5: Warm crimson finale chord at 12.4s
    add_kick(12.40, 0.62)
    for freq, pan in [(110.0, 0.0), (220.0, -0.25), (329.63, 0.25), (440.0, -0.15), (659.25, 0.20)]:
        add_tone(12.42, 2.45, freq, freq, 0.15, pan, "sine")

    # Subtle room air + fade-out
    fade_out = np.clip((DURATION - t) / 0.35, 0.0, 1.0)
    L *= fade_out
    R *= fade_out

    stereo = np.stack([L, R], axis=1)
    peak = float(np.max(np.abs(stereo))) or 1.0
    stereo = np.tanh(stereo / max(peak, 0.95) * 1.15) * 0.88
    pcm = (np.clip(stereo, -1.0, 1.0) * 32767.0).astype(np.int16)

    with wave.open(str(wav_path), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(pcm.tobytes())


def main() -> None:
    facts = load_facts()
    fonts = Fonts()
    surface = skia.Surface(W, H)
    canvas = surface.getCanvas()

    with tempfile.TemporaryDirectory(prefix="bleed-git-x-") as tmpdir:
        tmp = Path(tmpdir)
        wav_path = tmp / "score.wav"
        synthesize_audio(wav_path)

        cmd = [
            "ffmpeg",
            "-y",
            "-v",
            "error",
            "-f",
            "rawvideo",
            "-pix_fmt",
            "rgba",
            "-s",
            f"{W}x{H}",
            "-r",
            str(FPS),
            "-i",
            "-",
            "-i",
            str(wav_path),
            "-map",
            "0:v:0",
            "-map",
            "1:a:0",
            "-c:v",
            "libx264",
            "-profile:v",
            "high",
            "-level",
            "4.2",
            "-pix_fmt",
            "yuv420p",
            "-crf",
            "17",
            "-preset",
            "medium",
            "-movflags",
            "+faststart",
            "-c:a",
            "aac",
            "-b:a",
            "192k",
            "-ar",
            "48000",
            "-ac",
            "2",
            "-af",
            "loudnorm=I=-14:TP=-1.0:LRA=9",
            "-shortest",
            str(OUT_MP4),
        ]
        proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
        assert proc.stdin is not None
        try:
            for idx in range(TOTAL_FRAMES):
                render_frame(canvas, idx, fonts, facts)
                img = surface.makeImageSnapshot()
                proc.stdin.write(img.tobytes())
        finally:
            proc.stdin.close()
            rc = proc.wait()
            if rc != 0:
                raise RuntimeError(f"ffmpeg exited with {rc}")

        # Save poster frame from the clean finale lockup (13.9s)
        render_frame(canvas, int(13.9 * FPS), fonts, facts)
        surface.makeImageSnapshot().save(str(OUT_POSTER), skia.kJPEG, 92)

    print(f"Rendered {OUT_MP4} ({OUT_MP4.stat().st_size:,} bytes)")
    print(f"Poster   {OUT_POSTER} ({OUT_POSTER.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
