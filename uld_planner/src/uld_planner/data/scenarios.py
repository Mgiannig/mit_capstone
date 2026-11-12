"""Test scenarios for the stage one heuristic, read from the team's workbook
``sets_prueba_heuristico_v1.xlsx`` (capstone folder ``data_sets``).

The workbook fixes, per scenario, the flower box pool, the blueberry pallets and the
build mode on the 22 side by side main deck positions of the 767. Box dimensions,
weights and every parameter are read from it; nothing is restated here. Its flower box
dimensions and several parameters are assumptions, flagged in its own sheets.
"""

from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, Optional

from ..models import BLUEBERRY, FLOWER, BoxType, PackingRules
from .loader import DATA_DIR

SCENARIO_FILE = Path(os.environ.get("ULD_PLANNER_SCENARIOS", DATA_DIR.parent / "data_sets" / "sets_prueba_heuristico_v1.xlsx"))

# Build modes of the workbook (sheet "Modos"). The heuristic covers the first three,
# the third without flowers on top of the pallets.
MODES = {
    "FLOR": "flowers only",
    "SEG": "segregated: a contour holds blueberry pallets or flowers, never both",
    "NUC": "blueberry pallets in the middle of the contour, flowers around",
    "BASE": "low blueberry pallets on the floor, flowers on top and around",
}

# Labels of the sheet "Parametros" used by the scenario runner.
PARAMS = {
    "divisor": "Divisor volumétrico IATA",
    "chw_target_md_kg": "Capacidad CHW cubierta principal (22 PAG)",
    "chw_rest_kg": "Capacidad CHW resto del avión (sin geometría)",
    "volume_md_m3": "Volumen geométrico cubierta principal",
    "flower_density_kg_m3": "Densidad bruta de la flor",
    "payload_kg": "Payload disponible para carga",
    "positions": "Número de posiciones PAG en cubierta principal",
    "real_median_fill": "Utilización real mediana (vuelos no-5Y) vs CHW 767",
    "real_best_fill": "Llenado del mejor vuelo real no-5Y vs meta CHW",
    "core_max_pallets": "Máx. pallets de arándano por PAG (modo núcleo)",
    "core_margin_cm": "Margen mínimo de flor alrededor del núcleo",
}


@dataclass
class Scenario:
    id: str
    mode: str
    types: Dict[str, BoxType]
    demand: Dict[str, int]
    flowers_on_top: bool = False
    params: Dict[str, float] = field(default_factory=dict)

    @property
    def supported(self) -> bool:
        return self.mode in ("FLOR", "SEG") or (self.mode == "NUC" and not self.flowers_on_top)

    def rules(self, core_pallets: Optional[int] = None) -> PackingRules:
        """Loading rules of the build mode. Blueberry pallets are mandatory, so they are
        placed first; the flower pool is optional and fills what is left. In the core
        mode ``core_pallets`` replaces the workbook's maximum of pallets per contour."""
        if not self.supported:
            what = MODES.get(self.mode, "unknown") + (", with flowers on top of the pallets" if self.flowers_on_top else "")
            raise NotImplementedError(f"build mode {self.mode} ({what}) is not covered by the heuristic yet")
        berry_kg = sum(self.types[t].weight * q for t, q in self.demand.items() if self.types[t].product == BLUEBERRY)
        rules = PackingRules(segregate=self.mode == "SEG", berry_policy="reserved" if berry_kg else "residual",
                             berry_reserved_kg=berry_kg)
        if self.mode == "NUC":
            rules.berry_core = int(core_pallets or self.params["core_max_pallets"])
            rules.core_margin = self.params["core_margin_cm"]
        return rules


def _sheet(path: Path, name: str, first_header: str):
    """A sheet as a table, taking as header the row whose first cell is ``first_header``
    (the sheets start with title and note rows)."""
    import pandas as pd

    raw = pd.read_excel(path, sheet_name=name, header=None)
    i = raw.index[raw[0] == first_header][0]
    d = raw.iloc[i + 1:].copy()
    d.columns = raw.iloc[i].tolist()
    return d[d[first_header].notna()].reset_index(drop=True)


def load_scenarios(path: Optional[Path] = None) -> Dict[str, Scenario]:
    path = Path(path or SCENARIO_FILE)
    if not path.exists():
        raise FileNotFoundError(f"scenario workbook not found: {path} (set ULD_PLANNER_SCENARIOS)")
    par = _sheet(path, "Parametros", "Parámetro").set_index("Parámetro")["Valor"]
    params = {k: float(par[label]) for k, label in PARAMS.items()}
    items = _sheet(path, "Items", "ID").set_index("ID")
    d = _sheet(path, "Demanda", "Escenario")
    d = d[d["Cantidad"] > 0]
    out: Dict[str, Scenario] = {}
    for sid, g in d.groupby("Escenario", sort=False):
        on_top = str(g["Flor encima del arándano"].iloc[0]).strip().lower().startswith("s")
        sc = Scenario(str(sid), str(g["Modo"].iloc[0]), {}, {}, on_top, params)
        for r in g.itertuples(index=False):
            item, pallet = str(r[1]), str(r[2]) == "Pallet"
            dims = dict(length=float(r[8]), width=float(r[9]), height=float(r[10]), weight=float(r[11]))
            if pallet:
                # A built blueberry pallet is one rigid unit that stands on the floor;
                # nothing is stacked on it unless the scenario allows flowers on top.
                sc.types[item] = BoxType(id=item, product=BLUEBERRY, priority=1, fbe=0.0, orientation="fixed",
                                         name=f"Blueberry pallet {item} ({int(r[6])} cartons)",
                                         max_load_on_top=None if on_top else 0.0, **dims)
            else:
                sc.types[item] = BoxType(id=item, product=FLOWER, fbe=float(items.loc[item, "Factor FE"]),
                                         orientation="upright", name=str(items.loc[item, "Descripción"]), **dims)
            sc.demand[item] = int(r[4])
        out[sc.id] = sc
    return out
