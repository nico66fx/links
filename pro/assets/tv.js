/* Paginas de producto con canales (12/12/2026): abrir hojas, efecto de foco tipo Apple TV y configurador de gestión. */
(() => {
  "use strict";
  const $$ = (s, r = document) => [...r.querySelectorAll(s)];
  let ultimo = null;

  function abrir(id, desdeHash) {
    const d = document.getElementById("h-" + id);
    if (!d || d.open) return;
    ultimo = document.activeElement;
    d.showModal();
    const t = d.querySelector(".hoja__t"); if (t) { t.tabIndex = -1; t.focus({ preventScroll: true }); }
    if (!desdeHash) history.replaceState(null, "", "#" + id);
  }
  function cerrar(d) { if (d.open) d.close(); }

  $$(".canal").forEach((b) => b.addEventListener("click", () => abrir(b.dataset.abre)));
  $$(".hoja").forEach((d) => {
    d.addEventListener("click", (e) => { if (e.target === d || e.target.closest("[data-cierra]")) cerrar(d); });
    d.addEventListener("close", () => {
      if (location.hash) history.replaceState(null, "", location.pathname + location.search);
      if (ultimo && ultimo.focus) ultimo.focus();
    });
  });
  const desdeUrl = () => { const id = location.hash.slice(1); if (id && /^[a-z]+$/.test(id)) abrir(id, true); };
  window.addEventListener("hashchange", desdeUrl);
  desdeUrl();

  // Foco tipo Apple TV: inclinación y brillo siguiendo al puntero (solo ratón y sin movimiento reducido)
  const fino = matchMedia("(hover:hover) and (pointer:fine)").matches;
  const quieto = matchMedia("(prefers-reduced-motion:reduce)").matches;
  if (fino && !quieto) {
    $$(".canal").forEach((b) => {
      const a = b.querySelector(".canal__arte");
      b.addEventListener("pointermove", (e) => {
        const r = a.getBoundingClientRect();
        const x = (e.clientX - r.left) / r.width, y = (e.clientY - r.top) / r.height;
        a.style.setProperty("--ry", ((x - 0.5) * 10).toFixed(2) + "deg");
        a.style.setProperty("--rx", ((0.5 - y) * 8).toFixed(2) + "deg");
        a.style.setProperty("--mx", (x * 100).toFixed(1) + "%");
        a.style.setProperty("--my", (y * 100).toFixed(1) + "%");
      });
      b.addEventListener("pointerleave", () => { ["--rx", "--ry"].forEach((p) => a.style.removeProperty(p)); });
    });
  }

  // Configurador: qué gestión encaja (cifras de la simulación 2016–2026 de la tabla)
  const conf = document.getElementById("conf");
  if (conf) {
    const G = {
      pro: { k: "g-pro", n: "PRO", t: "Gestión PRO", d: "La más tranquila: la caída más pequeña (19,9 %) y un solo año en negativo de 11." },
      r4: { k: "g-4r", n: "4R", t: "Gestión 4R", d: "La que más ha crecido (16,6 % al año) y la que más exámenes aprueba (59 % con la bajada de riesgo cerca del límite)." },
    };
    const tips = {
      propia: "Preset «Propia».",
      examen: "Preset de tu firma: lleva sus límites y para al llegar al objetivo de la fase.",
      fondeada: "Preset de tu firma con «Objetivo de la fase» a 0 y la bajada de riesgo cerca del límite activada.",
    };
    const out = conf.querySelector(".conf__res");
    const tabla = document.querySelector(".g-tabla");
    const pinta = () => {
      const donde = conf.querySelector('input[name="donde"]:checked').value;
      const pref = conf.querySelector('input[name="pref"]:checked').value;
      const g = donde === "examen" ? G.r4 : pref === "mas" ? G.r4 : G.pro;
      out.innerHTML = "";
      const chip = document.createElement("span"); chip.className = "g " + g.k; chip.textContent = g.n;
      const t = document.createElement("b"); t.textContent = "Te encaja la " + g.t;
      const s = document.createElement("small"); s.textContent = g.d + " " + tips[donde] + " Puedes cambiarla cuando quieras: también tienes la LEGACY, la de siempre.";
      out.append(chip, t, s);
      if (tabla) {
        const col = g === G.pro ? 1 : 3;
        tabla.querySelectorAll("tbody tr").forEach((tr) => [...tr.children].forEach((c, i) => c.classList.toggle("sel", i === col)));
      }
    };
    conf.addEventListener("change", pinta);
    pinta();
  }
})();
