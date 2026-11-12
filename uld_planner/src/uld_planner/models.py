"""Core domain objects shared by stage one, the aircraft stage and the API.

Units: centimeters for lengths, kilograms for weights, cubic centimeters for volumes
unless a name says otherwise (``_m3``, ``_l``).
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple

FLOWER = "flower"
BLUEBERRY = "blueberry"

# Orientation policies. "upright" keeps the height axis vertical and allows the
# 90 degree turn around it (two orientations), which is how flower boxes lie flat.
# "all" allows the six axis aligned orientations (Paquay, 2017); "fixed" allows one.
ORIENTATION_POLICIES = ("fixed", "upright", "all")


@dataclass(frozen=True)
class BoxType:
    """A family of identical boxes (same dimensions, weight and attributes)."""

    id: str
    length: float
    width: float
    height: float
    weight: float
    product: str = FLOWER
    priority: int = 0
    fbe: float = 1.0
    value: Optional[float] = None
    orientation: str = "upright"
    name: str = ""
    group: str = ""
    max_load_on_top: Optional[float] = None

    @property
    def volume(self) -> float:
        return self.length * self.width * self.height

    @property
    def density_kg_m3(self) -> float:
        return self.weight / (self.volume / 1e6) if self.volume else 0.0

    @property
    def objective_value(self) -> float:
        """Value of one box in the objective. Defaults to its full box equivalent for
        flowers and to its weight for blueberries, which carry no full box equivalent."""
        if self.value is not None:
            return self.value
        return self.fbe if self.product != BLUEBERRY else self.weight

    def orientations(self) -> List[Tuple[float, float, float]]:
        l, w, h = self.length, self.width, self.height
        if self.orientation == "fixed":
            dims = [(l, w, h)]
        elif self.orientation == "all":
            dims = [(l, w, h), (w, l, h), (l, h, w), (h, l, w), (w, h, l), (h, w, l)]
        else:
            dims = [(l, w, h), (w, l, h)]
        unique: List[Tuple[float, float, float]] = []
        for d in dims:
            if d not in unique:
                unique.append(d)
        return unique


@dataclass(frozen=True)
class HalfSpace:
    """Linear cut a_x*x + a_y*y + a_z*z <= b that shapes a contour inside its bounding box."""

    ax: float
    ay: float
    az: float
    b: float


@dataclass
class ULDType:
    """A unit load device and the contour it may be built to.

    The admissible region is the bounding box [0, length] x [0, width] x [0, height]
    intersected with the half spaces. Side chamfers of main deck and lower deck
    contours are expressed as half spaces in (y, z).

    ``bands`` describes a stepped contour instead: pairs (top height, usable width from
    y = 0) in increasing height, with widths that never grow. The region is not convex,
    so it cannot be written as half spaces; a box is inside if it fits the width of
    every band it reaches.
    """

    code: str
    name: str
    length: float
    width: float
    height: float
    max_gross_kg: float
    tare_kg: float = 0.0
    halfspaces: List[HalfSpace] = field(default_factory=list)
    deck: str = "main"
    source: str = ""
    status: str = "assumption"
    bands: List[Tuple[float, float]] = field(default_factory=list)

    @property
    def payload_kg(self) -> float:
        return self.max_gross_kg - self.tare_kg

    def band_width(self, z_top: float) -> float:
        """Usable width (from y = 0) for a box whose top is at ``z_top``: the width of
        the highest band it reaches. The full width when the contour has no bands."""
        w = self.width
        z_from = 0.0
        for z_to, bw in self.bands:
            if z_top > z_from + 1e-9:
                w = min(w, bw)
            z_from = z_to
        return w

    @property
    def x_invariant(self) -> bool:
        return all(abs(h.ax) < 1e-12 for h in self.halfspaces)

    @property
    def y_invariant(self) -> bool:
        return all(abs(h.ay) < 1e-12 for h in self.halfspaces)

    def usable_volume(self, step: float = 1.0) -> float:
        """Volume of the admissible region (cm3), by numerical integration on a grid."""
        import numpy as np

        if not self.halfspaces and not self.bands:
            return self.length * self.width * self.height
        if not self.halfspaces:
            area, z_from = 0.0, 0.0
            for z_to, bw in self.bands:
                area += min(bw, self.width) * max(0.0, min(z_to, self.height) - z_from)
                z_from = z_to
            return self.length * (area + self.width * max(0.0, self.height - z_from))
        if self.bands:
            raise NotImplementedError("a contour with both bands and half spaces has no volume formula")
        if self.x_invariant:
            ys = np.arange(step / 2, self.width, step)
            zs = np.arange(step / 2, self.height, step)
            yy, zz = np.meshgrid(ys, zs, indexing="ij")
            ok = np.ones_like(yy, dtype=bool)
            for h in self.halfspaces:
                ok &= h.ay * yy + h.az * zz <= h.b + 1e-9
            return float(ok.sum()) * step * step * self.length
        n = 120
        xs = np.linspace(0, self.length, n, endpoint=False) + self.length / (2 * n)
        ys = np.linspace(0, self.width, n, endpoint=False) + self.width / (2 * n)
        zs = np.linspace(0, self.height, n, endpoint=False) + self.height / (2 * n)
        xx, yy, zz = np.meshgrid(xs, ys, zs, indexing="ij")
        ok = np.ones_like(xx, dtype=bool)
        for h in self.halfspaces:
            ok &= h.ax * xx + h.ay * yy + h.az * zz <= h.b + 1e-9
        return float(ok.mean()) * self.length * self.width * self.height


@dataclass
class Placement:
    """One box placed in a ULD. (x, y, z) is the corner closest to the origin and
    (dx, dy, dz) are the dimensions in the chosen orientation."""

    box_type: str
    x: float
    y: float
    z: float
    dx: float
    dy: float
    dz: float
    weight: float
    product: str
    column: int
    seq: int

    @property
    def volume(self) -> float:
        return self.dx * self.dy * self.dz

    def to_dict(self) -> dict:
        return {
            "box_type": self.box_type,
            "x": round(self.x, 3),
            "y": round(self.y, 3),
            "z": round(self.z, 3),
            "dx": self.dx,
            "dy": self.dy,
            "dz": self.dz,
            "weight": round(self.weight, 3),
            "product": self.product,
            "column": self.column,
            "seq": self.seq,
        }


@dataclass
class PackingRules:
    """Loading rules for stage one: the constraints a plan must respect and the mode.
    Every default is a stated assumption that the sensitivity analysis can vary."""

    # Minimum share of a box base that must rest on the floor or on boxes below.
    min_support: float = 0.8
    # Optional cap on the height of a stack (cm).
    max_stack_height: Optional[float] = None
    # Center of gravity tolerance of the loaded contour, as a share of base length and
    # width around the base center (Paquay, 2017 treats it as a hard constraint).
    cg_tolerance_x: float = 0.10
    cg_tolerance_y: float = 0.10
    enforce_cg: bool = True
    # Blueberry policy: "residual" (flowers first, berries fill what is left; Section 3.3
    # of Delivery 2), "reserved" (reserve berry_reserved_kg before flowers) or
    # "weighted" (value per volume decides the mix).
    berry_policy: str = "residual"
    berry_reserved_kg: float = 0.0
    berry_share_max: Optional[float] = None
    # A contour holds one product only (flowers or blueberries, never both).
    segregate: bool = False
    # Blueberry core: up to this many blueberry units (built pallets) stand side by side
    # along the length in the middle of each contour, at least core_margin cm from the
    # usable edges of the base, and flowers fill the floor around them (0: no core).
    berry_core: int = 0
    core_margin: float = 0.0
    # Loading mode: "max_load" (fixed set of contours, choose what to load; charter) or
    # "min_ulds" (load everything with as few contours as possible; commercial booking).
    mode: str = "max_load"


@dataclass
class ULDSlot:
    """A contour available to the plan: a position bought on the flight, or a contour
    already being built (``existing``) that replanning must keep."""

    uld_id: str
    uld_type: ULDType
    weight_cap: Optional[float] = None
    position: Optional[str] = None
    existing: List[Placement] = field(default_factory=list)
    closed: bool = False


@dataclass
class ULDLoad:
    """A built (or partially built) contour."""

    uld_id: str
    uld_type: ULDType
    placements: List[Placement] = field(default_factory=list)
    closed: bool = False
    weight_cap: Optional[float] = None
    position: Optional[str] = None
    rule: str = ""

    @property
    def cargo_weight(self) -> float:
        return sum(p.weight for p in self.placements)

    @property
    def gross_weight(self) -> float:
        return self.cargo_weight + self.uld_type.tare_kg

    @property
    def cargo_volume(self) -> float:
        return sum(p.volume for p in self.placements)

    def count_by_type(self) -> Dict[str, int]:
        out: Dict[str, int] = {}
        for p in self.placements:
            out[p.box_type] = out.get(p.box_type, 0) + 1
        return out

    def center_of_gravity(self) -> Tuple[float, float, float]:
        w = self.cargo_weight
        if w <= 0:
            return (self.uld_type.length / 2, self.uld_type.width / 2, 0.0)
        cx = sum(p.weight * (p.x + p.dx / 2) for p in self.placements) / w
        cy = sum(p.weight * (p.y + p.dy / 2) for p in self.placements) / w
        cz = sum(p.weight * (p.z + p.dz / 2) for p in self.placements) / w
        return (cx, cy, cz)


@dataclass
class Plan:
    """Result of stage one (and optionally stage two) for one request."""

    ulds: List[ULDLoad]
    unplaced: Dict[str, int]
    box_types: Dict[str, BoxType]
    rules: PackingRules
    warnings: List[str] = field(default_factory=list)
    runtime_s: float = 0.0
    assignment: Optional[dict] = None

    def loaded_counts(self) -> Dict[str, int]:
        out: Dict[str, int] = {}
        for u in self.ulds:
            for k, v in u.count_by_type().items():
                out[k] = out.get(k, 0) + v
        return out
