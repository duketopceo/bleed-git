#!/usr/bin/env python3
"""Render the 22-second Transfuse-style funny blood explainer for Bleed-Git (1920x1080, 60fps).

Clinical surgical mint (#d8eee5), glossy 3D arterial crimson blood (#c8102e),
tactile glass/IV visuals, step-by-step explainer pacing, and deadpan blood comedy:
  Scene 1 (0.0-3.2s):   Patient Diagnosis ("Git has run on C for 21 years. Time for a blood transfusion.") + bouncy blood-drop wipe
  Scene 2 (3.2-7.6s):   Step 1 Explainer — IV Blood Bag pumps pure Blood into Git while flushing orange C/malloc out the drain
  Scene 3 (7.6-12.4s):  Step 2 Explainer — 3 sloshing glass beakers (Binary Size 5.7x, Speed 2.89x, RAM 3.85x) + sweat drops on C Git
  Scene 4 (12.4-15.6s): Step 3 Proof — Stock `git fsck --full --strict` certifies [ BLOODWORK: CLEAN ]
  Scene 5 (15.6-18.8s): Side Effects — ECG monitor flatlines ("Can it clone GitHub over HTTPS?" -> [ NO. ] + honest TLS 1.3 label)
  Scene 6 (18.8-22.0s): Heartbeat restart + blood splatter finale with glossy Git-in-Blood droplet emblem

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

# Surgical Mint + Glossy Arterial Crimson Palette (Transfuse-grade tactile polish)
C_MINT = skia.Color(216, 238, 229)        # #d8eee5 clinical surgical mint
C_MINT_GRID = skia.Color(194, 222, 211)   # #c2ded3 subtle lab grid
C_MINT_CARD = skia.Color(238, 249, 244)   # #eef9f4 crisp bright glass card
C_GLASS = skia.Color(246, 253, 250)       # #f6fdfa beaker glass fill
C_GLASS_EDGE = skia.Color(150, 186, 173)  # #96baad beaker glass outline
C_CRIMSON = skia.Color(200, 16, 46)       # #c8102e arterial blood
C_CRIMSON_HI = skia.Color(255, 58, 86)    # #ff3a56 glossy highlight
C_CRIMSON_DARK = skia.Color(122, 7, 27)   # #7a071b deep vein crimson
C_C_ORANGE = skia.Color(238, 92, 48)      # #ee5c30 old C-Git orange
C_C_ORANGE_DK = skia.Color(186, 56, 22)   # #ba3816 deeper orange
C_INK = skia.Color(15, 22, 20)            # #0f1614 deep surgical ink
C_INK_SUB = skia.Color(62, 86, 78)        # #3e564e calm sage body ink
C_TERM_BG = skia.Color(16, 20, 23)        # #101417 monitor / terminal dark
C_TERM_BAR = skia.Color(28, 34, 39)       # #1c2227 terminal header
C_WHITE = skia.Color(251, 252, 250)       # #fbfcfa crisp white
C_MUTED = skia.Color(142, 156, 162)       # #8e9ca2 muted monitor text
C_GREEN = skia.Color(52, 211, 128)        # #34d380 lab clean green
C_GREEN_DK = skia.Color(16, 128, 72)      # #108048 stamp dark green
C_AMBER = skia.Color(251, 191, 36)        # #fbbf24 warning amber
C_SWEAT = skia.Color(96, 184, 245)        # #60b8f5 comical sweat drop blue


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
        "bin_ratio": s_bin / b_bin,
        "time_ratio": s_tot / b_tot,
        "rss_ratio": s_rss_avg / b_rss_avg,
        "repack_b_ms": b_cases["repack_all_medium"]["median_ms"],
        "repack_s_ms": s_cases["repack_all_medium"]["median_ms"],
        "repack_speedup": s_cases["repack_all_medium"]["median_ms"] / b_cases["repack_all_medium"]["median_ms"],
        "repack_b_rss": b_cases["repack_all_medium"]["peak_rss_mib"],
        "repack_s_rss": s_cases["repack_all_medium"]["peak_rss_mib"],
        "repack_rss_ratio": s_cases["repack_all_medium"]["peak_rss_mib"] / b_cases["repack_all_medium"]["peak_rss_mib"],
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


def draw_mint_bg(canvas: skia.Canvas) -> None:
    canvas.clear(C_MINT)
    # Soft studio radial glow + delicate clinical grid
    glow = skia.GradientShader.MakeRadial(
        center=(W * 0.5, H * 0.42),
        radius=980.0,
        colors=[skia.Color(240, 251, 246, 175), skia.Color(216, 238, 229, 0)],
    )
    canvas.drawRect(skia.Rect.MakeWH(W, H), skia.Paint(Shader=glow))
    gp = skia.Paint(AntiAlias=False, Color=C_MINT_GRID, StrokeWidth=1.0)
    gp.setAlphaf(0.42)
    for x in range(0, W, 96):
        canvas.drawLine(x, 0, x, H, gp)
    for y in range(0, H, 96):
        canvas.drawLine(0, y, W, y, gp)


def draw_pill(
    canvas: skia.Canvas,
    cx: float,
    cy: float,
    text: str,
    font: skia.Font,
    bg: int,
    fg: int,
    pad_x: float = 28.0,
    h: float = 52.0,
    alpha: float = 1.0,
) -> None:
    tw = font.measureText(text)
    w = tw + pad_x * 2.0
    p = skia.Paint(AntiAlias=True, Color=bg)
    if alpha < 1.0:
        p.setAlphaf(clamp(alpha))
    canvas.drawRoundRect(skia.Rect.MakeXYWH(cx - w * 0.5, cy - h * 0.5, w, h), h * 0.5, h * 0.5, p)
    draw_text(canvas, text, cx, cy + font.getSize() * 0.35, font, fg, align="center", alpha=alpha)


def make_droplet_path(cx: float, cy: float, radius: float, stretch_y: float = 1.0, stretch_x: float = 1.0) -> skia.Path:
    rx = radius * stretch_x
    ry = radius * stretch_y
    top_y = cy - ry * 1.65
    bot_y = cy + ry * 0.95
    path = skia.Path()
    path.moveTo(cx, top_y)
    path.cubicTo(cx + rx * 0.48, cy - ry * 0.72, cx + rx * 1.10, cy - ry * 0.05, cx + rx * 0.98, cy + ry * 0.40)
    path.cubicTo(cx + rx * 0.85, cy + ry * 0.92, cx + rx * 0.40, bot_y, cx, bot_y)
    path.cubicTo(cx - rx * 0.40, bot_y, cx - rx * 0.85, cy + ry * 0.92, cx - rx * 0.98, cy + ry * 0.40)
    path.cubicTo(cx - rx * 1.10, cy - ry * 0.05, cx - rx * 0.48, cy - ry * 0.72, cx, top_y)
    path.close()
    return path


def draw_glossy_droplet(
    canvas: skia.Canvas,
    cx: float,
    cy: float,
    radius: float,
    stretch_y: float = 1.0,
    stretch_x: float = 1.0,
    rings: bool = False,
    color_hi: int = C_CRIMSON_HI,
    color_mid: int = C_CRIMSON,
    color_dk: int = C_CRIMSON_DARK,
) -> None:
    if radius <= 1.0:
        return
    if rings:
        for mult, a in [(1.30, 0.14), (1.15, 0.24)]:
            rp = skia.Paint(AntiAlias=True, Color=color_mid)
            rp.setAlphaf(a)
            canvas.drawPath(make_droplet_path(cx, cy, radius * mult, stretch_y, stretch_x), rp)
    path = make_droplet_path(cx, cy, radius, stretch_y, stretch_x)
    sh = skia.Paint(AntiAlias=True, Color=skia.Color(60, 12, 22, 65))
    sh.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, max(3.0, radius * 0.09)))
    canvas.save()
    canvas.translate(0, radius * 0.09)
    canvas.drawPath(path, sh)
    canvas.restore()

    shader = skia.GradientShader.MakeRadial(
        center=(cx - radius * 0.24, cy - radius * 0.12),
        radius=radius * 1.55,
        colors=[color_hi, color_mid, color_dk],
        positions=[0.0, 0.55, 1.0],
    )
    canvas.drawPath(path, skia.Paint(AntiAlias=True, Shader=shader))

    spec = skia.Paint(AntiAlias=True, Color=skia.Color(255, 232, 236, 188))
    spec.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, max(1.5, radius * 0.03)))
    canvas.save()
    canvas.clipPath(path, doAntiAlias=True)
    canvas.drawOval(
        skia.Rect.MakeXYWH(cx - radius * 0.52 * stretch_x, cy - radius * 0.24 * stretch_y, radius * 0.30 * stretch_x, radius * 0.58 * stretch_y),
        spec,
    )
    canvas.restore()


def draw_git_branch_icon(canvas: skia.Canvas, cx: float, cy: float, scale: float, color: int, hole_color: int) -> None:
    p_line = skia.Paint(
        AntiAlias=True,
        Style=skia.Paint.kStroke_Style,
        StrokeWidth=10.5 * scale,
        StrokeCap=skia.Paint.kRound_Cap,
        Color=color,
    )
    canvas.drawLine(cx - 22 * scale, cy + 44 * scale, cx - 22 * scale, cy - 30 * scale, p_line)
    bp = skia.Path()
    bp.moveTo(cx - 22 * scale, cy + 16 * scale)
    bp.cubicTo(cx - 22 * scale, cy - 6 * scale, cx + 22 * scale, cy - 6 * scale, cx + 22 * scale, cy - 26 * scale)
    canvas.drawPath(bp, p_line)
    for nx, ny in [(cx - 22 * scale, cy + 44 * scale), (cx - 22 * scale, cy - 32 * scale), (cx + 22 * scale, cy - 26 * scale)]:
        canvas.drawCircle(nx, ny, 14.0 * scale, skia.Paint(AntiAlias=True, Color=color))
        canvas.drawCircle(nx, ny, 6.0 * scale, skia.Paint(AntiAlias=True, Color=hole_color))


def draw_blood_droplet_git_mark(canvas: skia.Canvas, cx: float, cy: float, radius: float) -> None:
    draw_glossy_droplet(canvas, cx, cy, radius, rings=True)
    draw_git_branch_icon(canvas, cx, cy, radius / 84.0, C_WHITE, C_CRIMSON)


def draw_blood_splatter(canvas: skia.Canvas, cx: float, cy: float, progress: float, max_r: float = 460.0) -> None:
    if progress <= 0.0:
        return
    p = ease_out_cubic(progress)
    for i in range(20):
        ang = i * (2 * math.pi / 20) + (i % 3) * 0.14
        dist = p * max_r * (0.42 + 0.58 * ((i * 7) % 10) / 10.0)
        r = max(4.0, (28.0 - 16.0 * p) * (0.45 + 0.55 * ((i * 3) % 5) / 5.0))
        dx = cx + math.cos(ang) * dist
        dy = cy + math.sin(ang) * dist
        paint = skia.Paint(AntiAlias=True, Color=C_CRIMSON if i % 2 == 0 else C_CRIMSON_HI)
        paint.setAlphaf(clamp(1.0 - max(0.0, progress - 0.55) / 0.45))
        canvas.drawCircle(dx, dy, r, paint)


def ecg_value(phase: float) -> float:
    """Single clean P-QRS-T cardiac waveform over phase in [0, 1)."""
    p = phase % 1.0
    if 0.10 <= p < 0.18:
        return 0.16 * math.sin((p - 0.10) / 0.08 * math.pi)
    if 0.24 <= p < 0.28:
        return -0.22 * math.sin((p - 0.24) / 0.04 * math.pi)
    if 0.28 <= p < 0.34:
        return 1.0 * math.sin((p - 0.28) / 0.06 * math.pi)
    if 0.34 <= p < 0.39:
        return -0.34 * math.sin((p - 0.34) / 0.05 * math.pi)
    if 0.48 <= p < 0.62:
        return 0.26 * math.sin((p - 0.48) / 0.14 * math.pi)
    return 0.0


def draw_ecg_line(
    canvas: skia.Canvas,
    x0: float,
    x1: float,
    cy: float,
    amp: float,
    t: float,
    color: int,
    flat_after_x: float | None = None,
    alpha: float = 0.28,
    stroke: float = 4.0,
) -> None:
    path = skia.Path()
    steps = 220
    for i in range(steps + 1):
        frac = i / steps
        x = x0 + (x1 - x0) * frac
        if flat_after_x is not None and x >= flat_after_x:
            y = cy
        else:
            y = cy - amp * ecg_value(frac * 3.2 - t * 1.15)
        if i == 0:
            path.moveTo(x, y)
        else:
            path.lineTo(x, y)
    p = skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=stroke, StrokeCap=skia.Paint.kRound_Cap, Color=color)
    p.setAlphaf(alpha)
    canvas.drawPath(path, p)


def draw_sloshing_liquid_rect(
    canvas: skia.Canvas,
    rect: skia.Rect,
    corner_r: float,
    fill_frac: float,
    t: float,
    col_top: int,
    col_bot: int,
    wave_amp: float = 7.0,
    phase_offset: float = 0.0,
) -> None:
    """Fill a rounded container from bottom up to fill_frac with a lively animated sine meniscus."""
    f = clamp(fill_frac, 0.0, 1.0)
    if f <= 0.002:
        return
    clip_path = skia.Path()
    clip_path.addRRect(skia.RRect.MakeRectXY(rect, corner_r, corner_r))
    canvas.save()
    canvas.clipPath(clip_path, doAntiAlias=True)

    surf_y = rect.bottom() - rect.height() * f
    lp = skia.Path()
    lp.moveTo(rect.left() - 4, rect.bottom() + 4)
    steps = 44
    for i in range(steps + 1):
        u = i / steps
        x = rect.left() + rect.width() * u
        w1 = math.sin(u * math.pi * 2.4 + t * 5.2 + phase_offset) * wave_amp
        w2 = math.cos(u * math.pi * 4.2 - t * 3.6 + phase_offset) * (wave_amp * 0.4)
        lp.lineTo(x, surf_y + w1 + w2)
    lp.lineTo(rect.right() + 4, rect.bottom() + 4)
    lp.close()

    shader = skia.GradientShader.MakeLinear(
        [(rect.left(), surf_y), (rect.left(), rect.bottom())],
        [col_top, col_bot],
    )
    canvas.drawPath(lp, skia.Paint(AntiAlias=True, Shader=shader))

    # Meniscus foam highlight line
    hp = skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=4.0, Color=skia.Color(255, 255, 255, 115))
    mp = skia.Path()
    for i in range(steps + 1):
        u = i / steps
        x = rect.left() + rect.width() * u
        w1 = math.sin(u * math.pi * 2.4 + t * 5.2 + phase_offset) * wave_amp
        w2 = math.cos(u * math.pi * 4.2 - t * 3.6 + phase_offset) * (wave_amp * 0.4)
        if i == 0:
            mp.moveTo(x, surf_y + w1 + w2 + 2.0)
        else:
            mp.lineTo(x, surf_y + w1 + w2 + 2.0)
    canvas.drawPath(mp, hp)

    # Subtle rising bubbles inside the liquid
    for b in range(5):
        bx = rect.left() + rect.width() * (0.18 + 0.16 * b) + math.sin(t * 2.4 + b) * 6.0
        by_frac = ((t * (0.35 + 0.08 * b) + b * 0.27) % 1.0)
        by = rect.bottom() - by_frac * rect.height() * f * 0.88
        if by > surf_y + 14:
            bp = skia.Paint(AntiAlias=True, Color=skia.Color(255, 255, 255, 85))
            canvas.drawCircle(bx, by, 4.0 + (b % 3) * 2.0, bp)
    canvas.restore()


# ---------------------------------------------------------------------------
# Scene 1 (0.0 - 3.2s): Patient Diagnosis + Bouncy Blood-Drop Splash Wipe
# ---------------------------------------------------------------------------

def draw_scene_1_diagnosis(canvas: skia.Canvas, t: float, f: Fonts) -> None:
    draw_mint_bg(canvas)
    draw_ecg_line(canvas, 0, W, H * 0.56, 86.0, t, C_CRIMSON, alpha=0.14, stroke=4.5)

    # Patient badge
    a0 = ease_out_cubic(t / 0.22)
    draw_pill(canvas, W * 0.5, 224, "PATIENT: GIT (WRITTEN IN C · 2005)", f.make("mono_med", 26), C_INK, C_WHITE, alpha=a0)

    # Clear 2-line setup
    a1 = ease_out_cubic((t - 0.10) / 0.28)
    y1 = 415.0 + 24.0 * (1.0 - a1)
    draw_text(canvas, "Git has run on C for 21 years.", W * 0.5, y1, f.make("black", 96), C_INK, align="center", alpha=a1)

    if t >= 0.88:
        lt = (t - 0.88) / 0.30
        e2 = ease_out_back(lt)
        canvas.save()
        canvas.translate(W * 0.5, 560.0)
        sc = 0.84 + 0.16 * e2
        canvas.scale(sc, sc)
        draw_text(canvas, "Time for a blood transfusion.", 0, 0, f.make("black", 104), C_CRIMSON, align="center", alpha=clamp(lt))
        canvas.restore()

    if t >= 1.38:
        a3 = ease_out_cubic((t - 1.38) / 0.24)
        draw_text(
            canvas,
            "(Linus did not sign the consent form.)",
            W * 0.5,
            664.0,
            f.make("med", 42),
            C_INK_SUB,
            align="center",
            alpha=a3,
        )

    # Comical glossy blood droplet falls, squishes on impact, bounces, then floods into Step 1!
    if t >= 1.92:
        dt = t - 1.92
        if dt < 0.38:
            # Falling & stretching vertically
            u = dt / 0.38
            dy = -90.0 + (795.0 + 90.0) * (u * u)
            draw_glossy_droplet(canvas, W * 0.5, dy, 54.0, stretch_y=1.30, stretch_x=0.84)
        elif dt < 0.62:
            # Squash on hit + rebound
            u = (dt - 0.38) / 0.24
            sq = math.sin(u * math.pi)
            draw_glossy_droplet(canvas, W * 0.5, 795.0 - sq * 22.0, 56.0, stretch_y=0.72 + 0.36 * u, stretch_x=1.38 - 0.38 * u)
        else:
            # Full crimson iris wipe with clipped title
            st = (dt - 0.62) / 0.66
            rad = ease_in_out_cubic(st) * 1450.0
            wipe = skia.Path()
            wipe.addCircle(W * 0.5, 780.0, max(1.0, rad))
            canvas.drawPath(wipe, skia.Paint(AntiAlias=True, Color=C_CRIMSON))
            if st > 0.16:
                canvas.save()
                canvas.clipPath(wipe, doAntiAlias=True)
                draw_text(
                    canvas,
                    "Meet Bleed-Git.",
                    W * 0.5,
                    H * 0.53,
                    f.make("black", 118),
                    C_WHITE,
                    align="center",
                    alpha=clamp((st - 0.16) / 0.22),
                )
                canvas.restore()


# ---------------------------------------------------------------------------
# Scene 2 (3.2 - 7.6s): Step 1 Explainer — IV Blood Bag -> Git Engine (Drains C!)
# ---------------------------------------------------------------------------

def draw_scene_2_transfusion(canvas: skia.Canvas, t: float, f: Fonts) -> None:
    """local t: 0..4.4s — Visual explainer: Pure Blood pumps in while old C flushes out."""
    draw_mint_bg(canvas)

    prog = ease_in_out_cubic((t - 0.25) / 3.45)

    # Crystal-clear step header
    draw_pill(canvas, W * 0.5, 86, "STEP 1 · THE PROCEDURE", f.make("mono_med", 24), C_CRIMSON, C_WHITE)
    draw_text(canvas, "Drain the C. Pump in pure Blood.", W * 0.5, 178, f.make("black", 72), C_INK, align="center")
    draw_text(
        canvas,
        "Blood is a new systems language — zero C shims, zero libgit2, zero wrappers.",
        W * 0.5,
        232,
        f.make("med", 32),
        C_INK_SUB,
        align="center",
    )

    # --- LEFT: HANGING IV BLOOD BAG ("PURE BLOOD 0.0.23") ---
    bag_x, bag_y, bag_w, bag_h = 180.0, 330.0, 310.0, 420.0
    bag_rect = skia.Rect.MakeXYWH(bag_x, bag_y, bag_w, bag_h)

    # Metal IV hook at top
    hook_p = skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=7.0, Color=C_INK_SUB)
    canvas.drawLine(bag_x + bag_w * 0.5, 272.0, bag_x + bag_w * 0.5, bag_y, hook_p)
    canvas.drawCircle(bag_x + bag_w * 0.5, bag_y + 24.0, 12.0, skia.Paint(AntiAlias=True, Color=C_MINT))
    canvas.drawCircle(bag_x + bag_w * 0.5, bag_y + 24.0, 12.0, skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=4.0, Color=C_GLASS_EDGE))

    # Bag shadow + translucent shell
    sh = skia.Paint(AntiAlias=True, Color=skia.Color(15, 40, 32, 30))
    sh.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 14.0))
    canvas.drawRoundRect(skia.Rect.MakeXYWH(bag_x, bag_y + 12, bag_w, bag_h), 42, 42, sh)
    canvas.drawRoundRect(bag_rect, 42, 42, skia.Paint(AntiAlias=True, Color=C_GLASS))

    # Draining arterial crimson blood inside the IV bag (0.90 -> 0.22)
    bag_level = 0.90 - 0.68 * prog
    draw_sloshing_liquid_rect(canvas, bag_rect, 40.0, bag_level, t, C_CRIMSON_HI, C_CRIMSON_DARK, wave_amp=8.0, phase_offset=0.4)

    # Bag border + glossy vertical sheen + clean medical sticker
    canvas.drawRoundRect(bag_rect, 42, 42, skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=5.0, Color=C_GLASS_EDGE))
    sticker = skia.Rect.MakeXYWH(bag_x + 34, bag_y + 72, bag_w - 68, 134)
    canvas.drawRoundRect(sticker, 16, 16, skia.Paint(AntiAlias=True, Color=skia.Color(255, 255, 255, 232)))
    draw_text(canvas, "PURE BLOOD", bag_x + bag_w * 0.5, bag_y + 120, f.make("black", 32), C_CRIMSON, align="center")
    draw_text(canvas, "v0.0.23 · 0% C", bag_x + bag_w * 0.5, bag_y + 156, f.make("mono_med", 22), C_INK, align="center")
    draw_text(canvas, "TYPE: O-FAST", bag_x + bag_w * 0.5, bag_y + 188, f.make("mono_med", 20), C_INK_SUB, align="center")

    # Drip chamber below bag with falling glossy crimson drop!
    dc_x = bag_x + bag_w * 0.5
    dc_rect = skia.Rect.MakeXYWH(dc_x - 24, bag_y + bag_h, 48, 86)
    canvas.drawRoundRect(dc_rect, 14, 14, skia.Paint(AntiAlias=True, Color=C_GLASS))
    canvas.drawRoundRect(dc_rect, 14, 14, skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=3.5, Color=C_GLASS_EDGE))
    if prog < 0.98:
        drop_u = (t * 2.8) % 1.0
        drop_y = bag_y + bag_h + 18.0 + drop_u * 52.0
        draw_glossy_droplet(canvas, dc_x, drop_y, 9.5, stretch_y=1.2)

    # --- CENTER: CURVED TRANSPARENT IV TUBE PUMPING BLOOD INTO GIT ENGINE ---
    tube = skia.Path()
    tube.moveTo(dc_x, bag_y + bag_h + 86.0)
    tube.cubicTo(dc_x, 945.0, 740.0, 945.0, 780.0, 610.0)
    tube.cubicTo(810.0, 390.0, 980.0, 540.0, 1140.0, 540.0)

    canvas.drawPath(tube, skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=26.0, StrokeCap=skia.Paint.kRound_Cap, Color=C_GLASS))
    canvas.drawPath(tube, skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=16.0, StrokeCap=skia.Paint.kRound_Cap, Color=C_CRIMSON))
    dash = skia.DashPathEffect.Make([36.0, 54.0], -t * 420.0)
    canvas.drawPath(
        tube,
        skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=8.0, StrokeCap=skia.Paint.kRound_Cap, Color=C_CRIMSON_HI, PathEffect=dash),
    )
    canvas.drawPath(tube, skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=26.0, StrokeCap=skia.Paint.kRound_Cap, Color=skia.Color(150, 186, 173, 120)))

    # Floating explainer pill on the tube
    draw_pill(canvas, 815, 760, "196 .blood files · 44,464 LOC", f.make("mono_med", 24), C_INK, C_WHITE)

    # --- RIGHT: GIT ENGINE TANK (OLD ORANGE C DRAINING OUT BOTTOM AS BLOOD FILLS IT!) ---
    eng_x, eng_y, eng_w, eng_h = 1140.0, 326.0, 580.0, 424.0
    eng_rect = skia.Rect.MakeXYWH(eng_x, eng_y, eng_w, eng_h)

    sh2 = skia.Paint(AntiAlias=True, Color=skia.Color(15, 40, 32, 34))
    sh2.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 16.0))
    canvas.drawRoundRect(skia.Rect.MakeXYWH(eng_x, eng_y + 12, eng_w, eng_h), 36, 36, sh2)
    canvas.drawRoundRect(eng_rect, 36, 36, skia.Paint(AntiAlias=True, Color=C_GLASS))

    # First draw remaining old C orange liquid shrinking from 100% -> 0%, then crimson blood rising 0% -> 100%!
    if prog < 0.85:
        c_frac = clamp(1.0 - prog * 1.15)
        draw_sloshing_liquid_rect(canvas, eng_rect, 34.0, c_frac, t, C_C_ORANGE, C_C_ORANGE_DK, wave_amp=5.0, phase_offset=2.1)
    draw_sloshing_liquid_rect(canvas, eng_rect, 34.0, prog, t, C_CRIMSON_HI, C_CRIMSON_DARK, wave_amp=9.0, phase_offset=0.0)
    canvas.drawRoundRect(eng_rect, 36, 36, skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=5.5, Color=C_INK))

    # Big Git icon + live command counter inside the engine tank
    draw_git_branch_icon(canvas, eng_x + 102, eng_y + 194, 1.30, C_WHITE if prog > 0.35 else C_INK, C_CRIMSON if prog > 0.35 else C_C_ORANGE)
    cmds_now = int(round(142 * prog))
    pct_blood = int(round(100 * prog))
    pct_c = 100 - pct_blood
    draw_text(canvas, f"{cmds_now} Git commands", eng_x + 192, eng_y + 168, f.make("black", 42), C_WHITE if prog > 0.55 else C_INK)
    draw_text(canvas, f"{pct_blood}% Blood  ·  {pct_c}% C", eng_x + 192, eng_y + 224, f.make("mono_med", 29), C_WHITE if prog > 0.45 else C_INK)
    draw_text(canvas, "init · commit · diff · merge", eng_x + 192, eng_y + 278, f.make("mono", 20), C_WHITE if prog > 0.3 else C_INK_SUB)

    # Comical bottom drain pipe flushing orange "C" / "malloc" / "libgit2" drops into a waste bucket!
    drain_x = eng_x + eng_w * 0.72
    canvas.drawRect(skia.Rect.MakeXYWH(drain_x - 14, eng_y + eng_h, 28, 62), skia.Paint(AntiAlias=True, Color=C_GLASS_EDGE))
    waste_labels = ["malloc()", "C99", "libgit2", "segfault?"]
    for wi, wlbl in enumerate(waste_labels):
        wu = ((t * 1.15 + wi * 0.25) % 1.0)
        if prog > 0.05 and prog < 0.96:
            wy = eng_y + eng_h + 72.0 + wu * 145.0
            wa = clamp(1.0 - max(0.0, wu - 0.65) / 0.35)
            draw_pill(canvas, drain_x + math.sin(wi * 2.0) * 32.0, wy, wlbl, f.make("mono_med", 20), C_C_ORANGE, C_WHITE, pad_x=16, h=34, alpha=wa)

    # Waste tray label at bottom right
    draw_text(
        canvas,
        "0 LINES OF C REMAINING" if prog >= 0.96 else "FLUSHING LEGACY C...",
        drain_x,
        1012,
        f.make("mono_med", 24),
        C_GREEN_DK if prog >= 0.96 else C_C_ORANGE_DK,
        align="center",
    )


# ---------------------------------------------------------------------------
# Scene 3 (7.6 - 12.4s): Step 2 Explainer — 3 Sloshing Glass Beakers (Size, Speed, RAM)
# ---------------------------------------------------------------------------

def draw_beaker_pair(
    canvas: skia.Canvas,
    cx: float,
    top_y: float,
    title: str,
    badge: str,
    stock_val: str,
    blood_val: str,
    stock_fill: float,
    blood_fill: float,
    t: float,
    f: Fonts,
    sweat: bool = False,
) -> None:
    """Draw one crisp clinical comparison card containing two sloshing graduated glass beakers."""
    card_w, card_h = 544.0, 626.0
    x0 = cx - card_w * 0.5
    card = skia.Rect.MakeXYWH(x0, top_y, card_w, card_h)

    sh = skia.Paint(AntiAlias=True, Color=skia.Color(15, 40, 32, 26))
    sh.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 14.0))
    canvas.drawRoundRect(skia.Rect.MakeXYWH(x0, top_y + 10, card_w, card_h), 32, 32, sh)
    canvas.drawRoundRect(card, 32, 32, skia.Paint(AntiAlias=True, Color=C_MINT_CARD))
    canvas.drawRoundRect(card, 32, 32, skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=2.5, Color=C_MINT_GRID))

    # Card title + big crimson win pill
    draw_text(canvas, title, cx, top_y + 58, f.make("black", 36), C_INK, align="center")
    draw_pill(canvas, cx, top_y + 106, badge, f.make("mono_med", 24), C_CRIMSON, C_WHITE, pad_x=22, h=40)

    # Two side-by-side glass beakers inside card
    bw, bh = 188.0, 340.0
    by = top_y + 158.0
    left_x = cx - bw - 26.0
    right_x = cx + 26.0

    for bx, fill, top_c, bot_c, lbl, val, is_blood in [
        (left_x, stock_fill, C_C_ORANGE, C_C_ORANGE_DK, "Stock Git (C)", stock_val, False),
        (right_x, blood_fill, C_CRIMSON_HI, C_CRIMSON_DARK, "Bleed-Git", blood_val, True),
    ]:
        brect = skia.Rect.MakeXYWH(bx, by, bw, bh)
        canvas.drawRoundRect(brect, 22, 22, skia.Paint(AntiAlias=True, Color=C_GLASS))
        draw_sloshing_liquid_rect(
            canvas,
            brect,
            20.0,
            fill,
            t,
            top_c,
            bot_c,
            wave_amp=6.5 if is_blood else 5.0,
            phase_offset=0.0 if is_blood else 1.8,
        )
        # Graduated lab tick marks on beaker glass
        tp = skia.Paint(AntiAlias=True, Color=skia.Color(15, 22, 20, 65), StrokeWidth=2.5)
        for k in range(1, 5):
            ty = by + bh * (k / 5.0)
            canvas.drawLine(bx + 12, ty, bx + (34 if k % 2 == 0 else 24), ty, tp)
        canvas.drawRoundRect(brect, 22, 22, skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=4.0, Color=C_CRIMSON if is_blood else C_GLASS_EDGE))

        # Big crisp measurement inside/above beaker
        draw_text(canvas, val, bx + bw * 0.5, by + bh + 44, f.make("black", 34), C_CRIMSON if is_blood else C_INK, align="center")
        draw_text(canvas, lbl, bx + bw * 0.5, by + bh + 82, f.make("mono_med", 22), C_INK_SUB, align="center")

    # Comical sweat drops flying off Stock Git's orange beaker while it struggles!
    if sweat:
        for si in range(2):
            su = (t * 2.1 + si * 0.5) % 1.0
            sx = left_x - 10.0 - su * 28.0
            sy = by + 40.0 + si * 36.0 - math.sin(su * math.pi) * 28.0 + su * 30.0
            draw_glossy_droplet(
                canvas,
                sx,
                sy,
                10.0 * (1.0 - su * 0.4),
                stretch_y=1.15,
                color_hi=skia.Color(168, 222, 255),
                color_mid=C_SWEAT,
                color_dk=skia.Color(42, 122, 198),
            )


def draw_scene_3_beakers(canvas: skia.Canvas, t: float, f: Fonts, facts: dict[str, float]) -> None:
    """local t: 0..4.8s — Three sloshing glass beaker comparisons (Size, Speed, Peak RAM)."""
    draw_mint_bg(canvas)

    draw_pill(canvas, W * 0.5, 80, "STEP 2 · CLINICAL TRIAL · APPLE M1 MAX", f.make("mono_med", 24), C_INK, C_WHITE)
    draw_text(canvas, "Same Git repo. Lower everything.", W * 0.5, 166, f.make("black", 72), C_INK, align="center")
    draw_text(
        canvas,
        "Measured on `git repack -a -d` (2,280 objects) + full 21-case benchmark suite — lower is better.",
        W * 0.5,
        216,
        f.make("med", 30),
        C_INK_SUB,
        align="center",
    )

    # Staggered animated fill (Bleed-Git settles fast; Stock Git keeps climbing!)
    p_fast = ease_out_cubic((t - 0.15) / 0.85)
    p_slow = ease_in_out_cubic((t - 0.15) / 2.60)
    sweating = 0.45 < t < 2.95

    draw_beaker_pair(
        canvas,
        cx=352,
        top_y=266,
        title="BINARY SIZE",
        badge=f"{facts['bin_ratio']:.1f}x SMALLER",
        stock_val=f"{facts['stock_bin_mb']:.1f} MB",
        blood_val=f"{facts['blood_bin_mb']:.2f} MB",
        stock_fill=0.88 * p_slow,
        blood_fill=0.18 * p_fast,
        t=t,
        f=f,
        sweat=False,
    )
    draw_beaker_pair(
        canvas,
        cx=960,
        top_y=266,
        title="REPACK SPEED",
        badge=f"{facts['repack_speedup']:.2f}x FASTER",
        stock_val=f"{facts['repack_s_ms']:.1f} ms",
        blood_val=f"{facts['repack_b_ms']:.1f} ms",
        stock_fill=0.88 * p_slow,
        blood_fill=0.31 * p_fast,
        t=t,
        f=f,
        sweat=sweating,
    )
    draw_beaker_pair(
        canvas,
        cx=1568,
        top_y=266,
        title="PEAK MEMORY",
        badge=f"{facts['repack_rss_ratio']:.2f}x LESS RAM",
        stock_val=f"{facts['repack_s_rss']:.1f} MiB",
        blood_val=f"{facts['repack_b_rss']:.1f} MiB",
        stock_fill=0.88 * p_slow,
        blood_fill=0.23 * p_fast,
        t=t,
        f=f,
        sweat=sweating,
    )

    # Bottom summary banner pops once Stock Git finishes chugging
    if t >= 2.55:
        bt = (t - 2.55) / 0.30
        e = ease_out_back(bt)
        canvas.save()
        canvas.translate(W * 0.5, 986.0)
        sc = 0.88 + 0.12 * e
        canvas.scale(sc, sc)
        draw_pill(
            canvas,
            0,
            0,
            f"ALL 21 / 21 BENCHMARKS BEAT STOCK GIT  ·  {facts['time_ratio']:.2f}x FASTER OVERALL  ·  {facts['rss_ratio']:.2f}x LESS RAM",
            f.make("mono_med", 26),
            C_INK,
            C_WHITE,
            pad_x=38,
            h=66,
            alpha=clamp(bt),
        )
        canvas.restore()


# ---------------------------------------------------------------------------
# Scene 4 (12.4 - 15.6s): Step 3 Proof — Stock `git fsck` Certifies Bloodwork Clean
# ---------------------------------------------------------------------------

def draw_scene_4_lab_proof(canvas: skia.Canvas, t: float, f: Fonts) -> None:
    """local t: 0..3.2s — Floating dark terminal + Stock Git fsck + [ BLOODWORK: CLEAN ] stamp."""
    draw_mint_bg(canvas)

    draw_pill(canvas, W * 0.5, 86, "STEP 3 · LAB VERIFICATION", f.make("mono_med", 24), C_GREEN_DK, C_WHITE)
    draw_text(canvas, "Even Stock Git certifies the bloodwork.", W * 0.5, 174, f.make("black", 68), C_INK, align="center")

    # Floating crisp terminal card framed in arterial crimson
    tx, ty, tw, th = 220.0, 232.0, 1480.0, 650.0
    sh = skia.Paint(AntiAlias=True, Color=skia.Color(15, 30, 26, 55))
    sh.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 22.0))
    canvas.drawRoundRect(skia.Rect.MakeXYWH(tx, ty + 16, tw, th), 28, 28, sh)

    trect = skia.Rect.MakeXYWH(tx, ty, tw, th)
    canvas.drawRoundRect(trect, 28, 28, skia.Paint(AntiAlias=True, Color=C_TERM_BG))
    # Header bar
    canvas.save()
    cpath = skia.Path()
    cpath.addRRect(skia.RRect.MakeRectXY(trect, 28, 28))
    canvas.clipPath(cpath, doAntiAlias=True)
    canvas.drawRect(skia.Rect.MakeXYWH(tx, ty, tw, 64), skia.Paint(AntiAlias=True, Color=C_TERM_BAR))
    canvas.restore()

    for i, c in enumerate([C_CRIMSON_HI, C_AMBER, C_GREEN]):
        canvas.drawCircle(tx + 38 + i * 28, ty + 32, 9.5, skia.Paint(AntiAlias=True, Color=c))
    draw_text(canvas, "bleed-git  ·  real interoperability check", tx + tw * 0.5, ty + 41, f.make("mono_med", 22), C_MUTED, align="center")
    canvas.drawRoundRect(trect, 28, 28, skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=3.5, Color=C_CRIMSON))

    lines = [
        (0.15, "$ ./bin/git --version", C_WHITE),
        (0.45, "git version 2.56.1 (blood 0.0.23)", C_CRIMSON_HI),
        (0.85, "$ ./bin/git init && ./bin/git add . && ./bin/git commit -m \"fresh blood\"", C_WHITE),
        (1.22, "[main (root-commit) a8f3c1e] fresh blood  (pack v2 + index v2)", C_MUTED),
        (1.62, "$ /usr/bin/git fsck --full --strict   # stock C Git checks our repo", C_AMBER),
        (2.02, "Checking object directories: 100% — PASS (0 errors, 0 corrupt objects)", C_GREEN),
    ]
    ly = ty + 140.0
    for lt, text, col in lines:
        if t >= lt:
            a = ease_out_cubic((t - lt) / 0.14)
            draw_text(canvas, text, tx + 46, ly + 12.0 * (1.0 - a), f.make("mono_med", 30), col, alpha=a)
        ly += 82.0

    # [ BLOODWORK: CLEAN ] green medical rubber stamp slams cleanly in open top-right of terminal!
    if t >= 2.25:
        st = (t - 2.25) / 0.18
        e = ease_out_back(st)
        canvas.save()
        canvas.translate(tx + tw - 275.0, ty + 168.0)
        canvas.rotate(6.0)
        sc = 1.65 - 0.65 * clamp(e, 0.0, 1.12)
        canvas.scale(sc, sc)
        sbox = skia.Rect.MakeXYWH(-235, -56, 470, 112)
        canvas.drawRoundRect(sbox, 16, 16, skia.Paint(AntiAlias=True, Color=C_GREEN_DK))
        canvas.drawRoundRect(sbox, 16, 16, skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=6.5, Color=C_WHITE))
        draw_text(canvas, "BLOODWORK: CLEAN", 0, 15, f.make("black", 42), C_WHITE, align="center")
        canvas.restore()

    draw_text(canvas, "Real Git objects, packs, refs, and history — readable by Stock Git.", W * 0.5, 962, f.make("bold", 34), C_INK_SUB, align="center")


# ---------------------------------------------------------------------------
# Scene 5 (15.6 - 18.8s): Side Effects — ECG Flatlines -> [ NO. ] HTTPS Roast!
# ---------------------------------------------------------------------------

def draw_scene_5_flatline(canvas: skia.Canvas, t: float, f: Fonts) -> None:
    """local t: 0..3.2s — Hospital monitor ECG flatlines when asked about GitHub HTTPS!"""
    canvas.clear(C_TERM_BG)

    # Subtle monitor grid
    gp = skia.Paint(AntiAlias=False, Color=skia.Color(52, 211, 128, 16), StrokeWidth=1.0)
    for x in range(0, W, 64):
        canvas.drawLine(x, 0, x, H, gp)
    for y in range(0, H, 64):
        canvas.drawLine(0, y, W, y, gp)

    # Live ECG monitor line along top that FLATLINES at t = 0.95s!
    flat = t >= 0.95
    ecg_col = C_CRIMSON_HI if flat else C_GREEN
    flat_x = 0.0 if flat else None
    draw_ecg_line(canvas, 80, W - 80, 154, 64.0, t, ecg_col, flat_after_x=flat_x, alpha=0.88, stroke=5.5)
    bpm_text = "0 BPM · FLATLINE" if flat else "72 BPM · NORMAL"
    draw_text(canvas, bpm_text, W - 90, 96, f.make("mono_med", 28), ecg_col, align="right")
    draw_text(canvas, "SIDE EFFECTS MONITOR", 90, 96, f.make("mono_med", 28), C_MUTED)

    # Question
    aq = ease_out_cubic(t / 0.18)
    draw_text(
        canvas,
        "\"Awesome. Can it clone GitHub over HTTPS?\"",
        W * 0.5,
        345.0,
        f.make("black", 72),
        C_WHITE,
        align="center",
        alpha=aq,
    )

    # [ NO. ] slams at t = 1.05s with camera shake
    if t >= 1.05:
        st = (t - 1.05) / 0.16
        e = ease_out_back(st)
        shake = math.sin((t - 1.05) * 90.0) * 14.0 * max(0.0, 1.0 - (t - 1.05) / 0.28)
        canvas.save()
        canvas.translate(W * 0.5 + shake, 578.0 + shake * 0.45)
        canvas.rotate(-5.0)
        sc = 1.95 - 0.95 * clamp(e, 0.0, 1.15)
        canvas.scale(sc, sc)
        box = skia.Rect.MakeXYWH(-265, -112, 530, 224)
        canvas.drawRoundRect(box, 22, 22, skia.Paint(AntiAlias=True, Color=C_CRIMSON))
        canvas.drawRoundRect(box, 22, 22, skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=9.0, Color=C_WHITE))
        draw_text(canvas, "NO.", 0, 56, f.make("black", 168), C_WHITE, align="center")
        canvas.restore()

    if t >= 1.60:
        a2 = ease_out_cubic((t - 1.60) / 0.22)
        draw_text(
            canvas,
            "Blood 0.0.23 has no TLS 1.3 yet — so we refuse HTTPS instead of faking it.",
            W * 0.5,
            828.0,
            f.make("bold", 40),
            C_WHITE,
            align="center",
            alpha=a2,
        )
        draw_text(
            canvas,
            "Local repos · file:// · git:// daemon · smart HTTP v2 all work today.",
            W * 0.5,
            896.0,
            f.make("mono_med", 30),
            C_AMBER,
            align="center",
            alpha=a2,
        )


# ---------------------------------------------------------------------------
# Scene 6 (18.8 - 22.0s): Heartbeat Restart + Surgical Mint Finale Lockup
# ---------------------------------------------------------------------------

def draw_scene_6_finale(canvas: skia.Canvas, t: float, f: Fonts, facts: dict[str, float]) -> None:
    """local t: 0..3.2s — Splatter burst + glossy Git-in-Blood droplet on surgical mint."""
    draw_mint_bg(canvas)
    draw_ecg_line(canvas, 0, W, 355.0, 62.0, t, C_CRIMSON, alpha=0.14, stroke=4.0)

    if t < 0.78:
        draw_blood_splatter(canvas, W * 0.5, 355.0, t / 0.78, max_r=520.0)

    e = ease_out_back(t / 0.36)
    pulse = 1.0 + 0.025 * math.sin(t * 7.5) if t > 0.4 else 1.0
    canvas.save()
    canvas.translate(W * 0.5, 355.0)
    sc = (0.20 + 0.80 * e) * pulse
    canvas.scale(sc, sc)
    draw_blood_droplet_git_mark(canvas, 0.0, 0.0, 110.0)
    canvas.restore()

    a1 = ease_out_cubic((t - 0.22) / 0.30)
    draw_text(canvas, "Bleed-Git", W * 0.5, 624.0 + 18.0 * (1.0 - a1), f.make("black", 134), C_INK, align="center", alpha=a1)

    a2 = ease_out_cubic((t - 0.48) / 0.30)
    draw_text(canvas, "Git, rewritten in Blood.", W * 0.5, 722.0, f.make("bold", 54), C_CRIMSON, align="center", alpha=a2)

    a3 = ease_out_cubic((t - 0.74) / 0.30)
    draw_pill(
        canvas,
        W * 0.5,
        844.0,
        f"21/21 benchmarks · {facts['blood_bin_mb']:.2f} MB · 0 lines of C · MIT · github.com/duketopceo/bleed-git",
        f.make("mono_med", 25),
        C_INK,
        C_WHITE,
        pad_x=34,
        h=58,
        alpha=a3,
    )


def render_frame(canvas: skia.Canvas, frame_idx: int, f: Fonts, facts: dict[str, float]) -> None:
    t = frame_idx / FPS
    if t < 3.2:
        draw_scene_1_diagnosis(canvas, t, f)
    elif t < 7.6:
        draw_scene_2_transfusion(canvas, t - 3.2, f)
    elif t < 12.4:
        draw_scene_3_beakers(canvas, t - 7.6, f, facts)
    elif t < 15.6:
        draw_scene_4_lab_proof(canvas, t - 12.4, f)
    elif t < 18.8:
        draw_scene_5_flatline(canvas, t - 15.6, f)
    else:
        draw_scene_6_finale(canvas, t - 18.8, f, facts)


# ---------------------------------------------------------------------------
# Procedural Stereo Audio (Playful Pulse + Liquid Bloops + ECG Flatline Beep!)
# ---------------------------------------------------------------------------

def synthesize_audio(wav_path: Path) -> None:
    sr = 48000
    n = int(DURATION * sr)
    t = np.arange(n, dtype=np.float64) / sr
    L = np.zeros(n, dtype=np.float64)
    R = np.zeros(n, dtype=np.float64)

    def add_tone(start: float, dur: float, f0: float, f1: float, amp: float, pan: float = 0.0, wave_type: str = "sine", decay: float = 0.34) -> None:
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
        env = np.exp(-lt / max(0.015, dur * decay)) * np.minimum(1.0, lt / 0.004)
        sig *= env * amp
        L[i0:i1] += sig * (0.5 - 0.5 * pan + 0.5)
        R[i0:i1] += sig * (0.5 + 0.5 * pan + 0.5)

    def add_flat_beep(start: float, dur: float, freq: float, amp: float) -> None:
        i0 = max(0, int(start * sr))
        i1 = min(n, int((start + dur) * sr))
        if i1 <= i0:
            return
        lt = np.arange(i1 - i0, dtype=np.float64) / sr
        env = np.minimum(1.0, lt / 0.012) * np.minimum(1.0, (dur - lt) / 0.04)
        sig = np.sin(2.0 * np.pi * freq * lt) * env * amp
        L[i0:i1] += sig
        R[i0:i1] += sig

    def add_kick(start: float, amp: float = 0.50) -> None:
        add_tone(start, 0.16, 136.0, 40.0, amp, 0.0, "sine")

    def add_hat(start: float, amp: float = 0.07, dur: float = 0.036) -> None:
        i0 = max(0, int(start * sr))
        i1 = min(n, int((start + dur) * sr))
        if i1 <= i0:
            return
        rng = np.random.default_rng(int(start * 10000) + 31)
        noise = rng.standard_normal(i1 - i0)
        noise = np.diff(noise, prepend=0.0)
        lt = np.arange(i1 - i0, dtype=np.float64) / sr
        sig = noise * np.exp(-lt / (dur * 0.35)) * amp
        L[i0:i1] += sig
        R[i0:i1] += sig

    # Playful, crisp 126 BPM surgical pulse from 0.2s -> 15.55s (cuts silent for flatline!)
    bpm = 126.0
    step = 60.0 / bpm / 2.0
    bass = [65.41, 65.41, 73.42, 82.41, 98.00, 82.41, 73.42, 65.41]
    k = 0
    while True:
        bt = k * step
        if bt >= 15.55:
            break
        if bt >= 0.20:
            if k % 2 == 0:
                add_kick(bt, 0.38 if bt >= 3.2 else 0.24)
                bn = bass[(k // 2) % len(bass)]
                add_tone(bt, 0.24, bn, bn * 0.99, 0.17 if bt >= 3.2 else 0.11, 0.0, "tri")
            if bt >= 3.2 and k % 2 == 1:
                add_hat(bt, 0.07)
        k += 1

    # Scene 1: bouncy droplet boing + splash wipe
    add_tone(2.30, 0.14, 180.0, 340.0, 0.24, 0.0, "sine")
    add_kick(2.54, 0.68)
    add_tone(2.54, 0.32, 420.0, 105.0, 0.26, 0.0, "sine")

    # Scene 2: liquid drip bloops during transfusion
    for d in range(8):
        dt = 3.55 + d * 0.45
        add_tone(dt, 0.09, 360.0 + d * 32.0, 620.0 + d * 38.0, 0.13, -0.35 + 0.10 * d, "sine")

    # Scene 3: crisp wins + summary chord
    add_tone(8.60, 0.20, 659.25, 659.25, 0.20, 0.25, "tri")
    add_kick(10.15, 0.56)
    add_tone(10.15, 0.35, 523.25, 523.25, 0.18, 0.0, "tri")

    # Scene 4: terminal ticks + [ BLOODWORK: CLEAN ] stamp
    for tt in (12.55, 13.25, 14.02, 14.42):
        add_tone(tt, 0.045, 760.0, 880.0, 0.11, 0.0, "sine")
    add_kick(14.65, 0.64)
    add_tone(14.65, 0.25, 587.33, 880.0, 0.22, 0.2, "tri")

    # Scene 5: Heartbeat beep -> FLATLINE BEEEEEP at 16.55s -> [ NO. ] RUBBER STAMP SLAM at 16.65s!
    add_flat_beep(15.80, 0.08, 980.0, 0.18)
    add_flat_beep(16.25, 0.08, 980.0, 0.18)
    add_flat_beep(16.55, 1.95, 980.0, 0.12)
    add_kick(16.65, 0.90)
    add_tone(16.65, 0.28, 128.0, 32.0, 0.54, 0.0, "square")
    add_hat(16.65, 0.32, 0.09)

    # Scene 6: Playful lub-DUB heartbeat restart + warm finale chord!
    add_kick(18.78, 0.54)
    add_kick(18.96, 0.66)
    for freq, pan in [(130.81, 0.0), (261.63, -0.25), (329.63, 0.25), (392.00, -0.15), (523.25, 0.20)]:
        add_tone(18.96, 2.85, freq, freq, 0.15, pan, "sine", decay=0.45)

    fade_out = np.clip((DURATION - t) / 0.40, 0.0, 1.0)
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

        # Poster frame from the clean surgical-mint finale lockup (20.4s)
        render_frame(canvas, int(20.4 * FPS), fonts, facts)
        surface.makeImageSnapshot().save(str(OUT_POSTER), skia.kJPEG, 92)

    print(f"Rendered {OUT_MP4} ({OUT_MP4.stat().st_size:,} bytes)")
    print(f"Poster   {OUT_POSTER} ({OUT_POSTER.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
