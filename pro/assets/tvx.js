/* Canales de /pro: cada botón [data-ir] enseña su ficha [data-f]. Con data-auto pasa solo
   cada 5 s mientras se ve en pantalla, y se para en cuanto alguien lo toca. */
(function () {
    'use strict';
    document.querySelectorAll('[data-tvx]').forEach(function (caja) {
        var botones = Array.prototype.slice.call(caja.querySelectorAll('[data-ir]'));
        var fichas = Array.prototype.slice.call(caja.querySelectorAll('[data-f]'));
        var fila = caja.querySelector('.tvx__rail'), actual = 0, reloj = 0;
        function ir(n, centrar) {
            actual = (n + botones.length) % botones.length;
            var id = botones[actual].getAttribute('data-ir');
            botones.forEach(function (b, i) { b.setAttribute('aria-pressed', String(i === actual)); });
            fichas.forEach(function (f) { f.toggleAttribute('data-on', f.getAttribute('data-f') === id); });
            if (centrar && fila) {
                var b = botones[actual];
                fila.scrollTo({ left: b.offsetLeft - fila.offsetLeft - (fila.clientWidth - b.offsetWidth) / 2, behavior: 'smooth' });
            }
        }
        function parar() { clearInterval(reloj); reloj = 0; caja.classList.remove('rueda'); }
        botones.forEach(function (b, i) { b.addEventListener('click', function () { auto = false; parar(); ir(i, true); }); });
        caja.classList.add('lista');
        var auto = caja.hasAttribute('data-auto') && 'IntersectionObserver' in window &&
            !window.matchMedia('(prefers-reduced-motion:reduce)').matches;
        if (!auto) return;
        function andar() { if (auto && !reloj) { caja.classList.add('rueda'); reloj = setInterval(function () { ir(actual + 1, true); }, 5000); } }
        new IntersectionObserver(function (e) { e[e.length - 1].isIntersecting ? andar() : parar(); }, { threshold: .5 }).observe(caja);
        ['pointerdown', 'focusin', 'wheel', 'touchstart'].forEach(function (t) {
            caja.addEventListener(t, function () { auto = false; parar(); }, { passive: true });
        });
        caja.addEventListener('pointerenter', function (e) { if (e.pointerType === 'mouse') parar(); });
        caja.addEventListener('pointerleave', function (e) { if (e.pointerType === 'mouse') andar(); });
    });
})();
