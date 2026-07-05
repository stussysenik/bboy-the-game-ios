#!/usr/bin/env bash
# EDGE Engine Reproduction Protocol
# Validates the full pipeline: mock video generation -> audio envelope -> Skia render -> frame output

set -e

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
cd "$SCRIPT_DIR"

echo "=== EDGE REPRO v1.0 ==="
echo ""

FAILURES=0

# --- Check 1: Dependencies ---
echo "[1/5] Checking Python dependencies..."
MODULES_OK=true
for mod in cv2 numpy librosa skia; do
    if ! python3 -c "import $mod" 2>/dev/null; then
        echo "  FAIL: $mod not installed"
        MODULES_OK=false
        ((FAILURES++))
    else
        echo "  OK: $mod"
    fi
done

if [ "$MODULES_OK" = false ]; then
    echo "  Hint: pip install -r requirements.txt"
fi

# --- Check 2: Module imports ---
echo "[2/5] Verifying module import chain..."
python3 -c "
import sys, warnings
warnings.filterwarnings('ignore')
sys.path.insert(0, '$SCRIPT_DIR')
from config.settings import EDGESettings, ScoringSettings, COCO_SHOULDER_L
from config.colors import ELECTRIC_GREEN, NEON_CRIMSON, VIVID_CYAN
from src.engine.audio import extract_audio_envelope, AudioEnvelope
from src.engine.spatial import PoseState, compute_center_of_mass, compute_velocity_spine_norm
from src.engine.ingestion import open_video, generate_mock_video
from src.engine.scoring import FrictionScores, evaluate_exec, evaluate_sync, evaluate_variety
from src.engine.vocabulary import VocabularyState, load_segments, build_state_map, get_state
from src.engine.interpolation import spline_bridge, alpha_fade_schedule
from src.render.canvas import init_canvas, upload_frame, download_frame
from src.render.hud import draw_top_bar, draw_dancer_huds
from src.render.overlays import draw_balance_axis, draw_shockwave, ShockwaveState, DISPATCH_TABLE
from src.pipeline import EDGEPipeline
print('  All modules import OK')
" 2>/dev/null && echo "  PASS" || { echo "  FAIL: Import chain broken"; ((FAILURES++)); }

# --- Check 3: Mock video generation ---
echo "[3/5] Generating mock video..."
python3 -c "
import sys, warnings, os
warnings.filterwarnings('ignore')
sys.path.insert(0, '$SCRIPT_DIR')
from config.settings import EDGESettings
from src.engine.ingestion import generate_mock_video
settings = EDGESettings()
path = '$SCRIPT_DIR/output/test_mock.mp4'
os.makedirs(os.path.dirname(path), exist_ok=True)
generate_mock_video(path, settings)
assert os.path.exists(path), 'Mock video not created'
print(f'  Created: {path}')
" 2>/dev/null && echo "  PASS" || { echo "  FAIL: Mock video generation failed"; ((FAILURES++)); }

# --- Check 4: Skia canvas zero-copy bridge ---
echo "[4/5] Verifying Skia zero-copy canvas..."
python3 -c "
import sys, warnings, numpy as np, cv2
warnings.filterwarnings('ignore')
sys.path.insert(0, '$SCRIPT_DIR')
from src.render.canvas import init_canvas, upload_frame, download_frame
edge = init_canvas(1280, 720)
assert edge.width == 1280, 'Bad width'
assert edge.canvas is not None, 'Canvas not created'
assert edge.frame_buffer.shape == (720, 1280, 4), f'Bad buffer shape: {edge.frame_buffer.shape}'

# Test upload/download roundtrip
test_frame = np.zeros((720, 1280, 3), dtype=np.uint8)
cv2.circle(test_frame, (640, 360), 100, (0, 255, 0), -1)
upload_frame(edge, test_frame)
output = download_frame(edge)
assert output.shape == (720, 1280, 3), 'Bad output shape'
assert np.sum(output > 0) > 0, 'Output is empty (no pixels written)'
print('  Zero-copy bridge OK')
" 2>/dev/null && echo "  PASS" || { echo "  FAIL: Skia canvas bridge broken"; ((FAILURES++)); }

# --- Check 5: Full pipeline frame render ---
echo "[5/5] Full pipeline end-to-end render..."
python3 -c "
import sys, warnings, cv2, os, time
warnings.filterwarnings('ignore')
sys.path.insert(0, '$SCRIPT_DIR')
from config.settings import EDGESettings
from src.pipeline import EDGEPipeline

settings = EDGESettings()
path = '$SCRIPT_DIR/output/test_mock.mp4'
pipeline = EDGEPipeline(path, settings)
pipeline.T_zero = time.monotonic()
start_elapsed = time.monotonic() - pipeline.T_zero

frames_ok = 0
for i in range(10):
    frame = pipeline.video.cap.read()[1]
    if frame is None:
        break
    elapsed = time.monotonic() - pipeline.T_zero - start_elapsed
    output = pipeline.step(frame, elapsed, i)
    assert output is not None, f'Null output at frame {i}'
    assert output.shape == (720, 1280, 3), f'Bad shape at frame {i}: {output.shape}'
    frames_ok += 1
pipeline.video.cap.release()
assert frames_ok >= 10, f'Only {frames_ok} frames rendered'
print(f'  {frames_ok} frames rendered successfully')
" 2>/dev/null && echo "  PASS" || { echo "  FAIL: Pipeline frame render failed"; ((FAILURES++)); }

# --- Cleanup ---
rm -f "$SCRIPT_DIR/output/test_mock.mp4"

echo ""
echo "=== REPRO COMPLETE: $FAILURES failures ==="
if [ "$FAILURES" -gt 0 ]; then
    echo "EXIT CODE: 1"
    exit 1
else
    echo "EXIT CODE: 0 - All checks passed."
    exit 0
fi
