"""
Vector overlay renderers: Balance axis, beat shockwaves, limb trails.
OpenSpec PRD Section 3: Core Feature Specifications.
"""

import skia
import numpy as np
from dataclasses import dataclass, field
from typing import List, Tuple, Dict, Optional
from src.render.canvas import EDGECanvas
from config.colors import ELECTRIC_GREEN, NEON_CRIMSON, VIVID_CYAN, ALERT_AMBER, TEXT_WHITE


@dataclass
class ShockwaveState:
    active: bool = False
    radius: float = 0.0
    color: skia.Color4f = field(default_factory=lambda: NEON_CRIMSON)
    scale: float = 1.0
    frame_remaining: int = 0


@dataclass
class VisualEvent:
    name: str
    priority: int
    color: skia.Color4f
    scale: float
    duration_frames: int
    opacity_curve: str = "linear"


DISPATCH_TABLE: Dict[str, VisualEvent] = {
    "PerfectFreeze": VisualEvent(
        "PerfectFreeze", 1, NEON_CRIMSON, 1.5, 15, "ease_out",
    ),
    "Crash": VisualEvent(
        "Crash", 1, ALERT_AMBER, 1.2, 20, "burst",
    ),
    "GoDown": VisualEvent(
        "GoDown", 2, NEON_CRIMSON, 1.0, 10, "ease_out",
    ),
    "Stumble": VisualEvent(
        "Stumble", 3, ALERT_AMBER, 0.8, 12, "linear",
    ),
    "Wobble": VisualEvent(
        "Wobble", 3, ELECTRIC_GREEN, 0.7, 8, "linear",
    ),
    "VocalChop": VisualEvent(
        "VocalChop", 2, VIVID_CYAN, 1.0, 8, "linear",
    ),
}


def resolve_visual_conflicts(
    active_events: List[Tuple[str, int]],
) -> List[str]:
    if not active_events:
        return []
    sorted_events = sorted(
        active_events,
        key=lambda e: DISPATCH_TABLE[e[0]].priority,
    )
    visible: List[str] = []
    suppressed_priorities: Dict[int, bool] = {}
    for name, _ in sorted_events:
        event = DISPATCH_TABLE[name]
        if event.priority == 1:
            suppressed_priorities[2] = True
            suppressed_priorities[3] = True
        if event.priority == 2 and suppressed_priorities.get(2):
            continue
        if event.priority == 3 and suppressed_priorities.get(3):
            continue
        visible.append(name)
    return visible


def draw_state_box(
    edge: EDGECanvas,
    box: Tuple[float, float, float, float],
    state: str,
    alpha: float = 1.0,
) -> None:
    canvas = edge.canvas
    x, y, w, h = box
    if state == "TRANSITION" or alpha <= 0.0:
        return
    color_map = {
        "TOPROCK": skia.Color4f(0.20, 0.80, 1.00, 0.25 * alpha),
        "FOOTWORK": skia.Color4f(0.20, 1.00, 0.40, 0.25 * alpha),
        "POWERMOVE": skia.Color4f(1.00, 0.20, 0.40, 0.25 * alpha),
    }
    color = color_map.get(state, color_map["TOPROCK"])
    lw = 2.0
    if state == "POWERMOVE":
        lw = 4.0
    box_paint = skia.Paint(
        Color=color,
        StrokeWidth=lw,
        Style=skia.Paint.kStroke_Style,
        AntiAlias=True,
    )
    canvas.drawRect(skia.Rect(x, y, x + w, y + h), box_paint)


def draw_balance_axis(
    edge: EDGECanvas,
    com_x: int,
    com_y: int,
    is_frozen: bool,
) -> None:
    canvas = edge.canvas

    color = ELECTRIC_GREEN if is_frozen else ALERT_AMBER
    glow_color = skia.Color4f(color.fR, color.fG, color.fB, 0.4)
    
    # Glow Paint
    glow_paint = skia.Paint(
        Color=glow_color,
        StrokeWidth=edge.line_weight_base * 3.0,
        Style=skia.Paint.kStroke_Style,
        AntiAlias=True,
    )
    glow_paint.setImageFilter(skia.ImageFilters.Blur(3.0, 3.0))

    axis_paint = skia.Paint(
        Color=color,
        StrokeWidth=edge.line_weight_base * 1.0,
        Style=skia.Paint.kStroke_Style,
        AntiAlias=True,
    )

    # Calculate bottom_y relative to sacred zone to match floor plane
    sacred_margin_y = int(edge.height * (1.0 - 0.60) / 2) 
    bottom_y = edge.height - sacred_margin_y
    
    # Draw glow then sharp line
    canvas.drawLine(com_x, com_y, com_x, bottom_y, glow_paint)
    canvas.drawLine(com_x, com_y, com_x, bottom_y, axis_paint)
    
    # Base "anchor" circle
    canvas.drawCircle(com_x, bottom_y, 4, axis_paint)


def draw_limb_trails(
    edge: EDGECanvas,
    limb_history: List[List[int]],
) -> None:
    if len(limb_history) < 2:
        return

    canvas = edge.canvas
    path = skia.Path()
    path.moveTo(limb_history[0][0], limb_history[0][1])
    for pt in limb_history[1:]:
        path.lineTo(pt[0], pt[1])

    # Subtile transparent trail with slight blur
    trail_paint = skia.Paint(
        Color=skia.Color4f(VIVID_CYAN.fR, VIVID_CYAN.fG, VIVID_CYAN.fB, 0.5),
        Style=skia.Paint.kStroke_Style,
        StrokeWidth=edge.line_weight_base * 1.5,
        StrokeCap=skia.Paint.kRound_Cap,
        AntiAlias=True,
    )
    trail_paint.setImageFilter(skia.ImageFilters.Blur(2.0, 2.0))

    canvas.drawPath(path, trail_paint)


def draw_shockwave(
    edge: EDGECanvas,
    com_x: int,
    com_y: int,
    shockwave: "ShockwaveState",
    canvas_width: int,
) -> None:
    if not shockwave.active:
        return

    canvas = edge.canvas
    max_radius = canvas_width * 0.25

    opacity = max(0.0, 1.0 - (shockwave.radius / max_radius))
    if opacity <= 0.0:
        shockwave.active = False
        return

    wave_paint = skia.Paint(
        Color=skia.Color4f(
            shockwave.color.fR,
            shockwave.color.fG,
            shockwave.color.fB,
            opacity,
        ),
        Style=skia.Paint.kStroke_Style,
        StrokeWidth=edge.line_weight_base * 1.5,
        AntiAlias=True,
    )
    canvas.drawCircle(com_x, com_y, int(shockwave.radius), wave_paint)


@dataclass
class RetroShockwave:
    active: bool = False
    origin_x: float = 0.0
    origin_y: float = 0.0
    radius_start: float = 0.0
    radius: float = 0.0
    color: skia.Color4f = field(default_factory=lambda: NEON_CRIMSON)
    frame_remaining: int = 4
    max_radius: float = 0.0


def draw_retro_shockwave(
    edge: EDGECanvas,
    shockwave: RetroShockwave,
    canvas_width: int,
) -> None:
    if not shockwave.active or shockwave.frame_remaining <= 0:
        return
    canvas = edge.canvas
    max_r = shockwave.max_radius if shockwave.max_radius > 0 else canvas_width * 0.25
    progress = 1.0 - (shockwave.frame_remaining / 4.0)
    radius = shockwave.radius_start + (max_r - shockwave.radius_start) * progress
    alpha = 1.0 - progress * 0.4
    wave_paint = skia.Paint(
        Color=skia.Color4f(shockwave.color.fR, shockwave.color.fG, shockwave.color.fB, alpha),
        Style=skia.Paint.kStroke_Style,
        StrokeWidth=edge.line_weight_base * 2.0,
        AntiAlias=True,
    )
    canvas.drawCircle(shockwave.origin_x, shockwave.origin_y, radius, wave_paint)


def draw_debug_event_panel(
    edge: EDGECanvas,
    events: List[Tuple[str, int]],
    visible: List[str],
    x: float = 10,
    y: float = 500,
) -> None:
    canvas = edge.canvas
    bg = skia.Paint(Color=skia.Color4f(0.0, 0.0, 0.0, 0.65), Style=skia.Paint.kFill_Style)
    canvas.drawRect(skia.Rect(x, y, x + 260, y + 20 + len(events) * 22), bg)

    header = skia.Paint(Color=TEXT_WHITE, AntiAlias=True)
    green = skia.Paint(Color=ELECTRIC_GREEN, AntiAlias=True)
    red = skia.Paint(Color=NEON_CRIMSON, AntiAlias=True)
    amber = skia.Paint(Color=ALERT_AMBER, AntiAlias=True)

    canvas.drawString("DISPATCH DEBUG", x + 8, y + 16, edge.font_small, header)
    for i, (ev_name, pri) in enumerate(events):
        row_y = y + 16 + (i + 1) * 22
        suppressed = ev_name not in visible
        paint = red if suppressed else green
        status = "SUPPR" if suppressed else "ACTIVE"
        canvas.drawString(f"P{pri} {ev_name}: {status}", x + 12, row_y, edge.font_small, paint)


def draw_floor_plane(
    edge: EDGECanvas,
    y: int,
    start_x: int,
    end_x: int,
) -> None:
    canvas = edge.canvas
    floor_paint = skia.Paint(
        Color=skia.Color4f(0.15, 0.15, 0.20, 0.50),
        StrokeWidth=edge.line_weight_base * 0.8,
        Style=skia.Paint.kStroke_Style,
        AntiAlias=True,
    )
    canvas.drawLine(start_x, y, end_x, y, floor_paint)


def draw_coco_skeleton(
    edge: EDGECanvas,
    keypoints_2d: np.ndarray,
    edges: List[Tuple[int, int]],
    color: skia.Color4f = VIVID_CYAN,
) -> None:
    canvas = edge.canvas
    lw = max(1.0, edge.line_weight_base * 0.6)

    # Skeleton Glow
    glow_paint = skia.Paint(
        Color=skia.Color4f(color.fR, color.fG, color.fB, 0.4),
        StrokeWidth=lw * 2.5,
        Style=skia.Paint.kStroke_Style,
        StrokeCap=skia.Paint.kRound_Cap,
        AntiAlias=True,
    )
    glow_paint.setImageFilter(skia.ImageFilters.Blur(2.0, 2.0))

    bone_paint = skia.Paint(
        Color=color,
        StrokeWidth=lw,
        Style=skia.Paint.kStroke_Style,
        StrokeCap=skia.Paint.kRound_Cap,
        AntiAlias=True,
    )
    
    joint_paint = skia.Paint(Color=TEXT_WHITE, Style=skia.Paint.kFill_Style, AntiAlias=True)
    joint_r = lw * 1.5

    for a, b in edges:
        x1, y1 = keypoints_2d[a]
        x2, y2 = keypoints_2d[b]
        if x1 <= 0 or y1 <= 0 or x2 <= 0 or y2 <= 0:
            continue
        canvas.drawLine(x1, y1, x2, y2, glow_paint)
        canvas.drawLine(x1, y1, x2, y2, bone_paint)

    for x, y in keypoints_2d:
        if x <= 0 or y <= 0:
            continue
        canvas.drawCircle(x, y, joint_r, joint_paint)
