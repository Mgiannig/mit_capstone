"""HTTP API of the decision support tool (Step 4 of the methodology).

A request carries the box list, the contour or aircraft parameters and the loading
rules; the response is the build plan. As cargo arrives the request can be sent again
with the contours already built (``existing_ulds``): closed contours are kept as they
are and open ones continue to be filled.

Run with:  uvicorn uld_planner.api:app --reload   (or: python -m uld_planner serve)
On Vercel the root ``app.py`` exposes this app. Browsers on other origins (a frontend
hosted elsewhere) are allowed only if listed, comma separated, in the environment
variable ULD_PLANNER_CORS_ORIGINS.
"""

from __future__ import annotations

import os
from dataclasses import replace
from typing import Dict, List, Literal, Optional

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from . import __version__
from .config import list_aircraft, load_aircraft, load_blueberry_types, load_ulds
from .economics import berry_kg_to_absorb_air, break_even_density, consolidate
from .loading.aircraft import ULDItem, assign_positions
from .models import BLUEBERRY, FLOWER, BoxType, PackingRules, ULDSlot
from .service import placements_from_dicts, plan_to_dict, run_plan

app = FastAPI(
    title="ULD planner",
    version=__version__,
    description="Build up plans for air cargo contours of flowers and blueberries (MIT GCLOG capstone, Elite Flower).",
)

_origins = [o.strip() for o in os.environ.get("ULD_PLANNER_CORS_ORIGINS", "").split(",") if o.strip()]
if _origins:
    app.add_middleware(CORSMiddleware, allow_origins=_origins, allow_methods=["GET", "POST"], allow_headers=["*"])


class BoxIn(BaseModel):
    id: str
    length: float = Field(gt=0, description="cm")
    width: float = Field(gt=0, description="cm")
    height: float = Field(gt=0, description="cm")
    weight: float = Field(ge=0, description="kg per box")
    quantity: int = Field(ge=0, description="boxes still to load")
    product: Literal["flower", "blueberry"] = FLOWER
    priority: Optional[int] = Field(None, description="lower loads first; default 0 for flowers and 1 for blueberries")
    fbe: Optional[float] = Field(None, description="full box equivalent per box; default 1 for flowers, 0 for blueberries")
    value: Optional[float] = Field(None, description="objective value per box (weighted policy)")
    orientation: Literal["fixed", "upright", "all"] = "upright"
    name: str = ""
    max_load_on_top: Optional[float] = Field(None, description="kg that may rest on one box")

    def to_box(self) -> BoxType:
        berry = self.product == BLUEBERRY
        return BoxType(
            id=self.id, length=self.length, width=self.width, height=self.height, weight=self.weight, product=self.product,
            priority=self.priority if self.priority is not None else (1 if berry else 0),
            fbe=self.fbe if self.fbe is not None else (0.0 if berry else 1.0), value=self.value,
            orientation=self.orientation, name=self.name or self.id, max_load_on_top=self.max_load_on_top,
        )


class RulesIn(BaseModel):
    mode: Literal["max_load", "min_ulds"] = "max_load"
    min_support: float = Field(0.8, ge=0, le=1)
    max_stack_height: Optional[float] = None
    cg_tolerance_x: float = 0.10
    cg_tolerance_y: float = 0.10
    enforce_cg: bool = True
    berry_policy: Literal["residual", "reserved", "weighted"] = "residual"
    berry_reserved_kg: float = 0.0
    berry_share_max: Optional[float] = Field(None, ge=0, lt=1)
    segregate: bool = Field(False, description="a contour holds flowers or blueberries, never both")
    berry_core: int = Field(0, ge=0, description="blueberry units placed as a core in the middle of each contour (0: none)")
    core_margin: float = Field(0.0, ge=0, description="cm of floor kept between the core and the usable edges")

    def to_rules(self) -> PackingRules:
        return PackingRules(**self.model_dump())


class PlacementIn(BaseModel):
    box_type: str
    x: float
    y: float
    z: float
    dx: float
    dy: float
    dz: float
    weight: Optional[float] = None
    product: Optional[str] = None
    column: Optional[int] = None
    seq: Optional[int] = None


class ExistingULDIn(BaseModel):
    uld_id: str
    uld_type: str = Field(description="catalog code; '@<height>' marks a position height limit, e.g. PAG_MD767@193")
    position: Optional[str] = None
    closed: bool = False
    placements: List[PlacementIn] = []


class PlanRequest(BaseModel):
    boxes: List[BoxIn]
    aircraft: Optional[str] = "b767-300f"
    uld_codes: Optional[List[str]] = None
    uld_counts: Optional[Dict[str, int]] = None
    max_ulds: Optional[int] = None
    rules: RulesIn = RulesIn()
    existing_ulds: List[ExistingULDIn] = []
    stage2: bool = True
    stage2_method: Literal["mip", "greedy"] = "mip"
    include_placements: bool = False
    include_instructions: bool = True
    respect_volumetric_capacity: bool = True


class AssignULD(BaseModel):
    uld_id: str
    uld_type: str
    gross_kg: float = Field(ge=0)


class AssignRequest(BaseModel):
    aircraft: str = "b767-300f"
    ulds: List[AssignULD]
    method: Literal["mip", "greedy"] = "mip"


class ConsolidationRequest(BaseModel):
    gross_kg: float = Field(ge=0)
    volumetric_kg: float = Field(ge=0)
    berry_kg: float = Field(ge=0)
    berry_density_kg_m3: float = Field(gt=0)
    divisor: float = 6000.0


def _uld_type(code: str):
    cat = load_ulds()
    base, _, h = code.partition("@")
    if base not in cat:
        raise HTTPException(422, f"unknown ULD type {base}")
    u = cat[base]
    return replace(u, code=code, height=float(h)) if h else u


@app.get("/")
def root():
    return {"service": "ULD planner", "version": __version__, "docs": "/docs", "health": "/health"}


@app.get("/health")
def health():
    return {"status": "ok", "version": __version__}


@app.get("/v1/catalog/ulds")
def catalog_ulds():
    return [
        {"code": u.code, "name": u.name, "length_cm": u.length, "width_cm": u.width, "height_cm": u.height,
         "usable_m3": round(u.usable_volume() / 1e6, 3), "max_gross_kg": u.max_gross_kg, "tare_kg": u.tare_kg,
         "deck": u.deck, "status": u.status, "source": u.source}
        for u in load_ulds().values()
    ]


@app.get("/v1/catalog/aircraft")
def catalog_aircraft():
    return list_aircraft()


@app.get("/v1/catalog/aircraft/{code}")
def aircraft_detail(code: str):
    try:
        ac = load_aircraft(code)
    except FileNotFoundError:
        raise HTTPException(404, f"unknown aircraft {code}")
    return {"code": ac.code, "name": ac.name, "illustrative": ac.illustrative, "payload_kg": ac.payload_kg,
            "max_volumetric_kg": ac.max_volumetric_kg, "divisor": ac.divisor, "sources": ac.sources,
            "positions": [p.__dict__ for p in ac.positions], "group_limits": [g.__dict__ for g in ac.groups],
            "cg_target_arm_m": ac.cg_target_arm_m, "cg_fwd_limit_arm_m": ac.cg_fwd_limit_arm_m,
            "cg_aft_limit_arm_m": ac.cg_aft_limit_arm_m, "lateral_imbalance_max_kg_m": ac.lateral_imbalance_max_kg_m}


@app.get("/v1/catalog/blueberry-boxes")
def blueberry_boxes():
    return [b.__dict__ for b in load_blueberry_types().values()]


@app.post("/v1/plan")
def plan(req: PlanRequest):
    types: Dict[str, BoxType] = {}
    demand: Dict[str, int] = {}
    for b in req.boxes:
        if b.id in types:
            raise HTTPException(422, f"duplicate box id {b.id}")
        types[b.id] = b.to_box()
        demand[b.id] = b.quantity
    existing = []
    for e in req.existing_ulds:
        missing = {p.box_type for p in e.placements} - set(types)
        if missing:
            raise HTTPException(422, f"placements of {e.uld_id} use box types not in 'boxes': {sorted(missing)}")
        ps = placements_from_dicts([p.model_dump() for p in e.placements], types)
        existing.append(ULDSlot(e.uld_id, _uld_type(e.uld_type), None, e.position, ps, e.closed))
    try:
        p = run_plan(types, demand, req.rules.to_rules(), req.aircraft, req.uld_codes, req.uld_counts, req.max_ulds,
                     existing, req.stage2, req.stage2_method, req.respect_volumetric_capacity)
    except NotImplementedError as exc:
        raise HTTPException(501, str(exc))
    except (ValueError, KeyError, FileNotFoundError) as exc:
        raise HTTPException(422, str(exc))
    return plan_to_dict(p, demand, include_placements=req.include_placements, include_instructions=req.include_instructions)


@app.post("/v1/assign")
def assign(req: AssignRequest):
    try:
        ac = load_aircraft(req.aircraft)
    except FileNotFoundError:
        raise HTTPException(404, f"unknown aircraft {req.aircraft}")
    items = []
    for u in req.ulds:
        t = _uld_type(u.uld_type)
        items.append(ULDItem(u.uld_id, u.uld_type.split("@")[0], t.height, u.gross_kg))
    heights = {c: v.height for c, v in load_ulds().items()}
    out = assign_positions(ac, items, heights, req.method).to_dict()
    out["illustrative_aircraft"] = ac.illustrative
    return out


@app.post("/v1/economics/consolidation")
def consolidation(req: ConsolidationRequest):
    c = consolidate(req.gross_kg, req.volumetric_kg, req.berry_kg, req.berry_density_kg_m3, req.divisor)
    return {
        "separate_chargeable_kg": round(c.separate_chargeable_kg, 2),
        "combined_chargeable_kg": round(c.combined_chargeable_kg, 2),
        "saving_kg": round(c.saving_kg, 2),
        "break_even_density_kg_m3": round(break_even_density(req.divisor), 2),
        "berry_kg_to_absorb_paid_air": round(berry_kg_to_absorb_air(req.gross_kg, req.volumetric_kg, req.berry_density_kg_m3, req.divisor), 1),
    }
