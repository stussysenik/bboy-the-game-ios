"""
Global Color Mapping Invariants per OpenSpec PRD Section 4.1.
Colors are tied to hardware tracking modules and physical metrics.
"""

from skia import Color4f


# --- Base HUD ---
HUD_BG_ONYX = Color4f(0.05, 0.05, 0.07, 0.40)

# --- Matrix Fallback Background ---
SOLID_ONYX = Color4f(0.05, 0.05, 0.07, 1.00)

# --- Drum / Snare Transients: Neon Crimson (#FF3366) ---
NEON_CRIMSON = Color4f(1.00, 0.20, 0.40, 1.00)

# --- Sub-Bass / Center of Mass: Electric Green (#33FF66) ---
ELECTRIC_GREEN = Color4f(0.20, 1.00, 0.40, 1.00)

# --- Vocal Chops / Extremities: Vivid Cyan (#33CCFF) ---
VIVID_CYAN = Color4f(0.20, 0.80, 1.00, 1.00)

# --- Alert / Off-Balance: Alert Amber ---
ALERT_AMBER = Color4f(1.00, 0.65, 0.00, 1.00)

# --- Bar Track Background ---
BAR_TRACK_BG = Color4f(0.20, 0.20, 0.25, 0.30)

# --- Text ---
TEXT_WHITE = Color4f(1.00, 1.00, 1.00, 1.00)

# --- Player Identity Colors ---
DANCER_A_BLUE = Color4f(0.20, 0.60, 1.00, 1.00)
DANCER_B_RED = Color4f(1.00, 0.25, 0.30, 1.00)
