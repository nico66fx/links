/* Contador de visitas propio: solo suma por día, sin cookies ni datos personales. */
(function () {
  var U = 'https://visitas.nico66fx.workers.dev/h';
  if (location.hostname !== 'nico66fx.com') return;
  var pag = /^\/pro\/?(index\.html)?$/.test(location.pathname) ? 'pro' : /^\/(index\.html)?$/.test(location.pathname) ? 'inicio' : '';
  if (!pag) return;
  function red(x) {
    x = (x || '').toLowerCase();
    if (/tiktok|musical_ly|bytedance|trill/.test(x)) return 'tiktok';
    if (/instagram/.test(x)) return 'instagram';
    if (/telegram|t\.me/.test(x)) return 'telegram';
    if (/youtube|youtu\.be/.test(x)) return 'youtube';
    if (/whatsapp|wa\.me|wa\.link/.test(x)) return 'whatsapp';
    if (/skool/.test(x)) return 'skool';
    if (/google|bing|duckduckgo/.test(x)) return 'google';
    return '';
  }
  var ref = '';
  try { ref = document.referrer ? new URL(document.referrer).hostname : ''; } catch (e) {}
  var utm = new URLSearchParams(location.search).get('utm_source');
  var dentro = ref === 'nico66fx.com';
  var src = dentro ? 'web' : red(utm) || red(ref) || red((navigator.userAgent.match(/musical_ly|BytedanceWebview|trill|TikTok|Instagram|Telegram/i) || [''])[0]) || (ref ? 'otro' : 'directo');
  // Elección del aviso de cookies de /pro. En /pro solo cuenta con permiso; si se rechaza, no cuenta en ninguna página.
  function permiso() {
    var c = null;
    try { c = JSON.parse(localStorage.getItem('nico66fx_consentimiento_v2')); } catch (x) {}
    if (c && c.analitica === false) return false;
    return pag === 'pro' ? !!(c && c.analitica === true) : true;
  }
  var contada = false;
  function manda(e, d) {
    if (!permiso()) return;
    var c = JSON.stringify({ p: pag, e: e, d: d || '', s: src });
    // fetch con keepalive: llega aunque el clic cambie de página (sendBeacon se pierde en algunos navegadores)
    try { fetch(U, { method: 'POST', body: c, keepalive: true }).catch(function () {}); } catch (x) {}
  }
  function destino(a) {
    var u; try { u = new URL(a.href); } catch (e) { return ''; }
    var h = u.hostname, p = u.pathname;
    if (/telegram|^t\.me$/.test(h)) return 'telegram';
    if (/skool/.test(h)) return /lite/.test(p) ? 'lite' : 'skool';
    if (/stripe/.test(h)) return 'pago:' + p.slice(-6);
    if (/wa\.link|wa\.me|whatsapp/.test(h)) return 'whatsapp';
    if (/myfxbook/.test(h)) return 'myfxbook';
    if (/netpika/.test(h)) return 'vps';
    if (/youtu/.test(h)) return 'youtube';
    if (/instagram/.test(h)) return 'instagram';
    if (/tiktok/.test(h)) return 'tiktok';
    if (h === 'nico66fx.com') return p === location.pathname ? '' : /^\/pro\/?$/.test(p) ? (u.hash ? 'pro-testimonios' : 'pro') : 'interno';
    return 'otro';
  }
  function visita() { if (!contada && permiso()) { contada = true; manda('visita'); } }
  visita();
  document.addEventListener('consentimiento', visita);
  document.addEventListener('click', function (ev) {
    var a = ev.target.closest && ev.target.closest('a[href]');
    var d = a && destino(a);
    if (d) manda('clic', d);
  }, true);
})();
