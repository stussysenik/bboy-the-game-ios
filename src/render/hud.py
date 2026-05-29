"""
Cyberpunk E-Sports Minimal HUD layer.
OpenSpec PRD Section 4: UI/UX Production Design System.
"""

import skia
import numpy as np
from typing import List, Tuple, Dict
from src.render.canvas import EDGECanvas
from config.colors import (
    HUD_BG_ONYX,
    ELECTRIC_GREEN,
    NEON_CRIMSON,
    VIVID_CYAN,
    ALERT_AMBER,
    BAR_TRACK_BG,
    TEXT_WHITE,
    DANCER_A_BLUE,
    DANCER_B_RED,
)


def draw_hud_panel(
    edge: EDGECanvas,
    x: float,
    y: float,
    width: float,
    height: float,
    label: str,
    metrics: List[Tuple[str, float]],
    accent_color: skia.Color4f,
) -> None:
    canvas = edge.canvas

    # Panel Backdrop with subtle border
    bg_paint = skia.Paint(Color=HUD_BG_ONYX, Style=skia.Paint.kFill_Style)
    canvas.drawRect(skia.Rect(x, y, x + width, y + height), bg_paint)
    
    border_paint = skia.Paint(
        Color=skia.Color4f(accent_color.fR, accent_color.fG, accent_color.fB, 0.3),
        Style=skia.Paint.kStroke_Style,
        StrokeWidth=1.0,
    )
    canvas.drawRect(skia.Rect(x, y, x + width, y + height), border_paint)

    # Header with glow effect
    header_paint = skia.Paint(Color=accent_color, AntiAlias=True)
    header_paint.setImageFilter(skia.ImageFilters.Blur(2.0, 2.0))
    canvas.drawString(label, x + 15, y + 30, edge.font_label, header_paint)
    canvas.drawString(label, x + 15, y + 30, edge.font_label, skia.Paint(Color=TEXT_WHITE, AntiAlias=True))

    bar_max_w = int(width - 30)
    bar_y_base = y + 55
    metric_paint = skia.Paint(Color=TEXT_WHITE, AntiAlias=True)

    for i, (metric_name, value) in enumerate(metrics):
        y_pos = bar_y_base + (i * 45)
        
        # Metric Label + Value
        canvas.drawString(metric_name, x + 15, y_pos, edge.font_small, metric_paint)
        val_str = f"{int(value)}%"
        canvas.drawString(val_str, x + width - 50, y_pos, edge.font_small, metric_paint)

        # Progress Bar Track
        track_y = y_pos + 10
        bar_bg = skia.Paint(Color=BAR_TRACK_BG, Style=skia.Paint.kFill_Style)
        canvas.drawRect(skia.Rect(x + 15, track_y, x + 15 + bar_max_w, track_y + 8), bar_bg)

        # Progress Bar Fill
        if "TECH" in metric_name or "BODY" in metric_name:
            bar_color = ELECTRIC_GREEN
        elif "SYNC" in metric_name or "SOUL" in metric_name:
            bar_color = NEON_CRIMSON
        elif "VOCAB" in metric_name or "MIND" in metric_name:
            bar_color = VIVID_CYAN
        else:
            bar_color = accent_color

        bar_fill = skia.Paint(Color=bar_color, Style=skia.Paint.kFill_Style)
        current_w = int(bar_max_w * (max(0, min(100, value)) / 100.0))
        canvas.drawRect(skia.Rect(x + 15, track_y, x + 15 + current_w, track_y + 8), bar_fill)


def draw_top_bar(
    edge: EDGECanvas,
    bpm: float,
    frame_id: int,
    round_label: str = "ROUND 1",
) -> None:
    canvas = edge.canvas
    white_paint = skia.Paint(Color=TEXT_WHITE, AntiAlias=True)
    cyan_paint = skia.Paint(Color=VIVID_CYAN, AntiAlias=True)

    canvas.drawString(
        f"BPM: {bpm:.0f}",
        20, 45, edge.font_main, cyan_paint,
    )

    canvas.drawString(
        f"FRAME: {frame_id:05d}",
        20, 75, edge.font_small, white_paint,
    )

    canvas.drawString(
        round_label,
        edge.width - 200, 45, edge.font_label, white_paint,
    )


def draw_dancer_huds(
    edge: EDGECanvas,
    scores_a: Dict[str, float],
    scores_b: Dict[str, float],
) -> None:
    panel_w = edge.width * 0.28
    panel_h = edge.height * 0.22

    draw_hud_panel(
        edge,
        20, 100,
        panel_w, panel_h,
        "DANCER A",
        [
            ("TECH", scores_a["body_execution"]),
            ("SYNC", scores_a["soul_musicality"]),
            ("VOCAB", scores_a["mind_vocabulary"]),
        ],
        DANCER_A_BLUE,
    )

    draw_hud_panel(
        edge,
        edge.width - panel_w - 20, 100,
        panel_w, panel_h,
        "DANCER B",
        [
            ("TECH", scores_b["body_execution"]),
            ("SYNC", scores_b["soul_musicality"]),
            ("VOCAB", scores_b["mind_vocabulary"]),
        ],
        DANCER_B_RED,
    )
