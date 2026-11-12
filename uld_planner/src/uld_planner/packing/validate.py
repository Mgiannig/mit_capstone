"""Independent check of a built contour against the essential constraints of Delivery 2
(Paquay, 2017): inside the contour, no overlap, support from below, weight limit and
center of gravity. It does not reuse the engine's bookkeeping, so it catches engine bugs."""

from __future__ import annotations

from typing import List, Optional

import numpy as np

from ..models import PackingRules, ULDLoad

EPS = 1e-4


def validate_uld(load: ULDLoad, rules: PackingRules, weight_cap: Optional[float] = None) -> List[str]:
    errors: List[str] = []
    P = load.placements
    if not P:
        return errors
    u = load.uld_type
    a = np.array([[p.x, p.y, p.z, p.x + p.dx, p.y + p.dy, p.z + p.dz] for p in P])
    if (a[:, :3] < -EPS).any() or (a[:, 3] > u.length + EPS).any() or (a[:, 4] > u.width + EPS).any() or (a[:, 5] > u.height + EPS).any():
        errors.append("box outside the bounding box")
    for h in u.halfspaces:
        lhs = (
            h.ax * np.where(h.ax > 0, a[:, 3], a[:, 0])
            + h.ay * np.where(h.ay > 0, a[:, 4], a[:, 1])
            + h.az * np.where(h.az > 0, a[:, 5], a[:, 2])
        )
        if (lhs > h.b + 1e-3).any():
            errors.append("box outside the contour")
            break
    if u.bands and "box outside the contour" not in errors:
        # Stepped contour: the outer side of a box stays within the narrowest band it reaches.
        limit = np.full(len(P), u.width)
        z_from = 0.0
        for z_to, bw in u.bands:
            limit = np.where(a[:, 5] > z_from + EPS, np.minimum(limit, bw), limit)
            z_from = z_to
        if (a[:, 4] > limit + 1e-3).any():
            errors.append("box outside the contour")
    ov = np.ones((len(P), len(P)), dtype=bool)
    for k in range(3):
        ov &= (a[:, None, k] < a[None, :, k + 3] - EPS) & (a[:, None, k + 3] > a[None, :, k] + EPS)
    np.fill_diagonal(ov, False)
    if ov.any():
        errors.append(f"{int(ov.sum() // 2)} overlapping pairs")
    ox = np.clip(np.minimum(a[:, None, 3], a[None, :, 3]) - np.maximum(a[:, None, 0], a[None, :, 0]), 0, None)
    oy = np.clip(np.minimum(a[:, None, 4], a[None, :, 4]) - np.maximum(a[:, None, 1], a[None, :, 1]), 0, None)
    touch = np.abs(a[None, :, 5] - a[:, None, 2]) <= 1e-3
    sup = (ox * oy * touch).sum(axis=1) / ((a[:, 3] - a[:, 0]) * (a[:, 4] - a[:, 1]))
    unsupported = (a[:, 2] > EPS) & (sup < rules.min_support - 1e-6)
    if unsupported.any():
        errors.append(f"{int(unsupported.sum())} boxes below the support threshold")
    cap = u.payload_kg if weight_cap is None else weight_cap
    if load.cargo_weight > cap + 1e-6:
        errors.append(f"cargo weight {load.cargo_weight:.1f} kg above the limit {cap:.1f} kg")
    if rules.enforce_cg:
        cx, cy, _ = load.center_of_gravity()
        if abs(cx - u.length / 2) > rules.cg_tolerance_x * u.length + 1e-6 or abs(cy - u.width / 2) > rules.cg_tolerance_y * u.width + 1e-6:
            errors.append("center of gravity outside the tolerance")
    return errors
