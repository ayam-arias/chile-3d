#!/usr/bin/env python3
"""Compila data/los_bronces.json (caso Los Bronces y río Mapocho) a partir de las capas GeoJSON del estudio.

Uso:  python scripts/caso_los_bronces.py CARPETA_CON_GEOJSON
Requiere shapely. No forma parte del cron: es un caso con fecha de corte, se vuelve a correr al actualizar las capas.
"""
import json
import sys
from pathlib import Path

from shapely.geometry import mapping, shape

CORTE = "2026-12-22"
SALIDA = Path(__file__).resolve().parent.parent / "data" / "los_bronces.json"
MINA = (-70.36, -33.24, -70.25, -33.13)  # O, S, E, N: entorno de la faena


def redondea(c, n=5):
    return [round(c[0], n), round(c[1], n)] if isinstance(c[0], (int, float)) else [redondea(x, n) for x in c]


def capa(carpeta, nombre, campos, tol=0.0, filtro=None):
    salida = []
    for f in json.loads((carpeta / f"{nombre}.geojson").read_text(encoding="utf-8"))["features"]:
        p = f["properties"]
        if filtro and not filtro(p, f):
            continue
        g = shape(f["geometry"])
        g = mapping(g.simplify(tol) if tol else g)
        salida.append({
            "type": "Feature",
            "geometry": {"type": g["type"], "coordinates": redondea(json.loads(json.dumps(g["coordinates"])))},
            "properties": {k: p[k] for k in campos if p.get(k) not in (None, "")},
        })
    return {"type": "FeatureCollection", "features": salida}


def en_mina(_, f):
    x, y = f["geometry"]["coordinates"]
    return MINA[0] <= x <= MINA[2] and MINA[1] <= y <= MINA[3]


def main():
    c = Path(sys.argv[1])
    d = {
        "situacion_al": CORTE,
        "ruta": capa(c, "ruta_tramos", ["tramo", "desde", "hasta", "km_ini", "km_fin", "largo_km", "cota_ini", "cota_fin", "pend_pct", "fuente"], 0.00005),
        "eventos": capa(c, "eventos_descarga", ["n", "fecha", "hora", "titulo", "detalle", "sustancia", "caudal_ls", "ph", "fuente", "ubicacion"]),
        "muestras": capa(c, "muestras_calidad", ["fecha", "punto", "ph", "mn_mgl", "cu_mgl", "veces_mn", "veces_cu", "tipo", "fuente", "ubicacion"]),
        "espejo": capa(c, "espejo_tranque", ["fecha", "sensor", "ha", "ha_min", "ha_max", "metodo", "fuente"], 0.00003),
        "plantas": capa(c, "plantas_agua_potable", ["nombre", "fuente_agua", "situacion", "fuente"]),
        "instalaciones": capa(c, "instalaciones", ["nombre", "tipo", "estado", "fuente"], filtro=en_mina),
        "estaciones": capa(c, "estaciones_dga", ["codigo", "nombre", "cota_m", "tipo", "km_ruta", "fuente"], filtro=lambda p, f: "FLUVIOMETRICA" in p["tipo"] and float(p["km_ruta"]) < 45),
        "areas": capa(c, "areas_protegidas", ["nombre", "categoria", "norma", "anio", "ha_decreto", "km_rio_100m", "fuente"], 0.0003, lambda p, f: float(p["dist_ruta_m"]) < 9000),
        "glaciares": capa(c, "glaciares", ["nombre", "clase", "km2", "fuente"], 0.0001),
        "perfil": [[float(f["properties"]["km"]), float(f["properties"]["cota_m"])]
                   for f in json.loads((c / "hitos_km.geojson").read_text(encoding="utf-8"))["features"]],
    }
    # el perfil suma los extremos de tramo, que son los puntos notables del cauce
    extremos = [(p["km_ini"], p["cota_ini"]) for p in (f["properties"] for f in d["ruta"]["features"])]
    ult = d["ruta"]["features"][-1]["properties"]
    extremos.append((ult["km_fin"], ult["cota_fin"]))
    d["perfil"] = sorted({round(k, 2): h for k, h in [*map(tuple, d["perfil"]), *extremos]}.items())
    SALIDA.write_text(json.dumps(d, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    print(SALIDA, round(SALIDA.stat().st_size / 1024), "KB", {k: len(v["features"]) for k, v in d.items() if isinstance(v, dict)})
    print(d["perfil"])


if __name__ == "__main__":
    main()
