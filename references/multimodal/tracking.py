"""Track reviewer-seeded regions within one shot, in normalized image coordinates."""
import numpy as np

from .core import number
from .vision import correspondences, verified_transform


def region_specs(items, start, end):
    regions = []
    used_ids = set()
    if not isinstance(items, list):
        raise ValueError("As regiões HPE devem estar em uma lista.")
    for item in items:
        name = item["id"]
        if not isinstance(name, str) or not name.strip() or name in used_ids:
            raise ValueError("Cada região HPE exige ID único.")
        used_ids.add(name)
        role = item.get("role", "object")
        if role not in ("object", "accessory", "face", "body", "landmark"):
            raise ValueError("Função de região HPE desconhecida.")
        x, y, width, height = map(number, item["bbox"])
        left = number(item.get("start_s", start))
        right = number(item.get("end_s", end))
        if not (0 <= x < x + width <= 1 and 0 <= y < y + height <= 1 and start <= left < right <= end):
            raise ValueError("Caixa normalizada ou intervalo inválido para região HPE.")
        regions.append({"id": name, "role": role, "bbox": [x, y, width, height],
                        "start_s": left, "end_s": right})
    return regions


def follow_region(frames, timeline, cuts, region):
    height, width = frames.shape[1:]
    size = np.asarray([width, height])
    normalization = np.tile(size, 2)
    box = np.asarray(region["bbox"]) * normalization
    entries = []
    stop = None
    for index, (ordinal, stamp) in enumerate(timeline):
        if not region["start_s"] <= stamp < region["end_s"]:
            continue
        row = {"frame": ordinal, "source_s": stamp, "bbox": None}
        if not entries:
            row.update(status="seed", bbox=region["bbox"])
        elif stop is not None:
            row.update(status="untracked")
        elif ordinal in cuts:
            stop = "shot_boundary"
            row.update(status="lost", reason=stop)
        else:
            x, y, dx, dy = box
            left, top = np.floor(np.maximum(box[:2], 0)).astype(int)
            right, bottom = np.ceil(np.minimum(box[:2] + box[2:], size)).astype(int)
            mask = np.zeros((height, width), np.uint8)
            mask[top:bottom, left:right] = 255
            a, b = correspondences(frames[index - 1], frames[index], mask)
            fit = verified_transform(a, b, min_points=4)
            if fit is None:
                stop = "insufficient_consistent_points"
            else:
                matrix, inliers, error = fit
                scale = float(np.linalg.norm(matrix[:, 0]))
                center = matrix[:, :2] @ np.asarray([x + dx / 2, y + dy / 2]) + matrix[:, 2]
                predicted_size = box[2:] * scale
                predicted = center - predicted_size / 2
                visible_left = np.maximum(0, predicted)
                visible_right = np.minimum(size, predicted + predicted_size)
                visible_size = np.maximum(0, visible_right - visible_left)
                visible_fraction = float(np.prod(visible_size) / np.prod(predicted_size)) if scale else 0
                if not 0.8 <= scale <= 1.25 or visible_fraction < 0.65:
                    stop = "scale_or_exit_candidate"
                else:
                    box = np.concatenate((visible_left, visible_size))
                    row.update(status="tracked", bbox=(box / normalization).tolist(), scale=scale,
                               center=(center / size).tolist(), inlier_fraction=float(inliers.mean()),
                               inliers=int(inliers.sum()), median_fit_error_px=error,
                               visible_fraction=visible_fraction)
            if stop:
                row.update(status="lost", reason=stop)
        entries.append(row)
    return {"id": region["id"], "role": region["role"], "frames": entries,
            "status": stop or ("window_end" if entries else "no_source_frames")}
