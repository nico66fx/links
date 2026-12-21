#!/usr/bin/env python3
"""Muros del Nasdaq · nico66fx
Calcula cada día la exposición gamma (GEX) de las opciones del Nasdaq (QQQ y NDX)
con los datos públicos retrasados de CBOE y guarda muros/data.json para la web.
Solo usa la librería estándar de Python.
"""
import json, math, os, re, sys, urllib.request, datetime as dt

AQUI = os.path.dirname(os.path.abspath(__file__))
SALIDA = os.path.join(AQUI, "data.json")
FUENTES = {"QQQ": "QQQ", "NDX": "_NDX"}
DIAS_MAX = 45          # vencimientos que cuentan
RANGO = 0.10           # strikes ±10 % del precio
PAT = re.compile(r"^([A-Z]+)(\d{6})([CP])(\d{8})$")


def baja(sym):
    url = f"https://cdn.cboe.com/api/global/delayed_quotes/options/{sym}.json"
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (muros nico66fx)", "Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=40) as r:
        return json.load(r)


def gamma_bs(S, K, T, iv, r=0.04):
    if T <= 0 or iv <= 0 or S <= 0:
        return 0.0
    d1 = (math.log(S / K) + (r + iv * iv / 2) * T) / (iv * math.sqrt(T))
    return math.exp(-d1 * d1 / 2) / math.sqrt(2 * math.pi) / (S * iv * math.sqrt(T))


def calcula(js, hoy):
    d = js["data"]
    S = float(d.get("current_price") or d.get("close") or 0)
    filas = []
    for o in d.get("options", []):
        m = PAT.match(o.get("option", ""))
        if not m:
            continue
        exp = dt.datetime.strptime(m.group(2), "%y%m%d").date()
        dias = (exp - hoy).days
        if dias < 0 or dias > DIAS_MAX:
            continue
        K = int(m.group(4)) / 1000
        if not (S * (1 - RANGO) <= K <= S * (1 + RANGO)):
            continue
        oi = float(o.get("open_interest") or 0)
        iv = float(o.get("iv") or 0)
        if oi <= 0:
            continue
        T = max(dias, 0.4) / 365
        filas.append((m.group(3), K, oi, iv if 0.03 < iv < 2 else 0.2, T))

    def perfil(spot):
        calls, puts = {}, {}
        for tipo, K, oi, iv, T in filas:
            g = gamma_bs(spot, K, T, iv) * oi * 100 * spot * spot * 0.01
            if tipo == "C":
                calls[K] = calls.get(K, 0) + g
            else:
                puts[K] = puts.get(K, 0) - g
        return calls, puts

    calls, puts = perfil(S)
    total = sum(calls.values()) + sum(puts.values())
    arriba = {k: v for k, v in calls.items() if k >= S * 0.995}
    abajo = {k: v for k, v in puts.items() if k <= S * 1.005}
    cw = max(arriba, key=arriba.get) if arriba else None
    pw = min(abajo, key=abajo.get) if abajo else None
    # cambio de régimen: precio en el que la gamma total cambia de signo
    flip, prev = None, None
    paso = S * 0.0025
    x = S * 0.92
    while x <= S * 1.08:
        c, p = perfil(x)
        t = sum(c.values()) + sum(p.values())
        if prev is not None and (t > 0) != (prev > 0):
            flip = round(x, 2)
            if abs(x - S) < S * 0.04:
                break
        prev = t
        x += paso
    neto = {}
    for k, v in calls.items():
        neto[k] = neto.get(k, 0) + v
    for k, v in puts.items():
        neto[k] = neto.get(k, 0) + v
    sec = sorted(neto, key=lambda k: abs(neto[k]), reverse=True)
    sec = sorted([k for k in sec if k not in (cw, pw)][:4])
    return {
        "precio": round(S, 2),
        "maximo": d.get("high"), "minimo": d.get("low"), "cierre_anterior": d.get("prev_day_close"),
        "muro": cw, "suelo": pw, "cambio": flip, "secundarios": sec,
        "gamma_total_mm": round(total / 1e6, 1),
        "regimen": "tranquilo" if total > 0 else "nervioso",
        "perfil": [[k, round(v / 1e6, 2)] for k, v in sorted(neto.items())],
        "contratos": len(filas),
    }


def main():
    ahora = dt.datetime.now(dt.timezone.utc)
    hoy = ahora.date()
    try:
        prev = json.load(open(SALIDA))
    except Exception:
        prev = {"historial": []}
    res, errores = {}, {}
    for nombre, sym in FUENTES.items():
        try:
            res[nombre] = calcula(baja(sym), hoy)
        except Exception as e:
            errores[nombre] = f"{type(e).__name__}: {e}"[:300]
            print(f"{nombre}: error {e}", file=sys.stderr)
    estado = {"hora": ahora.strftime("%Y-%m-%dT%H:%MZ"), "ok": list(res), "errores": errores}
    json.dump(estado, open(os.path.join(AQUI, "estado.json"), "w"), ensure_ascii=False, indent=1)
    if not res:
        print("sin datos", file=sys.stderr)
        return
    fecha = hoy.isoformat()
    tarde = ahora.hour >= 20  # pasada sesión de NY (cierre 21:00 UTC)
    hist = [h for h in prev.get("historial", []) if h.get("fecha") != fecha]
    viejo = next((h for h in prev.get("historial", []) if h.get("fecha") == fecha), None)
    q = res.get("QQQ") or next(iter(res.values()))
    entrada = viejo or {"fecha": fecha, "muro": q["muro"], "suelo": q["suelo"], "cambio": q["cambio"]}
    if tarde:
        entrada.update({"maximo": q["maximo"], "minimo": q["minimo"], "cierre": q["precio"]})
    hist.append(entrada)
    hist = sorted(hist, key=lambda h: h["fecha"])[-60:]
    if not tarde or viejo is None:
        salida = {"actualizado": ahora.strftime("%Y-%m-%dT%H:%MZ"), "fecha": fecha, "datos": res, "historial": hist}
    else:  # por la tarde solo se apunta cómo acabó el día; los niveles del día no se tocan
        salida = dict(prev, historial=hist, cierre_actualizado=ahora.strftime("%Y-%m-%dT%H:%MZ"))
    n = lambda v: "" if v is None else f"{v:g}"
    linea = f"CW={n(q['muro'])};PW={n(q['suelo'])};FLIP={n(q['cambio'])};G=" + ",".join(n(k) for k in q["secundarios"])
    salida["linea_tradingview"] = salida.get("linea_tradingview") if tarde and viejo else linea
    json.dump(salida, open(SALIDA, "w"), ensure_ascii=False, indent=1)
    print("ok", fecha, {k: (v["muro"], v["suelo"], v["cambio"], v["regimen"]) for k, v in res.items()})


if __name__ == "__main__":
    main()
