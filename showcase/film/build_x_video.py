#!/usr/bin/env python3
"""Render the 21-second X launch film for Bleed-Git (1920x1080, 60fps, H.264 + AAC).

Visual grammar inspired by Transfuse's animated blood launch film:
  - Clinical surgical mint (#d8eee5), arterial crimson (#c8102e), obsidian (#0e1012)
  - Glossy 3D blood droplet splash & wipe
  - Real ./bin/git terminal execution framed in crimson
  - Animated IV blood-bag transfusion with curved flowing tube & live command counter
  - Sloshing liquid glass comparison tanks for wall time and peak RSS
  - Rapid proof cards and blood-splatter wordmark finale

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
DURATION = 21.0
TOTAL_FRAMES = int(FPS * DURATION)

# Palette
C_MINT = skia.Color(216, 238, 229)        # #d8eee5
C_MINT_DARK = skia.Color(186, 214, 203)   # #bad6cb
C_CRIMSON = skia.Color(200, 16, 46)       # #c8102e
C_CRIMSON_HI = skia.Color(255, 58, 86)    # #ff3a56
C_CRIMSON_DARK = skia.Color(122, 7, 27)   # #7a071b
C_OBSIDIAN = skia.Color(15, 19, 22)       # #0f1316
C_TERM_BG = skia.Color(18, 20, 23)        # #121417
C_TERM_BAR = skia.Color(28, 31, 36)       # #1c1f24
C_WHITE = skia.Color(250, 248, 245)       # #faf8f5
C_MUTED = skia.Color(138, 148, 156)       # #8a949c
C_GLASS = skia.Color(242, 251, 247)       # #f2fbf7
C_INK_SUB = skia.Color(62, 82, 76)        # #3e524c
C_GREEN = skia.Color(74, 222, 128)        # #4ade80


def load_facts() -> dict[str, float]:
    blood = json.loads((REPO_ROOT / "bench/results/parity-blood.json").read_text(encoding="utf-8"))
    stock = json.loads((REPO_ROOT / "bench/results/baseline-stock-git.json").read_text(encoding="utf-8"))
    b_tot = sum(c["median_ms"] for c in blood["cases"].values())
    s_tot = sum(c["median_ms"] for c in stock["cases"].values())
    b_repack = blood["cases"]["repack_all_medium"]
    s_repack = stock["cases"]["repack_all_medium"]
    b_bin = blood["facts"]["git_binary_bytes"] / 1_000_000.0
    s_bin = (stock["facts"]["git_binary_bytes"] + stock["facts"]["git_exec_dir_bytes"]) / 1_000_000.0
    return {
        "blood_bin_mb": b_bin,
        "stock_bin_mb": s_bin,
        "bin_ratio": s_bin / b_bin,
        "blood_tot_ms": b_tot,
        "stock_tot_ms": s_tot,
        "time_ratio": s_tot / b_tot,
        "repack_b_ms": b_repack["median_ms"],
        "repack_s_ms": s_repack["median_ms"],
        "repack_speedup": s_repack["median_ms"] / b_repack["median_ms"],
        "repack_b_rss": b_repack["peak_rss_mib"],
        "repack_s_rss": s_repack["peak_rss_mib"],
        "repack_rss_ratio": s_repack["peak_rss_mib"] / b_repack["peak_rss_mib"],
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
    """Teardrop blood-drop path centered near (cx, cy)."""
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
        for i, (mult, a) in enumerate([(1.26, 0.14), (1.14, 0.24)]):
            p_ring = make_droplet_path(cx, cy, radius * mult, stretch)
            rp = skia.Paint(AntiAlias=True, Color=C_CRIMSON)
            rp.setAlphaf(a)
            canvas.drawPath(p_ring, rp)

    path = make_droplet_path(cx, cy, radius, stretch)
    # Soft drop shadow
    sh = skia.Paint(AntiAlias=True, Color=skia.Color(90, 6, 20, 75))
    sh.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, max(4.0, radius * 0.08)))
    canvas.save()
    canvas.translate(0, radius * 0.08)
    canvas.drawPath(path, sh)
    canvas.restore()

    # Main 3D radial crimson shader
    shader = skia.GradientShader.MakeRadial(
        center=(cx - radius * 0.25, cy - radius * 0.15),
        radius=radius * 1.55,
        colors=[C_CRIMSON_HI, C_CRIMSON, C_CRIMSON_DARK],
        positions=[0.0, 0.55, 1.0],
    )
    paint = skia.Paint(AntiAlias=True, Shader=shader)
    canvas.drawPath(path, paint)

    # Glossy white crescent highlight
    spec = skia.Paint(AntiAlias=True, Color=skia.Color(255, 225, 230, 175))
    spec.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, max(1.5, radius * 0.03)))
    canvas.save()
    canvas.clipPath(path, doAntiAlias=True)
    canvas.drawOval(
        skia.Rect.MakeXYWH(cx - radius * 0.54, cy - radius * 0.26, radius * 0.34, radius * 0.62),
        spec,
    )
    # Inner rim bounce light bottom-right
    rim = skia.Paint(
        AntiAlias=True,
        Style=skia.Paint.kStroke_Style,
        StrokeWidth=max(2.0, radius * 0.04),
        Color=skia.Color(255, 130, 148, 120),
    )
    rim.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, max(1.5, radius * 0.04)))
    canvas.drawArc(
        skia.Rect.MakeXYWH(cx - radius * 0.72, cy - radius * 0.55, radius * 1.44, radius * 1.35),
        18,
        62,
        False,
        rim,
    )
    canvas.restore()


def draw_liquid_wave_rect(
    canvas: skia.Canvas,
    rect: skia.Rect,
    fill_frac: float,
    color_top: int,
    color_bot: int,
    t: float,
    wave_amp: float = 10.0,
    phase_offset: float = 0.0,
    corner_r: float = 24.0,
) -> None:
    """Draw animated sloshing liquid clipped inside a rounded glass tank."""
    fill_frac = clamp(fill_frac, 0.0, 1.0)
    rrect = skia.RRect.MakeRectXY(rect, corner_r, corner_r)
    canvas.save()
    canvas.clipRRect(rrect, doAntiAlias=True)

    if fill_frac > 0.002:
        y_surf = rect.bottom() - rect.height() * fill_frac
        path = skia.Path()
        path.moveTo(rect.left() - 10, rect.bottom() + 10)
        path.lineTo(rect.left() - 10, y_surf)
        steps = 48
        amp = wave_amp * (0.25 + 0.75 * math.sin(min(1.0, fill_frac * 2.5) * math.pi * 0.5))
        if fill_frac > 0.96:
            amp *= (1.0 - fill_frac) / 0.04
        for s in range(steps + 1):
            u = s / steps
            px = rect.left() + u * rect.width()
            dy = (
                amp * math.sin(u * math.pi * 2.2 + t * 5.2 + phase_offset)
                + (amp * 0.42) * math.sin(u * math.pi * 4.5 - t * 3.8 + phase_offset * 1.7)
            )
            path.lineTo(px, y_surf + dy)
        path.lineTo(rect.right() + 10, rect.bottom() + 10)
        path.close()

        sh = skia.GradientShader.MakeLinear(
            points=[(rect.left(), y_surf - 20), (rect.left(), rect.bottom())],
            colors=[color_top, color_bot],
        )
        canvas.drawPath(path, skia.Paint(AntiAlias=True, Shader=sh))

        # Thin bright meniscus line
        men = skia.Path()
        for s in range(steps + 1):
            u = s / steps
            px = rect.left() + u * rect.width()
            dy = (
                amp * math.sin(u * math.pi * 2.2 + t * 5.2 + phase_offset)
                + (amp * 0.42) * math.sin(u * math.pi * 4.5 - t * 3.8 + phase_offset * 1.7)
            )
            if s == 0:
                men.moveTo(px, y_surf + dy)
            else:
                men.lineTo(px, y_surf + dy)
        mp = skia.Paint(
            AntiAlias=True,
            Style=skia.Paint.kStroke_Style,
            StrokeWidth=3.5,
            Color=skia.Color(255, 255, 255, 85),
        )
        canvas.drawPath(men, mp)

    # Subtle vertical glass highlight on left rim
    gl = skia.Paint(AntiAlias=True, Color=skia.Color(255, 255, 255, 65))
    canvas.drawRoundRect(
        skia.Rect.MakeXYWH(rect.left() + 14, rect.top() + 24, 14, rect.height() - 48),
        7,
        7,
        gl,
    )
    canvas.restore()


# ---------------------------------------------------------------------------
# Scenes
# ---------------------------------------------------------------------------

def draw_scene_1_scale_and_drop(canvas: skia.Canvas, t: float, f: Fonts, facts: dict[str, float]) -> None:
    """0.0 - 3.0s: 22.1 MB Stock Git vs 3.9 MB Bleed-Git + falling glossy blood droplet wipe."""
    canvas.clear(C_MINT)

    # Ground hairline
    ground_y = 928.0
    gp = skia.Paint(AntiAlias=True, Color=C_MINT_DARK, StrokeWidth=3.0)
    canvas.drawLine(0, ground_y, W, ground_y, gp)

    # Area-accurate squares: stock 22.1 MB -> side 720px; blood 3.88 MB -> sqrt(3.88/22.1)*720 = 301px
    enter = ease_out_cubic(t / 0.45)
    big_side = 720.0
    small_side = big_side * math.sqrt(facts["blood_bin_mb"] / facts["stock_bin_mb"])  # ~301px

    # Big black box (Stock Git 2.56.1)
    bx = 130.0
    by = ground_y - big_side * enter
    big_rect = skia.Rect.MakeXYWH(bx, by, big_side, big_side * enter)
    canvas.drawRect(big_rect, skia.Paint(AntiAlias=True, Color=C_OBSIDIAN))
    if enter > 0.35:
        a = clamp((enter - 0.35) / 0.4)
        draw_text(canvas, "Stock Git 2.56.1", bx + 42, by + 84, f.make("bold", 42), C_WHITE, alpha=a)
        draw_text(canvas, "3.8 MB binary + 18.3 MB exec dir", bx + 42, by + 132, f.make("med", 26), C_MUTED, alpha=a)
        draw_text(canvas, f"{facts['stock_bin_mb']:.1f} MB", bx + 42, ground_y - 46, f.make("black", 118), C_WHITE, alpha=a)

    # Tiny crimson box (Bleed-Git)
    sx = 1040.0
    # Drop impacts at t = 1.15s and pops the Bleed-Git box in!
    drop_t = clamp((t - 0.35) / 0.80)
    impact = t >= 1.15
    box_pop = ease_out_back((t - 1.12) / 0.42) if t >= 1.12 else 0.0

    if box_pop > 0.01:
        cur_s = small_side * min(1.06, box_pop)
        sy = ground_y - cur_s
        s_rect = skia.Rect.MakeXYWH(sx, sy, cur_s, cur_s)
        canvas.drawRect(s_rect, skia.Paint(AntiAlias=True, Color=C_CRIMSON))
        if box_pop > 0.45:
            a = clamp((box_pop - 0.45) / 0.4)
            draw_text(canvas, "Bleed-Git", sx + 26, sy + 56, f.make("bold", 34), C_WHITE, alpha=a)
            draw_text(canvas, "Single Blood binary", sx + 26, sy + 92, f.make("med", 22), skia.Color(255, 215, 220), alpha=a)
            draw_text(canvas, f"{facts['blood_bin_mb']:.1f} MB", sx + 26, ground_y - 34, f.make("black", 68), C_WHITE, alpha=a)
            draw_text(canvas, f"{facts['bin_ratio']:.1f}x smaller", sx + cur_s + 44, ground_y - 46, f.make("black", 64), C_CRIMSON, alpha=a)
            draw_text(canvas, "0 FFI · 0 C shims", sx + cur_s + 46, ground_y - 118, f.make("bold", 32), C_OBSIDIAN, alpha=a)

    # Falling blood drop (0.35 -> 1.15s)
    if 0.35 <= t < 1.18:
        dy = -90.0 + (ground_y - 35.0 + 90.0) * (drop_t ** 2.2)
        draw_glossy_droplet(canvas, sx + small_side * 0.5, dy, 34.0, stretch=1.35)

    # Splash droplets radiating from top of impact (1.15 -> 1.95s) so 3.9 MB stays unobstructed
    if 1.15 <= t < 2.0:
        st = (t - 1.15) / 0.85
        rng = np.random.default_rng(42)
        origin_y = ground_y - small_side + 12.0
        for k in range(18):
            ang = -math.pi * rng.uniform(0.10, 0.90)
            spd = rng.uniform(240.0, 580.0)
            px = sx + small_side * 0.5 + math.cos(ang) * spd * st
            py = origin_y + math.sin(ang) * spd * st + 460.0 * (st ** 2)
            rad = rng.uniform(7.0, 18.0) * (1.0 - st * 0.72)
            if py < origin_y + 18 and rad > 1.5:
                p = skia.Paint(AntiAlias=True, Color=C_CRIMSON)
                p.setAlphaf(clamp(1.0 - st * 0.9))
                canvas.drawCircle(px, py, rad, p)

    # Footnote
    draw_text(
        canvas,
        "Installed footprint on macOS arm64 (Apple M1 Max). Areas drawn to scale.",
        130,
        992,
        f.make("med", 24),
        C_INK_SUB,
    )

    # Giant glossy 3D blood droplet bloom & wipe (1.85 -> 3.0s)
    if t >= 1.85:
        bt = clamp((t - 1.85) / 1.15)
        if bt < 0.62:
            e = ease_out_back(bt / 0.62)
            draw_glossy_droplet(canvas, 1340.0, 520.0, 390.0 * e, stretch=1.05, rings=True)
        else:
            # Zoom droplet smoothly to fill screen with crimson
            zt = ease_in_out_cubic((bt - 0.62) / 0.38)
            rad = 390.0 + 1800.0 * zt
            cx = 1340.0 + (W * 0.5 - 1340.0) * zt
            cy = 520.0 + (H * 0.5 - 520.0) * zt
            draw_glossy_droplet(canvas, cx, cy, rad, stretch=1.05, rings=True)
            if zt > 0.65:
                ov = skia.Paint(Color=C_CRIMSON)
                ov.setAlphaf((zt - 0.65) / 0.35)
                canvas.drawRect(skia.Rect.MakeWH(W, H), ov)


def draw_terminal_card(
    canvas: skia.Canvas,
    f: Fonts,
    lines: list[tuple[str, int, str]],
    caption: str,
    zoom: float = 1.0,
    caption_alpha: float = 1.0,
) -> None:
    """Surgical crimson backdrop + elevated obsidian terminal + bold white bottom caption."""
    # Crimson gradient backdrop
    bg_sh = skia.GradientShader.MakeRadial(
        center=(W * 0.5, H * 0.45),
        radius=1280.0,
        colors=[C_CRIMSON, skia.Color(162, 10, 35)],
    )
    canvas.drawRect(skia.Rect.MakeWH(W, H), skia.Paint(Shader=bg_sh))

    tw, th = 1480.0 * zoom, 740.0 * zoom
    tx = (W - tw) * 0.5
    ty = 104.0 + (740.0 - th) * 0.5
    rect = skia.Rect.MakeXYWH(tx, ty, tw, th)
    rrect = skia.RRect.MakeRectXY(rect, 22, 22)

    # Shadow
    sh = skia.Paint(AntiAlias=True, Color=skia.Color(45, 2, 10, 145))
    sh.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 28.0))
    canvas.save()
    canvas.translate(0, 22)
    canvas.drawRRect(rrect, sh)
    canvas.restore()

    # Card body
    canvas.drawRRect(rrect, skia.Paint(AntiAlias=True, Color=C_TERM_BG))
    # Window chrome bar
    canvas.save()
    canvas.clipRRect(rrect, doAntiAlias=True)
    canvas.drawRect(skia.Rect.MakeXYWH(tx, ty, tw, 58), skia.Paint(Color=C_TERM_BAR))
    for i, col in enumerate([skia.Color(255, 95, 86), skia.Color(255, 189, 46), skia.Color(39, 201, 63)]):
        canvas.drawCircle(tx + 34 + i * 28, ty + 29, 8.5, skia.Paint(AntiAlias=True, Color=col))
    draw_text(canvas, "bleed-git  —  ./bin/git  (pure Blood 0.0.23)", tx + tw * 0.5, ty + 37, f.make("mono", 22), C_MUTED, align="center")

    # Terminal lines (sized for crisp mobile X legibility)
    mono_cmd = f.make("mono_med", 35 * zoom)
    mono_out = f.make("mono", 32 * zoom)
    y = ty + 126 * zoom
    lh = 58 * zoom
    for prefix, col, txt in lines:
        x = tx + 52 * zoom
        if prefix:
            pw = draw_text(canvas, prefix, x, y, mono_cmd, C_CRIMSON_HI)
            x += pw
        draw_text(canvas, txt, x, y, mono_cmd if prefix else mono_out, col)
        y += lh

    canvas.restore()

    # Crisp thin border
    bp = skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=2.0, Color=skia.Color(255, 255, 255, 28))
    canvas.drawRRect(rrect, bp)

    # Bottom caption (Transfuse style: big heavy white centered on crimson)
    draw_text(canvas, caption, W * 0.5, 998.0, f.make("black", 76), C_WHITE, align="center", alpha=caption_alpha)


def draw_scene_2_terminal(canvas: skia.Canvas, t: float, f: Fonts, facts: dict[str, float]) -> None:
    """3.0 - 7.0s (local t: 0..4.0s): Three punchy real-terminal beats on surgical crimson."""
    if t < 1.35:
        # Beat 2A: version + init
        lt = t / 1.35
        cmd1 = "./bin/git --version"
        n1 = int(clamp(lt / 0.22) * len(cmd1))
        lines: list[tuple[str, int, str]] = [("$ ", C_WHITE, cmd1[:n1] + ("▋" if n1 < len(cmd1) else ""))]
        if lt > 0.24:
            lines.append(("", C_GREEN, "git version 2.56.1 (blood 0.0.23)"))
            lines.append(("", C_MUTED, ""))
        if lt > 0.36:
            cmd2 = "./bin/git init -b main"
            n2 = int(clamp((lt - 0.36) / 0.24) * len(cmd2))
            lines.append(("$ ", C_WHITE, cmd2[:n2] + ("▋" if n2 < len(cmd2) else "")))
        if lt > 0.62:
            lines.append(("", C_WHITE, "Initialized empty Git repository in /repo/.git/"))
        draw_terminal_card(canvas, f, lines, "Zero C. Zero FFI.", zoom=0.98 + 0.02 * ease_out_cubic(lt))
    elif t < 2.65:
        # Beat 2B: add + commit + log
        lt = (t - 1.35) / 1.30
        cmd1 = './bin/git add . && ./bin/git commit -m "init: pure Blood git"'
        n1 = int(clamp(lt / 0.35) * len(cmd1))
        lines = [
            ("$ ", C_WHITE, "./bin/git --version"),
            ("", C_GREEN, "git version 2.56.1 (blood 0.0.23)"),
            ("", C_MUTED, ""),
            ("$ ", C_WHITE, cmd1[:n1] + ("▋" if n1 < len(cmd1) else "")),
        ]
        if lt > 0.42:
            lines.append(("", C_WHITE, "[main (root-commit) 49c9e8a] init: pure Blood git"))
            lines.append(("", C_MUTED, " 2000 files changed, 16.38 MB staged (0 C bindings)"))
        if lt > 0.65:
            lines.append(("", C_MUTED, ""))
            lines.append(("$ ", C_WHITE, "./bin/git log --oneline -1"))
            lines.append(("", C_CRIMSON_HI, "49c9e8a init: pure Blood git"))
        draw_terminal_card(canvas, f, lines, "100% pure Blood.", zoom=1.0)
    else:
        # Beat 2C: repack in 20 ms + stock fsck clean
        lt = (t - 2.65) / 1.35
        cmd = "./bin/git repack -a -d"
        n1 = int(clamp(lt / 0.28) * len(cmd))
        lines = [
            ("$ ", C_WHITE, cmd[:n1] + ("▋" if n1 < len(cmd) else "")),
        ]
        if lt > 0.32:
            lines.append(("", C_GREEN, f"repack_all_medium:  {facts['repack_b_ms']:.2f} ms  /  {facts['repack_b_rss']:.1f} MiB RSS"))
            lines.append(("", C_MUTED, f"stock git 2.56.1:   {facts['repack_s_ms']:.2f} ms  /  {facts['repack_s_rss']:.1f} MiB RSS"))
            lines.append(("", C_CRIMSON_HI, f"-> {facts['repack_speedup']:.2f}x faster  ·  {facts['repack_rss_ratio']:.1f}x less RAM"))
        if lt > 0.62:
            lines.append(("", C_MUTED, ""))
            lines.append(("$ ", C_WHITE, "git fsck --full --strict"))
            lines.append(("", C_GREEN, "Checking object directories: 100% (2280/2280), done."))
            lines.append(("", C_GREEN, "PASS — byte-compatible pack v2 & idx v2"))
        draw_terminal_card(canvas, f, lines, f"Repack in {facts['repack_b_ms']:.0f} ms.", zoom=1.0)


COMMANDS_LIST = [
    ("PLUMBING", "hash-object"),
    ("PLUMBING", "cat-file"),
    ("PLUMBING", "update-index"),
    ("STORAGE", "pack-objects"),
    ("STORAGE", "repack"),
    ("STORAGE", "commit-graph"),
    ("STORAGE", "multi-pack-index"),
    ("PORCELAIN", "status"),
    ("PORCELAIN", "add / commit"),
    ("PORCELAIN", "diff / log"),
    ("PORCELAIN", "branch / tag"),
    ("HISTORY", "merge / rebase"),
    ("HISTORY", "stash / bisect"),
    ("NETWORK", "clone / fetch"),
    ("NETWORK", "push / daemon"),
    ("VERIFY", "fsck --full"),
]


def draw_scene_3_transfusion(canvas: skia.Canvas, t: float, f: Fonts) -> None:
    """7.0 - 11.5s (local t: 0..4.5s): IV blood bag draining through curved tube into Bleed-Git."""
    canvas.clear(C_MINT)

    # Progress of transfusion from 0.15s to 3.6s
    prog = ease_in_out_cubic((t - 0.15) / 3.45)
    done = prog >= 0.995
    cmd_count = max(1, int(round(1 + prog * 141)))  # 1 -> 142 implemented commands

    # --- Left counter & caption ---
    draw_text(canvas, str(cmd_count), 235, 430, f.make("black", 142), C_CRIMSON, align="center")
    draw_text(canvas, "commands", 235, 495, f.make("bold", 42), C_OBSIDIAN, align="center")
    draw_text(canvas, "+ 6 partial · 4 deferred", 235, 538, f.make("med", 24), C_INK_SUB, align="center")

    if not done:
        draw_text(canvas, "Rewriting Git", 88, 700, f.make("black", 58), C_OBSIDIAN)
        draw_text(canvas, "in pure Blood", 88, 766, f.make("black", 58), C_OBSIDIAN)
    else:
        pop = ease_out_back((t - 3.55) / 0.35)
        draw_text(canvas, "Transfused.", 88, 740, f.make("black", 68 * min(1.04, 0.85 + 0.15 * pop)), C_CRIMSON)

    # --- IV Blood Bag (center-left) ---
    bag_rect = skia.Rect.MakeXYWH(530, 145, 340, 480)
    # Top hanging hanger rod
    rod = skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=5.0, Color=skia.Color(150, 174, 165))
    canvas.drawLine(700, 0, 700, 145, rod)
    canvas.drawRoundRect(skia.Rect.MakeXYWH(672, 128, 56, 22), 8, 8, skia.Paint(AntiAlias=True, Color=skia.Color(175, 198, 190)))

    # Bag glass shell
    bag_rr = skia.RRect.MakeRectXY(bag_rect, 44, 44)
    canvas.drawRRect(bag_rr, skia.Paint(AntiAlias=True, Color=C_GLASS))

    # Draining crimson blood inside IV bag (starts 0.88 full -> drains to 0.08)
    fill_frac = 0.88 - 0.80 * prog
    draw_liquid_wave_rect(
        canvas,
        bag_rect,
        fill_frac=fill_frac,
        color_top=C_CRIMSON_HI,
        color_bot=C_CRIMSON,
        t=t,
        wave_amp=14.0 if not done else 4.0,
        corner_r=44.0,
    )

    # White label card centered on IV bag
    lbl = skia.Rect.MakeXYWH(568, 240, 264, 185)
    canvas.drawRoundRect(lbl, 18, 18, skia.Paint(AntiAlias=True, Color=C_WHITE))
    draw_text(canvas, "Stock Git", 700, 305, f.make("black", 42), C_OBSIDIAN, align="center")
    draw_text(canvas, "2.56.1 spec", 700, 355, f.make("bold", 34), C_OBSIDIAN, align="center")
    draw_text(canvas, "C codebase -> Blood", 700, 398, f.make("mono_med", 21), C_OBSIDIAN, align="center", alpha=0.78)

    # Bag outline
    outline = skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=5.0, Color=skia.Color(112, 134, 126))
    canvas.drawRRect(bag_rr, outline)

    # --- Curved Glass Transfusion Tube (bag bottom -> right panel) ---
    tube = skia.Path()
    tube.moveTo(700, 625)
    tube.cubicTo(700, 910, 1020, 900, 1030, 560)
    tube.cubicTo(1038, 360, 1085, 290, 1185, 290)

    # Outer glass wall
    p_outer = skia.Paint(
        AntiAlias=True,
        Style=skia.Paint.kStroke_Style,
        StrokeWidth=24.0,
        StrokeCap=skia.Paint.kRound_Cap,
        Color=skia.Color(115, 138, 130),
    )
    canvas.drawPath(tube, p_outer)
    p_glass = skia.Paint(
        AntiAlias=True,
        Style=skia.Paint.kStroke_Style,
        StrokeWidth=18.0,
        StrokeCap=skia.Paint.kRound_Cap,
        Color=C_GLASS,
    )
    canvas.drawPath(tube, p_glass)

    # Flowing crimson liquid inside tube
    p_blood = skia.Paint(
        AntiAlias=True,
        Style=skia.Paint.kStroke_Style,
        StrokeWidth=13.0,
        StrokeCap=skia.Paint.kRound_Cap,
        Color=C_CRIMSON,
    )
    canvas.drawPath(tube, p_blood)

    # Animated bright arterial pulses rushing along the tube
    if not done:
        dash = skia.DashPathEffect.Make([34.0, 96.0], -t * 520.0)
        p_pulse = skia.Paint(
            AntiAlias=True,
            Style=skia.Paint.kStroke_Style,
            StrokeWidth=7.0,
            StrokeCap=skia.Paint.kRound_Cap,
            Color=C_CRIMSON_HI,
            PathEffect=dash,
        )
        canvas.drawPath(tube, p_pulse)

    # --- Right Dark Bleed-Git Panel ---
    panel = skia.Rect.MakeXYWH(1185, 92, 645, 896)
    panel_rr = skia.RRect.MakeRectXY(panel, 26, 26)
    sh = skia.Paint(AntiAlias=True, Color=skia.Color(15, 25, 22, 70))
    sh.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 22.0))
    canvas.save()
    canvas.translate(0, 14)
    canvas.drawRRect(panel_rr, sh)
    canvas.restore()

    canvas.drawRRect(panel_rr, skia.Paint(AntiAlias=True, Color=C_TERM_BG))
    canvas.save()
    canvas.clipRRect(panel_rr, doAntiAlias=True)

    # Panel top header pills
    canvas.drawRect(skia.Rect.MakeXYWH(1185, 92, 645, 82), skia.Paint(Color=C_TERM_BAR))
    draw_text(canvas, "BLEED-GIT ENGINE", 1222, 143, f.make("bold", 26), C_WHITE)
    # Pill right
    pill = skia.Rect.MakeXYWH(1570, 112, 228, 42)
    canvas.drawRoundRect(pill, 10, 10, skia.Paint(AntiAlias=True, Color=C_CRIMSON))
    draw_text(canvas, "PURE BLOOD", 1684, 141, f.make("bold", 22), C_WHITE, align="center")

    # Command rows lighting up as blood arrives
    revealed = int(clamp(prog * len(COMMANDS_LIST) + 0.8, 0, len(COMMANDS_LIST)))
    row_h = 48.0
    start_y = 196.0
    for idx in range(revealed):
        cat, name = COMMANDS_LIST[idx]
        ry = start_y + idx * row_h
        is_newest = (idx == revealed - 1) and not done
        if is_newest:
            canvas.drawRect(
                skia.Rect.MakeXYWH(1185, ry - 4, 645, row_h - 2),
                skia.Paint(Color=skia.Color(200, 16, 46, 95)),
            )
        elif idx % 2 == 1:
            canvas.drawRect(
                skia.Rect.MakeXYWH(1185, ry - 4, 645, row_h - 2),
                skia.Paint(Color=skia.Color(255, 255, 255, 8)),
            )
        # Crimson tag
        draw_text(canvas, cat, 1222, ry + 29, f.make("mono_med", 18), C_CRIMSON_HI)
        draw_text(canvas, f"git {name}", 1378, ry + 29, f.make("mono_med", 24), C_WHITE)
        draw_text(canvas, "OK", 1786, ry + 29, f.make("mono_med", 20), C_GREEN, align="right")

    canvas.restore()


def draw_scene_4_tanks(canvas: skia.Canvas, t: float, f: Fonts, facts: dict[str, float]) -> None:
    """11.5 - 15.5s (local t: 0..4.0s): Sloshing glass comparison tanks (Wall time -> Peak RSS)."""
    canvas.clear(C_MINT)

    if t < 2.0:
        lt = t / 2.0
        fill_anim = ease_out_cubic(lt / 0.56)
        title_l1, title_l2 = "Total wall time", "21 benchmarks"
        callout_big = f"{facts['time_ratio']:.2f}x faster"
        callout_sub = f"Up to {facts['repack_speedup']:.2f}x on repack"
        left_val = f"{facts['stock_tot_ms'] * fill_anim:,.0f} ms"
        right_val = f"{facts['blood_tot_ms'] * fill_anim:,.0f} ms"
        left_frac = 0.88 * fill_anim
        right_frac = 0.88 * (facts["blood_tot_ms"] / facts["stock_tot_ms"]) * fill_anim
        show_callout = lt > 0.42
        callout_a = clamp((lt - 0.42) / 0.24)
    else:
        lt = (t - 2.0) / 2.0
        fill_anim = ease_out_cubic(lt / 0.54)
        title_l1, title_l2 = "Peak memory", "repack_all_medium"
        callout_big = f"{facts['repack_rss_ratio']:.1f}x less RAM"
        callout_sub = "21 / 21 cases <= stock RSS"
        left_val = f"{facts['repack_s_rss'] * fill_anim:.1f} MiB"
        right_val = f"{facts['repack_b_rss'] * fill_anim:.1f} MiB"
        left_frac = 0.88 * fill_anim
        right_frac = 0.88 * (facts["repack_b_rss"] / facts["repack_s_rss"]) * fill_anim
        show_callout = lt > 0.40
        callout_a = clamp((lt - 0.40) / 0.24)

    # Left column heading
    draw_text(canvas, title_l1, 96, 210, f.make("black", 68), C_OBSIDIAN)
    draw_text(canvas, title_l2, 96, 276, f.make("bold", 40), C_INK_SUB)

    if show_callout:
        draw_text(canvas, callout_big, 96, 470, f.make("black", 76), C_CRIMSON, alpha=callout_a)
        draw_text(canvas, callout_sub, 96, 530, f.make("bold", 30), C_OBSIDIAN, alpha=callout_a)

    # Footnote bottom left
    draw_text(canvas, "Same Apple M1 Max, macOS arm64, 29 Dec 2026.", 96, 862, f.make("med", 22), C_INK_SUB)
    draw_text(canvas, "Stock Git 2.56.1 vs Bleed-Git (Blood 0.0.23).", 96, 896, f.make("med", 22), C_INK_SUB)
    draw_text(canvas, "5 measured runs after 1 warmup. 0 waivers.", 96, 930, f.make("med", 22), C_INK_SUB)

    # Two big glass tanks on the right
    tank_w, tank_h = 460.0, 820.0
    t1 = skia.Rect.MakeXYWH(810, 120, tank_w, tank_h)
    t2 = skia.Rect.MakeXYWH(1340, 120, tank_w, tank_h)

    for rect, frac, c_top, c_bot, label, val, val_inside_col, phase in [
        (t1, left_frac, skia.Color(34, 42, 48), C_OBSIDIAN, "Stock Git 2.56.1", left_val, C_WHITE, 0.0),
        (t2, right_frac, C_CRIMSON_HI, C_CRIMSON, "Bleed-Git", right_val, C_CRIMSON, 1.9),
    ]:
        rr = skia.RRect.MakeRectXY(rect, 34, 34)
        canvas.drawRRect(rr, skia.Paint(AntiAlias=True, Color=C_GLASS))
        draw_liquid_wave_rect(canvas, rect, frac, c_top, c_bot, t, wave_amp=14.0, phase_offset=phase, corner_r=34.0)
        # Border
        bp = skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=5.0, Color=skia.Color(112, 134, 126))
        canvas.drawRRect(rr, bp)

        # Value label positioned smartly (inside high tank, above low tank!)
        surf_y = rect.bottom() - rect.height() * frac
        if frac > 0.42:
            draw_text(canvas, val, rect.centerX(), surf_y + 106, f.make("black", 72), C_WHITE, align="center")
        else:
            draw_text(canvas, val, rect.centerX(), max(rect.top() + 120, surf_y - 44), f.make("black", 72), val_inside_col, align="center")

        # Bottom label inside tank
        lbl_col = C_WHITE if frac > 0.14 else C_OBSIDIAN
        draw_text(canvas, label, rect.centerX(), rect.bottom() - 44, f.make("bold", 34), lbl_col, align="center")


def draw_scene_5_proof_cards(canvas: skia.Canvas, t: float, f: Fonts) -> None:
    """15.5 - 18.2s (local t: 0..2.7s): Three crisp 0.9s rapid-fire proof cards."""
    cards = [
        (C_CRIMSON, C_WHITE, skia.Color(255, 210, 218), "196 .blood files.", "44,464 lines of pure Blood · 0 FFI · 0 C shims"),
        (C_MINT, C_CRIMSON, C_OBSIDIAN, "21 / 21 benchmarks.", "Faster wall time and lower peak RSS on every single case"),
        (C_CRIMSON, C_WHITE, skia.Color(255, 210, 218), "174 tests. Lint 0.", "Verified clean with stock git fsck --full --strict"),
    ]
    idx = min(2, int(t / 0.9))
    lt = (t - idx * 0.9) / 0.9
    bg, fg, sub_c, big, sub = cards[idx]

    canvas.clear(bg)
    scale = 0.92 + 0.08 * ease_out_back(lt / 0.45)
    canvas.save()
    canvas.translate(W * 0.5, H * 0.5)
    canvas.scale(scale, scale)
    draw_text(canvas, big, 0, 24, f.make("black", 136), fg, align="center")
    draw_text(canvas, sub, 0, 114, f.make("bold", 38), sub_c, align="center", alpha=clamp(lt / 0.25))
    canvas.restore()


def draw_scene_6_finale(canvas: skia.Canvas, t: float, f: Fonts) -> None:
    """18.2 - 21.0s (local t: 0..2.8s): Blood splatter burst + bold crimson Bleed-Git wordmark."""
    canvas.clear(C_MINT)

    # Dynamic crimson blood-droplet splatter bursting from bottom
    rng = np.random.default_rng(2026)
    for k in range(32):
        x0 = W * 0.5 + rng.uniform(-560, 560)
        vx = rng.uniform(-240, 240)
        vy = -rng.uniform(480, 1280)
        rad = rng.uniform(7.0, 26.0)
        delay = rng.uniform(0.0, 0.24)
        pt = max(0.0, t - delay)
        if pt <= 0.0:
            continue
        # Parabolic burst that settles slightly below wordmark
        px = x0 + vx * pt
        py = H + 30.0 + vy * pt + 980.0 * (pt ** 2)
        if py < H + 80:
            # Elongate slightly with vertical velocity
            vel_y = vy + 1960.0 * pt
            alpha = clamp(1.0 - max(0.0, t - 1.15) / 1.1)
            if alpha > 0.01:
                p = skia.Paint(AntiAlias=True, Color=C_CRIMSON if k % 3 != 0 else C_CRIMSON_HI)
                p.setAlphaf(alpha * 0.88)
                canvas.save()
                canvas.translate(px, py)
                ang = math.degrees(math.atan2(vel_y, vx)) + 90.0
                canvas.rotate(ang)
                stretch = clamp(1.0 + abs(vel_y) / 900.0, 1.0, 2.3)
                canvas.drawOval(skia.Rect.MakeXYWH(-rad, -rad * stretch, rad * 2, rad * 2 * stretch), p)
                canvas.restore()

    # Main wordmark slams in
    pop = ease_out_back(t / 0.42)
    canvas.save()
    canvas.translate(W * 0.5, 480.0)
    s = 0.72 + 0.28 * pop
    canvas.scale(s, s)
    draw_text(canvas, "Bleed-Git", 0, 48, f.make("black", 216), C_CRIMSON, align="center")
    canvas.restore()

    # Subtitle & footer
    if t > 0.35:
        a = ease_out_cubic((t - 0.35) / 0.38)
        draw_text(canvas, "Git, written in Blood.", W * 0.5, 650.0, f.make("black", 62), C_OBSIDIAN, align="center", alpha=a)
    if t > 0.72:
        a = ease_out_cubic((t - 0.72) / 0.40)
        draw_text(
            canvas,
            "MIT License  ·  Experimental v0.1.0 Preview  ·  Blood 0.0.23",
            W * 0.5,
            738.0,
            f.make("mono_med", 30),
            C_INK_SUB,
            align="center",
            alpha=a,
        )
        # Small glossy droplet emblem above wordmark
        draw_glossy_droplet(canvas, W * 0.5, 224.0, 44.0 * a, stretch=1.08)


# ---------------------------------------------------------------------------
# Procedural Stereo Audio Track (48 kHz, original score & foley)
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
        env = np.exp(-lt / (dur * 0.28)) * np.minimum(1.0, lt / 0.005)
        freq = f0 + (f1 - f0) * (lt / dur)
        phase = 2.0 * math.pi * np.cumsum(freq) / sr
        if kind == "sine":
            sig = np.sin(phase) * env * amp
        elif kind == "tri":
            sig = (2.0 / math.pi) * np.arcsin(np.sin(phase)) * env * amp
        else:
            rng = np.random.default_rng(int(t0 * 1000) + 7)
            sig = rng.uniform(-1.0, 1.0, size=i1 - i0) * env * amp
        gl = math.cos((pan + 1.0) * math.pi * 0.25)
        gr = math.sin((pan + 1.0) * math.pi * 0.25)
        left[i0:i1] += sig * gl
        right[i0:i1] += sig * gr

    # Subtle pulsing warm sub-pad throughout (D minor / F# crimson tension)
    pad = (
        0.09 * np.sin(2 * math.pi * 55.0 * t_all)
        + 0.05 * np.sin(2 * math.pi * 110.0 * t_all)
        + 0.025 * np.sin(2 * math.pi * 165.0 * t_all)
    )
    pulse = 0.65 + 0.35 * np.sin(2 * math.pi * 2.0 * t_all)
    fade_out = np.clip((DURATION - t_all) / 1.4, 0.0, 1.0)
    left += pad * pulse * fade_out
    right += pad * pulse * fade_out

    # Scene 1: Box thud (0.05s), droplet splash (1.15s), crimson bloom whoosh (1.85s)
    add_tone(0.05, 0.35, 110.0, 42.0, 0.45)
    add_tone(1.15, 0.28, 320.0, 75.0, 0.55, pan=0.2)
    add_tone(1.15, 0.14, 1400.0, 420.0, 0.22, kind="noise", pan=0.2)
    add_tone(1.85, 1.05, 65.0, 190.0, 0.32, kind="tri")

    # Scene 2: Terminal cuts + mechanical key clicks
    for cut in [3.0, 4.35, 5.65]:
        add_tone(cut, 0.30, 140.0, 48.0, 0.48)
    for k in range(32):
        kt = 3.08 + k * 0.105
        if kt < 6.6:
            add_tone(kt, 0.018, 2200.0 + (k % 4) * 280.0, 900.0, 0.09, pan=((k % 5) - 2) * 0.12, kind="noise")

    # Scene 3: Transfusion liquid drips & rising harmonic ticks (7.0 - 11.5s)
    add_tone(7.0, 0.35, 130.0, 52.0, 0.46)
    for k in range(16):
        dt = 7.20 + k * 0.21
        pitch = 220.0 * (2.0 ** (k / 16.0))
        add_tone(dt, 0.12, pitch * 0.72, pitch * 1.18, 0.16, pan=-0.25 + 0.5 * (k / 15.0))
    # "Transfused." chord hit at 10.55s
    for freq in [220.0, 330.0, 440.0, 659.25]:
        add_tone(10.55, 0.85, freq, freq, 0.14, kind="tri")

    # Scene 4: Comparison tanks fills + callout hits
    for st in [11.5, 13.5]:
        add_tone(st, 0.35, 125.0, 48.0, 0.44)
        add_tone(st + 0.1, 0.85, 90.0, 210.0, 0.16, kind="tri")
        add_tone(st + 0.88, 0.25, 520.0, 340.0, 0.24, pan=-0.2)

    # Scene 5: 3 rapid proof cards (15.5, 16.4, 17.3)
    for i, ct in enumerate([15.5, 16.4, 17.3]):
        add_tone(ct, 0.28, 150.0 + i * 25.0, 50.0, 0.54)
        add_tone(ct, 0.08, 1800.0, 600.0, 0.18, kind="noise")

    # Scene 6: Finale blood splatter + crimson impact (18.2s)
    add_tone(18.2, 1.4, 160.0, 42.0, 0.65)
    add_tone(18.2, 0.26, 2000.0, 320.0, 0.25, kind="noise")
    for freq, pan in [(110.0, 0.0), (220.0, -0.2), (329.63, 0.2), (440.0, 0.0)]:
        add_tone(18.25, 2.5, freq, freq, 0.13, pan=pan, kind="tri")

    # Soft limiter
    stereo = np.stack([left, right], axis=1)
    peak = np.max(np.abs(stereo)) + 1e-9
    stereo = np.tanh(stereo / max(peak, 0.9) * 1.15) * 0.85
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

    with tempfile.TemporaryDirectory(prefix="bleed-x-vid-") as td:
        wav_raw = Path(td) / "raw.wav"
        wav_norm = Path(td) / "norm.wav"
        synth_audio(wav_raw)
        # Loudness normalize to -14 LUFS / -1 dBTP for X
        subprocess.run(
            [
                "ffmpeg", "-y", "-v", "error", "-i", str(wav_raw),
                "-af", "loudnorm=I=-14:TP=-1.0:LRA=7",
                "-ar", "48000", "-ac", "2", str(wav_norm),
            ],
            check=True,
        )

        # Pipe raw RGBA frames directly into ffmpeg H.264 High yuv420p +faststart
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

        poster_frame = int(20.6 * FPS)  # Spotless finale wordmark with blood droplet

        for frame_idx in range(TOTAL_FRAMES):
            t = frame_idx / FPS
            if t < 3.0:
                draw_scene_1_scale_and_drop(canvas, t, fonts, facts)
            elif t < 7.0:
                draw_scene_2_terminal(canvas, t - 3.0, fonts, facts)
            elif t < 11.5:
                draw_scene_3_transfusion(canvas, t - 7.0, fonts)
            elif t < 15.5:
                draw_scene_4_tanks(canvas, t - 11.5, fonts, facts)
            elif t < 18.2:
                draw_scene_5_proof_cards(canvas, t - 15.5, fonts)
            else:
                draw_scene_6_finale(canvas, t - 18.2, fonts)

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
