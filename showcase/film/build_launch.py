#!/usr/bin/env python3
"""Build the Bleed-Git Bloodshot launch project and synthesized score.

Run from this directory:
    python3 build_launch.py
Then render:
    /tmp/bloodshot-src/scripts/bloodshot project render bleed-git-launch.json -o ../../showcase/assets/launch.mp4
"""
from __future__ import annotations

import json
import math
import random
import re
import struct
import subprocess
import wave
from pathlib import Path

HERE = Path(__file__).resolve().parent
RATE = 60
WIDTH, HEIGHT = 1920, 1080
SCENE = 144
SCENES = 7
FRAMES = SCENE * SCENES
DURATION = FRAMES / RATE
RED = "#FF2A35"
RED_HOT = "#FF4852"
RED_DARK = "#B40A18"
CREAM = "#F6EBE2"
PAPER = "#FFD9D2"
INK = "#090102"
MUTED = "#BE8A8E"
BLACK = "#050102"


def ease_out(at: int, value: float, end: int, target: float) -> list[dict]:
    return [
        {"at": at, "value": value, "ease": "bezier", "bezier": [0.16, 1, 0.3, 1]},
        {"at": end, "value": target},
    ]


def fade(delay: int, fade_frames: int, duration: int = SCENE) -> list[dict]:
    keys = []
    if delay > 0:
        keys.append({"at": 0, "value": 0})
        keys.append({"at": delay, "value": 0, "ease": "smooth"})
    else:
        keys.append({"at": 0, "value": 0, "ease": "smooth"})
    keys.append({"at": min(duration, delay + fade_frames), "value": 1})
    if delay + fade_frames < duration:
        keys.append({"at": duration, "value": 1})
    return keys


def rise(delay: int, frames: int, distance: float = 54.0) -> list[dict]:
    keys = [{"at": 0, "value": distance}]
    if delay > 0:
        keys.append({"at": delay, "value": distance})
    keys.append({"at": delay + frames, "value": 0, "ease": "bezier", "bezier": [0.16, 1, 0.3, 1]})
    return keys


def reveal_animator(delay: int, frames: int = 28, ty: float = 46.0) -> dict:
    return {
        "ty": ty,
        "opacity": 0,
        "selector": {
            "shape": "ramp_up",
            "end": 0.55,
            "offset": [
                {"at": delay, "value": -0.55, "ease": "smooth"},
                {"at": delay + frames, "value": 1},
            ],
        },
    }


def text_media(text: str, size: int, color: str, font: str = "Didot-Bold", align: str = "left",
               valign: str = "top", tracking: float | None = None, animator: dict | None = None,
               line_height: float | None = None) -> dict:
    out: dict = {
        "type": "text",
        "text": text,
        "size": size,
        "color": color,
        "font": font,
        "align": align,
        "valign": valign,
    }
    if tracking is not None:
        out["tracking_em"] = tracking
    if animator is not None:
        out["animator"] = animator
    if line_height is not None:
        out["line_height"] = line_height
    return out


def mono(text: str, size: int, color: str, align: str = "left", valign: str = "top",
         tracking: float = 0.1) -> dict:
    return text_media(text, size, color, font="Menlo-Regular", align=align, valign=valign, tracking=tracking)


def clip(cid: str, track: int, src: str, at: int, duration: int, rect: list[int] | None = None,
         transform: dict | None = None, effects: list[dict] | None = None, opacity: float | None = None,
         blend: str | None = None, **extra) -> dict:
    c: dict = {"id": cid, "track": track, "src": src, "at": at, "in": 0, "duration": duration}
    if rect is not None:
        c["rect"] = rect
    if transform:
        c["transform"] = transform
    if effects:
        c["effects"] = effects
    if opacity is not None:
        c["opacity"] = opacity
    if blend:
        c["blend"] = blend
    c.update(extra)
    return c


def build_project() -> dict:
    media: dict[str, dict] = {}
    clips: list[dict] = []

    def add_media(name: str, spec: dict) -> str:
        media[name] = spec
        return name

    # Backgrounds.
    add_media("bg_deep", {"type": "gradient", "from": "#0B0102", "to": "#2A0307", "angle": 128})
    add_media("bg_nearblack", {"type": "gradient", "from": "#090102", "to": "#190205", "angle": 145})
    add_media("bg_hero", {"type": "gradient", "from": "#260307", "to": "#52050D", "angle": 115})
    add_media("bg_crimson", {"type": "gradient", "from": "#FF2835", "to": "#C90A18", "angle": 118})
    add_media("bg_black", {"type": "solid", "color": BLACK})
    add_media("red", {"type": "solid", "color": RED})
    add_media("red_dark", {"type": "solid", "color": RED_DARK})
    add_media("cream", {"type": "solid", "color": CREAM})
    add_media("ink", {"type": "solid", "color": INK})
    add_media("dot", {"type": "solid", "color": PAPER, "radius": 14})

    # Background clips, one per scene, contiguous hard cuts.
    scene_bgs = ["bg_deep", "bg_nearblack", "bg_hero", "bg_deep", "bg_deep", "bg_crimson", "bg_black"]
    for i, bg in enumerate(scene_bgs):
        clips.append(clip(f"bg_{i+1}", 0, bg, i * SCENE, SCENE))

    # Scene 1: premise.
    s1 = 0
    add_media("s1_left_bar", {"type": "solid", "color": RED})
    clips.append(clip("s1_bar", 1, "s1_left_bar", s1, SCENE, [0, 0, 18, 1080],
                      transform={"scale_y": fade(0, 20, SCENE), "anchor_y": 0}))
    add_media("s1_label", mono("01 / THE PREMISE", 25, RED_HOT, tracking=0.14))
    clips.append(clip("s1_label_c", 2, "s1_label", s1, SCENE, [140, 100, 900, 60],
                      transform={"opacity": fade(2, 14, SCENE)}))
    add_media("s1_write", text_media("WRITE IT", 246, CREAM, animator=reveal_animator(4, 30, 58)))
    clips.append(clip("s1_write_c", 2, "s1_write", s1, SCENE, [148, 270, 1620, 330],
                      transform={"opacity": fade(0, 6, SCENE)}))
    add_media("s1_blood", text_media("IN BLOOD.", 246, RED, font="Didot-Bold",
                                     animator=reveal_animator(22, 34, 66)))
    clips.append(clip("s1_blood_c", 2, "s1_blood", s1, SCENE, [148, 570, 1620, 330],
                      transform={"opacity": fade(16, 8, SCENE)}))
    add_media("s1_bar_line", {"type": "solid", "color": RED})
    clips.append(clip("s1_bar_line_c", 1, "s1_bar_line", s1, SCENE, [150, 926, 980, 8],
                      transform={"scale_x": fade(74, 28, SCENE), "anchor_x": 150}))
    add_media("s1_foot", mono("A CLEAN-ROOM GIT ENGINE / ZERO FOREIGN CALLS", 23, MUTED, tracking=0.12))
    clips.append(clip("s1_foot_c", 2, "s1_foot", s1, SCENE, [150, 968, 1400, 52],
                      transform={"opacity": fade(88, 18, SCENE)}))
    add_media("s1_ghost", text_media("01", 148, RED, font="Menlo-Regular", align="right", valign="center"))
    clips.append(clip("s1_ghost_c", 1, "s1_ghost", s1, SCENE, [1460, 760, 310, 180], opacity=0.16,
                      transform={"opacity": fade(40, 30, SCENE)}))

    # Scene 2: refusals.
    s2 = SCENE
    add_media("s2_label", mono("02 / THREE REFUSALS", 25, RED_HOT, tracking=0.14))
    clips.append(clip("s2_label_c", 2, "s2_label", s2, SCENE, [140, 96, 900, 60],
                      transform={"opacity": fade(0, 10, SCENE)}))
    lines = [
        ("s2_no_ffi", "NO FFI.", CREAM, 150, 6),
        ("s2_no_shims", "NO SHIMS.", RED, 410, 18),
        ("s2_no_stock", "NO STOCK GIT.", CREAM, 670, 30),
    ]
    for i, (name, text, color, y, delay) in enumerate(lines):
        add_media(name, text_media(text, 194, color, animator=reveal_animator(delay, 26, 42)))
        clips.append(clip(f"{name}_c", 2, name, s2, SCENE, [146, y, 1650, 240],
                          transform={"opacity": fade(i * 12, 6, SCENE)}))
    for i, y in enumerate([374, 634]):
        add_media(f"s2_rule_{i}", {"type": "solid", "color": RED})
        clips.append(clip(f"s2_rule_{i}_c", 1, f"s2_rule_{i}", s2, SCENE, [148, y, 1624, 4],
                          transform={"scale_x": fade(28 + i * 22, 28, SCENE), "anchor_x": 148}))
    add_media("s2_foot", mono("PURE BLOOD 0.0.23 / NO SHIMS / NO STOCK BINARY", 24, MUTED, tracking=0.12))
    clips.append(clip("s2_foot_c", 2, "s2_foot", s2, SCENE, [148, 962, 1540, 54],
                      transform={"opacity": fade(72, 20, SCENE)}))

    # Scene 3: hero title + graph + particles.
    s3 = SCENE * 2
    add_media("s3_git", text_media("GIT", 530, RED, font="Didot-Bold", tracking=-0.03,
                                   animator=reveal_animator(4, 26, 90)))
    clips.append(clip("s3_git_c", 2, "s3_git", s3, SCENE, [140, 96, 1640, 560],
                      transform={"opacity": fade(0, 5, SCENE)},
                      effects=[{"type": "glow", "tint": [1, 0.13, 0.18, 0.7], "radius": 46, "intensity": 0.75}]))
    add_media("s3_inblood", text_media("IN BLOOD", 220, CREAM, font="Didot", tracking=0.065,
                                       animator=reveal_animator(20, 28, 48)))
    clips.append(clip("s3_inblood_c", 2, "s3_inblood", s3, SCENE, [166, 624, 1600, 260],
                      transform={"opacity": fade(14, 6, SCENE)}))
    add_media("s3_label", mono("BLEED-GIT / A CLEAN-ROOM GIT ENGINE", 25, PAPER, tracking=0.14))
    clips.append(clip("s3_label_c", 2, "s3_label", s3, SCENE, [144, 92, 1100, 56],
                      transform={"opacity": fade(0, 10, SCENE)}))
    add_media("s3_sub", mono("BUILT IN BLOOD / MIT", 24, PAPER, align="right", tracking=0.14))
    clips.append(clip("s3_sub_c", 2, "s3_sub", s3, SCENE, [1150, 92, 626, 56],
                      transform={"opacity": fade(34, 16, SCENE)}))

    # Commit graph beneath the type.
    add_media("commit_path", {
        "type": "path",
        "viewbox": [1920, 1080],
        "commands": [
            ["M", 120, 930],
            ["C", 330, 760, 500, 1000, 730, 880],
            ["C", 940, 770, 1080, 1000, 1310, 884],
            ["C", 1490, 794, 1630, 850, 1800, 742],
        ],
        "stroke": RED,
        "stroke_width": 7,
        "trim_end": [
            {"at": 22, "value": 0, "ease": "smooth"},
            {"at": 94, "value": 100},
        ],
    })
    clips.append(clip("commit_path_c", 1, "commit_path", s3, SCENE, [0, 0, 1920, 1080],
                      transform={"opacity": fade(14, 8, SCENE)}))
    for i, (x, y, delay) in enumerate([(120, 930, 28), (730, 880, 52), (1310, 884, 74), (1800, 742, 96)]):
        clips.append(clip(f"commit_dot_{i}", 2, "dot", s3, SCENE, [x - 14, y - 14, 28, 28],
                          transform={"opacity": fade(delay, 8, SCENE),
                                     "scale_x": ease_out(max(0, delay - 2), 0.2, delay + 10, 1.0),
                                     "scale_y": ease_out(max(0, delay - 2), 0.2, delay + 10, 1.0)}))

    add_media("embers", {
        "type": "particles",
        "seed": 19,
        "rate": 28,
        "burst": [{"at": 0, "value": 150}, {"at": 24, "value": 90}, {"at": 68, "value": 70}],
        "life_ms": 1450,
        "life_random": 0.35,
        "delay_ms": 0,
        "origin": [0.5, 0.94],
        "shape": "box",
        "extent": [720, 12],
        "emitter_velocity": [0, -20],
        "angle": -90,
        "spread": 64,
        "speed": 390,
        "speed_random": 0.82,
        "gravity": [0, 145],
        "drag": 0.55,
        "size": [3, 14, 0],
        "size_at": 0.24,
        "fade": [0, 1, 0],
        "fade_at": 0.62,
        "color": RED_HOT,
        "end_color": "#390006",
        "blend": "add",
        "alpha": 0.88,
    })
    clips.append(clip("embers_c", 3, "embers", s3, SCENE, [0, 0, 1920, 1080],
                      transform={"opacity": fade(0, 10, SCENE)}))

    # Scene 4: evidence / parity.
    s4 = SCENE * 3
    add_media("s4_label", mono("03 / THE EVIDENCE", 25, RED_HOT, tracking=0.14))
    clips.append(clip("s4_label_c", 2, "s4_label", s4, SCENE, [144, 96, 900, 56],
                      transform={"opacity": fade(0, 10, SCENE)}))
    add_media("s4_21", text_media("21 / 21", 356, RED, font="Didot-Bold", tracking=-0.025,
                                  animator=reveal_animator(3, 24, 66)))
    clips.append(clip("s4_21_c", 2, "s4_21", s4, SCENE, [144, 164, 1640, 420],
                      transform={"opacity": fade(0, 5, SCENE)},
                      effects=[{"type": "glow", "tint": [1, 0.13, 0.18, 0.55], "radius": 42, "intensity": 0.5}]))
    add_media("s4_caption", text_media("PARITY CASES AGAINST STOCK GIT 2.56.1", 62, CREAM, font="Didot", tracking=0.02))
    clips.append(clip("s4_caption_c", 2, "s4_caption", s4, SCENE, [154, 594, 1640, 92],
                      transform={"opacity": fade(34, 16, SCENE), "ty": rise(34, 20, 24)}))
    add_media("s4_speed", text_media("1.53x", 118, RED, font="Didot-Bold", tracking=-0.01))
    add_media("s4_waivers", text_media("0", 118, RED, font="Didot-Bold"))
    add_media("s4_tests", text_media("174", 118, RED, font="Didot-Bold"))
    add_media("s4_lab_speed", mono("GEOMEAN SPEEDUP", 23, PAPER, tracking=0.12))
    add_media("s4_lab_waivers", mono("R12 WAIVERS", 23, PAPER, tracking=0.12))
    add_media("s4_lab_tests", mono("BLOOD TESTS PASS", 23, PAPER, tracking=0.12))
    metric_x = [154, 706, 1258]
    metric_specs = [
        ("s4_speed", "s4_lab_speed", metric_x[0], 54),
        ("s4_waivers", "s4_lab_waivers", metric_x[1], 64),
        ("s4_tests", "s4_lab_tests", metric_x[2], 74),
    ]
    for i, (src, lab, x, delay) in enumerate(metric_specs):
        clips.append(clip(f"metric_num_{i}", 2, src, s4, SCENE, [x, 738, 470, 142],
                          transform={"opacity": fade(delay, 12, SCENE), "ty": rise(delay, 20, 30)}))
        clips.append(clip(f"metric_lab_{i}", 2, lab, s4, SCENE, [x + 4, 888, 490, 52],
                          transform={"opacity": fade(delay + 10, 16, SCENE)}))
    add_media("s4_foot", mono("LOWER MEDIAN WALL TIME + LOWER PEAK RSS / EVERY CASE", 23, MUTED, tracking=0.11))
    clips.append(clip("s4_foot_c", 2, "s4_foot", s4, SCENE, [154, 966, 1580, 54],
                      transform={"opacity": fade(92, 20, SCENE)}))

    # Scene 5: command surface.
    s5 = SCENE * 4
    add_media("s5_label", mono("04 / THE ENGINE", 25, RED_HOT, tracking=0.14))
    clips.append(clip("s5_label_c", 2, "s5_label", s5, SCENE, [144, 96, 900, 56],
                      transform={"opacity": fade(0, 10, SCENE)}))
    add_media("s5_152", text_media("152", 450, RED, font="Didot-Bold", tracking=-0.035,
                                   animator=reveal_animator(3, 26, 74)))
    clips.append(clip("s5_152_c", 2, "s5_152", s5, SCENE, [132, 150, 820, 540],
                      transform={"opacity": fade(0, 5, SCENE)},
                      effects=[{"type": "glow", "tint": [1, 0.13, 0.18, 0.5], "radius": 40, "intensity": 0.45}]))
    add_media("s5_cmd", text_media("COMMAND", 96, CREAM, font="Didot", tracking=0.02))
    add_media("s5_names", text_media("NAMES", 96, CREAM, font="Didot", tracking=0.02))
    clips.append(clip("s5_cmd_c", 2, "s5_cmd", s5, SCENE, [932, 328, 800, 118],
                      transform={"opacity": fade(26, 14, SCENE), "ty": rise(26, 22, 26)}))
    clips.append(clip("s5_names_c", 2, "s5_names", s5, SCENE, [932, 442, 800, 118],
                      transform={"opacity": fade(36, 14, SCENE), "ty": rise(36, 22, 26)}))
    add_media("s5_body", mono("142 IMPLEMENTED / 6 PARTIAL / 4 DEFERRED\n196 BLOOD FILES / 44,423 LINES / 3 PACKAGES",
                              28, PAPER, tracking=0.06))
    media["s5_body"]["line_height"] = 56
    media["s5_body"].pop("tracking_em", None)
    clips.append(clip("s5_body_c", 2, "s5_body", s5, SCENE, [936, 616, 850, 168],
                      transform={"opacity": fade(56, 16, SCENE)}))
    add_media("s5_foot", mono("STOCK GIT 2.56.1 SURFACE / UNSUPPORTED FLAGS EXIT 129", 23, MUTED, tracking=0.11))
    clips.append(clip("s5_foot_c", 2, "s5_foot", s5, SCENE, [144, 966, 1620, 54],
                      transform={"opacity": fade(90, 18, SCENE)}))
    add_media("s5_rule", {"type": "solid", "color": RED})
    clips.append(clip("s5_rule_c", 1, "s5_rule", s5, SCENE, [932, 284, 744, 4],
                      transform={"scale_x": fade(18, 24, SCENE), "anchor_x": 932}))

    # Scene 6: crimson inversion.
    s6 = SCENE * 5
    add_media("s6_label", mono("05 / SHIP IT", 25, INK, tracking=0.14))
    clips.append(clip("s6_label_c", 2, "s6_label", s6, SCENE, [144, 96, 900, 56],
                      transform={"opacity": fade(0, 8, SCENE)}))
    add_media("s6_title", text_media("BLEED-GIT", 286, INK, font="Didot-Bold", align="center",
                                     tracking=-0.02, animator=reveal_animator(2, 22, 70)))
    clips.append(clip("s6_title_c", 2, "s6_title", s6, SCENE, [120, 320, 1680, 360],
                      transform={"opacity": fade(0, 4, SCENE)}))
    add_media("s6_sub", mono("OPEN SOURCE / MIT", 46, INK, align="center", tracking=0.18))
    clips.append(clip("s6_sub_c", 2, "s6_sub", s6, SCENE, [360, 714, 1200, 76],
                      transform={"opacity": fade(28, 12, SCENE), "ty": rise(28, 18, 20)}))
    add_media("s6_tiny", mono("A FULL GIT ENGINE / ZERO STOCK BINARY", 25, INK, align="center", tracking=0.12))
    clips.append(clip("s6_tiny_c", 2, "s6_tiny", s6, SCENE, [360, 876, 1200, 52],
                      transform={"opacity": fade(58, 16, SCENE)}))
    for i, (x, w) in enumerate([(130, 168), (1622, 168)]):
        add_media(f"s6_edge_{i}", {"type": "solid", "color": INK})
        clips.append(clip(f"s6_edge_{i}_c", 1, f"s6_edge_{i}", s6, SCENE, [x, 306, w, 4],
                          transform={"scale_x": fade(18 + i * 12, 26, SCENE),
                                     "anchor_x": x if i == 0 else x + w}))
        clips.append(clip(f"s6_edge_b_{i}_c", 1, f"s6_edge_{i}", s6, SCENE, [x, 794, w, 4],
                          transform={"scale_x": fade(24 + i * 12, 26, SCENE),
                                     "anchor_x": x if i == 0 else x + w}))

    # Scene 7: end card.
    s7 = SCENE * 6
    add_media("s7_kicker", mono("OPEN SOURCE / MIT / 2026", 26, RED_HOT, align="center", tracking=0.18))
    clips.append(clip("s7_kicker_c", 2, "s7_kicker", s7, SCENE, [360, 170, 1200, 60],
                      transform={"opacity": fade(0, 14, SCENE)}))
    add_media("s7_line1", text_media("GIT, ENTIRELY", 176, CREAM, font="Didot-Bold", align="center",
                                     tracking=-0.015, animator=reveal_animator(6, 24, 46)))
    clips.append(clip("s7_line1_c", 2, "s7_line1", s7, SCENE, [80, 338, 1760, 230],
                      transform={"opacity": fade(0, 5, SCENE)}))
    add_media("s7_line2", text_media("IN BLOOD.", 194, RED, font="Didot-Bold", align="center",
                                     tracking=-0.01, animator=reveal_animator(20, 28, 52)))
    clips.append(clip("s7_line2_c", 2, "s7_line2", s7, SCENE, [80, 558, 1760, 252],
                      transform={"opacity": fade(14, 6, SCENE)},
                      effects=[{"type": "glow", "tint": [1, 0.13, 0.18, 0.5], "radius": 38, "intensity": 0.45}]))
    add_media("s7_foot", mono("BUILT IN BLOOD 0.0.23 / BENCHMARKED AGAINST STOCK GIT 2.56.1",
                              23, MUTED, align="center", tracking=0.11))
    clips.append(clip("s7_foot_c", 2, "s7_foot", s7, SCENE, [260, 914, 1400, 54],
                      transform={"opacity": fade(64, 18, SCENE)}))
    add_media("s7_rule", {"type": "solid", "color": RED})
    clips.append(clip("s7_rule_c", 1, "s7_rule", s7, SCENE, [660, 866, 600, 4],
                      transform={"scale_x": fade(44, 26, SCENE), "anchor_x": 660}))

    # Persistent top and bottom rules through scenes 1-5.
    add_media("top_rule", {"type": "solid", "color": RED})
    clips.append(clip("top_rule_c", 3, "top_rule", 0, SCENE * 5, [0, 0, 1920, 4], opacity=0.62))
    clips.append(clip("bottom_rule_c", 3, "top_rule", 0, SCENE * 5, [0, 1076, 1920, 4], opacity=0.62))
    add_media("persistent_right", mono("GIT IN BLOOD / 2026", 21, RED_HOT, align="right", tracking=0.14))
    clips.append(clip("persistent_right_c", 3, "persistent_right", 0, SCENE * 5, [1500, 1030, 376, 42],
                      opacity=0.68))

    # Adjustment layer for a fine cinematic grain.
    add_media("grain_adj", {"type": "adjustment"})
    clips.append(clip("grain_c", 4, "grain_adj", 0, FRAMES,
                      effects=[{"type": "film_grain", "amount": 0.18, "size": 1.15, "seed": 17}]))

    # Score clip on its own track.
    media["score"] = "launch-audio.wav"
    clips.append({"id": "score_c", "track": 10, "src": "score", "at": 0, "in": 0, "duration": FRAMES})

    return {
        "version": 1,
        "rate": str(RATE),
        "size": [WIDTH, HEIGHT],
        "media": media,
        "clips": clips,
    }


def write_score(path: Path) -> None:
    """Synthesize a 16.8 s dark-pulse score at 48 kHz, 16-bit stereo."""
    sr = 48000
    total = int(round(DURATION * sr))
    rng = random.Random(20261229)
    beat = 0.6
    left = [0.0] * total
    right = [0.0] * total

    def add_sample(i: int, sample: float, pan: float = 0.0) -> None:
        if i < 0 or i >= total:
            return
        l = sample * math.sqrt((1.0 - pan) * 0.5)
        r = sample * math.sqrt((1.0 + pan) * 0.5)
        left[i] += l
        right[i] += r

    # Slow low drone with a gentle wobble.
    for i in range(total):
        t = i / sr
        env = 0.055 * (0.65 + 0.35 * math.sin(2 * math.pi * 0.19 * t))
        wob = 0.5 + 0.5 * math.sin(2 * math.pi * 0.31 * t + 0.4)
        drone = (math.sin(2 * math.pi * 55.0 * t) * 0.72
                 + math.sin(2 * math.pi * 82.4 * t + 0.2) * 0.22 * wob
                 + math.sin(2 * math.pi * 110.0 * t) * 0.08)
        left[i] += env * drone
        right[i] += env * drone * 0.97

    def kick(at: float, strength: float = 0.72, drop: float = 76.0, decay: float = 7.5) -> None:
        start = int(round(at * sr))
        n = int(0.48 * sr)
        phase = 0.0
        for j in range(n):
            t = j / sr
            freq = 42.0 + (drop - 42.0) * math.exp(-t * 18.0)
            phase += 2 * math.pi * freq / sr
            env = math.exp(-t * decay) * min(1.0, t / 0.004)
            add_sample(start + j, math.sin(phase) * env * strength, 0.0)

    def tick(at: float, strength: float = 0.09, pan: float = 0.35) -> None:
        start = int(round(at * sr))
        n = int(0.05 * sr)
        prev = 0.0
        for j in range(n):
            t = j / sr
            noise = rng.uniform(-1.0, 1.0)
            high = noise - prev * 0.94
            prev = noise
            env = math.exp(-t * 110.0)
            add_sample(start + j, high * env * strength, pan)

    def boom(at: float, strength: float = 0.9) -> None:
        start = int(round(at * sr))
        n = int(1.5 * sr)
        phase = 0.0
        lp = 0.0
        for j in range(n):
            t = j / sr
            freq = 27.0 + 58.0 * math.exp(-t * 7.0)
            phase += 2 * math.pi * freq / sr
            env = math.exp(-t * 3.4) * min(1.0, t / 0.01)
            noise = rng.uniform(-1.0, 1.0)
            lp += (noise - lp) * 0.035
            add_sample(start + j, (math.sin(phase) * 0.72 + lp * 0.45) * env * strength, 0.0)

    def riser(start_at: float, end_at: float, strength: float = 0.16, pan: float = 0.0) -> None:
        start = int(round(start_at * sr))
        end = int(round(end_at * sr))
        n = max(1, end - start)
        lp = 0.0
        for j in range(n):
            x = j / n
            noise = rng.uniform(-1.0, 1.0)
            cutoff = 0.015 + 0.22 * x * x
            lp += (noise - lp) * cutoff
            env = (x ** 2.2) * (0.65 + 0.35 * math.sin(2 * math.pi * 9.0 * (j / sr)))
            add_sample(start + j, lp * env * strength, pan)

    # Beat pulse on every beat, stronger on two-beat accents.
    scene_cuts = [i * (SCENE / RATE) for i in range(SCENES)]
    for b in range(int(DURATION / beat)):
        at = b * beat
        if at >= DURATION - 0.2:
            break
        accent = 0.82 if b % 2 == 0 else 0.54
        if b < 24:
            kick(at, accent)
        if b % 2 == 1:
            tick(at + 0.3, 0.07, -0.3)
            tick(at + 0.45, 0.045, 0.4)
    # Scene hits and risers.
    for idx, cut in enumerate(scene_cuts):
        if cut > 0:
            riser(max(0.0, cut - 0.5), cut, 0.19 if idx == 5 else 0.13)
            boom(cut, 0.95 if idx in (2, 5) else 0.72)
        else:
            boom(0.0, 0.68)
    # Hero accent shimmer on the title burst.
    for k in range(12):
        tick(2.4 + 0.075 * k, 0.12 * (1.0 - k / 14.0), (-1) ** k * 0.55)
    # Final fade tail.
    fade_start = int((DURATION - 0.75) * sr)
    for i in range(fade_start, total):
        env = 1.0 - (i - fade_start) / (total - fade_start)
        left[i] *= env
        right[i] *= env

    # Soft limiter and normalization.
    peak = max(max(abs(x) for x in left), max(abs(x) for x in right), 1e-9)
    target = 0.92
    gain = target / peak if peak > target else 1.0
    pcm = bytearray()
    for i in range(total):
        l = math.tanh(left[i] * gain * 1.05) * 0.96
        r = math.tanh(right[i] * gain * 1.05) * 0.96
        pcm += struct.pack("<hh", int(max(-1.0, min(1.0, l)) * 32767),
                           int(max(-1.0, min(1.0, r)) * 32767))
    with wave.open(str(path), "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(sr)
        w.writeframes(pcm)
    print(f"wrote {path} ({DURATION:.1f}s, {len(pcm)} bytes)")


def repack_visual_tracks(project: dict) -> None:
    """Pack overlapping clips into distinct tracks while preserving group order."""
    special = {0: [], "grain": [], "audio": []}
    groups: dict[int, list[dict]] = {}
    for c in project["clips"]:
        if c["track"] == 0:
            special[0].append(c)
        elif c["track"] == 4:
            special["grain"].append(c)
        elif c["track"] == 10:
            special["audio"].append(c)
        else:
            groups.setdefault(c["track"], []).append(c)
    cursor = 1
    for group_track in sorted(groups):
        ends: list[int] = []
        for c in sorted(groups[group_track], key=lambda item: (item["at"], item["id"])):
            placed = False
            for idx, end in enumerate(ends):
                if c["at"] >= end:
                    c["track"] = cursor + idx
                    ends[idx] = c["at"] + c["duration"]
                    placed = True
                    break
            if not placed:
                c["track"] = cursor + len(ends)
                ends.append(c["at"] + c["duration"])
        cursor += len(ends)
    for c in special["grain"]:
        c["track"] = cursor
    cursor += 1
    for c in special["audio"]:
        c["track"] = cursor


def master_score(raw_path: Path, out_path: Path, target_lufs: float = -14.0,
                 ceiling_dbtp: float = -1.0, lra: float = 7.0) -> None:
    """Two-pass EBU R128 normalization to social/launch loudness."""
    base = f"loudnorm=I={target_lufs}:TP={ceiling_dbtp}:LRA={lra}"
    analysis = subprocess.run(
        ["ffmpeg", "-hide_banner", "-nostats", "-i", str(raw_path),
         "-af", f"{base}:print_format=json", "-f", "null", "-"],
        capture_output=True, text=True, check=True,
    )
    blocks = re.findall(r"\{[^{}]+\}", analysis.stderr)
    if not blocks:
        raise RuntimeError("ffmpeg loudnorm produced no analysis")
    stats = json.loads(blocks[-1])
    measured = (
        f"measured_I={stats['input_i']}:measured_TP={stats['input_tp']}:"
        f"measured_LRA={stats['input_lra']}:measured_thresh={stats['input_thresh']}:"
        f"offset={stats['target_offset']}:linear=true"
    )
    subprocess.run(
        ["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-i", str(raw_path),
         "-af", f"{base}:{measured}", "-ar", "48000", "-ac", "2", "-c:a", "pcm_s16le", str(out_path)],
        check=True,
    )
    print(f"mastered {out_path.name}: {target_lufs:.1f} LUFS / {ceiling_dbtp:.1f} dBTP ceiling")


def main() -> None:
    project = build_project()
    repack_visual_tracks(project)
    json_path = HERE / "bleed-git-launch.json"
    json_path.write_text(json.dumps(project, indent=2) + "\n")
    raw_path = HERE / ".launch-audio-raw.wav"
    write_score(raw_path)
    master_score(raw_path, HERE / "launch-audio.wav")
    raw_path.unlink()
    print(f"wrote {json_path} ({len(project['media'])} media, {len(project['clips'])} clips, {FRAMES} frames)")


if __name__ == "__main__":
    main()
