"""Loading of the ULD catalog, aircraft layouts and product assumptions (JSON files in
``config/``). Every value keeps its ``status`` and ``source`` so that outputs can flag
results that rest on assumptions."""

from __future__ import annotations

import json
import os
from dataclasses import dataclass, field, replace
from pathlib import Path
from typing import Dict, List, Optional

from .models import BLUEBERRY, BoxType, HalfSpace, ULDType

def _config_dir() -> Path:
    """``ULD_PLANNER_CONFIG`` if set, else ``config/`` next to ``src/``, else in the
    working directory (an installed copy of the package lives elsewhere)."""
    if os.environ.get("ULD_PLANNER_CONFIG"):
        return Path(os.environ["ULD_PLANNER_CONFIG"])
    beside = Path(__file__).resolve().parents[2] / "config"
    return beside if beside.exists() else Path.cwd() / "config"


CONFIG_DIR = _config_dir()


def uld_from_spec(spec: dict) -> ULDType:
    """Contour from its JSON spec. Three kinds of cut are supported:

    * ``chamfers``: from ``from_z`` the usable extent shrinks linearly so that at the top
      it is reduced by ``inset`` on that side; ``axis`` "y" (default, sides "left" and
      "right" of the width) or "x" (sides "front" and "back" of the length, for pallets
      loaded across the aircraft at the nose and tail).
    * ``profile``: a side drawn as break points [height, width] measured from the opposite
      edge of the base, as airlines publish the 767 side by side contour (only the
      outboard side tapers). Each segment becomes a half space; the region is convex
      because the drawn widths shrink faster with height.
    * ``base_bevel``: the angled lower side of a lower deck container.
    * ``bands``: a stepped side given as [top height, usable width] per band, the width
      measured from the inboard edge of the usable base (y = 0). Not convex, so it is
      kept as bands instead of half spaces.

    ``usable_length`` and ``usable_width`` replace the base minus the rim when the
    source states the usable base directly.
    """
    rim = float(spec.get("rim", 0.0))
    L = float(spec.get("usable_length", float(spec["base_length"]) - 2 * rim))
    W = float(spec.get("usable_width", float(spec["base_width"]) - 2 * rim))
    H = float(spec["height"])
    hs: List[HalfSpace] = []
    for c in spec.get("chamfers", []):
        h0, d = float(c["from_z"]), float(c["inset"])
        span = H - h0
        if span <= 0 or d <= 0:
            continue
        along_x = c.get("axis", "y") == "x"
        ext = L if along_x else W
        if c["side"] in ("left", "front"):
            a, b = -span, d * h0
        else:
            a, b = span, d * h0 + span * ext
        hs.append(HalfSpace(a, 0.0, d, b) if along_x else HalfSpace(0.0, a, d, b))
    prof = spec.get("profile")
    if prof:
        pts = [(float(z), float(w)) for z, w in prof["points"]]
        for (z1, w1), (z2, w2) in zip(pts, pts[1:]):
            s = (w2 - w1) / (z2 - z1)  # width change per cm of height (negative)
            # Distance from the opposite edge of the base, minus the rim, stays below the
            # line through the two break points: y - s*z <= w1 - s*z1 - rim.
            if prof.get("side", "right") == "right":
                hs.append(HalfSpace(0.0, 1.0, -s, w1 - s * z1 - rim))
            else:
                hs.append(HalfSpace(0.0, -1.0, -s, w1 - s * z1 - rim - W))
    bev = spec.get("base_bevel")
    if bev:
        wf, tz = float(bev["floor_width"]) - rim, float(bev["to_z"])
        side = bev.get("side", "right")
        if side == "right":
            hs.append(HalfSpace(0.0, tz, -(W - wf), wf * tz))
        elif side == "left":
            hs.append(HalfSpace(0.0, -tz, -(W - wf), -(W - wf) * tz))
        else:  # "both": the floor is centered and both lower sides are angled
            i = (W - wf) / 2
            hs.append(HalfSpace(0.0, tz, -i, (W - i) * tz))
            hs.append(HalfSpace(0.0, -tz, -i, -i * tz))
    return ULDType(
        code=spec["code"],
        name=spec.get("name", spec["code"]),
        length=L,
        width=W,
        height=H,
        max_gross_kg=float(spec["max_gross_kg"]),
        tare_kg=float(spec.get("tare_kg", 0.0)),
        halfspaces=hs,
        deck=spec.get("deck", "main"),
        source=spec.get("source", ""),
        status=spec.get("status", "assumption"),
        bands=[(float(z), float(w)) for z, w in spec.get("bands", [])],
    )


def load_ulds(path: Optional[Path] = None) -> Dict[str, ULDType]:
    path = Path(path or CONFIG_DIR / "ulds.json")
    data = json.loads(path.read_text(encoding="utf8"))
    return {s["code"]: uld_from_spec(s) for s in data["ulds"]}


@dataclass
class Position:
    id: str
    deck: str
    uld_types: List[str]
    arm_m: float
    lat_m: float = 0.0
    max_kg: Optional[float] = None
    max_height: Optional[float] = None


@dataclass
class GroupLimit:
    """Combined gross weight limit over a set of positions: a row (left plus right), a
    zone of main and lower deck positions, or a cumulative limit from the nose or tail."""

    name: str
    positions: List[str]
    max_kg: float


@dataclass
class Aircraft:
    code: str
    name: str
    positions: List[Position]
    payload_kg: float
    max_volumetric_kg: Optional[float] = None
    divisor: float = 6000.0
    cg_target_arm_m: Optional[float] = None
    cg_fwd_limit_arm_m: Optional[float] = None
    cg_aft_limit_arm_m: Optional[float] = None
    lateral_imbalance_max_kg_m: Optional[float] = None
    illustrative: bool = True
    sources: Dict[str, str] = field(default_factory=dict)
    groups: List[GroupLimit] = field(default_factory=list)

    @property
    def max_volume_cm3(self) -> Optional[float]:
        if self.max_volumetric_kg is None:
            return None
        return self.max_volumetric_kg * self.divisor

    def uld_for(self, pos: Position, catalog: Dict[str, ULDType], code: Optional[str] = None) -> ULDType:
        """ULD type used at a position, with the position's height limit applied."""
        code = code or pos.uld_types[0]
        if code not in pos.uld_types:
            raise ValueError(f"ULD {code} not allowed at position {pos.id}")
        u = catalog[code]
        if pos.max_height is not None and pos.max_height < u.height:
            u = replace(u, code=f"{u.code}@{int(pos.max_height)}", height=float(pos.max_height),
                        halfspaces=list(u.halfspaces))
        return u


def load_aircraft(name: str = "b767-300f", path: Optional[Path] = None) -> Aircraft:
    path = Path(path or CONFIG_DIR / "aircraft" / f"{name.lower()}.json")
    d = json.loads(path.read_text(encoding="utf8"))
    pos = [
        Position(p["id"], p.get("deck", "main"), list(p["uld_types"]), float(p["arm_m"]), float(p.get("lat_m", 0.0)),
                 p.get("max_kg"), p.get("max_height"))
        for p in d["positions"]
    ]
    return Aircraft(
        code=d["code"],
        name=d.get("name", d["code"]),
        positions=pos,
        payload_kg=float(d["payload_kg"]),
        max_volumetric_kg=d.get("max_volumetric_kg"),
        divisor=float(d.get("volumetric_divisor_cm3_per_kg", 6000.0)),
        cg_target_arm_m=d.get("cg_target_arm_m"),
        cg_fwd_limit_arm_m=d.get("cg_fwd_limit_arm_m"),
        cg_aft_limit_arm_m=d.get("cg_aft_limit_arm_m"),
        lateral_imbalance_max_kg_m=d.get("lateral_imbalance_max_kg_m"),
        illustrative=bool(d.get("illustrative", True)),
        sources={k: v for k, v in d.items() if k.endswith("_source")},
        groups=[GroupLimit(g["name"], list(g["positions"]), float(g["max_kg"])) for g in d.get("group_limits", [])],
    )


def list_aircraft() -> List[str]:
    return sorted(p.stem for p in (CONFIG_DIR / "aircraft").glob("*.json"))


def load_blueberry_types(path: Optional[Path] = None) -> Dict[str, BoxType]:
    path = Path(path or CONFIG_DIR / "products.json")
    d = json.loads(path.read_text(encoding="utf8"))
    out = {}
    for b in d["blueberry_boxes"]:
        out[b["id"]] = BoxType(
            id=b["id"], length=b["length"], width=b["width"], height=b["height"], weight=b["weight"],
            product=BLUEBERRY, priority=1, fbe=0.0, orientation=b.get("orientation", "upright"), name=b.get("name", b["id"]),
        )
    return out
