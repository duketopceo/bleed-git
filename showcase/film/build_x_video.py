#!/usr/bin/env python3
"""Render the 22-second Transfuse-style funny blood explainer for Bleed-Git v0.3.0 (1920x1080, 60fps).

Big visuals, big words, big numbers, minimal small type:
  Scene 1 (0.0-3.2s):   "Git has run on C for 21 years." / "Time for fresh Blood." + giant bouncy blood-drop wipe
  Scene 2 (3.2-7.6s):   "Drain the C. Pump in Blood." — giant IV bag -> Git tank (146 cmds, 0% C) flushing malloc/C99/OpenSSL/libgit2 into a shaking trash bin
  Scene 3 (7.6-12.4s):  "Faster. Lighter. Smaller." — 3 giant sloshing glass beakers (5.0x smaller incl. TLS 1.3, 2.89x faster, 3.85x less RAM) + sweat drops + "21 / 21 BENCHMARKS WON"
  Scene 4 (12.4-15.4s): "Even Stock Git approves." — giant 2-line `$ git fsck --strict` -> `100% PASS` + [ BLOODWORK: CLEAN ] stamp + 182 tests
  Scene 5 (15.4-19.0s): ECG flatline -> "Clone GitHub over HTTPS?" -> [ NO. ] -> DEFIBRILLATOR ZAP -> [ YES. ] PURE BLOOD TLS 1.3 + X.509 · ZERO OPENSSL
  Scene 6 (19.0-22.0s): Heartbeat restart + splatter -> giant pulsing Git-in-Blood droplet + Bleed-Git v0.3.0 + #ThereWillBeBlood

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

# Surgical Mint + Glossy Arterial Crimson Palette
C_MINT = skia.Color(216, 238, 229)        # #d8eee5 clinical surgical mint
C_MINT_GRID = skia.Color(194, 222, 211)   # #c2ded3 subtle lab grid
C_MINT_CARD = skia.Color(240, 250, 246)   # #f0faf6 bright card
C_GLASS = skia.Color(248, 254, 251)       # #f8fefb glass fill
C_GLASS_EDGE = skia.Color(146, 182, 169)  # #92b6a9 glass edge
C_CRIMSON = skia.Color(200, 16, 46)       # #c8102e arterial blood
C_CRIMSON_HI = skia.Color(255, 58, 86)    # #ff3a56 highlight
C_CRIMSON_DARK = skia.Color(120, 6, 26)   # #78061a deep vein
C_C_ORANGE = skia.Color(238, 92, 48)      # #ee5c30 legacy C orange
C_C_ORANGE_DK = skia.Color(186, 56, 22)   # #ba3816 deeper orange
C_INK = skia.Color(14, 21, 19)            # #0e1513 crisp ink
C_INK_SUB = skia.Color(58, 82, 74)        # #3a524a sage ink
C_TERM_BG = skia.Color(15, 19, 22)        # #0f1316 monitor dark
C_TERM_BAR = skia.Color(28, 34, 39)       # #1c2227 header dark
C_WHITE = skia.Color(251, 252, 250)       # #fbfcfa white
C_MUTED = skia.Color(150, 164, 170)       # #96a4aa muted monitor
C_GREEN = skia.Color(52, 211, 128)        # #34d380 pass green
C_GREEN_DK = skia.Color(16, 130, 72)      # #108248 stamp green
C_AMBER = skia.Color(251, 191, 36)        # #fbbf24 amber
C_SWEAT = skia.Color(86, 180, 248)        # #56b4f8 sweat blue


def load_facts() -> dict[str, float]:
    blood = json.loads((REPO_ROOT / "bench/results/parity-blood.json").read_text(encoding="utf-8"))
    stock = json.loads((REPO_ROOT / "bench/results/baseline-stock-git.json").read_text(encoding="utf-8"))
    b_cases = blood["cases"]
    s_cases = stock["cases"]
    b_tot = sum(c["median_ms"] for c in b_cases.values())
    s_tot = sum(c["median_ms"] for c in s_cases.values())
    b_rss_avg = sum(c["peak_rss_mib"] for c in b_cases.values()) / len(b_cases)
    s_rss_avg = sum(c["peak_rss_mib"] for c in s_cases.values()) / len(s_cases)
    live_bin = REPO_ROOT / "bin" / "git"
    b_bin_bytes = live_bin.stat().st_size if live_bin.is_file() else blood["facts"]["git_binary_bytes"]
    b_bin = b_bin_bytes / 1_000_000.0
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
    glow = skia.GradientShader.MakeRadial(
        center=(W * 0.5, H * 0.44),
        radius=1020.0,
        colors=[skia.Color(242, 252, 247, 185), skia.Color(216, 238, 229, 0)],
    )
    canvas.drawRect(skia.Rect.MakeWH(W, H), skia.Paint(Shader=glow))
    gp = skia.Paint(AntiAlias=False, Color=C_MINT_GRID, StrokeWidth=1.0)
    gp.setAlphaf(0.38)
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
    pad_x: float = 34.0,
    h: float = 64.0,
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

    spec = skia.Paint(AntiAlias=True, Color=skia.Color(255, 232, 236, 190))
    spec.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, max(1.5, radius * 0.03)))
    canvas.save()
    canvas.clipPath(path, doAntiAlias=True)
    canvas.drawOval(
        skia.Rect.MakeXYWH(
            cx - radius * 0.52 * stretch_x,
            cy - radius * 0.24 * stretch_y,
            radius * 0.30 * stretch_x,
            radius * 0.58 * stretch_y,
        ),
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


def draw_blood_splatter(canvas: skia.Canvas, cx: float, cy: float, progress: float, max_r: float = 520.0) -> None:
    if progress <= 0.0:
        return
    p = ease_out_cubic(progress)
    for i in range(22):
        ang = i * (2 * math.pi / 22) + (i % 3) * 0.14
        dist = p * max_r * (0.42 + 0.58 * ((i * 7) % 10) / 10.0)
        r = max(5.0, (34.0 - 18.0 * p) * (0.45 + 0.55 * ((i * 3) % 5) / 5.0))
        dx = cx + math.cos(ang) * dist
        dy = cy + math.sin(ang) * dist
        paint = skia.Paint(AntiAlias=True, Color=C_CRIMSON if i % 2 == 0 else C_CRIMSON_HI)
        paint.setAlphaf(clamp(1.0 - max(0.0, progress - 0.55) / 0.45))
        canvas.drawCircle(dx, dy, r, paint)


def ecg_value(phase: float) -> float:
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
    flat: bool = False,
    alpha: float = 0.28,
    stroke: float = 5.0,
) -> None:
    path = skia.Path()
    steps = 220
    for i in range(steps + 1):
        frac = i / steps
        x = x0 + (x1 - x0) * frac
        y = cy if flat else cy - amp * ecg_value(frac * 3.0 - t * 1.15)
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
    wave_amp: float = 9.0,
    phase_offset: float = 0.0,
) -> None:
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
        w1 = math.sin(u * math.pi * 2.4 + t * 5.4 + phase_offset) * wave_amp
        w2 = math.cos(u * math.pi * 4.2 - t * 3.8 + phase_offset) * (wave_amp * 0.42)
        lp.lineTo(x, surf_y + w1 + w2)
    lp.lineTo(rect.right() + 4, rect.bottom() + 4)
    lp.close()

    shader = skia.GradientShader.MakeLinear([(rect.left(), surf_y), (rect.left(), rect.bottom())], [col_top, col_bot])
    canvas.drawPath(lp, skia.Paint(AntiAlias=True, Shader=shader))

    # Meniscus foam highlight
    hp = skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=4.5, Color=skia.Color(255, 255, 255, 125))
    mp = skia.Path()
    for i in range(steps + 1):
        u = i / steps
        x = rect.left() + rect.width() * u
        w1 = math.sin(u * math.pi * 2.4 + t * 5.4 + phase_offset) * wave_amp
        w2 = math.cos(u * math.pi * 4.2 - t * 3.8 + phase_offset) * (wave_amp * 0.42)
        if i == 0:
            mp.moveTo(x, surf_y + w1 + w2 + 2.0)
        else:
            mp.lineTo(x, surf_y + w1 + w2 + 2.0)
    canvas.drawPath(mp, hp)

    for b in range(6):
        bx = rect.left() + rect.width() * (0.15 + 0.14 * b) + math.sin(t * 2.6 + b) * 7.0
        by_frac = (t * (0.38 + 0.09 * b) + b * 0.24) % 1.0
        by = rect.bottom() - by_frac * rect.height() * f * 0.88
        if by > surf_y + 16:
            canvas.drawCircle(bx, by, 5.0 + (b % 3) * 2.5, skia.Paint(AntiAlias=True, Color=skia.Color(255, 255, 255, 92)))
    canvas.restore()


# ---------------------------------------------------------------------------
# Scene 1 (0.0 - 3.2s): Poster-Grade Frame 0 Thumbnail + Bouncy Blood Drop Wipe
# ---------------------------------------------------------------------------

def draw_scene_1_hook(canvas: skia.Canvas, t: float, f: Fonts) -> None:
    draw_mint_bg(canvas)
    draw_ecg_line(canvas, 0, W, 248.0, 88.0, t, C_CRIMSON, alpha=0.16, stroke=5.0)

    # Full-opacity Frame 0 lockup so X's auto-thumbnail is an instant scroll-stopper!
    draw_text(canvas, "Git has run on C for 21 years.", W * 0.5, 560.0, f.make("black", 104), C_INK, align="center")
    draw_text(canvas, "Time for fresh Blood.", W * 0.5, 706.0, f.make("black", 118), C_CRIMSON, align="center")
    pill_alpha = clamp(1.0 - max(0.0, t - 1.35) / 0.25)
    if pill_alpha > 0.01:
        draw_pill(
            canvas,
            W * 0.5,
            856.0,
            "BLEED-GIT v0.3.0  ·  0% C  ·  PURE BLOOD TLS 1.3",
            f.make("mono_med", 34),
            C_INK,
            C_WHITE,
            pad_x=44,
            h=72,
            alpha=pill_alpha,
        )

    # Top-center glossy Git-in-Blood droplet pulses like a heartbeat, then detaches & drops to splash-wipe!
    if t < 1.50:
        pulse = 1.0 + 0.035 * math.sin(t * 7.8)
        canvas.save()
        canvas.translate(W * 0.5, 255.0)
        canvas.scale(pulse, pulse)
        draw_blood_droplet_git_mark(canvas, 0.0, 0.0, 108.0)
        canvas.restore()
    else:
        dt = t - 1.50
        if dt < 0.42:
            u = dt / 0.42
            dy = 255.0 + (825.0 - 255.0) * (u * u)
            draw_glossy_droplet(canvas, W * 0.5, dy, 84.0, stretch_y=1.34, stretch_x=0.82)
        elif dt < 0.76:
            u = (dt - 0.42) / 0.34
            sq = math.sin(u * math.pi)
            draw_glossy_droplet(canvas, W * 0.5, 830.0 - sq * 36.0, 86.0, stretch_y=0.66 + 0.44 * u, stretch_x=1.48 - 0.48 * u)
        else:
            st = (dt - 0.76) / 0.94
            rad = ease_in_out_cubic(st) * 1480.0
            wipe = skia.Path()
            wipe.addCircle(W * 0.5, 790.0, max(1.0, rad))
            canvas.drawPath(wipe, skia.Paint(AntiAlias=True, Color=C_CRIMSON))
            if st > 0.14:
                canvas.save()
                canvas.clipPath(wipe, doAntiAlias=True)
                draw_text(
                    canvas,
                    "Meet Bleed-Git.",
                    W * 0.5,
                    H * 0.54,
                    f.make("black", 140),
                    C_WHITE,
                    align="center",
                    alpha=clamp((st - 0.14) / 0.22),
                )
                canvas.restore()


# ---------------------------------------------------------------------------
# Scene 2 (3.2 - 7.6s): GIANT IV Blood Bag -> Git Engine + Shaking C Trash Bin!
# ---------------------------------------------------------------------------

def draw_trash_bin(canvas: skia.Canvas, cx: float, top_y: float, shake: float, f: Fonts) -> None:
    """Playful bold vector trash bin that wobbles whenever legacy C chunks drop into it."""
    canvas.save()
    canvas.translate(cx, top_y + 70.0)
    canvas.rotate(shake * 7.5)
    canvas.translate(0.0, -70.0)

    # Bin body trapezoid
    body = skia.Path()
    body.moveTo(-88, 16)
    body.lineTo(88, 16)
    body.lineTo(68, 134)
    body.lineTo(-68, 134)
    body.close()
    canvas.drawPath(body, skia.Paint(AntiAlias=True, Color=C_INK))
    canvas.drawRoundRect(skia.Rect.MakeXYWH(-100, -2, 200, 22), 11, 11, skia.Paint(AntiAlias=True, Color=C_INK_SUB))
    # Big crisp white label on the bin
    draw_text(canvas, "OLD C", 0, 92, f.make("black", 38), C_C_ORANGE, align="center")
    canvas.restore()


def draw_scene_2_transfusion(canvas: skia.Canvas, t: float, f: Fonts) -> None:
    """local t: 0..4.4s — Giant IV bag pumps Blood into Git while C99/malloc/libgit2 drop into trash."""
    draw_mint_bg(canvas)

    prog = ease_in_out_cubic((t - 0.20) / 3.45)

    # ONE HUGE headline — zero tiny subtitles!
    draw_text(canvas, "Drain the C.  Pump in Blood.", W * 0.5, 132, f.make("black", 90), C_INK, align="center")

    # --- LEFT: GIANT HANGING IV BLOOD BAG ---
    bag_x, bag_y, bag_w, bag_h = 128.0, 226.0, 390.0, 510.0
    bag_rect = skia.Rect.MakeXYWH(bag_x, bag_y, bag_w, bag_h)

    canvas.drawLine(bag_x + bag_w * 0.5, 174.0, bag_x + bag_w * 0.5, bag_y, skia.Paint(AntiAlias=True, StrokeWidth=9.0, Color=C_INK_SUB))
    sh = skia.Paint(AntiAlias=True, Color=skia.Color(15, 40, 32, 34))
    sh.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 18.0))
    canvas.drawRoundRect(skia.Rect.MakeXYWH(bag_x, bag_y + 14, bag_w, bag_h), 50, 50, sh)
    canvas.drawRoundRect(bag_rect, 50, 50, skia.Paint(AntiAlias=True, Color=C_GLASS))

    bag_level = 0.92 - 0.72 * prog
    draw_sloshing_liquid_rect(canvas, bag_rect, 48.0, bag_level, t, C_CRIMSON_HI, C_CRIMSON_DARK, wave_amp=10.0, phase_offset=0.4)
    canvas.drawRoundRect(bag_rect, 50, 50, skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=6.5, Color=C_GLASS_EDGE))

    # Big bold medical bag label
    sticker = skia.Rect.MakeXYWH(bag_x + 36, bag_y + 66, bag_w - 72, 168)
    canvas.drawRoundRect(sticker, 20, 20, skia.Paint(AntiAlias=True, Color=skia.Color(255, 255, 255, 238)))
    draw_text(canvas, "BLOOD", bag_x + bag_w * 0.5, bag_y + 146, f.make("black", 68), C_CRIMSON, align="center")
    draw_text(canvas, "0% C · v0.0.23", bag_x + bag_w * 0.5, bag_y + 206, f.make("mono_med", 30), C_INK, align="center")

    # Big drip chamber with giant falling crimson droplet
    dc_x = bag_x + bag_w * 0.5
    dc_rect = skia.Rect.MakeXYWH(dc_x - 32, bag_y + bag_h, 64, 108)
    canvas.drawRoundRect(dc_rect, 18, 18, skia.Paint(AntiAlias=True, Color=C_GLASS))
    canvas.drawRoundRect(dc_rect, 18, 18, skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=4.5, Color=C_GLASS_EDGE))
    if prog < 0.98:
        drop_u = (t * 2.9) % 1.0
        draw_glossy_droplet(canvas, dc_x, bag_y + bag_h + 24.0 + drop_u * 62.0, 14.0, stretch_y=1.22)

    # --- CENTER: THICK CURVED IV TUBE ---
    tube = skia.Path()
    tube.moveTo(dc_x, bag_y + bag_h + 108.0)
    tube.cubicTo(dc_x, 1020.0, 740.0, 1020.0, 780.0, 610.0)
    tube.cubicTo(815.0, 355.0, 945.0, 480.0, 1070.0, 480.0)

    canvas.drawPath(tube, skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=34.0, StrokeCap=skia.Paint.kRound_Cap, Color=C_GLASS))
    canvas.drawPath(tube, skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=22.0, StrokeCap=skia.Paint.kRound_Cap, Color=C_CRIMSON))
    dash = skia.DashPathEffect.Make([44.0, 62.0], -t * 480.0)
    canvas.drawPath(
        tube,
        skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=10.5, StrokeCap=skia.Paint.kRound_Cap, Color=C_CRIMSON_HI, PathEffect=dash),
    )
    canvas.drawPath(tube, skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=34.0, StrokeCap=skia.Paint.kRound_Cap, Color=skia.Color(146, 182, 169, 125)))

    # --- RIGHT: GIANT GIT ENGINE TANK ---
    eng_x, eng_y, eng_w, eng_h = 1070.0, 224.0, 720.0, 512.0
    eng_rect = skia.Rect.MakeXYWH(eng_x, eng_y, eng_w, eng_h)

    sh2 = skia.Paint(AntiAlias=True, Color=skia.Color(15, 40, 32, 36))
    sh2.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 18.0))
    canvas.drawRoundRect(skia.Rect.MakeXYWH(eng_x, eng_y + 14, eng_w, eng_h), 42, 42, sh2)
    canvas.drawRoundRect(eng_rect, 42, 42, skia.Paint(AntiAlias=True, Color=C_GLASS))

    if prog < 0.85:
        draw_sloshing_liquid_rect(canvas, eng_rect, 40.0, clamp(1.0 - prog * 1.15), t, C_C_ORANGE, C_C_ORANGE_DK, wave_amp=6.0, phase_offset=2.0)
    draw_sloshing_liquid_rect(canvas, eng_rect, 40.0, prog, t, C_CRIMSON_HI, C_CRIMSON_DARK, wave_amp=11.0, phase_offset=0.0)
    canvas.drawRoundRect(eng_rect, 42, 42, skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=6.5, Color=C_INK))

    # GIANT Git icon + GIANT numbers inside engine
    fg_main = C_WHITE if prog > 0.45 else C_INK
    draw_git_branch_icon(canvas, eng_x + 126, eng_y + 252, 1.78, fg_main, C_CRIMSON if prog > 0.45 else C_C_ORANGE)
    cmds_now = int(round(146 * prog))
    pct_c = 100 - int(round(100 * prog))
    draw_text(canvas, f"{cmds_now}", eng_x + 250, eng_y + 252, f.make("black", 148), fg_main)
    draw_text(canvas, "GIT COMMANDS", eng_x + 254, eng_y + 320, f.make("black", 42), fg_main)
    draw_text(canvas, f"{pct_c}% C LEFT", eng_x + 254, eng_y + 394, f.make("mono_med", 42), C_WHITE if prog > 0.25 else C_INK)

    # --- FUNNY BOTTOM DRAIN FLUSHING BIG LEGACY C CHUNKS INTO SHAKING TRASH BIN ---
    drain_x = eng_x + eng_w * 0.72
    canvas.drawRect(skia.Rect.MakeXYWH(drain_x - 20, eng_y + eng_h, 40, 56), skia.Paint(AntiAlias=True, Color=C_GLASS_EDGE))

    chunks = ["OpenSSL", "malloc()", "C99", "libgit2"]
    bin_shake = 0.0
    if 0.06 < prog < 0.96:
        drop_phase = t * 1.45
        ci = int(drop_phase) % len(chunks)
        clbl = chunks[ci]
        cu = drop_phase % 1.0
        cy = eng_y + eng_h + 62.0 + cu * 135.0
        rot = math.sin(cu * math.pi * 2.0 + ci) * 14.0
        if cu > 0.78:
            bin_shake = math.sin((cu - 0.78) * 55.0)
        canvas.save()
        canvas.translate(drain_x + math.sin(ci * 2.3) * 14.0, cy)
        canvas.rotate(rot)
        draw_pill(canvas, 0, 0, clbl, f.make("mono_med", 30), C_C_ORANGE, C_WHITE, pad_x=22, h=48, alpha=clamp(1.0 - max(0.0, cu - 0.80) / 0.20))
        canvas.restore()

    draw_trash_bin(canvas, drain_x, 894.0, bin_shake, f)


# ---------------------------------------------------------------------------
# Scene 3 (7.6 - 12.4s): GIANT Beakers & GIANT Numbers (Zero Small Text!)
# ---------------------------------------------------------------------------

def draw_big_beaker_card(
    canvas: skia.Canvas,
    cx: float,
    top_y: float,
    big_win: str,
    stock_val: str,
    blood_val: str,
    stock_fill: float,
    blood_fill: float,
    t: float,
    f: Fonts,
    sweat: bool = False,
) -> None:
    card_w, card_h = 564.0, 688.0
    x0 = cx - card_w * 0.5
    card = skia.Rect.MakeXYWH(x0, top_y, card_w, card_h)

    sh = skia.Paint(AntiAlias=True, Color=skia.Color(15, 40, 32, 28))
    sh.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 16.0))
    canvas.drawRoundRect(skia.Rect.MakeXYWH(x0, top_y + 12, card_w, card_h), 36, 36, sh)
    canvas.drawRoundRect(card, 36, 36, skia.Paint(AntiAlias=True, Color=C_MINT_CARD))
    canvas.drawRoundRect(card, 36, 36, skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=3.0, Color=C_MINT_GRID))

    # ONE GIANT crimson win headline at top of card!
    draw_text(canvas, big_win, cx, top_y + 82, f.make("black", 56), C_CRIMSON, align="center")

    # Tall glossy beakers
    bw, bh = 210.0, 396.0
    by = top_y + 126.0
    left_x = cx - bw - 22.0
    right_x = cx + 22.0

    for bx, fill, top_c, bot_c, lbl, val, is_blood in [
        (left_x, stock_fill, C_C_ORANGE, C_C_ORANGE_DK, "GIT (C)", stock_val, False),
        (right_x, blood_fill, C_CRIMSON_HI, C_CRIMSON_DARK, "BLOOD", blood_val, True),
    ]:
        brect = skia.Rect.MakeXYWH(bx, by, bw, bh)
        canvas.drawRoundRect(brect, 26, 26, skia.Paint(AntiAlias=True, Color=C_GLASS))
        draw_sloshing_liquid_rect(canvas, brect, 24.0, fill, t, top_c, bot_c, wave_amp=8.0 if is_blood else 6.0, phase_offset=0.0 if is_blood else 1.7)
        tp = skia.Paint(AntiAlias=True, Color=skia.Color(15, 22, 20, 72), StrokeWidth=3.0)
        for k in range(1, 4):
            ty = by + bh * (k / 4.0)
            canvas.drawLine(bx + 14, ty, bx + 38, ty, tp)
        canvas.drawRoundRect(brect, 26, 26, skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=5.0, Color=C_CRIMSON if is_blood else C_GLASS_EDGE))

        draw_text(canvas, val, bx + bw * 0.5, by + bh + 58, f.make("black", 48), C_CRIMSON if is_blood else C_INK, align="center")
        draw_text(canvas, lbl, bx + bw * 0.5, by + bh + 106, f.make("black", 32), C_INK_SUB, align="center")

    # BIGGER comical sweat drops popping off C Git while it wheezes!
    if sweat:
        for si in range(2):
            su = (t * 2.2 + si * 0.5) % 1.0
            sx = left_x - 8.0 - su * 36.0
            sy = by + 48.0 + si * 46.0 - math.sin(su * math.pi) * 34.0 + su * 36.0
            draw_glossy_droplet(
                canvas,
                sx,
                sy,
                14.5 * (1.0 - su * 0.35),
                stretch_y=1.18,
                color_hi=skia.Color(175, 228, 255),
                color_mid=C_SWEAT,
                color_dk=skia.Color(38, 118, 198),
            )


def draw_scene_3_beakers(canvas: skia.Canvas, t: float, f: Fonts, facts: dict[str, float]) -> None:
    """local t: 0..4.8s — Three huge beaker cards + giant 21/21 banner."""
    draw_mint_bg(canvas)

    draw_text(canvas, "Faster.  Lighter.  Smaller.", W * 0.5, 134, f.make("black", 92), C_INK, align="center")

    p_fast = ease_out_cubic((t - 0.15) / 0.85)
    p_slow = ease_in_out_cubic((t - 0.15) / 2.60)
    sweating = 0.40 < t < 2.95

    draw_big_beaker_card(
        canvas,
        cx=344,
        top_y=188,
        big_win=f"{facts['bin_ratio']:.1f}x SMALLER",
        stock_val=f"{facts['stock_bin_mb']:.1f} MB",
        blood_val=f"{facts['blood_bin_mb']:.2f} MB",
        stock_fill=0.88 * p_slow,
        blood_fill=0.18 * p_fast,
        t=t,
        f=f,
        sweat=False,
    )
    draw_big_beaker_card(
        canvas,
        cx=960,
        top_y=188,
        big_win=f"{facts['repack_speedup']:.2f}x FASTER",
        stock_val=f"{facts['repack_s_ms']:.0f} ms",
        blood_val=f"{facts['repack_b_ms']:.0f} ms",
        stock_fill=0.88 * p_slow,
        blood_fill=0.31 * p_fast,
        t=t,
        f=f,
        sweat=sweating,
    )
    draw_big_beaker_card(
        canvas,
        cx=1576,
        top_y=188,
        big_win=f"{facts['repack_rss_ratio']:.2f}x LESS RAM",
        stock_val=f"{facts['repack_s_rss']:.0f} MiB",
        blood_val=f"{facts['repack_b_rss']:.1f} MiB",
        stock_fill=0.88 * p_slow,
        blood_fill=0.23 * p_fast,
        t=t,
        f=f,
        sweat=sweating,
    )

    if t >= 2.50:
        bt = (t - 2.50) / 0.30
        e = ease_out_back(bt)
        canvas.save()
        canvas.translate(W * 0.5, 976.0)
        sc = 0.86 + 0.14 * e
        canvas.scale(sc, sc)
        draw_pill(
            canvas,
            0,
            0,
            "21 / 21 BENCHMARKS WON",
            f.make("black", 48),
            C_INK,
            C_WHITE,
            pad_x=56,
            h=92,
            alpha=clamp(bt),
        )
        canvas.restore()


# ---------------------------------------------------------------------------
# Scene 4 (12.4 - 15.6s): Giant 2-Line Stock `git fsck` + [ BLOODWORK: CLEAN ]
# ---------------------------------------------------------------------------

def draw_scene_4_lab_proof(canvas: skia.Canvas, t: float, f: Fonts) -> None:
    """local t: 0..3.2s — Huge legible terminal (only 2 giant lines!) + big green stamp."""
    draw_mint_bg(canvas)

    draw_text(canvas, "Even Stock Git approves.", W * 0.5, 162, f.make("black", 96), C_INK, align="center")

    tx, ty, tw, th = 160.0, 236.0, 1600.0, 620.0
    sh = skia.Paint(AntiAlias=True, Color=skia.Color(15, 30, 26, 55))
    sh.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 22.0))
    canvas.drawRoundRect(skia.Rect.MakeXYWH(tx, ty + 16, tw, th), 34, 34, sh)

    trect = skia.Rect.MakeXYWH(tx, ty, tw, th)
    canvas.drawRoundRect(trect, 34, 34, skia.Paint(AntiAlias=True, Color=C_TERM_BG))
    canvas.save()
    cpath = skia.Path()
    cpath.addRRect(skia.RRect.MakeRectXY(trect, 34, 34))
    canvas.clipPath(cpath, doAntiAlias=True)
    canvas.drawRect(skia.Rect.MakeXYWH(tx, ty, tw, 76), skia.Paint(AntiAlias=True, Color=C_TERM_BAR))
    canvas.restore()

    for i, c in enumerate([C_CRIMSON_HI, C_AMBER, C_GREEN]):
        canvas.drawCircle(tx + 44 + i * 34, ty + 38, 11.5, skia.Paint(AntiAlias=True, Color=c))
    canvas.drawRoundRect(trect, 34, 34, skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=4.5, Color=C_CRIMSON))

    # ONLY TWO GIANT LINES — instantly readable on a tiny phone screen!
    if t >= 0.15:
        a1 = ease_out_cubic((t - 0.15) / 0.18)
        draw_text(canvas, "$ git fsck --strict", tx + 76, ty + 230, f.make("mono_med", 64), C_WHITE, alpha=a1)

    if t >= 0.90:
        a2 = ease_out_cubic((t - 0.90) / 0.18)
        draw_text(canvas, "100% PASS · 0 ERRORS", tx + 76, ty + 365, f.make("mono_med", 68), C_GREEN, alpha=a2)

    # Giant tilted green lab stamp centered cleanly in lower open space!
    if t >= 1.45:
        st = (t - 1.45) / 0.18
        e = ease_out_back(st)
        canvas.save()
        canvas.translate(tx + tw * 0.5, ty + 522.0)
        canvas.rotate(-4.0)
        sc = 1.75 - 0.75 * clamp(e, 0.0, 1.12)
        canvas.scale(sc, sc)
        sbox = skia.Rect.MakeXYWH(-345, -66, 690, 132)
        canvas.drawRoundRect(sbox, 20, 20, skia.Paint(AntiAlias=True, Color=C_GREEN_DK))
        canvas.drawRoundRect(sbox, 20, 20, skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=8.0, Color=C_WHITE))
        draw_text(canvas, "BLOODWORK: CLEAN", 0, 22, f.make("black", 62), C_WHITE, align="center")
        canvas.restore()

    if t >= 1.68:
        ap = ease_out_cubic((t - 1.68) / 0.22)
        draw_pill(
            canvas,
            W * 0.5,
            966.0,
            "182 BLOOD TESTS  ·  0 WARNINGS  ·  CI GREEN",
            f.make("mono_med", 34),
            C_INK,
            C_WHITE,
            pad_x=46,
            h=74,
            alpha=ap,
        )


# ---------------------------------------------------------------------------
# Scene 5 (15.4 - 19.0s): ECG Flatline -> [ NO. ] -> DEFIBRILLATOR ZAP -> [ YES. ] PURE BLOOD TLS 1.3!
# ---------------------------------------------------------------------------

def draw_scene_5_flatline(canvas: skia.Canvas, t: float, f: Fonts) -> None:
    """local t: 0..3.6s — Flatline fakeout [ NO. ] smashed by defibrillator [ YES. ] Pure-Blood TLS 1.3!"""
    canvas.clear(C_TERM_BG)

    gp = skia.Paint(AntiAlias=False, Color=skia.Color(52, 211, 128, 16), StrokeWidth=1.0)
    for x in range(0, W, 64):
        canvas.drawLine(x, 0, x, H, gp)
    for y in range(0, H, 64):
        canvas.drawLine(0, y, W, y, gp)

    revived = t >= 1.70
    flat = (0.65 <= t < 1.70)
    if revived:
        ecg_col = C_GREEN
        bpm_txt = "128 BPM · REVIVED!"
        ecg_t = t * 1.75
    elif flat:
        ecg_col = C_CRIMSON_HI
        bpm_txt = "0 BPM · FLATLINE"
        ecg_t = t
    else:
        ecg_col = C_GREEN
        bpm_txt = "72 BPM"
        ecg_t = t

    draw_ecg_line(canvas, 80, W - 80, 152, 74.0, ecg_t, ecg_col, flat=flat, alpha=0.94, stroke=6.5)
    draw_text(canvas, bpm_txt, W - 90, 92, f.make("black", 40), ecg_col, align="right")

    aq = ease_out_cubic(t / 0.18)
    draw_text(
        canvas,
        "\"Clone GitHub over HTTPS?\"",
        W * 0.5,
        336.0,
        f.make("black", 94),
        C_WHITE,
        align="center",
        alpha=aq,
    )

    # Phase A: [ NO. ] slams at 0.75s, then gets blasted away at 1.70s!
    if 0.75 <= t < 2.20:
        st = (t - 0.75) / 0.14
        e = ease_out_back(st)
        shake = math.sin((t - 0.75) * 90.0) * 15.0 * max(0.0, 1.0 - (t - 0.75) / 0.25)
        if revived:
            dt = (t - 1.70) / 0.50
            fly_x = dt * 620.0
            fly_y = -dt * 240.0 + (dt * dt) * 480.0
            fly_rot = -5.0 + dt * 42.0
            no_alpha = clamp(1.0 - dt * 1.8)
            sc = 1.0 - dt * 0.25
        else:
            fly_x, fly_y, fly_rot, no_alpha = 0.0, 0.0, -5.0, 1.0
            sc = 2.0 - 1.0 * clamp(e, 0.0, 1.15)
        if no_alpha > 0.01:
            canvas.save()
            canvas.translate(W * 0.5 + shake + fly_x, 578.0 + shake * 0.45 + fly_y)
            canvas.rotate(fly_rot)
            canvas.scale(sc, sc)
            box = skia.Rect.MakeXYWH(-300, -120, 600, 240)
            p_bg = skia.Paint(AntiAlias=True, Color=C_CRIMSON)
            p_bg.setAlphaf(no_alpha)
            p_st = skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=10.0, Color=C_WHITE)
            p_st.setAlphaf(no_alpha)
            canvas.drawRoundRect(box, 26, 26, p_bg)
            canvas.drawRoundRect(box, 26, 26, p_st)
            draw_text(canvas, "NO.", 0, 68, f.make("black", 192), C_WHITE, align="center", alpha=no_alpha)
            canvas.restore()

    # Defibrillator shockwave ring + electric flash at 1.70s!
    if 1.70 <= t < 2.25:
        zt = (t - 1.70) / 0.55
        if zt < 0.22:
            flash = skia.Paint(AntiAlias=True, Color=skia.Color(255, 252, 230, int(185 * (1.0 - zt / 0.22))))
            canvas.drawRect(skia.Rect.MakeWH(W, H), flash)
        ring = skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=max(2.0, 18.0 * (1.0 - zt)), Color=C_GREEN)
        ring.setAlphaf(clamp(1.0 - zt))
        canvas.drawCircle(W * 0.5, 578.0, 120.0 + ease_out_cubic(zt) * 760.0, ring)

    # Phase B: Giant [ YES. ] slams in at 1.70s!
    if revived:
        yt = (t - 1.70) / 0.16
        ye = ease_out_back(yt)
        yshake = math.sin((t - 1.70) * 95.0) * 14.0 * max(0.0, 1.0 - (t - 1.70) / 0.26)
        canvas.save()
        canvas.translate(W * 0.5 + yshake, 578.0 + yshake * 0.4)
        canvas.rotate(3.0)
        ysc = 1.95 - 0.95 * clamp(ye, 0.0, 1.14)
        canvas.scale(ysc, ysc)
        ybox = skia.Rect.MakeXYWH(-330, -124, 660, 248)
        canvas.drawRoundRect(ybox, 26, 26, skia.Paint(AntiAlias=True, Color=C_GREEN_DK))
        canvas.drawRoundRect(ybox, 26, 26, skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=10.0, Color=C_WHITE))
        draw_text(canvas, "YES.", 0, 68, f.make("black", 192), C_WHITE, align="center")
        canvas.restore()

    if t >= 2.02:
        a2 = ease_out_cubic((t - 2.02) / 0.20)
        draw_text(canvas, "Pure-Blood TLS 1.3 + X.509.", W * 0.5, 844.0, f.make("black", 62), C_WHITE, align="center", alpha=a2)
        draw_text(canvas, "Zero OpenSSL  ·  GitHub · GitLab · Codeberg", W * 0.5, 922.0, f.make("mono_med", 38), C_GREEN, align="center", alpha=a2)


# ---------------------------------------------------------------------------
# Scene 6 (19.0 - 22.0s): Heartbeat Restart + GIANT Surgical Mint Finale
# ---------------------------------------------------------------------------

def draw_scene_6_finale(canvas: skia.Canvas, t: float, f: Fonts) -> None:
    draw_mint_bg(canvas)
    draw_ecg_line(canvas, 0, W, 325.0, 72.0, t, C_CRIMSON, alpha=0.14, stroke=5.0)

    if t < 0.78:
        draw_blood_splatter(canvas, W * 0.5, 325.0, t / 0.78, max_r=560.0)

    e = ease_out_back(t / 0.36)
    pulse = 1.0 + 0.03 * math.sin(t * 7.5) if t > 0.4 else 1.0
    canvas.save()
    canvas.translate(W * 0.5, 325.0)
    sc = (0.20 + 0.80 * e) * pulse
    canvas.scale(sc, sc)
    draw_blood_droplet_git_mark(canvas, 0.0, 0.0, 118.0)
    canvas.restore()

    a1 = ease_out_cubic((t - 0.18) / 0.26)
    draw_text(canvas, "Bleed-Git", W * 0.5, 616.0 + 18.0 * (1.0 - a1), f.make("black", 150), C_INK, align="center", alpha=a1)

    a2 = ease_out_cubic((t - 0.40) / 0.26)
    draw_text(canvas, "Git + TLS 1.3, written in Blood.", W * 0.5, 712.0, f.make("black", 62), C_CRIMSON, align="center", alpha=a2)

    a3 = ease_out_cubic((t - 0.62) / 0.26)
    draw_pill(
        canvas,
        W * 0.5,
        838.0,
        "v0.3.0  ·  0% C  ·  MIT  ·  github.com/duketopceo/bleed-git",
        f.make("mono_med", 34),
        C_INK,
        C_WHITE,
        pad_x=44,
        h=74,
        alpha=a3,
    )
    draw_text(canvas, "#ThereWillBeBlood", W * 0.5, 954.0, f.make("black", 46), C_CRIMSON, align="center", alpha=a3)


def render_frame(canvas: skia.Canvas, frame_idx: int, f: Fonts, facts: dict[str, float]) -> None:
    t = frame_idx / FPS
    if t < 3.2:
        draw_scene_1_hook(canvas, t, f)
    elif t < 7.6:
        draw_scene_2_transfusion(canvas, t - 3.2, f)
    elif t < 12.4:
        draw_scene_3_beakers(canvas, t - 7.6, f, facts)
    elif t < 15.4:
        draw_scene_4_lab_proof(canvas, t - 12.4, f)
    elif t < 19.0:
        draw_scene_5_flatline(canvas, t - 15.4, f)
    else:
        draw_scene_6_finale(canvas, t - 19.0, f)


# ---------------------------------------------------------------------------
# Procedural Stereo Audio (Playful Pulse + Trash Clanks + ECG Flatline Beep!)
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
        rng = np.random.default_rng(int(start * 10000) + 41)
        noise = rng.standard_normal(i1 - i0)
        noise = np.diff(noise, prepend=0.0)
        lt = np.arange(i1 - i0, dtype=np.float64) / sr
        sig = noise * np.exp(-lt / (dur * 0.35)) * amp
        L[i0:i1] += sig
        R[i0:i1] += sig

    bpm = 126.0
    step = 60.0 / bpm / 2.0
    bass = [65.41, 65.41, 73.42, 82.41, 98.00, 82.41, 73.42, 65.41]
    k = 0
    while True:
        bt = k * step
        if bt >= 15.35:
            break
        if bt >= 0.20:
            if k % 2 == 0:
                add_kick(bt, 0.38 if bt >= 3.2 else 0.24)
                bn = bass[(k // 2) % len(bass)]
                add_tone(bt, 0.24, bn, bn * 0.99, 0.17 if bt >= 3.2 else 0.11, 0.0, "tri")
            if bt >= 3.2 and k % 2 == 1:
                add_hat(bt, 0.07)
        k += 1

    # Scene 1: bouncy boing + splash wipe
    add_tone(2.05, 0.16, 175.0, 360.0, 0.26, 0.0, "sine")
    add_kick(2.37, 0.70)
    add_tone(2.37, 0.32, 420.0, 105.0, 0.26, 0.0, "sine")

    # Scene 2: liquid drip bloops + playful trash plinks
    for d in range(8):
        dt = 3.50 + d * 0.44
        add_tone(dt, 0.09, 360.0 + d * 32.0, 620.0 + d * 38.0, 0.13, -0.35 + 0.10 * d, "sine")

    # Scene 3: crisp wins + 21/21 slam
    add_tone(8.55, 0.20, 659.25, 659.25, 0.20, 0.25, "tri")
    add_kick(10.10, 0.58)
    add_tone(10.10, 0.35, 523.25, 523.25, 0.18, 0.0, "tri")

    # Scene 4: 2 punchy ticks + [ BLOODWORK: CLEAN ] slam
    add_tone(12.55, 0.055, 760.0, 880.0, 0.14, 0.0, "sine")
    add_tone(13.30, 0.12, 659.25, 880.0, 0.18, 0.0, "tri")
    add_kick(13.85, 0.68)
    add_tone(13.85, 0.28, 587.33, 880.0, 0.24, 0.15, "tri")

    # Scene 5: Heartbeat -> FLATLINE BEEEEEP at 16.05s -> [ NO. ] SLAM at 16.15s -> DEFIBRILLATOR CHARGE + [ YES. ] ZAP at 17.10s!
    add_flat_beep(15.55, 0.07, 980.0, 0.18)
    add_flat_beep(15.86, 0.07, 980.0, 0.18)
    add_flat_beep(16.05, 0.90, 980.0, 0.13)
    add_kick(16.15, 0.85)
    add_tone(16.15, 0.24, 128.0, 34.0, 0.50, 0.0, "square")
    add_hat(16.15, 0.28, 0.08)

    # Defibrillator charge whine -> SHOCK + [ YES. ] slam!
    add_tone(16.92, 0.18, 720.0, 2650.0, 0.22, 0.0, "sine", decay=0.95)
    add_kick(17.10, 0.96)
    add_hat(17.10, 0.42, 0.11)
    for freq, pan in [(261.63, -0.25), (329.63, 0.25), (392.00, -0.15), (523.25, 0.20)]:
        add_tone(17.10, 0.85, freq, freq * 1.005, 0.18, pan, "tri", decay=0.42)
    add_flat_beep(17.65, 0.07, 1175.0, 0.16)
    add_flat_beep(18.12, 0.07, 1175.0, 0.16)
    add_flat_beep(18.58, 0.07, 1175.0, 0.16)

    # Scene 6: lub-DUB restart + finale chord
    add_kick(18.96, 0.56)
    add_kick(19.14, 0.68)
    for freq, pan in [(130.81, 0.0), (261.63, -0.25), (329.63, 0.25), (392.00, -0.15), (523.25, 0.20)]:
        add_tone(19.14, 2.75, freq, freq, 0.15, pan, "sine", decay=0.45)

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

        render_frame(canvas, int(20.4 * FPS), fonts, facts)
        surface.makeImageSnapshot().save(str(OUT_POSTER), skia.kJPEG, 92)

    print(f"Rendered {OUT_MP4} ({OUT_MP4.stat().st_size:,} bytes)")
    print(f"Poster   {OUT_POSTER} ({OUT_POSTER.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
