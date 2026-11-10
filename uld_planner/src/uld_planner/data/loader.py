"""Reading and joining the three sponsor workbooks.

Rules inherited from the team's data analysis (16 September 2026):
  * the three files join on the air waybill without loss;
  * ``shipment_detail`` must never be deduplicated (its 39,979 identical rows are real
    packing lines and deduplicating breaks the reconciliation with waybill totals);
  * waybill totals are the ``AWB_`` columns of ``awb_detail``, repeated on every row;
  * flight numbers are free text and are normalized; two combined strings cannot be
    assigned to a single flight and are flagged.
"""

from __future__ import annotations

import os
import pickle
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Optional, Tuple

import pandas as pd

DATA_DIR = Path(os.environ.get("ULD_PLANNER_DATA", Path(__file__).resolve().parents[4] / "data"))
CACHE_DIR = Path(os.environ.get("ULD_PLANNER_CACHE", Path(__file__).resolve().parents[3] / ".cache"))

LINE_COLUMNS = [
    "AWB", "Alias", "TipoCaja", "eqPorFull", "PiezasDespachadas", "Full_Despachadas", "Producto",
    "ProductoMaestro", "Cliente", "Destino", "Tipo_Empaque", "Grado", "FechaSalida",
]


@dataclass
class RawData:
    flights: pd.DataFrame  # one row per waybill: date, flight as recorded, normalized flight
    awb_rows: pd.DataFrame  # waybill by customer
    awb: pd.DataFrame  # one row per waybill with the AWB_ totals
    lines: pd.DataFrame  # packing lines (never deduplicated)


def normalize_flight(s: str) -> Tuple[str, bool]:
    """Return (normalized flight, resolvable). '5Y072', '5Y074' and '5Y0074' differ only
    by leading zeros; '21 7796' and '21-7796' only by separators. Strings that name two
    flights or part of one are kept as recorded and flagged as not resolvable."""
    raw = str(s).upper().strip()
    if " Y " in raw or "PARTE" in raw:
        return raw, False
    t = re.sub(r"[\s\-]", "", raw)
    prefix_len = 3 if re.match(r"^[A-Z]{3}", t) else 2
    prefix, rest = t[:prefix_len], t[prefix_len:]
    if rest.isdigit():
        return f"{prefix}{int(rest)}", True
    return t, True


def _read_excel(path: Path, **kw) -> pd.DataFrame:
    return pd.read_excel(path, **kw)


def load_raw(data_dir: Optional[Path] = None, use_cache: bool = True) -> RawData:
    data_dir = Path(data_dir or DATA_DIR)
    files = [data_dir / f for f in ("flight_list.xlsx", "awb_detail.xlsx", "shipment_detail.xlsx")]
    for f in files:
        if not f.exists():
            raise FileNotFoundError(f"sponsor file not found: {f}")
    stamp = tuple((f.name, f.stat().st_mtime, f.stat().st_size) for f in files)
    cache = CACHE_DIR / "raw.pkl"
    if use_cache and cache.exists():
        try:
            with open(cache, "rb") as fh:
                saved = pickle.load(fh)
            if saved.get("stamp") == stamp:
                return saved["raw"]
        except Exception:
            pass
    fl = _read_excel(files[0], dtype={"awb": str, "no_vuelo": str, "date": str})
    aw = _read_excel(files[1], dtype={"MAWB": str})
    ln = _read_excel(files[2], usecols=LINE_COLUMNS, dtype={"AWB": str, "Alias": str})
    raw = assemble(fl, aw, ln)
    if use_cache:
        CACHE_DIR.mkdir(parents=True, exist_ok=True)
        with open(cache, "wb") as fh:
            pickle.dump({"stamp": stamp, "raw": raw}, fh)
    return raw


def assemble(fl: pd.DataFrame, aw: pd.DataFrame, ln: pd.DataFrame) -> RawData:
    fl = fl.copy()
    fl["awb"] = fl["awb"].astype(str).str.strip()
    fl["date"] = pd.to_datetime(fl["date"]).dt.date.astype(str)
    norm = fl["no_vuelo"].map(normalize_flight)
    fl["flight"] = norm.map(lambda t: t[0])
    fl["flight_resolvable"] = norm.map(lambda t: t[1])
    fl["flight_key"] = fl["date"] + " " + fl["flight"]
    aw = aw.copy()
    aw["MAWB"] = aw["MAWB"].astype(str).str.strip()
    totals = (
        aw.groupby("MAWB", as_index=False)
        .agg(
            gross_kg=("AWB_Gross_Weight", "first"),
            volumetric_kg=("AWB_Volume_Weight", "first"),
            chargeable_kg=("AWB_Chargeable_Weight", "first"),
            awb_fbe=("AWB_FullBoxes", "first"),
            departure=("Departure", "first"),
            arrival=("Arrival", "first"),
            id_airline=("Id_Airline", "first"),
            airline=("Airline", "first"),
            agency=("Agency", "first"),
        )
        .rename(columns={"MAWB": "awb"})
    )
    third = aw.assign(tp=aw["Company_Freight"].eq("THIRD_PARTIES"))
    tp_share = (
        third.groupby("MAWB")
        .apply(lambda g: g.loc[g["tp"], "Volume_Weight"].sum() / g["Volume_Weight"].sum() if g["Volume_Weight"].sum() else 0.0,
               include_groups=False)
        .rename("third_party_vol_share")
        .reset_index()
        .rename(columns={"MAWB": "awb"})
    )
    totals = totals.merge(tp_share, on="awb", how="left")
    ln = ln.copy()
    ln["AWB"] = ln["AWB"].astype(str).str.strip()
    ln["Alias"] = ln["Alias"].astype(str).str.strip()
    ln["TipoCaja"] = ln["TipoCaja"].astype(str).str.strip()
    return RawData(flights=fl, awb_rows=aw, awb=totals, lines=ln)
