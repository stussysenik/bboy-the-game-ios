"""
Zero-copy Skia canvas bridge over OpenCV frame buffer.
OpenSpec PRD Section 2: Technical System Architecture.
"""

import numpy as np
import cv2
import skia
from dataclasses import dataclass
from typing import Tuple


@dataclass
class EDGECanvas:
    width: int
    height: int
    frame_buffer: np.ndarray
    surface: skia.Surface
    canvas: skia.Canvas
    typeface: skia.Typeface
    font_main: skia.Font
    font_label: skia.Font
    font_small: skia.Font
    line_weight_base: float


def init_canvas(width: int, height: int) -> EDGECanvas:
    frame_buffer = np.zeros((height, width, 4), dtype=np.uint8)

    image_info = skia.ImageInfo.MakeN32Premul(width, height)
    surface = skia.Surface.MakeRasterDirect(
        image_info, frame_buffer, width * 4
    )
    canvas = surface.getCanvas()

    typeface = skia.Typeface.MakeFromName("Helvetica", skia.FontStyle.Bold())

    font_large_scale = int(height * 0.045)
    font_small_scale = int(height * 0.022)

    line_weight = max(1.0, height * 0.005)

    return EDGECanvas(
        width=width,
        height=height,
        frame_buffer=frame_buffer,
        surface=surface,
        canvas=canvas,
        typeface=typeface,
        font_main=skia.Font(typeface, font_large_scale),
        font_label=skia.Font(typeface, font_small_scale),
        font_small=skia.Font(typeface, int(font_small_scale * 0.7)),
        line_weight_base=line_weight,
    )


def upload_frame(edge: EDGECanvas, bgr_frame: np.ndarray) -> None:
    bgra = cv2.cvtColor(bgr_frame, cv2.COLOR_BGR2BGRA)
    edge.frame_buffer[:, :, :] = bgra


def download_frame(edge: EDGECanvas) -> np.ndarray:
    return cv2.cvtColor(edge.frame_buffer, cv2.COLOR_BGRA2BGR)
