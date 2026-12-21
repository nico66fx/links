// Pegar en la pestaña de Yahoo Finance ya abierta en https://finance.yahoo.com/quote/QQQ/options/?date=TS
// Cambia FECHA por la fecha del vencimiento (AAAA-MM-DD). Guarda las filas en localStorage y devuelve cuántas hay.
const FECHA='AAAA-MM-DD';
await new Promise(r=>setTimeout(r,2500));
const out=[];[...document.querySelectorAll('table')].forEach((t,ti)=>{[...t.rows].slice(1).forEach(r=>{const c=[...r.cells].map(x=>x.textContent.trim());if(c.length<11)return;out.push([ti?'P':'C',parseFloat(c[2].replace(/,/g,'')),parseInt(c[9].replace(/,/g,''))||0])})});
localStorage.setItem('gex_'+FECHA,JSON.stringify(out));out.length
