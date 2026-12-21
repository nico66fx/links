#!/usr/bin/env python3
"""Publica en muros/data.json el resumen calculado en el navegador (tarea programada diaria).
Uso: python3 muros/publica.py resumen.json NAS100_ULTIMO_CIERRE [MAX_AYER MIN_AYER CIERRE_AYER]
Los tres últimos son el máximo, mínimo y cierre de QQQ de la sesión anterior (para el historial)."""
import json, os, sys, datetime as dt
AQUI = os.path.dirname(os.path.abspath(__file__)); SALIDA = os.path.join(AQUI, "data.json")
q = json.load(open(sys.argv[1])); nas = float(sys.argv[2]) if len(sys.argv) > 2 and sys.argv[2] not in ("", "-") else None
prev = json.load(open(SALIDA)) if os.path.exists(SALIDA) else {}
ahora = dt.datetime.now(dt.timezone.utc); fecha = dt.datetime.now().date().isoformat()
hist = [h for h in prev.get("historial", []) if h.get("fecha") != fecha]
if len(sys.argv) > 5 and hist:  # cómo acabó la sesión anterior
    hist[-1].update({"maximo": float(sys.argv[3]), "minimo": float(sys.argv[4]), "cierre": float(sys.argv[5])})
hist.append({"fecha": fecha, "muro": q["muro"], "suelo": q["suelo"], "cambio": q["cambio"]})
q.setdefault("maximo", None); q.setdefault("minimo", None)
datos = {"QQQ": q}
ratio = round(nas / q["precio"], 4) if nas else prev.get("ratio_nas100")
if ratio:
    cv = lambda v: None if v is None else round(v * ratio, 1)
    datos["NAS100"] = dict(q, precio=nas or cv(q["precio"]), muro=cv(q["muro"]), suelo=cv(q["suelo"]), cambio=cv(q["cambio"]),
                           secundarios=[cv(k) for k in q["secundarios"]], perfil=[[cv(k), v] for k, v in q["perfil"]])
n = lambda v: "" if v is None else f"{v:g}"
salida = {"actualizado": ahora.strftime("%Y-%m-%dT%H:%MZ"), "fecha": fecha, "fuente": "cadena pública de opciones de QQQ (Yahoo Finance), calculada en el navegador",
          "datos": datos, "historial": sorted(hist, key=lambda h: h["fecha"])[-60:], "velas": prev.get("velas", []), "ratio_nas100": ratio,
          "linea_tradingview": f"CW={n(q['muro'])};PW={n(q['suelo'])};FLIP={n(q['cambio'])};G=" + ",".join(n(k) for k in q["secundarios"])}
json.dump(salida, open(SALIDA, "w"), ensure_ascii=False, indent=1)
print("publicado", fecha, salida["linea_tradingview"], "NAS100" in datos)
