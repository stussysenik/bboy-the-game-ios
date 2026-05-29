"""
EDGE Pipeline: Main deterministic monolith execution loop.
Coordinates all subsystems: video ingestion -> spatial analysis -> scoring -> rendering.
OpenSpec PRD Section 2: Technical System Architecture.
"""

import time
import os
import cv2
import numpy as np
from typing import Optional, Callable
from dataclasses import dataclass
from pathlib import Path

from config.settings import EDGESettings, STATE_TOLERANCE_WINDOWS
from config.colors import NEON_CRIMSON, VIVID_CYAN, ALERT_AMBER, HUD_BG_ONYX, SOLID_ONYX

from src.engine.ingestion import open_video, read_frame, release_video, VideoStream
from src.engine.audio import extract_audio_envelope, AudioEnvelope
from src.engine.spatial import (
    PoseState,
    detect_motion_contours,
    compute_center_of_mass,
    compute_velocity_scalar,
    push_limb_history,
    simulate_limb_offset,
    compute_spine_length,
    compute_com_spine_norm,
)
from src.engine.scoring import (
    FrictionScores,
    evaluate_exec,
    evaluate_sync,
    evaluate_variety,
    evaluate_godown_impact,
)
from src.engine.vocabulary import (
    VocabularyState,
    load_segments,
    build_state_map,
    get_state,
)
from src.engine.interpolation import (
    spline_bridge,
    alpha_fade_schedule,
    back_calc_impulse,
)
from src.engine.brace_loader import (
    load_brace_sequence,
    BRACESequence,
    BRACEFrame,
    COCO_SKELETON_EDGES,
    compute_com,
)

from src.render.canvas import EDGECanvas, init_canvas, upload_frame, download_frame
from src.render.hud import draw_top_bar, draw_dancer_huds
from src.render.overlays import (
    draw_balance_axis,
    draw_limb_trails,
    draw_shockwave,
    draw_floor_plane,
    draw_coco_skeleton,
    draw_state_box,
    draw_retro_shockwave,
    draw_debug_event_panel,
    ShockwaveState,
    RetroShockwave,
    DISPATCH_TABLE,
    resolve_visual_conflicts,
)


@dataclass
class FrameState:
    frame_id: int = 0
    timestamp_sec: float = 0.0
    is_drum_transient: bool = False
    is_vocal_chop: bool = False
    vocal_activity: float = 0.0


class EDGEPipeline:
    def __init__(
        self,
        video_path: str,
        settings: EDGESettings,
        brace_root: Optional[str] = None,
        video_id: Optional[str] = None,
        sequence_start_frame: int = 0,
        seg_csv_path: Optional[str] = None,
        beats_json_path: Optional[str] = None,
        seq_idx: int = 0,
        wireframe_only: bool = False,
    ):
        self.settings = settings
        self.video_id = video_id
        self.sequence_start_frame = sequence_start_frame
        self.wireframe_only = wireframe_only
        self.T_zero: float = 0.0
        self._audio_drift: float = 0.0
        self._audio_get_time: Optional[Callable[[], float]] = None
        self._frame_drop_count: int = 0
        self._video_frame_idx: int = 0

        self._paused: bool = False
        self._step_elapsed: float = 0.0
        self._pause_offset: float = 0.0

        print("[EDGE-INIT] Loading video stream...")
        self.video = open_video(video_path)
        print(f"  Resolution: {self.video.width}x{self.video.height} @ {self.video.fps:.1f} FPS")

        sequence_uid = f"{video_id}.{seq_idx}" if video_id else None
        print("[EDGE-INIT] Extracting audio envelope via Librosa...")
        self.audio = extract_audio_envelope(video_path, beats_json_path, sequence_uid)
        beat_count = len(self.audio.beat_times_sec)
        confidence_str = f" (confidence={self.audio.beats_confidence:.2f})" if self.audio.beats_confidence > 0 else ""
        print(f"  Tempo: {self.audio.tempo_bpm:.1f} BPM | Beats: {beat_count}{confidence_str}")

        print("[EDGE-INIT] Initializing Skia zero-copy canvas...")
        self.edge = init_canvas(self.video.width, self.video.height)

        self.brace: Optional[BRACESequence] = None
        if brace_root and video_id:
            print(f"[EDGE-INIT] Loading BRACE keypoints for {video_id}...")
            self.brace = load_brace_sequence(brace_root, video_id)
            print(f"  {len(self.brace)} keypoint frames loaded")

        self.state_map: dict = {}
        if seg_csv_path and video_id:
            print(f"[EDGE-INIT] Loading vocabulary state map for {sequence_uid}...")
            segments = load_segments(seg_csv_path, video_id, seq_idx)
            self.state_map = build_state_map(segments, sequence_start_frame)
            print(f"  {len(segments)} segments, {len(self.state_map)} frame mappings")

        self.pose = PoseState(history_max_len=settings.render.trail_history_len)
        self.scores_a = FrictionScores()
        self.scores_b = FrictionScores()
        if self.audio.beats_confidence > 0 and self.audio.beats_confidence < 1.5:
            self.scores_a.sync_disabled = True
            print("[EDGE-INIT] SYNC accumulator disabled: low beat confidence")
        self.shockwave = ShockwaveState()
        self.prev_gray: Optional[np.ndarray] = None
        self._prev_brace: Optional[BRACEFrame] = None
        self._prev_brace_com: Optional[np.ndarray] = None
        self._transition_active: bool = False
        self._transition_splines: Optional[list] = None
        self._transition_start: int = 0
        self._transition_ref_box: Optional[list] = None
        self._transition_next_box: Optional[list] = None
        self._active_visual_events: list = []
        self._total_frames_processed: int = 0
        self._retro_shockwave: RetroShockwave = RetroShockwave()
        self._suppressed_events: list = []
        self._matrix_frame: Optional[np.ndarray] = None
        if self.wireframe_only:
            mat = np.zeros((self.video.height, self.video.width, 3), dtype=np.uint8)
            mat[:, :] = (13, 13, 17)
            self._matrix_frame = mat
            print("[EDGE-INIT] Matrix Mode: video reads halted, Onyx canvas engaged.")

        self.dt = 1.0 / max(self.video.fps, 1.0)
        print(f"[EDGE-INIT] Pipeline ready. Frame budget: {self.dt * 1000:.1f} ms")
        print("[EDGE-INIT] Press 'q' to stop.")

    def step(self, frame: np.ndarray, elapsed: float, frame_id: int) -> np.ndarray:
        effective_elapsed = elapsed + self._audio_drift
        query_frame = int(effective_elapsed * 30.0)
        self._total_frames_processed += 1

        state = get_state(query_frame, self.state_map)
        state_name = state.value if isinstance(state, VocabularyState) else str(state)

        beat_near = False
        beat_ts = 0.0
        nearest_beat_dist = float("inf")
        for bt in self.audio.beat_times_sec:
            dist = abs(effective_elapsed - bt)
            if dist < self.settings.audio.drum_phase_window_ms / 1000.0:
                beat_near = True
                if dist < nearest_beat_dist:
                    nearest_beat_dist = dist
                    beat_ts = bt

        brace_has_data = False
        skeleton_alpha = 1.0
        box_draw = None

        if self.brace is not None and not self._transition_active:
            bf = self.brace.get(query_frame)
            if bf is not None:
                brace_has_data = True
                box_draw = list(bf.box)

                if bf.spine_length > 0:
                    self.pose.velocity = float(np.linalg.norm(
                        np.array(bf.com) - self._prev_brace_com
                    )) if self._prev_brace_com is not None else 0.0
                    self.pose.velocity = self.pose.velocity / bf.spine_length
                else:
                    self.pose.velocity = float(np.linalg.norm(
                        np.array(bf.com) - self._prev_brace_com
                    )) if self._prev_brace_com is not None else 0.0

                self._prev_brace_com = np.array(bf.com)
                self.pose.center_of_mass = (int(bf.com[0]), int(bf.com[1]))

                wrist_r = [int(bf.keypoints[9][0]), int(bf.keypoints[9][1])]
                ankle_r = [int(bf.keypoints[15][0]), int(bf.keypoints[15][1])]
                self.pose.limb_history_wrist = push_limb_history(
                    self.pose.limb_history_wrist, wrist_r, self.pose.history_max_len
                )
                self.pose.limb_history_ankle = push_limb_history(
                    self.pose.limb_history_ankle, ankle_r, self.pose.history_max_len
                )
                self._prev_brace = bf
            elif state_name == "TRANSITION":
                if not self._transition_active:
                    self._transition_active = True
                    self._transition_start = query_frame
                    prev_bf = self.brace.get(query_frame - 1)
                    next_scan = query_frame + 1
                    next_bf = None
                    while next_scan < query_frame + 30:
                        candidate = self.brace.get(next_scan)
                        if candidate is not None:
                            next_bf = candidate
                            break
                        next_scan += 1
                    if prev_bf is not None and next_bf is not None:
                        gap_size = next_scan - query_frame
                        box_a = list(prev_bf.box)
                        box_b = list(next_bf.box)
                        self._transition_splines = spline_bridge(box_a, box_b, gap_size)
                        self._transition_ref_box = box_a
                        self._transition_next_box = box_b
                    else:
                        self._transition_splines = None

        if self._transition_active and self._transition_splines is not None:
            gap_idx = query_frame - self._transition_start
            if 0 <= gap_idx < len(self._transition_splines):
                box_draw = self._transition_splines[gap_idx]
            skeleton_alpha = alpha_fade_schedule(query_frame, self._transition_start)
            if box_draw is None and self._transition_next_box:
                box_draw = self._transition_next_box
                next_state = get_state(query_frame + 1, self.state_map)
                if next_state != VocabularyState.TRANSITION:
                    self._transition_active = False
                    if self._transition_splines is not None and len(self._transition_splines) > 0:
                        for gap_offset, spline_box in enumerate(self._transition_splines):
                            gap_frame = self._transition_start + gap_offset
                            gap_time = gap_frame / 30.0
                            for bt in self.audio.beat_times_sec:
                                if abs(gap_time - bt) < 0.045:
                                    impact = back_calc_impulse(
                                        np.array([spline_box[:2], self._transition_next_box[:2]]),
                                        self.pose.velocity,
                                        self.dt,
                                    )
                                    if impact > 0:
                                        mid_x = spline_box[0] + spline_box[2] / 2
                                        mid_y = spline_box[1] + spline_box[3] / 2
                                        self._scores_a.sync_soul += settings.scoring.go_down_sync_bonus
                                        self._active_visual_events.append(("GoDown", 2))
                                        self._retro_shockwave.active = True
                                        self._retro_shockwave.origin_x = mid_x
                                        self._retro_shockwave.origin_y = mid_y
                                        self._retro_shockwave.radius_start = self.edge.width * 0.25 * 0.7
                                        self._retro_shockwave.radius = self._retro_shockwave.radius_start
                                        self._retro_shockwave.max_radius = self.edge.width * 0.25
                                        self._retro_shockwave.frame_remaining = 4
                                        self._retro_shockwave.color = NEON_CRIMSON
                                        print(f"  [DISPATCH] GoDown(P2) retroactive @ gap frame {gap_frame} → origin ({int(mid_x)},{int(mid_y)})")
                                    break
                            if self._retro_shockwave.active:
                                break

        if not brace_has_data and not self._transition_active:
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            contours, _ = detect_motion_contours(gray, self.prev_gray, threshold=20)
            self.prev_gray = gray

            if contours:
                largest = max(contours, key=cv2.contourArea)
                self.pose.center_of_mass = compute_center_of_mass(
                    largest, self.video.width, self.video.height
                )
                self.pose.velocity = compute_velocity_scalar(
                    largest, self.video.width, self.video.height
                )
            else:
                self.pose.velocity *= 0.9

            wrist_r, _, ankle_r, _ = simulate_limb_offset(self.pose.center_of_mass)
            self.pose.limb_history_wrist = push_limb_history(
                self.pose.limb_history_wrist, wrist_r, self.pose.history_max_len
            )
            self.pose.limb_history_ankle = push_limb_history(
                self.pose.limb_history_ankle, ankle_r, self.pose.history_max_len
            )

        if not self._transition_active:
            exec_penalty, velocity, wobble_frames = evaluate_exec(
                self.pose.velocity,
                state_name,
                beat_near,
                self.pose.center_of_mass[1],
                self.scores_a.prev_velocities,
                self.scores_a.prev_com_y,
                self.scores_a.wobble_frames,
                self.settings.scoring,
            )
            self.scores_a.exec_body = max(0.0, self.scores_a.exec_body + exec_penalty)
            self.scores_a.wobble_frames = wobble_frames

            if not self.scores_a.sync_disabled:
                sync_bonus, new_events = evaluate_sync(
                    self.pose.velocity,
                    state_name,
                    beat_near,
                    beat_ts,
                    effective_elapsed,
                    STATE_TOLERANCE_WINDOWS,
                    self.scores_a.active_events,
                    self.settings.scoring,
                )
                self.scores_a.sync_soul = self.scores_a.sync_soul * (1.0 - self.settings.scoring.sync_decay_rate)
                self.scores_a.sync_soul = max(0.0, self.scores_a.sync_soul + sync_bonus)
                self.scores_a.active_events = new_events

            variety, state_history = evaluate_variety(
                state_name,
                self.scores_a.state_history,
                self._total_frames_processed,
                self.settings.scoring,
            )
            self.scores_a.variety_mind = variety

            self._active_visual_events = new_events
        else:
            self.scores_a.sync_soul = self.scores_a.sync_soul * 0.99

        visible_events = resolve_visual_conflicts(self._active_visual_events)
        for event_name in visible_events:
            ev = DISPATCH_TABLE.get(event_name)
            if ev is None:
                continue
            if not self.shockwave.active and ev.name in ("PerfectFreeze", "GoDown", "VocalChop"):
                self.shockwave.active = True
                self.shockwave.radius = 0.0
                self.shockwave.color = ev.color
                self.shockwave.scale = ev.scale
                self.shockwave.frame_remaining = ev.duration_frames

        upload_frame(self.edge, self._matrix_frame if self.wireframe_only else frame)

        com_x, com_y = self.pose.center_of_mass

        if brace_has_data and self.brace is not None and skeleton_alpha > 0.0:
            bf_draw = self.brace.get(query_frame)
            if bf_draw is not None:
                skel_color = VIVID_CYAN
                if state_name == "POWERMOVE":
                    skel_color = ALERT_AMBER
                draw_coco_skeleton(self.edge, bf_draw.joints_2d, COCO_SKELETON_EDGES, skel_color)

        if box_draw is not None:
            draw_state_box(self.edge, tuple(box_draw), state_name, skeleton_alpha)

        is_frozen = self.pose.velocity < self.settings.spatial.freeze_velocity_threshold
        draw_balance_axis(self.edge, com_x, com_y, is_frozen)

        sacred_margin_x = int(self.edge.width * (1.0 - self.settings.render.sacred_zone_ratio) / 2)
        sacred_margin_y = int(self.edge.height * (1.0 - self.settings.render.sacred_zone_ratio) / 2)
        floor_y = self.edge.height - sacred_margin_y
        draw_floor_plane(self.edge, floor_y, sacred_margin_x, self.edge.width - sacred_margin_x)

        draw_limb_trails(self.edge, self.pose.limb_history_wrist)
        draw_limb_trails(self.edge, self.pose.limb_history_ankle)

        if self.shockwave.active and self.shockwave.frame_remaining > 0:
            self.shockwave.radius += self.edge.width * self.settings.render.shockwave_growth_factor
            self.shockwave.frame_remaining -= 1
        draw_shockwave(self.edge, com_x, com_y, self.shockwave, self.edge.width)

        if self._retro_shockwave.active:
            self._retro_shockwave.frame_remaining -= 1
            if self._retro_shockwave.frame_remaining <= 0:
                self._retro_shockwave.active = False
        draw_retro_shockwave(self.edge, self._retro_shockwave, self.edge.width)

        if self._active_visual_events:
            visible = resolve_visual_conflicts(self._active_visual_events)
            self._suppressed_events = [
                (ev[0], DISPATCH_TABLE[ev[0]].priority)
                for ev in self._active_visual_events
                if ev[0] not in visible
            ]
            draw_debug_event_panel(
                self.edge,
                [(ev[0], DISPATCH_TABLE[ev[0]].priority) for ev in self._active_visual_events],
                visible,
                x=10,
                y=int(self.edge.height * 0.45),
            )

        draw_top_bar(self.edge, self.audio.tempo_bpm, frame_id, f"{state_name}")
        draw_dancer_huds(self.edge, self.scores_a.to_dict(), self.scores_b.to_dict())

        self.scores_b.exec_body = max(10.0, 100.0 - self.scores_a.exec_body * 0.5)
        self.scores_b.sync_soul = max(10.0, self.scores_a.sync_soul * 0.7)
        self.scores_b.variety_mind = self.scores_a.variety_mind

        return download_frame(self.edge)

    def run(self) -> None:
        print("[EDGE-RUN] ========================================")
        if not self.wireframe_only:
            print("[EDGE-RUN] Pre-seeking to sequence start...")
            if self.sequence_start_frame > 0:
                self.video.cap.set(cv2.CAP_PROP_POS_FRAMES, self.sequence_start_frame)
                print(f"  Video seek: frame {self.sequence_start_frame}")
        else:
            print("[EDGE-RUN] Matrix Mode: video reads bypassed. Onyx canvas active.")
        self.T_zero = time.monotonic()
        print(f"[EDGE-RUN] T_zero wall-clock ignition at {self.T_zero:.3f}")
        print("[EDGE-RUN] CONTROLS: SPACE=pause, RIGHT/n=step fwd, q=quit")
        print("[EDGE-RUN] Starting monolith frame loop...")

        dt_target = 1.0 / 30.0
        dt_tolerance = dt_target * 1.5

        while True:
            key = cv2.waitKey(1) & 0xFF
            if key == ord("q"):
                break
            if key == ord(" "):
                self._paused = not self._paused
                if self._paused:
                    self._pause_offset = time.monotonic() - self.T_zero
                    print(f"  [PAUSE] Frame {self._video_frame_idx} | elapsed={self._pause_offset:.3f}s")
                    print("  [PAUSE] Press SPACE to resume, RIGHT/n to step frame")
                else:
                    self.T_zero = time.monotonic() - self._step_elapsed
                    print(f"  [RESUME] Frame {self._video_frame_idx}")
            if self._paused and (key in (ord("n"), 81, 83, 255)):
                step_elapsed = self._step_elapsed + dt_target
                self._step_elapsed = step_elapsed
                if self.wireframe_only:
                    frame = self._matrix_frame
                else:
                    frame = read_frame(self.video)
                    if frame is None:
                        break
                output = self.step(frame, step_elapsed, self._video_frame_idx)
                self._video_frame_idx += 1
                cv2.imshow("EDGE System Matrix Monitor - BRACE Engine", output)
                self.T_zero = time.monotonic() - step_elapsed
                continue
            if self._paused:
                cv2.imshow("EDGE System Matrix Monitor - BRACE Engine", download_frame(self.edge))
                continue

            start_t = time.time()
            if self.wireframe_only:
                frame = self._matrix_frame
            else:
                frame = read_frame(self.video)
                if frame is None:
                    break

            elapsed = time.monotonic() - self.T_zero
            self._step_elapsed = elapsed

            if not self.wireframe_only:
                if self._audio_get_time is not None:
                    audio_pos = self._audio_get_time()
                    drift = audio_pos - elapsed
                    if abs(drift) > 0.010:
                        self._audio_drift = drift

                expected_frame = int(elapsed * 30.0)
                if expected_frame > self._video_frame_idx + 1 and elapsed > self._video_frame_idx * dt_target + dt_tolerance:
                    self._frame_drop_count += 1
                    self._video_frame_idx += 1
                    wait_ms = max(1, int((self.dt * 1000.0) * 0.5))
                    cv2.imshow("EDGE System Matrix Monitor - BRACE Engine", download_frame(self.edge))
                    if cv2.waitKey(wait_ms) & 0xFF == ord("q"):
                        break
                    continue

            output = self.step(frame, elapsed, self._video_frame_idx)
            self._video_frame_idx += 1

            elapsed_ms = (time.time() - start_t) * 1000.0
            wait_ms = max(1, int(self.dt * 1000.0 - elapsed_ms))

            cv2.imshow("EDGE System Matrix Monitor - BRACE Engine", output)
            if cv2.waitKey(wait_ms) & 0xFF == ord("q"):
                break

        release_video(self.video)
        cv2.destroyAllWindows()
        drops_str = f"Frame drops: {self._frame_drop_count}" if self._frame_drop_count > 0 else ""
        print(f"[EDGE-RUN] Pipeline shutdown complete. {drops_str}")


def generate_mock_video(output_path: str, settings: EDGESettings) -> str:
    from src.engine.ingestion import generate_mock_video as _gen
    return _gen(output_path, settings)


def run_pipeline(
    video_path: str,
    settings: EDGESettings = None,
    brace_root: Optional[str] = None,
    video_id: Optional[str] = None,
    sequence_start_frame: int = 0,
    seg_csv_path: Optional[str] = None,
    beats_json_path: Optional[str] = None,
    seq_idx: int = 0,
    wireframe_only: bool = False,
) -> None:
    if settings is None:
        settings = EDGESettings()
    engine = EDGEPipeline(
        video_path, settings,
        brace_root=brace_root, video_id=video_id,
        sequence_start_frame=sequence_start_frame,
        seg_csv_path=seg_csv_path,
        beats_json_path=beats_json_path,
        seq_idx=seq_idx,
        wireframe_only=wireframe_only,
    )
    engine.run()
