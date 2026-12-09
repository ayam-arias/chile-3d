#!/usr/bin/env python3
"""Pipeline GeoIAN · Chile 3D: descarga catálogos de amenazas y los versiona en data/*.json.

Fuentes:
  - USGS ComCat (FDSN Event Web Service): sismos M>=5 desde 1973 y M>=7 desde 1900.
  - NOAA NCEI Global Historical Tsunami Database (HazEL API): eventos y run-ups en Chile desde 1900.
  - NASA COOLR / Global Landslide Catalog (ArcGIS FeatureServer): remociones en masa en Chile.
  - NASA FIRMS: focos de calor VIIRS (S-NPP, NOAA-20, NOAA-21) de los últimos 7 días. Usa los archivos
    públicos de Sudamérica; si existe la variable FIRMS_MAP_KEY usa la API de área.

Cada archivo se reescribe solo si cambió su contenido (sin contar la fecha de generación),
de modo que el workflow hace commit únicamente cuando hay datos nuevos.
Uso: python scripts/pipeline.py            # todos los catálogos
     python scripts/pipeline.py incendios  # solo FIRMS (ejecución horaria)
"""
from __future__ import annotations

import csv
import io
import json
import os
import sys
import time
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

DATA = Path(__file__).resolve().parent.parent / "data"
UA = {"User-Agent": "GeoIAN-chile-3d/1.0 (https://github.com/ayam-arias/chile-3d)"}
# [S, N, O, E]: Chile continental e insular (Rapa Nui)
BBOXES = [(-57, -16, -80, -64), (-29, -25, -111, -107)]
USGS = "https://earthquake.usgs.gov/fdsnws/event/1/query"
NCEI = "https://www.ngdc.noaa.gov/hazel/hazard-service/api/v1/tsunamis/"
FIRMS = "https://firms.modaps.eosdis.nasa.gov"
FIRMS_FILES = {  # archivos públicos (sin clave), 7 días, Sudamérica
    "N": "suomi-npp-viirs-c2/csv/SUOMI_VIIRS_C2_South_America_7d.csv",
    "N20": "noaa-20-viirs-c2/csv/J1_VIIRS_C2_South_America_7d.csv",
    "N21": "noaa-21-viirs-c2/csv/J2_VIIRS_C2_South_America_7d.csv",
}
FIRMS_API = {"N": "VIIRS_SNPP_NRT", "N20": "VIIRS_NOAA20_NRT", "N21": "VIIRS_NOAA21_NRT"}
COOLR = "https://gis.earthdata.nasa.gov/portal/rest/services/Landslides/COOLR_Reports_Points/FeatureServer"


def get_json(url: str, params: dict | None = None, tries: int = 4) -> dict:
    if params:
        url += ("&" if "?" in url else "?") + urllib.parse.urlencode(params)
    for k in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=120) as r:
                return json.load(r)
        except Exception as e:  # noqa: BLE001 - reintento con espera exponencial
            if k == tries - 1:
                raise
            print(f"  reintento {k + 1} ({e}) {url[:90]}", file=sys.stderr)
            time.sleep(5 * 2**k)
    raise RuntimeError("inalcanzable")


def dec_year(ms: float | str | None) -> float | None:
    if ms in (None, ""):
        return None
    if isinstance(ms, str) and not ms.isdigit():
        try:
            d = datetime.fromisoformat(ms.replace("Z", "+00:00"))
        except ValueError:
            return None
    else:
        d = datetime.fromtimestamp(float(ms) / 1000, tz=timezone.utc)
    return round(d.year + (d.month - 1 + (d.day - 1) / 31) / 12, 4)


def usgs(minmag: float, start: str) -> list:
    rows = []
    for s, n, w, e in BBOXES:
        j = get_json(USGS, {"format": "geojson", "orderby": "time-asc", "minmagnitude": minmag,
                            "starttime": start, "minlatitude": s, "maxlatitude": n,
                            "minlongitude": w, "maxlongitude": e, "limit": 20000})
        for f in j.get("features", []):
            p, g = f["properties"], f.get("geometry")
            if p.get("mag") is None or not g:
                continue
            lon, lat, dep = (g["coordinates"] + [0])[:3]
            rows.append([dec_year(p["time"]), round(lat, 3), round(lon, 3), round(dep or 0, 1),
                         round(float(p["mag"]), 1), p.get("place") or ""])
    return sorted(rows, key=lambda r: r[0])


def ncei_pages(path: str, params: dict) -> list:
    first = get_json(NCEI + path, {**params, "page": 1})
    items = list(first.get("items", []))
    for page in range(2, int(first.get("totalPages", 1)) + 1):
        items += get_json(NCEI + path, {**params, "page": page}).get("items", [])
    return items


def tsunamis() -> dict:
    ev = [{"id": e.get("id"), "y": e.get("year"), "lat": e.get("latitude"), "lon": e.get("longitude"),
           "mag": e.get("eqMagnitude"), "h": e.get("maxWaterHeight"), "lugar": e.get("locationName") or "",
           "muertes": e.get("deathsTotal", e.get("deaths")), "val": e.get("eventValidity")}
          for e in ncei_pages("events", {"country": "CHILE", "minYear": 1900})]
    ru = [[r.get("tsunamiEventId"), r.get("year"), r["latitude"], r["longitude"], r["runupHt"],
           r.get("locationName") or "", 1 if r.get("doubtful") == "Y" else 0,
           r.get("sourceEqMagnitude"), r.get("sourceEventValidity")]
          for r in ncei_pages("runups", {"country": "CHILE", "minYear": 1900, "minRunupHt": 0.5})
          if r.get("latitude") is not None and r.get("runupHt") is not None]
    return {"eventos": ev, "runups": ru}


def pick(p: dict, keys: list):
    for k in keys:
        if p.get(k) not in (None, ""):
            return p[k]
    return None


def remociones() -> list:
    layer = (get_json(COOLR, {"f": "json"}).get("layers") or [{"id": 0}])[0]["id"]
    out = []
    for s, n, w, e in BBOXES[:1]:
        off = 0
        while True:
            j = get_json(f"{COOLR}/{layer}/query", {
                "where": "1=1", "geometry": f"{w},{s},{e},{n}", "geometryType": "esriGeometryEnvelope",
                "inSR": 4326, "spatialRel": "esriSpatialRelIntersects", "outFields": "*", "outSR": 4326,
                "f": "geojson", "resultOffset": off, "resultRecordCount": 2000})
            feats = j.get("features", [])
            for f in feats:
                g, p = f.get("geometry"), f.get("properties") or {}
                if not g:
                    continue
                lon, lat = g["coordinates"][:2]
                out.append([dec_year(pick(p, ["event_date", "ev_date", "date"])), round(lat, 4), round(lon, 4),
                            pick(p, ["landslide_category", "ls_cat"]) or "",
                            pick(p, ["landslide_trigger", "ls_trigger"]) or "",
                            pick(p, ["fatality_count", "fatalities"]),
                            pick(p, ["event_title", "location_description"]) or ""])
            if len(feats) < 2000:
                break
            off += 2000
    return sorted(out, key=lambda r: r[0] or 0)


def get_text(url: str, tries: int = 4) -> str:
    for k in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=180) as r:
                return r.read().decode("utf-8", "replace")
        except Exception as e:  # noqa: BLE001
            if k == tries - 1:
                raise
            print(f"  reintento {k + 1} ({e}) {url[:90]}", file=sys.stderr)
            time.sleep(5 * 2**k)
    raise RuntimeError("inalcanzable")


def in_chile(lat: float, lon: float) -> bool:
    return any(s <= lat <= n and w <= lon <= e for s, n, w, e in BBOXES)


def incendios() -> dict:
    key = os.environ.get("FIRMS_MAP_KEY", "").strip()
    rows, fuentes = {}, []
    for sat in FIRMS_FILES:
        try:
            if key:  # API de área: máximo 5 días por consulta
                txt = "".join(get_text(f"{FIRMS}/api/area/csv/{key}/{FIRMS_API[sat]}/{w},{s},{e},{n}/5")
                              for s, n, w, e in BBOXES)
            else:
                txt = get_text(f"{FIRMS}/data/active_fire/{FIRMS_FILES[sat]}")
        except Exception as ex:  # noqa: BLE001 - un satélite caído no detiene los otros
            print(f"  FIRMS {sat}: {ex}", file=sys.stderr)
            continue
        fuentes.append(sat)
        for r in csv.DictReader(io.StringIO(txt)):
            try:
                lat, lon = float(r["latitude"]), float(r["longitude"])
            except (KeyError, ValueError):
                continue  # cabeceras repetidas al concatenar
            if not in_chile(lat, lon):
                continue
            t = r.get("acq_time", "0000").zfill(4)
            iso = f"{r['acq_date']}T{t[:2]}:{t[2:]}Z"
            frp = float(r["frp"]) if r.get("frp") else None
            rows[(round(lat, 4), round(lon, 4), iso)] = [round(lat, 4), round(lon, 4), iso, frp,
                                                         r.get("confidence", ""), sat, r.get("daynight", "")]
    if not fuentes:
        raise RuntimeError("ningún satélite FIRMS respondió")
    items = sorted(rows.values(), key=lambda x: x[2])
    return {"fuente": "NASA FIRMS VIIRS 375 m (" + ", ".join(fuentes) + ")", "modo": "api" if key else "archivos públicos",
            "desde": items[0][2] if items else None, "hasta": items[-1][2] if items else None, "items": items}


def write(name: str, payload: dict) -> bool:
    path = DATA / name
    if path.exists():
        old = json.loads(path.read_text(encoding="utf-8"))
        old.pop("generado", None)
        if old == json.loads(json.dumps(payload)):
            print(f"= {name}: sin cambios")
            return False
    stamp = datetime.now(ZoneInfo("America/Santiago")).strftime("%d-%m-%Y %H:%M")
    path.write_text(json.dumps({"generado": stamp, **payload}, ensure_ascii=False, separators=(",", ":")),
                    encoding="utf-8")
    print(f"+ {name}: actualizado")
    return True


def main() -> int:
    DATA.mkdir(exist_ok=True)
    fallos = 0
    tareas = {
        "sismos.json": lambda: {"fuente": "USGS ComCat", "mc": 5.0, "desde": 1973,
                                "q": usgs(5.0, "1973-01-01"), "grandes": usgs(7.0, "1900-01-01")},
        "tsunamis.json": lambda: {"fuente": "NOAA NCEI Global Historical Tsunami Database", **tsunamis()},
        "remociones.json": lambda: {"fuente": "NASA COOLR / Global Landslide Catalog", "items": remociones()},
        "incendios.json": incendios,
    }
    pedido = sys.argv[1:]
    if pedido:
        tareas = {k: v for k, v in tareas.items() if k.removesuffix(".json") in pedido}
    for name, fn in tareas.items():
        try:
            write(name, fn())
        except Exception as e:  # noqa: BLE001 - una fuente caída no detiene las demás
            fallos += 1
            print(f"! {name}: {e}", file=sys.stderr)
    return 1 if fallos == len(tareas) else 0


if __name__ == "__main__":
    sys.exit(main())
