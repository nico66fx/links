#!/usr/bin/env python3
"""Muros del Nasdaq · nico66fx
Calcula cada día la exposición gamma (GEX) de las opciones del Nasdaq (QQQ y NDX)
con los datos públicos retrasados de CBOE y guarda muros/data.json para la web.
Solo usa la librería estándar de Python.
"""
import json, math, os, re, sys, urllib.request, datetime as dt

AQUI = os.path.dirname(os.path.abspath(__file__))
SALIDA = os.path.join(AQUI, "data.json")
FUENTES = {"QQQ": "QQQ"}
TRADIER = os.environ.get("TRADIER_TOKEN", "").strip()
LITE = "https://rawlite.nico66fx.workers.dev/api/lite"
DIAS_MAX = 45          # vencimientos que cuentan
RANGO = 0.10           # strikes ±10 % del precio
PAT = re.compile(r"^([A-Z]+)(\d{6})([CP])(\d{8})$")


def _get(url, headers=None):
    req = urllib.request.Request(url, headers=dict({"User-Agent": "Mozilla/5.0 (muros nico66fx)", "Accept": "application/json"}, **(headers or {})))
    with urllib.request.urlopen(req, timeout=40) as r:
        return json.load(r)


def baja_tradier(sym):
    """API oficial de Tradier (gratis con cuenta de desarrollador, retraso 15 min). Devuelve el mismo formato que CBOE."""
    base = "https://sandbox.tradier.com/v1/markets"
    h = {"Authorization": "Bearer " + TRADIER}
    q = _get(f"{base}/quotes?symbols={sym}", h)["quotes"]["quote"]
    exps = _get(f"{base}/options/expirations?symbol={sym}", h)["expirations"]["date"]
    hoy = dt.date.today()
    opts = []
    for e in exps:
        if (dt.date.fromisoformat(e) - hoy).days > DIAS_MAX:
            break
        ch = _get(f"{base}/options/chains?symbol={sym}&expiration={e}&greeks=true", h)
        for o in (ch.get("options") or {}).get("option") or []:
            g = o.get("greeks") or {}
            opts.append({"option": o["symbol"], "open_interest": o.get("open_interest") or 0, "iv": g.get("mid_iv") or 0})
    return {"data": {"current_price": q.get("last"), "high": q.get("high"), "low": q.get("low"), "prev_day_close": q.get("prevclose"), "options": opts}}


def baja(sym):
    if TRADIER:
        return baja_tradier(sym)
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
        print("sin datos de opciones", file=sys.stderr)
        try:
            prev["velas"] = _get(LITE)["state"].get("candles", [])[-160:]
            json.dump(prev, open(SALIDA, "w"), ensure_ascii=False, indent=1)
        except Exception as e:
            errores["NAS100"] = str(e)[:300]
        json.dump(dict(estado, errores=errores), open(os.path.join(AQUI, "estado.json"), "w"), ensure_ascii=False, indent=1)
        return
    # velas del NAS100 del panel RAW NASDAQ LIVE (para el gráfico) y relación con QQQ
    velas, ratio = prev.get("velas", []), prev.get("ratio_nas100")
    try:
        st = _get(LITE)["state"]
        velas = st.get("candles", [])[-160:]
        if velas and "QQQ" in res and res["QQQ"]["precio"]:
            ratio = round(velas[-1][4] / res["QQQ"]["precio"], 4)
    except Exception as e:
        errores["NAS100"] = f"{type(e).__name__}: {e}"[:300]
    if ratio and "QQQ" in res:
        q0 = res["QQQ"]; cv = lambda v: None if v is None else round(v * ratio, 1)
        res["NAS100"] = dict(q0, precio=velas[-1][4] if velas else cv(q0["precio"]), muro=cv(q0["muro"]), suelo=cv(q0["suelo"]), cambio=cv(q0["cambio"]),
                             secundarios=[cv(k) for k in q0["secundarios"]], perfil=[[cv(k), v] for k, v in q0["perfil"]], maximo=None, minimo=None)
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
        salida = {"actualizado": ahora.strftime("%Y-%m-%dT%H:%MZ"), "fecha": fecha, "datos": res, "historial": hist, "velas": velas, "ratio_nas100": ratio}
    else:  # por la tarde solo se apunta cómo acabó el día; los niveles del día no se tocan
        salida = dict(prev, historial=hist, velas=velas, cierre_actualizado=ahora.strftime("%Y-%m-%dT%H:%MZ"))
    n = lambda v: "" if v is None else f"{v:g}"
    linea = f"CW={n(q['muro'])};PW={n(q['suelo'])};FLIP={n(q['cambio'])};G=" + ",".join(n(k) for k in q["secundarios"])
    salida["linea_tradingview"] = salida.get("linea_tradingview") if tarde and viejo else linea
    json.dump(salida, open(SALIDA, "w"), ensure_ascii=False, indent=1)
    print("ok", fecha, {k: (v["muro"], v["suelo"], v["cambio"], v["regimen"]) for k, v in res.items()})


if __name__ == "__main__":
    main()
