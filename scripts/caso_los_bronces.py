#!/usr/bin/env python3
"""Compila data/los_bronces.json (caso Los Bronces y río Mapocho) a partir de las capas GeoJSON del estudio.

Uso:  python scripts/caso_los_bronces.py CARPETA_CON_GEOJSON
Requiere shapely. No forma parte del cron: es un caso con fecha de corte, se vuelve a correr al actualizar las capas.
"""
import json
import sys
from pathlib import Path

from shapely import affinity
from shapely.geometry import LineString, Point, mapping, shape

CORTE = "2026-12-23"
SF_VTO, RM_LA = (-70.33665, -33.18258), (-70.39812, -33.37389)  # puntos de monitoreo SMA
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


def muestras_extra(ruta):
    """Muestras del Gobierno de Santiago del 4-12-2026, ubicadas de forma aproximada por kilómetro del cauce."""
    pts = [(p["km_ini"], p["km_fin"], shape(f["geometry"])) for f in ruta["features"] for p in [f["properties"]]]
    salida = []
    for punto, km, mn in (("Río Mapocho en El Arrayán", 37.3, 18.772), ("Río Mapocho en Quinta Normal", 62.0, 14.446)):
        a, b, g = next(t for t in pts if t[0] <= km <= t[1])
        q = g.interpolate((km - a) / (b - a), normalized=True)
        salida.append({"type": "Feature", "geometry": {"type": "Point", "coordinates": redondea([q.x, q.y])}, "properties": {
            "fecha": "2026-12-04", "punto": punto, "mn_mgl": mn, "veces_mn": round(mn / 0.2, 1), "tipo": "Cauce o captación",
            "fuente": "Gobierno de Santiago, vía Duplos (19-12-2026)", "ubicacion": "Aproximada"}})
    return salida


def muestras_sma():
    """Manganeso total del expediente SMA MP-016-2026, con las coordenadas oficiales de cada punto (UTM 19S llevadas a grados)."""
    sma = "Expediente SMA MP-016-2026"
    filas = (("2026-12-03", "Río San Francisco, SF-VTO", SF_VTO, 178.0, None, sma),
             ("2026-12-03", "Río Mapocho en Los Almendros (total)", RM_LA, 46.98, None, sma),
             ("2026-12-19", "Río Mapocho en Los Almendros", RM_LA, 94.10, 180.0, sma + ", vía Diario Financiero (2026)"),
             ("2026-12-20", "Río Mapocho en Los Almendros", RM_LA, 95.25, 166.0, sma + ", vía Diario Financiero (2026)"))
    return [{"type": "Feature", "geometry": {"type": "Point", "coordinates": list(xy)}, "properties": {
        "fecha": f, "punto": p, "mn_mgl": mn, **({"cu_mgl": cu, "veces_cu": round(cu / 0.2, 1)} if cu else {}), "veces_mn": round(mn / 0.2, 1),
        "tipo": "Cauce o captación", "fuente": fu, "ubicacion": "Oficial: punto de monitoreo SMA"}} for f, p, xy, mn, cu, fu in filas]


def oceano():
    """Franja de mar a menos de 15 km de la desembocadura del Maipo, recortada con la costa de data/regiones.geojson.

    Esa costa está generalizada y avanza unos 2 km sobre el mar en la desembocadura: se retrae 0,022 grados para compensarlo."""
    boca, k = Point(-71.632, -33.616), 0.8328  # k = cos(latitud)
    tierra = [shape(f["geometry"]).buffer(-0.022) for f in json.loads((SALIDA.parent / "regiones.geojson").read_text(encoding="utf-8"))["features"]]
    zona = affinity.scale(boca.buffer(15 / 111.2, 48), 1 / k, 1, origin=boca)
    for t in tierra:
        zona = zona.difference(t)
    partes = sorted(getattr(zona, "geoms", [zona]), key=lambda g: g.area)
    d = 11 / 111.2 * 0.7071
    flecha = LineString([(boca.x, boca.y), (boca.x - d / k, boca.y + d)])
    return {"type": "FeatureCollection", "features": [
        {"type": "Feature", "geometry": json.loads(json.dumps(mapping(g))), "properties": {"c": c}} for g, c in ((partes[-1].simplify(0.0005), "zona"), (flecha, "rumbo"))]}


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
    d["muestras"]["features"] += muestras_extra(d["ruta"]) + muestras_sma()
    for f in d["eventos"]["features"]:
        if f["properties"]["n"] == 6:
            f["properties"]["detalle"] += " La empresa informó que detuvo la descarga el 20-dic a las 23:51; la SMA constató que seguía el 21-dic y presentó una denuncia. La empresa lo niega."
    d["oceano"] = oceano()
    for f in d["oceano"]["features"]:
        f["geometry"]["coordinates"] = redondea(f["geometry"]["coordinates"])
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
