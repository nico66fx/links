/* nico66fx PRO · los botones de WhatsApp abren una ventana con tres opciones y cada una lleva su mensaje escrito.
   Sin JavaScript, el enlace de siempre (wa.link) sigue funcionando. */
(function () {
    'use strict';
    var doc = document, TEL = '34644706334', VIEJO = 'wa.link/md9s5v';
    if (!('HTMLDialogElement' in window)) return;
    var yo = doc.currentScript, base = yo.src.replace(/wa\.js.*$/, '');
    var I = {
        fondeo: '<path d="M8 21h8M12 17v4M7 4h10v5a5 5 0 0 1-10 0V4Z"/><path d="M7 6H4v1a3 3 0 0 0 3 3M17 6h3v1a3 3 0 0 1-3 3"/>',
        cuenta: '<path d="M4 19V5M4 19h16"/><path d="m7.5 14.5 3.5-4 3 2.5 5-6"/>',
        duda: '<path d="M20 12a8 8 0 0 1-11.6 7.1L4 20l1-4A8 8 0 1 1 20 12Z"/><path d="M10 10a2 2 0 1 1 2.8 1.8c-.5.3-.8.6-.8 1.2M12 15.5v.01"/>'
    };
    var OPS = [
        { id: 'fondeo', t: 'Quiero pasar un fondeo', d: 'CFD o futuros. Te digo qué usar según tu empresa y tu cuenta.', m: 'Buenas Nico! Vengo de la web y quiero pasar una cuenta de fondeo.\nEmpresa y tamaño de cuenta ' },
        { id: 'cuenta', t: 'Quiero operar mi cuenta', d: 'Bots, indicadores, RAW NASDAQ en directo y cursos.', m: 'Buenas Nico! Vengo de la web y quiero operar mi propia cuenta.\nAhora mismo opero con ' },
        { id: 'duda', t: 'Tengo otra duda', d: 'Qué incluye PRO, pagos, cripto o lo que necesites.', m: 'Buenas Nico! Vengo de la web y tengo una duda.\n' }
    ];
    function ico(p, c) { return '<svg class="' + (c || '') + '" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">' + p + '</svg>'; }
    var dlg;
    function crear() {
        dlg = doc.createElement('dialog');
        dlg.className = 'wa-pop';
        dlg.setAttribute('aria-labelledby', 'wa-pop-t');
        dlg.innerHTML = '<div class="wa-pop__in"><div class="wa-pop__cab"><img src="' + base + 'profile.webp" alt="" width="48" height="48"><div><h2 class="wa-pop__t" id="wa-pop-t">¿En qué te ayudo?</h2><p class="wa-pop__s">Elige una y se abre WhatsApp</p></div></div>' +
            '<ul class="wa-pop__ops">' + OPS.map(function (o) {
                return '<li><a class="wa-op" data-op="' + o.id + '" target="_blank" rel="noopener" href="https://wa.me/' + TEL + '?text=' + encodeURIComponent(o.m) + '"><span class="wa-op__i">' + ico(I[o.id]) + '</span><span><strong>' + o.t + '</strong><span>' + o.d + '</span></span>' + ico('<path d="m9 5 7 7-7 7"/>', 'wa-op__f') + '</a></li>';
            }).join('') + '</ul><p class="wa-pop__n">Termina la frase antes de enviar y te contesto directo a lo tuyo.</p>' +
            '<button type="button" class="wa-pop__x" aria-label="Cerrar">' + ico('<path d="M6 6l12 12M18 6 6 18"/>') + '</button></div>';
        doc.body.appendChild(dlg);
        dlg.addEventListener('click', function (ev) {
            var a = ev.target.closest('.wa-op');
            if (a && window.nicoEvt) window.nicoEvt('pro_whatsapp_opcion', { opcion: a.getAttribute('data-op') });
            if (a || ev.target.closest('.wa-pop__x') || ev.target === dlg) dlg.close();
        });
    }
    doc.addEventListener('click', function (ev) {
        var a = ev.target.closest('a[href*="' + VIEJO + '"]');
        if (!a || ev.metaKey || ev.ctrlKey || ev.shiftKey || ev.button) return;
        ev.preventDefault();
        if (!dlg) crear();
        dlg.showModal();
        if (window.nicoEvt) window.nicoEvt('pro_whatsapp_abre');
    });
})();
