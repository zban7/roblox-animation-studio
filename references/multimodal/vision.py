"""PTS-indexed visual evidence for the Hybrid Perception Engine."""
from math import atan2, degrees, hypot

import cv2
import numpy as np


CUT_CHANGE = 0.15
CUT_RATIO = 1.75


def composition(frames, timeline):
    """Return per-pair scores and review candidates for cuts, flashes, and fades to black."""
    differences = [float(cv2.absdiff(a, b).mean() / 255) for a, b in zip(frames, frames[1:])]
    brightness = [float(frame.mean() / 255) for frame in frames]
    flashes = set()
    for middle in range(1, len(frames) - 1):
        if min(differences[middle - 1:middle + 1]) < CUT_CHANGE:
            continue
        if (brightness[middle] - max(brightness[middle - 1], brightness[middle + 1]) >= 0.12
                and cv2.absdiff(frames[middle - 1], frames[middle + 1]).mean() / 255 <= 0.04):
            flashes.add(middle)
    pairs = []
    events = []
    for index, change in enumerate(differences, 1):
        near = differences[max(0, index - 4):index - 1] + differences[index:index + 3]
        context = max(0.015, float(np.median(near))) if near else 0.015
        ratio = change / context
        frame, stamp = timeline[index]
        flash = index in flashes or index - 1 in flashes
        cut = change >= CUT_CHANGE and ratio >= CUT_RATIO and not flash
        pairs.append({"frame": frame, "source_s": stamp, "change": change, "context_ratio": ratio,
                      "baseline_cut_candidate": change >= CUT_CHANGE, "cut_candidate": cut,
                      "flash_transition": flash})
        if cut:
            events.append({"kind": "cut", "frame": frame, "source_s": stamp,
                           "change": change, "context_ratio": ratio})
        if index in flashes:
            events.append({"kind": "flash", "frame": frame, "source_s": stamp})
    # A monotone change with a dark endpoint catches short fades without relabeling cuts.
    previous_end = -1
    for index in range(6, len(frames)):
        start = index - 6
        if start < previous_end:
            continue
        curve = brightness[start:index + 1]
        changes = differences[start:index]
        steps = np.diff(curve)
        if (min(curve[0], curve[-1]) <= 0.12 and abs(curve[-1] - curve[0]) >= 0.20
                and max(changes) < CUT_CHANGE and (np.all(steps >= -0.005) or np.all(steps <= 0.005))):
            events.append({"kind": "fade", "frame": timeline[index][0], "source_s": timeline[index][1],
                           "start_source_s": timeline[start][1],
                           "direction": "in" if curve[-1] > curve[0] else "out"})
            previous_end = index
    return pairs, sorted(events, key=lambda event: (event["source_s"], event["kind"]))


def correspondences(previous, current, mask=None):
    """Sparse Lucas–Kanade correspondences filtered by a forward-backward check."""
    points = cv2.goodFeaturesToTrack(previous, 180, 0.01, 5, mask=mask)
    if points is None:
        return np.empty((0, 2)), np.empty((0, 2))
    moved, forward, _ = cv2.calcOpticalFlowPyrLK(previous, current, points, None)
    if moved is None:
        return np.empty((0, 2)), np.empty((0, 2))
    backed, backward, _ = cv2.calcOpticalFlowPyrLK(current, previous, moved, None)
    if backed is None:
        return np.empty((0, 2)), np.empty((0, 2))
    consistent = np.linalg.norm((backed - points).reshape(-1, 2), axis=1) <= 1.0
    keep = consistent & (forward.ravel() == 1) & (backward.ravel() == 1)
    return points[keep, 0, :], moved[keep, 0, :]


def verified_transform(start, end, *, min_points):
    if len(start) < min_points:
        return None
    matrix, mask = cv2.estimateAffinePartial2D(start, end, method=cv2.RANSAC, ransacReprojThreshold=1.5)
    if matrix is None or mask is None or not np.isfinite(matrix).all():
        return None
    inliers = mask.ravel().astype(bool)
    if int(inliers.sum()) < min_points or inliers.mean() < 0.55:
        return None
    error = np.linalg.norm(start[inliers] @ matrix[:, :2].T + matrix[:, 2] - end[inliers], axis=1)
    return matrix, inliers, float(np.median(error))


def dense_estimator(method):
    if method == "dis":
        process = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_FAST)
        return lambda a, b: process.calc(a, b, None)
    if method == "farneback":
        return lambda a, b: cv2.calcOpticalFlowFarneback(a, b, None, 0.5, 3, 15, 3, 5, 1.2, 0)
    raise ValueError("Método de fluxo denso desconhecido.")


def motion_pairs(frames, timeline, pairs, method):
    """Compare dense image flow with a spatially supported LK similarity transform."""
    estimate = dense_estimator(method)
    height, width = frames.shape[1:]
    y, x = np.mgrid[:height, :width]
    previous_sample = None
    for index, row in enumerate(pairs, 1):
        if row["cut_candidate"] or row["flash_transition"]:
            previous_sample = None
            row["motion"] = None
            continue
        previous, current = frames[index - 1:index + 1]
        delta = timeline[index][1] - timeline[index - 1][1]
        field = estimate(previous, current)
        magnitudes = np.linalg.norm(field, axis=2)
        motion = {"apparent_p90_px_s": float(np.percentile(magnitudes, 90) / delta),
                  "global_transform": None, "residual_p90_px_s": None}
        start, end = correspondences(previous, current)
        fit = verified_transform(start, end, min_points=8)
        if fit is not None:
            matrix, inliers, residual = fit
            spans = np.ptp(start[inliers], axis=0) / [width, height]
            if min(spans) >= 0.45:
                matrix = matrix.copy()
                matrix[0, 0] -= 1
                matrix[1, 1] -= 1
                global_field = np.stack([a * x + b * y + c for a, b, c in matrix], axis=2)
                speed = global_field[height // 2, width // 2] / delta
                midpoint = timeline[index][1] - delta / 2
                acceleration = None
                if previous_sample is not None:
                    previous_speed, previous_midpoint = previous_sample
                    acceleration = ((speed - previous_speed) / (midpoint - previous_midpoint)).tolist()
                motion["global_transform"] = {
                    "center_velocity_px_s": speed.tolist(), "center_acceleration_px_s2": acceleration,
                    "rotation_deg": degrees(atan2(matrix[1, 0], matrix[0, 0] + 1)),
                    "scale": hypot(matrix[0, 0] + 1, matrix[1, 0]),
                    "inliers": int(inliers.sum()), "tracked_points": len(start),
                    "median_fit_error_px": residual,
                }
                motion["residual_p90_px_s"] = float(np.percentile(np.linalg.norm(field - global_field, axis=2), 90) / delta)
                previous_sample = (speed, midpoint)
            else:
                previous_sample = None
        else:
            previous_sample = None
        row["motion"] = motion
    return pairs


def detail_windows(pairs, start, end):
    """Estimate review needs from measurements, using 3 s windows with 1 s overlap."""
    windows = []
    left = start
    while left < end:
        right = min(end, left + 3)
        rows = [row for row in pairs if left <= row["source_s"] < right]
        boundary = any(row["cut_candidate"] or row["flash_transition"] for row in rows)
        speed = max(((row.get("motion") or {}).get("apparent_p90_px_s", 0) for row in rows), default=0)
        fps = 24 if boundary or speed >= 120 else 12 if speed >= 30 else 8
        windows.append({"start_s": left, "end_s": right, "requested_review_fps": fps,
                        "prefer_consecutive_source_frames": fps == 24,
                        "reason": "boundary_candidate" if boundary else "apparent_motion",
                        "peak_apparent_motion_px_s": speed})
        if right == end:
            break
        left += 2
    return windows
