#!/usr/bin/env python3
"""Render the 22-second funny Git-vs-Git X launch film for Bleed-Git (1920x1080, 60fps).

100% original Git-vs-Git comedy concept with studio Skia 60fps craft:
  Scene 1 (0.0-3.2s):  Cold-open premise ("Nobody asked... Especially not Linus... We did it anyway.")
  Scene 2 (3.2-7.8s):  Split-screen repack -a -d drag race (Bleed-Git finishes at 20.24ms & makes coffee while C Git wheezes to 58.42ms)
  Scene 3 (7.8-11.8s): Animated Git branch/merge graph pumping liquid crimson blood through U1..v0.1.0
  Scene 4 (11.8-15.8s): Fight-night scorecard: STOCK GIT 0 — 21 BLEED-GIT (zero waivers)
  Scene 5 (15.8-18.8s): Deadpan HTTPS self-roast ("Can it clone GitHub over HTTPS?" -> [ NO. ])
  Scene 6 (18.8-22.0s): Blood-splatter wordmark finale with Git-branch blood-drop emblem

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
DURATION = 22.0
TOTAL_FRAMES = int(FPS * DURATION)

# Original Git-vs-Blood Editorial Palette
C_PAPER = skia.Color(244, 239, 230)       # #f4efe6 warm editorial cream
C_PAPER_LINE = skia.Color(224, 217, 205)  # #e0d9cd subtle drafting line
C_CRIMSON = skia.Color(200, 16, 46)       # #c8102e arterial blood
C_CRIMSON_HI = skia.Color(255, 56, 84)    # #ff3854 bright highlight
C_CRIMSON_DARK = skia.Color(118, 6, 26)   # #76061a deep vein
C_GIT_ORANGE = skia.Color(240, 80, 50)    # #f05032 classic Git orange
C_INK = skia.Color(16, 19, 23)            # #101317 obsidian ink
C_SLATE = skia.Color(26, 30, 36)          # #1a1e24 dark card
C_BAR = skia.Color(36, 41, 49)            # #242931 window bar
C_WHITE = skia.Color(251, 249, 245)       # #fbf9f5 crisp white
C_MUTED = skia.Color(145, 154, 164)       # #919aa4 muted terminal text
C_SUB_PAPER = skia.Color(92, 86, 78)      # #5c564e warm dark gray on cream
C_GREEN = skia.Color(74, 222, 128)        # #4ade80 pass green
C_AMBER = skia.Color(251, 191, 36)        # #fbbf24 warning amber


def load_facts() -> dict[str, object]:
    blood = json.loads((REPO_ROOT / "bench/results/parity-blood.json").read_text(encoding="utf-8"))
    stock = json.loads((REPO_ROOT / "bench/results/baseline-stock-git.json").read_text(encoding="utf-8"))
    b_cases = blood["cases"]
    s_cases = stock["cases"]
    b_tot = sum(c["median_ms"] for c in b_cases.values())
    s_tot = sum(c["median_ms"] for c in s_cases.values())
    b_rss_avg = sum(c["peak_rss_mib"] for c in b_cases.values()) / len(b_cases)
    s_rss_avg = sum(c["peak_rss_mib"] for c in s_cases.values()) / len(s_cases)

    ranked = []
    for name, bc in b_cases.items():
        sc = s_cases[name]
        ranked.append(
            {
                "id": name,
                "label": name.replace("_medium", "").replace("_small_200x4K", " (small)").replace("_2000x8K", "").replace("_", " "),
                "b_ms": bc["median_ms"],
                "s_ms": sc["median_ms"],
                "ratio": sc["median_ms"] / bc["median_ms"],
                "b_rss": bc["peak_rss_mib"],
                "s_rss": sc["peak_rss_mib"],
            }
        )
    ranked.sort(key=lambda r: r["ratio"], reverse=True)

    b_bin = blood["facts"]["git_binary_bytes"] / 1_000_000.0
    s_bin = (stock["facts"]["git_binary_bytes"] + stock["facts"]["git_exec_dir_bytes"]) / 1_000_000.0
    return {
        "blood_bin_mb": b_bin,
        "stock_bin_mb": s_bin,
        "blood_tot_ms": b_tot,
        "stock_tot_ms": s_tot,
        "time_ratio": s_tot / b_tot,
        "rss_ratio": s_rss_avg / b_rss_avg,
        "repack_b_ms": b_cases["repack_all_medium"]["median_ms"],
        "repack_s_ms": s_cases["repack_all_medium"]["median_ms"],
        "repack_speedup": s_cases["repack_all_medium"]["median_ms"] / b_cases["repack_all_medium"]["median_ms"],
        "repack_b_rss": b_cases["repack_all_medium"]["peak_rss_mib"],
        "repack_s_rss": s_cases["repack_all_medium"]["peak_rss_mib"],
        "repack_rss_ratio": s_cases["repack_all_medium"]["peak_rss_mib"] / b_cases["repack_all_medium"]["peak_rss_mib"],
        "ranked": ranked,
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
        for mult, a in [(1.28, 0.14), (1.14, 0.24)]:
            rp = skia.Paint(AntiAlias=True, Color=C_CRIMSON)
            rp.setAlphaf(a)
            canvas.drawPath(make_droplet_path(cx, cy, radius * mult, stretch), rp)
    path = make_droplet_path(cx, cy, radius, stretch)
    sh = skia.Paint(AntiAlias=True, Color=skia.Color(80, 5, 18, 70))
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

    spec = skia.Paint(AntiAlias=True, Color=skia.Color(255, 228, 232, 180))
    spec.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, max(1.5, radius * 0.03)))
    canvas.save()
    canvas.clipPath(path, doAntiAlias=True)
    canvas.drawOval(skia.Rect.MakeXYWH(cx - radius * 0.52, cy - radius * 0.25, radius * 0.32, radius * 0.60), spec)
    canvas.restore()


def draw_paper_grid(canvas: skia.Canvas) -> None:
    canvas.clear(C_PAPER)
    p = skia.Paint(AntiAlias=False, Color=C_PAPER_LINE, StrokeWidth=1.0)
    p.setAlphaf(0.45)
    for x in range(0, W, 96):
        canvas.drawLine(x, 0, x, H, p)
    for y in range(0, H, 96):
        canvas.drawLine(0, y, W, y, p)


# ---------------------------------------------------------------------------
# Scene 1 (0.0 - 3.2s): Cold Open Deadpan Premise + Blood Drop Wipe
# ---------------------------------------------------------------------------

def draw_scene_1_cold_open(canvas: skia.Canvas, t: float, f: Fonts, facts: dict[str, object]) -> None:
    draw_paper_grid(canvas)

    # Line 1 slams in at 0.0s
    a1 = ease_out_cubic(t / 0.25)
    y1 = 385.0 + 26.0 * (1.0 - a1)
    draw_text(canvas, "Nobody asked for Git", W * 0.5, y1, f.make("black", 104), C_INK, align="center", alpha=a1)
    draw_text(canvas, "rewritten in Blood.", W * 0.5, y1 + 114, f.make("black", 104), C_CRIMSON, align="center", alpha=a1)

    # Line 2 comedic beat at 1.0s
    if t >= 1.0:
        lt = (t - 1.0) / 0.28
        e2 = ease_out_back(lt)
        canvas.save()
        canvas.translate(W * 0.5, 650.0)
        sc = 0.86 + 0.14 * e2
        canvas.scale(sc, sc)
        draw_text(canvas, "Especially not Linus.", 0, 0, f.make("black", 76), C_INK, align="center", alpha=clamp(lt))
        canvas.restore()

        sub_a = clamp((t - 1.22) / 0.25)
        draw_text(
            canvas,
            f"Stock Git 2.56.1:  21 years of C  ·  {facts['stock_bin_mb']:.1f} MB installed  ·  152 commands",
            W * 0.5,
            738.0,
            f.make("mono_med", 28),
            C_SUB_PAPER,
            align="center",
            alpha=sub_a,
        )

    # Falling glossy blood drop hits at 2.05s and splatters crimson wipe into "We did it anyway."
    if 1.72 <= t < 2.12:
        dt = (t - 1.72) / 0.40
        dy = -80.0 + (540.0 + 80.0) * (dt ** 2.2)
        draw_glossy_droplet(canvas, W * 0.5, dy, 46.0, stretch=1.35)

    if t >= 2.05:
        wt = clamp((t - 2.05) / 0.48)
        rad = 46.0 + 1500.0 * ease_in_out_cubic(wt)
        # Micro shake right on impact
        shake_x = math.sin((t - 2.05) * 90.0) * 10.0 * clamp(1.0 - (t - 2.05) / 0.25)
        shake_y = math.cos((t - 2.05) * 75.0) * 8.0 * clamp(1.0 - (t - 2.05) / 0.25)
        canvas.save()
        canvas.translate(shake_x, shake_y)
        # Crimson liquid circle expanding with splatter droplets ahead of edge
        canvas.drawCircle(W * 0.5, H * 0.5, rad, skia.Paint(AntiAlias=True, Color=C_CRIMSON))
        rng = np.random.default_rng(11)
        for k in range(20):
            ang = rng.uniform(0, 2 * math.pi)
            d = rad * rng.uniform(0.92, 1.18)
            r_dot = rng.uniform(14.0, 42.0) * (1.0 - wt * 0.5)
            canvas.drawCircle(W * 0.5 + math.cos(ang) * d, H * 0.5 + math.sin(ang) * d, r_dot, skia.Paint(AntiAlias=True, Color=C_CRIMSON))
        if t >= 2.24:
            ta = ease_out_back((t - 2.24) / 0.30)
            canvas.save()
            canvas.translate(W * 0.5, H * 0.5 + 24)
            s = 0.8 + 0.2 * ta
            canvas.scale(s, s)
            draw_text(canvas, "We did it anyway.", 0, 0, f.make("black", 128), C_WHITE, align="center")
            canvas.restore()
        canvas.restore()


# ---------------------------------------------------------------------------
# Scene 2 (3.2 - 7.8s): GIT vs GIT Split-Screen Drag Race (repack -a -d)
# ---------------------------------------------------------------------------

def draw_scene_2_drag_race(canvas: skia.Canvas, t: float, f: Fonts, facts: dict[str, object]) -> None:
    """local t: 0..4.6s. Race plays out from t=0.35s to t=3.65s (representing 0..58.42 ms)."""
    canvas.clear(C_INK)

    b_ms = float(facts["repack_b_ms"])  # 20.24
    s_ms = float(facts["repack_s_ms"])  # 58.42
    b_rss = float(facts["repack_b_rss"])  # 5.2
    s_rss = float(facts["repack_s_rss"])  # 20.0
    speedup = float(facts["repack_speedup"])  # 2.89
    rss_ratio = float(facts["repack_rss_ratio"])  # 3.85

    race_dur = 3.25
    race_frac = clamp((t - 0.35) / race_dur)
    sim_ms = race_frac * s_ms

    stock_prog = clamp(sim_ms / s_ms)
    blood_prog = clamp(sim_ms / b_ms)
    blood_done = sim_ms >= b_ms
    stock_done = sim_ms >= s_ms

    # Top bar header
    canvas.drawRect(skia.Rect.MakeXYWH(0, 0, W, 118), skia.Paint(Color=skia.Color(11, 13, 16)))
    draw_text(canvas, "GIT vs GIT  ·  LIVE BENCHMARK RACE", 64, 52, f.make("bold", 26), C_MUTED)
    draw_text(canvas, "$ git repack -a -d   (2,280 objects · 18.3 MB)", 64, 94, f.make("mono_med", 30), C_WHITE)

    # Digital stopwatch top-right
    sw_rect = skia.Rect.MakeXYWH(W - 380, 22, 316, 74)
    canvas.drawRoundRect(sw_rect, 14, 14, skia.Paint(AntiAlias=True, Color=C_CRIMSON if blood_done and not stock_done else C_BAR))
    draw_text(canvas, f"{sim_ms:5.2f} ms", sw_rect.centerX(), 74, f.make("mono_med", 42), C_WHITE, align="center")

    # Left Lane: Stock Git 2.56.1 (C)
    left_card = skia.Rect.MakeXYWH(52, 148, 882, 760)
    canvas.drawRoundRect(left_card, 22, 22, skia.Paint(AntiAlias=True, Color=C_SLATE))
    # Header pill
    canvas.drawRoundRect(skia.Rect.MakeXYWH(84, 182, 326, 46), 10, 10, skia.Paint(AntiAlias=True, Color=C_GIT_ORANGE))
    draw_text(canvas, "STOCK GIT 2.56.1 · C", 247, 214, f.make("bold", 24), C_WHITE, align="center")
    draw_text(canvas, "22.1 MB installed", 900, 214, f.make("mono", 24), C_MUTED, align="right")

    # Stock progress bar
    pbar_l = skia.Rect.MakeXYWH(84, 272, 818, 66)
    canvas.drawRoundRect(pbar_l, 14, 14, skia.Paint(AntiAlias=True, Color=C_INK))
    if stock_prog > 0.005:
        canvas.drawRoundRect(
            skia.Rect.MakeXYWH(84, 272, max(24, 818 * stock_prog), 66),
            14,
            14,
            skia.Paint(AntiAlias=True, Color=C_GIT_ORANGE),
        )
    draw_text(canvas, f"{int(stock_prog * 100):3d}%", 493, 318, f.make("mono_med", 34), C_WHITE, align="center")

    # Stock RAM meter
    cur_s_rss = s_rss * ease_out_cubic(stock_prog)
    draw_text(canvas, f"PEAK RAM:  {cur_s_rss:4.1f} MiB", 84, 404, f.make("mono_med", 30), C_AMBER if cur_s_rss > 10 else C_MUTED)
    ram_l = skia.Rect.MakeXYWH(84, 424, 818, 28)
    canvas.drawRoundRect(ram_l, 8, 8, skia.Paint(AntiAlias=True, Color=C_INK))
    canvas.drawRoundRect(skia.Rect.MakeXYWH(84, 424, max(10, 818 * (cur_s_rss / 22.0)), 28), 8, 8, skia.Paint(AntiAlias=True, Color=C_AMBER))

    # Stock terminal log lines (chugging)
    s_logs = [
        (0.05, "Enumerating objects: 2280..."),
        (0.28, "Counting objects: 64% (1459/2280)..."),
        (0.55, "Compressing objects: 78% (allocating 20 MiB)..."),
        (0.82, "Writing objects: 94% (almost there)..."),
    ]
    sy = 520.0
    for thresh, line in s_logs:
        if stock_prog >= thresh:
            draw_text(canvas, line, 84, sy, f.make("mono", 25), C_MUTED)
            sy += 48.0

    if stock_done:
        badge = skia.Rect.MakeXYWH(84, 770, 818, 96)
        canvas.drawRoundRect(badge, 16, 16, skia.Paint(AntiAlias=True, Color=skia.Color(52, 57, 66)))
        draw_text(canvas, f"FINALLY  ·  {s_ms:.2f} ms  ·  {speedup:.2f}x slower", badge.centerX(), 832, f.make("black", 36), C_MUTED, align="center")

    # Right Lane: Bleed-Git (Pure Blood)
    right_card = skia.Rect.MakeXYWH(986, 148, 882, 760)
    canvas.drawRoundRect(right_card, 22, 22, skia.Paint(AntiAlias=True, Color=skia.Color(24, 15, 18)))
    border_r = skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=3.0, Color=C_CRIMSON)
    canvas.drawRoundRect(right_card, 22, 22, border_r)

    canvas.drawRoundRect(skia.Rect.MakeXYWH(1018, 182, 344, 46), 10, 10, skia.Paint(AntiAlias=True, Color=C_CRIMSON))
    draw_text(canvas, "BLEED-GIT · PURE BLOOD", 1190, 214, f.make("bold", 24), C_WHITE, align="center")
    draw_text(canvas, "3.88 MB binary", 1836, 214, f.make("mono", 24), skia.Color(255, 165, 176), align="right")

    # Blood progress bar
    pbar_r = skia.Rect.MakeXYWH(1018, 272, 818, 66)
    canvas.drawRoundRect(pbar_r, 14, 14, skia.Paint(AntiAlias=True, Color=C_INK))
    if blood_prog > 0.005:
        sh_bar = skia.GradientShader.MakeLinear(points=[(1018, 272), (1836, 272)], colors=[C_CRIMSON, C_CRIMSON_HI])
        canvas.drawRoundRect(
            skia.Rect.MakeXYWH(1018, 272, max(24, 818 * blood_prog), 66),
            14,
            14,
            skia.Paint(AntiAlias=True, Shader=sh_bar),
        )
    draw_text(canvas, "100%  DONE" if blood_done else f"{int(blood_prog * 100):3d}%", 1427, 318, f.make("mono_med", 34), C_WHITE, align="center")

    # Blood RAM meter
    cur_b_rss = b_rss * ease_out_cubic(blood_prog)
    draw_text(canvas, f"PEAK RAM:  {cur_b_rss:4.1f} MiB", 1018, 404, f.make("mono_med", 30), C_GREEN)
    ram_r = skia.Rect.MakeXYWH(1018, 424, 818, 28)
    canvas.drawRoundRect(ram_r, 8, 8, skia.Paint(AntiAlias=True, Color=C_INK))
    canvas.drawRoundRect(skia.Rect.MakeXYWH(1018, 424, max(10, 818 * (cur_b_rss / 22.0)), 28), 8, 8, skia.Paint(AntiAlias=True, Color=C_GREEN))

    # Blood finish banner + hilarious deadpan waiting commentary while C is still chugging!
    if blood_done:
        done_t = t - (0.35 + race_dur * (b_ms / s_ms))
        pop = ease_out_back(done_t / 0.28)
        badge_r = skia.Rect.MakeXYWH(1018, 770, 818, 96)
        canvas.drawRoundRect(badge_r, 16, 16, skia.Paint(AntiAlias=True, Color=C_CRIMSON))
        draw_text(canvas, f"WINNER  ·  {b_ms:.2f} ms  ·  {b_rss:.1f} MiB RAM", badge_r.centerX(), 832, f.make("black", 36 * min(1.03, 0.9 + 0.1 * pop)), C_WHITE, align="center")

        # Splash particles burst right when Bleed-Git finishes
        if done_t < 0.75:
            st = done_t / 0.75
            rng = np.random.default_rng(77)
            for k in range(18):
                ang = rng.uniform(0, 2 * math.pi)
                spd = rng.uniform(120, 420)
                px = 1820 + math.cos(ang) * spd * st
                py = 305 + math.sin(ang) * spd * st
                rp = skia.Paint(AntiAlias=True, Color=C_CRIMSON_HI)
                rp.setAlphaf(clamp(1.0 - st))
                canvas.drawCircle(px, py, rng.uniform(5, 13) * (1.0 - st * 0.5), rp)

        # Comedic idle status messages while Stock Git is still running!
        jokes = [
            (0.08, C_GREEN, "✓ pack v2 + idx v2 written in 20.24 ms"),
            (0.55, C_WHITE, "> done. waiting on C Git..."),
            (1.15, C_WHITE, "> still waiting... brewed an espresso"),
            (1.75, C_CRIMSON_HI, "> ran stock `git fsck --full --strict` (PASS)"),
            (2.25, C_MUTED, "> seriously, C is STILL repacking?"),
        ]
        by = 520.0
        for jt, col, msg in jokes:
            if done_t >= jt:
                a = clamp((done_t - jt) / 0.18)
                draw_text(canvas, msg, 1018, by, f.make("mono_med", 26), col, alpha=a)
                by += 48.0

    # Bottom punchline strip
    canvas.drawRect(skia.Rect.MakeXYWH(0, 944, W, 136), skia.Paint(Color=C_CRIMSON))
    draw_text(
        canvas,
        f"Same packfile. Same fsck. {speedup:.2f}x faster · {rss_ratio:.1f}x less RAM.",
        W * 0.5,
        1030,
        f.make("black", 52),
        C_WHITE,
        align="center",
    )


# ---------------------------------------------------------------------------
# Scene 3 (7.8 - 11.8s): Blood-Fed Git Commit Graph (git log --graph)
# ---------------------------------------------------------------------------

GRAPH_NODES = [
    # (time_frac, lane_x, y, tag, desc)
    (0.05, 120, 875, "U1–U3", "pure-Blood SHA-1 + zlib"),
    (0.20, 120, 745, "U5–U7", "index v2 · Myers diff · log"),
    (0.34, 230, 625, "feat/pack", "pack v2 + OFS/REF deltas"),
    (0.48, 120, 505, "U10–U11", "git:// daemon + smart HTTP v2"),
    (0.62, 230, 385, "feat/u13", "SHA-256 · reftable · MIDX"),
    (0.76, 120, 265, "U12–U16", "3-way merge · rebase · blame"),
    (0.88, 120, 145, "HEAD -> v0.1.0", "3.88 MB binary · 0 C · 0 FFI"),
]


def draw_scene_3_commit_graph(canvas: skia.Canvas, t: float, f: Fonts) -> None:
    """local t: 0..4.0s: Arterial crimson blood pumping up an animated Git commit/merge graph."""
    draw_paper_grid(canvas)

    prog = ease_in_out_cubic(t / 3.25)

    # Main branch line (bottom -> top) + feature branch forks/merges (tight left lanes, zero text overlap)
    main_path = skia.Path()
    main_path.moveTo(120, 915)
    main_path.lineTo(120, 145)

    branch_1 = skia.Path()
    branch_1.moveTo(120, 745)
    branch_1.cubicTo(120, 685, 230, 685, 230, 625)
    branch_1.cubicTo(230, 565, 120, 565, 120, 505)

    branch_2 = skia.Path()
    branch_2.moveTo(120, 505)
    branch_2.cubicTo(120, 445, 230, 445, 230, 385)
    branch_2.cubicTo(230, 325, 120, 325, 120, 265)

    # Base muted ink rails
    p_rail = skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=13.0, StrokeCap=skia.Paint.kRound_Cap, Color=C_PAPER_LINE)
    for bp in (main_path, branch_1, branch_2):
        canvas.drawPath(bp, p_rail)

    # Animated crimson blood rising up the graph clipped to current blood level y_blood!
    y_blood = 915.0 - (915.0 - 115.0) * prog
    canvas.save()
    canvas.clipRect(skia.Rect.MakeXYWH(0, y_blood, 1180, H - y_blood))

    p_blood = skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=13.0, StrokeCap=skia.Paint.kRound_Cap, Color=C_CRIMSON)
    dash = skia.DashPathEffect.Make([32.0, 68.0], t * 380.0)
    p_pulse = skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=6.0, StrokeCap=skia.Paint.kRound_Cap, Color=C_CRIMSON_HI, PathEffect=dash)
    for bp in (main_path, branch_1, branch_2):
        canvas.drawPath(bp, p_blood)
        canvas.drawPath(bp, p_pulse)
    canvas.restore()

    # Commit nodes bursting crimson as blood reaches them
    for nf, nx, ny, tag, desc in GRAPH_NODES:
        lit = prog >= nf
        local_pop = ease_out_back((prog - nf) / 0.12) if lit else 0.0
        r = 21.0 + (9.0 * local_pop if lit else 0.0)
        if lit:
            halo = skia.Paint(AntiAlias=True, Color=C_CRIMSON)
            halo.setAlphaf(0.22)
            canvas.drawCircle(nx, ny, r * 1.65, halo)
        canvas.drawCircle(nx, ny, r, skia.Paint(AntiAlias=True, Color=C_CRIMSON if lit else C_PAPER_LINE))
        canvas.drawCircle(nx, ny, r * 0.42, skia.Paint(AntiAlias=True, Color=C_WHITE if lit else C_PAPER))

        if lit:
            a = clamp((prog - nf) / 0.08)
            tx = 296.0
            # Subtle connector ticks from node to aligned label column
            cp = skia.Paint(AntiAlias=True, Color=C_PAPER_LINE, StrokeWidth=2.5)
            cp.setAlphaf(a)
            canvas.drawLine(nx + r + 8.0, ny - 6.0, tx - 12.0, ny - 6.0, cp)
            tw = f.make("mono_med", 24).measureText(tag) + 28
            canvas.drawRoundRect(skia.Rect.MakeXYWH(tx, ny - 26, tw, 40), 9, 9, skia.Paint(AntiAlias=True, Color=C_CRIMSON if "HEAD" in tag else C_INK))
            draw_text(canvas, tag, tx + 14, ny + 2, f.make("mono_med", 24), C_WHITE, alpha=a)
            draw_text(canvas, desc, tx + tw + 18, ny + 2, f.make("bold", 29), C_INK, alpha=a)

    # Right side: Big deadpan stats card
    card = skia.Rect.MakeXYWH(1210, 120, 634, 728)
    canvas.drawRoundRect(card, 26, 26, skia.Paint(AntiAlias=True, Color=C_INK))
    draw_text(canvas, "PURE BLOOD REWRITE", 1260, 188, f.make("mono_med", 24), C_CRIMSON_HI)

    cmds = max(1, int(round(1 + prog * 141)))
    files = max(1, int(round(1 + prog * 195)))
    draw_text(canvas, f"{cmds}", 1260, 326, f.make("black", 122), C_WHITE)
    draw_text(canvas, "Git commands implemented", 1260, 372, f.make("bold", 30), C_MUTED)
    draw_text(canvas, "+ 6 partial · 4 deferred", 1260, 408, f.make("mono", 22), C_MUTED)

    draw_text(canvas, f"{files}", 1260, 548, f.make("black", 112), C_CRIMSON_HI)
    draw_text(canvas, ".blood files · 44,464 lines", 1260, 592, f.make("bold", 30), C_MUTED)

    draw_text(canvas, "0", 1260, 738, f.make("black", 116), C_GREEN)
    draw_text(canvas, "lines of C · 0 FFI · 0 shims", 1260, 782, f.make("bold", 30), C_WHITE)

    # Bottom deadpan punchline
    draw_text(canvas, "Not a wrapper. Not libgit2. Not sorry.", W * 0.5, 1004, f.make("black", 62), C_INK, align="center")


# ---------------------------------------------------------------------------
# Scene 4 (11.8 - 15.8s): Fight-Night Scorecard — STOCK GIT 0 vs 21 BLEED-GIT
# ---------------------------------------------------------------------------

def draw_scene_4_scorecard(canvas: skia.Canvas, t: float, f: Fonts, facts: dict[str, object]) -> None:
    """local t: 0..4.0s: Boxing/fight-night scorecard stamping all 21 benchmark wins."""
    canvas.clear(C_INK)

    ranked = facts["ranked"]
    assert isinstance(ranked, list)

    # Crimson header banner
    canvas.drawRect(skia.Rect.MakeXYWH(0, 0, W, 178), skia.Paint(Color=C_CRIMSON))
    draw_text(canvas, "GIT (C)   vs   GIT (BLOOD)", 76, 82, f.make("black", 66), C_WHITE)
    draw_text(canvas, "21 BENCHMARK ROUNDS  ·  WALL TIME + PEAK RAM  ·  ZERO WAIVERS", 76, 134, f.make("mono_med", 26), skia.Color(255, 220, 225))

    # Score counter top-right
    prog = clamp((t - 0.12) / 2.2)
    wins = min(21, int(round(prog * 21)))
    draw_text(canvas, "STOCK", 1470, 56, f.make("mono_med", 24), skia.Color(255, 210, 218), align="center")
    draw_text(canvas, "0", 1470, 146, f.make("black", 96), skia.Color(255, 210, 218), align="center")
    draw_text(canvas, "—", 1595, 136, f.make("black", 72), C_WHITE, align="center")
    draw_text(canvas, "BLEED-GIT", 1740, 56, f.make("mono_med", 24), C_WHITE, align="center")
    draw_text(canvas, f"{wins}", 1740, 146, f.make("black", 96), C_WHITE, align="center")

    # 14 marquee rounds in 2 clean columns (7 per column) + summary banner for all 21
    shown = ranked[:14]
    for idx, row in enumerate(shown):
        col_idx = idx // 7
        row_idx = idx % 7
        rx = 76.0 + col_idx * 912.0
        ry = 224.0 + row_idx * 94.0
        reveal_t = 0.10 + idx * 0.12
        if t < reveal_t:
            continue
        a = ease_out_cubic((t - reveal_t) / 0.16)
        rect = skia.Rect.MakeXYWH(rx, ry, 864.0, 78.0)
        canvas.drawRoundRect(rect, 14, 14, skia.Paint(AntiAlias=True, Color=C_SLATE))

        # Round number
        draw_text(canvas, f"R{idx + 1:02d}", rx + 24, ry + 49, f.make("mono_med", 24), C_MUTED, alpha=a)
        draw_text(canvas, str(row["label"]), rx + 96, ry + 49, f.make("bold", 29), C_WHITE, alpha=a)

        # Speedup + RAM
        draw_text(canvas, f"{row['ratio']:.2f}x", rx + 690, ry + 49, f.make("mono_med", 30), C_CRIMSON_HI, align="right", alpha=a)
        draw_text(canvas, f"{row['b_rss']:.1f}M", rx + 778, ry + 49, f.make("mono", 24), C_GREEN, align="right", alpha=a)

        # Crimson W stamp
        stamp = skia.Rect.MakeXYWH(rx + 800, ry + 18, 44, 42)
        canvas.drawRoundRect(stamp, 9, 9, skia.Paint(AntiAlias=True, Color=C_CRIMSON))
        draw_text(canvas, "W", stamp.centerX(), ry + 49, f.make("black", 28), C_WHITE, align="center", alpha=a)

    # Bottom summary strip
    if t >= 1.9:
        sa = ease_out_cubic((t - 1.9) / 0.25)
        bar = skia.Rect.MakeXYWH(76, 906, W - 152, 92)
        canvas.drawRoundRect(bar, 16, 16, skia.Paint(AntiAlias=True, Color=skia.Color(28, 16, 20)))
        canvas.drawRoundRect(bar, 16, 16, skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=2.5, Color=C_CRIMSON))
        draw_text(
            canvas,
            f"ALL 21 / 21 CASES WON   ·   {facts['time_ratio']:.2f}x faster aggregate   ·   {facts['rss_ratio']:.2f}x lower avg RAM",
            W * 0.5,
            964,
            f.make("black", 36),
            C_WHITE,
            align="center",
            alpha=sa,
        )

    draw_text(
        canvas,
        "Apple M1 Max, macOS arm64, 29 Dec 2026 · 5 measured runs after 1 warmup · 174 Blood tests + 0 lint warnings.",
        W * 0.5,
        1044,
        f.make("mono", 22),
        C_MUTED,
        align="center",
    )


# ---------------------------------------------------------------------------
# Scene 5 (15.8 - 18.8s): The Deadpan HTTPS Self-Roast
# ---------------------------------------------------------------------------

def draw_scene_5_honesty_joke(canvas: skia.Canvas, t: float, f: Fonts) -> None:
    """local t: 0..3.0s: Deadpan pause + giant crimson rubber stamp [ NO. ]."""
    draw_paper_grid(canvas)

    # Question appears cleanly at t=0
    qa = ease_out_cubic(t / 0.22)
    draw_text(canvas, "“Sick. Can it clone GitHub", W * 0.5, 310, f.make("black", 88), C_INK, align="center", alpha=qa)
    draw_text(canvas, "over HTTPS?”", W * 0.5, 412, f.make("black", 88), C_INK, align="center", alpha=qa)

    # 0.78s comedic beat -> MASSIVE crimson rubber stamp slams down with micro-shake!
    if t >= 0.78:
        st = t - 0.78
        slam = clamp(st / 0.14)
        sc = 2.15 - 1.15 * ease_out_cubic(slam)
        if slam >= 1.0:
            sc = 1.0
        shake = math.sin(st * 110.0) * 14.0 * clamp(1.0 - st / 0.22)

        canvas.save()
        canvas.translate(W * 0.5 + shake, 608.0 + shake * 0.5)
        canvas.rotate(-7.5)
        canvas.scale(sc, sc)

        # Heavy rubber stamp frame
        box = skia.Rect.MakeXYWH(-235, -112, 470, 224)
        canvas.drawRoundRect(box, 20, 20, skia.Paint(AntiAlias=True, Color=skia.Color(200, 16, 46, 22)))
        canvas.drawRoundRect(box, 20, 20, skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=16.0, Color=C_CRIMSON))
        draw_text(canvas, "NO.", 0, 62, f.make("black", 184), C_CRIMSON, align="center")
        canvas.restore()

    # Deadpan explanation fades in underneath
    if t >= 1.18:
        ea = ease_out_cubic((t - 1.18) / 0.30)
        draw_text(
            canvas,
            "Blood 0.0.23 has no TLS 1.3 yet — so we refuse HTTPS instead of faking it.",
            W * 0.5,
            846,
            f.make("bold", 38),
            C_INK,
            align="center",
            alpha=ea,
        )
        draw_text(
            canvas,
            "Local, git://, and smart HTTP work end-to-end.  Stock `git fsck --full --strict`: clean.",
            W * 0.5,
            906,
            f.make("mono_med", 28),
            C_SUB_PAPER,
            align="center",
            alpha=ea,
        )


# ---------------------------------------------------------------------------
# Scene 6 (18.8 - 22.0s): Blood-Splatter Finale with Git-Branch Blood Emblem
# ---------------------------------------------------------------------------

def draw_git_blood_emblem(canvas: skia.Canvas, cx: float, cy: float, scale: float) -> None:
    if scale <= 0.01:
        return
    canvas.save()
    canvas.translate(cx, cy)
    canvas.scale(scale, scale)

    # Glossy crimson blood droplet housing a crisp white Git branch fork icon!
    draw_glossy_droplet(canvas, 0, 0, 68.0, stretch=1.08)

    # White Git fork inside droplet
    p = skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=7.5, StrokeCap=skia.Paint.kRound_Cap, Color=C_WHITE)
    canvas.drawLine(-16, 36, -16, -24, p)
    fork = skia.Path()
    fork.moveTo(-16, 16)
    fork.cubicTo(-16, -4, 20, 4, 20, -18)
    canvas.drawPath(fork, p)
    for nx, ny in [(-16, 36), (-16, -24), (20, -18)]:
        canvas.drawCircle(nx, ny, 9.0, skia.Paint(AntiAlias=True, Color=C_WHITE))
        canvas.drawCircle(nx, ny, 4.0, skia.Paint(AntiAlias=True, Color=C_CRIMSON))

    canvas.restore()


def draw_scene_6_finale(canvas: skia.Canvas, t: float, f: Fonts, facts: dict[str, object]) -> None:
    """local t: 0..3.2s: Blood splatter burst (clears before poster frame) + Bleed-Git lockup."""
    draw_paper_grid(canvas)

    # Blood droplets bursting from bottom (fully faded out by t = 2.0s so poster at t = 2.7s is spotless!)
    if t < 2.05:
        rng = np.random.default_rng(2027)
        for k in range(30):
            x0 = W * 0.5 + rng.uniform(-580, 580)
            vx = rng.uniform(-220, 220)
            vy = -rng.uniform(460, 1220)
            rad = rng.uniform(7.0, 24.0)
            delay = rng.uniform(0.0, 0.22)
            pt = max(0.0, t - delay)
            if pt <= 0.0:
                continue
            px = x0 + vx * pt
            py = H + 30.0 + vy * pt + 1020.0 * (pt ** 2)
            alpha = clamp(1.0 - max(0.0, t - 1.0) / 0.95)
            if py < H + 70 and alpha > 0.01:
                vel_y = vy + 2040.0 * pt
                p = skia.Paint(AntiAlias=True, Color=C_CRIMSON if k % 3 != 0 else C_CRIMSON_HI)
                p.setAlphaf(alpha * 0.88)
                canvas.save()
                canvas.translate(px, py)
                canvas.rotate(math.degrees(math.atan2(vel_y, vx)) + 90.0)
                st = clamp(1.0 + abs(vel_y) / 900.0, 1.0, 2.2)
                canvas.drawOval(skia.Rect.MakeXYWH(-rad, -rad * st, rad * 2, rad * 2 * st), p)
                canvas.restore()

    # Emblem + wordmark slam in
    pop = ease_out_back(t / 0.42)
    draw_git_blood_emblem(canvas, W * 0.5, 250.0, clamp(pop, 0.0, 1.08))

    canvas.save()
    canvas.translate(W * 0.5, 535.0)
    sc = 0.74 + 0.26 * pop
    canvas.scale(sc, sc)
    draw_text(canvas, "Bleed-Git", 0, 52, f.make("black", 218), C_CRIMSON, align="center")
    canvas.restore()

    if t >= 0.34:
        a = ease_out_cubic((t - 0.34) / 0.36)
        draw_text(canvas, "Git, written in Blood.", W * 0.5, 700.0, f.make("black", 62), C_INK, align="center", alpha=a)

    if t >= 0.68:
        a = ease_out_cubic((t - 0.68) / 0.38)
        draw_text(
            canvas,
            f"{facts['blood_bin_mb']:.2f} MB binary  ·  21 / 21 benchmarks  ·  0 C shims  ·  MIT  ·  v0.1.0 Preview",
            W * 0.5,
            788.0,
            f.make("mono_med", 28),
            C_SUB_PAPER,
            align="center",
            alpha=a,
        )


# ---------------------------------------------------------------------------
# Procedural Stereo Audio (22.0s, 48kHz, original comedy timing + foley)
# ---------------------------------------------------------------------------

def synth_audio(wav_path: Path) -> None:
    sr = 48000
    n = int(sr * DURATION)
    left = np.zeros(n, dtype=np.float64)
    right = np.zeros(n, dtype=np.float64)
    t_all = np.arange(n, dtype=np.float64) / sr

    def add_tone(t0: float, dur: float, f0: float, f1: float, amp: float, pan: float = 0.0, kind: str = "sine") -> None:
        i0 = max(0, int(t0 * sr))
        i1 = min(n, int((t0 + dur) * sr))
        if i1 <= i0:
            return
        lt = np.arange(i1 - i0, dtype=np.float64) / sr
        env = np.exp(-lt / (dur * 0.28)) * np.minimum(1.0, lt / 0.004)
        freq = f0 + (f1 - f0) * (lt / dur)
        phase = 2.0 * math.pi * np.cumsum(freq) / sr
        if kind == "sine":
            sig = np.sin(phase) * env * amp
        elif kind == "tri":
            sig = (2.0 / math.pi) * np.arcsin(np.sin(phase)) * env * amp
        else:
            rng = np.random.default_rng(int(t0 * 1000) + 19)
            sig = rng.uniform(-1.0, 1.0, size=i1 - i0) * env * amp
        gl = math.cos((pan + 1.0) * math.pi * 0.25)
        gr = math.sin((pan + 1.0) * math.pi * 0.25)
        left[i0:i1] += sig * gl
        right[i0:i1] += sig * gr

    # Warm minimal rhythmic bass pulse — DUCKS TO SILENCE during the HTTPS comedic pause (15.8 - 16.58s)!
    pad = 0.08 * np.sin(2 * math.pi * 55.0 * t_all) + 0.045 * np.sin(2 * math.pi * 110.0 * t_all)
    pulse = 0.6 + 0.4 * np.sin(2 * math.pi * 2.2 * t_all)
    duck = np.where((t_all >= 15.78) & (t_all < 16.58), 0.04, 1.0)
    fade_out = np.clip((DURATION - t_all) / 1.4, 0.0, 1.0)
    left += pad * pulse * duck * fade_out
    right += pad * pulse * duck * fade_out

    # Scene 1: Line 1 hit, "Especially not Linus" rim-click, blood drop splash & crimson slam
    add_tone(0.03, 0.28, 120.0, 48.0, 0.42)
    add_tone(1.00, 0.16, 280.0, 140.0, 0.36)
    add_tone(2.05, 0.42, 190.0, 42.0, 0.68)
    add_tone(2.05, 0.20, 1600.0, 340.0, 0.26, kind="noise")

    # Scene 2: Drag race start beep, Bleed-Git victory chime at t=3.2+1.48=4.68s, idle typing clicks, Stock Git tired sigh at 6.8s
    add_tone(3.55, 0.18, 660.0, 660.0, 0.24)
    # Victory fanfare chord when Bleed-Git crosses 20.24ms!
    for fr in [330.0, 440.0, 554.37, 659.25]:
        add_tone(4.68, 0.55, fr, fr, 0.15, pan=0.35, kind="tri")
    add_tone(4.68, 0.25, 160.0, 55.0, 0.48, pan=0.35)
    # Casual typing clicks while waiting on C
    for kt in [5.23, 5.83, 6.43, 6.93]:
        add_tone(kt, 0.04, 1900.0, 900.0, 0.12, pan=0.3, kind="noise")
    # Comedic downward trombone-like "finally" sigh for Stock Git at 6.8s
    add_tone(6.80, 0.45, 220.0, 145.0, 0.26, pan=-0.4, kind="tri")

    # Scene 3: Commit graph blood pulses rising across 7 nodes (7.8 - 11.8s)
    add_tone(7.80, 0.30, 130.0, 52.0, 0.42)
    for k, (nf, *_rest) in enumerate(GRAPH_NODES):
        nt = 7.80 + nf * 3.25
        pitch = 220.0 * (2.0 ** (k / 10.0))
        add_tone(nt, 0.18, pitch * 0.8, pitch * 1.15, 0.20, pan=-0.25 + 0.08 * k)

    # Scene 4: Fight-night scorecard rapid stamps (11.8 - 15.8s)
    add_tone(11.80, 0.35, 150.0, 46.0, 0.55)
    for idx in range(14):
        rt = 11.90 + idx * 0.12
        add_tone(rt, 0.07, 320.0 + idx * 24.0, 150.0, 0.18, pan=-0.25 if idx < 7 else 0.25)
    # 21-0 knockout bell
    add_tone(13.70, 0.65, 880.0, 875.0, 0.18, kind="tri")

    # Scene 5: Deadpan silence -> dry tick -> GIANT [ NO. ] RUBBER STAMP SLAM at 15.8 + 0.78 = 16.58s!
    add_tone(15.82, 0.06, 900.0, 500.0, 0.16)
    add_tone(16.58, 0.55, 175.0, 36.0, 0.82)
    add_tone(16.58, 0.18, 2400.0, 280.0, 0.34, kind="noise")

    # Scene 6: Finale blood-splatter impact + warm crimson resolve (18.8 - 22.0s)
    add_tone(18.80, 1.4, 160.0, 42.0, 0.66)
    add_tone(18.80, 0.24, 2100.0, 340.0, 0.25, kind="noise")
    for freq, pan in [(110.0, 0.0), (220.0, -0.2), (329.63, 0.2), (440.0, 0.0)]:
        add_tone(18.85, 2.8, freq, freq, 0.13, pan=pan, kind="tri")

    stereo = np.stack([left, right], axis=1)
    peak = np.max(np.abs(stereo)) + 1e-9
    stereo = np.tanh(stereo / max(peak, 0.9) * 1.15) * 0.86
    pcm = (np.clip(stereo, -1.0, 1.0) * 32767.0).astype(np.int16)

    with wave.open(str(wav_path), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(pcm.tobytes())


def render() -> None:
    facts = load_facts()
    fonts = Fonts()
    OUT_MP4.parent.mkdir(parents=True, exist_ok=True)

    with tempfile.TemporaryDirectory(prefix="bleed-gitvsgit-") as td:
        wav_raw = Path(td) / "raw.wav"
        wav_norm = Path(td) / "norm.wav"
        synth_audio(wav_raw)
        subprocess.run(
            [
                "ffmpeg", "-y", "-v", "error", "-i", str(wav_raw),
                "-af", "loudnorm=I=-14:TP=-1.0:LRA=7",
                "-ar", "48000", "-ac", "2", str(wav_norm),
            ],
            check=True,
        )

        cmd = [
            "ffmpeg", "-y", "-v", "error",
            "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{W}x{H}", "-r", str(FPS),
            "-i", "-",
            "-i", str(wav_norm),
            "-c:v", "libx264", "-preset", "medium", "-crf", "17",
            "-pix_fmt", "yuv420p", "-profile:v", "high", "-level:v", "4.2",
            "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2",
            "-movflags", "+faststart",
            "-shortest",
            str(OUT_MP4),
        ]
        proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
        assert proc.stdin is not None

        info = skia.ImageInfo.Make(W, H, skia.ColorType.kRGBA_8888_ColorType, skia.AlphaType.kUnpremul_AlphaType)
        buf = np.zeros((H, W, 4), dtype=np.uint8)
        surface = skia.Surface.MakeRasterDirect(info, buf)
        canvas = surface.getCanvas()

        poster_frame = int(21.4 * FPS)  # Spotless finale frame with Git-blood emblem

        for frame_idx in range(TOTAL_FRAMES):
            t = frame_idx / FPS
            if t < 3.2:
                draw_scene_1_cold_open(canvas, t, fonts, facts)
            elif t < 7.8:
                draw_scene_2_drag_race(canvas, t - 3.2, fonts, facts)
            elif t < 11.8:
                draw_scene_3_commit_graph(canvas, t - 7.8, fonts)
            elif t < 15.8:
                draw_scene_4_scorecard(canvas, t - 11.8, fonts, facts)
            elif t < 18.8:
                draw_scene_5_honesty_joke(canvas, t - 15.8, fonts)
            else:
                draw_scene_6_finale(canvas, t - 18.8, fonts, facts)

            surface.flushAndSubmit()
            proc.stdin.write(buf.tobytes())

            if frame_idx == poster_frame:
                img = surface.makeImageSnapshot()
                data = img.encodeToData(skia.EncodedImageFormat.kJPEG, 92)
                OUT_POSTER.write_bytes(bytes(data))

        proc.stdin.close()
        rc = proc.wait()
        if rc != 0:
            raise RuntimeError(f"ffmpeg exited with {rc}")

    print(f"Rendered {OUT_MP4} ({OUT_MP4.stat().st_size:,} bytes)")
    print(f"Poster   {OUT_POSTER} ({OUT_POSTER.stat().st_size:,} bytes)")


if __name__ == "__main__":
    render()
