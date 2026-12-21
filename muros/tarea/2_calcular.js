// Pegar en la misma pestaña de Yahoo cuando estén leídos todos los vencimientos.
// Calcula los muros con volatilidad plana del 20 % y devuelve el resumen en trozos (unir con '').
const IV=0.20;
const S0=parseFloat([...document.querySelectorAll('[data-testid="qsp-price"]')].map(e=>e.textContent.replace(/[^0-9.]/g,''))[0]);
const now=Date.now()/1000;const keys=Object.keys(localStorage).filter(k=>k.startsWith('gex_')).sort();
const N=x=>Math.exp(-x*x/2)/Math.sqrt(2*Math.PI);const gam=(S,K,T)=>{const d1=(Math.log(S/K)+(0.04+IV*IV/2)*T)/(IV*Math.sqrt(T));return N(d1)/(S*IV*Math.sqrt(T))};
const all=[];for(const k of keys){const d=k.slice(4);const exp=Date.UTC(+d.slice(0,4),+d.slice(5,7)-1,+d.slice(8,10),21,0)/1000;const T=Math.max((exp-now)/(365*86400),0.4/365);JSON.parse(localStorage.getItem(k)).forEach(r=>{if(r[2]>0)all.push([r[0],r[1],r[2],T])})}
const prof=S=>{const c={},p={};for(const [t,K,oi,T] of all){if(K<S*0.9||K>S*1.1)continue;const g=gam(S,K,T)*oi*100*S*S*0.01;if(t==='C')c[K]=(c[K]||0)+g;else p[K]=(p[K]||0)-g}return [c,p]};
const [c,p]=prof(S0);const tot=o=>Object.values(o).reduce((a,b)=>a+b,0);const total=tot(c)+tot(p);
const up=Object.keys(c).map(Number).filter(k=>k>=S0*0.995);const dn=Object.keys(p).map(Number).filter(k=>k<=S0*1.005);
const muro=up.reduce((a,k)=>c[k]>(c[a]??-1)?k:a,up[0]);const suelo=dn.reduce((a,k)=>p[k]<(p[a]??1)?k:a,dn[0]);
let cambio=null,prev=null;for(let S=S0*0.92;S<=S0*1.08;S+=S0*0.0025){const [a,b]=prof(S);const t=tot(a)+tot(b);if(prev!==null&&(t>0)!==(prev>0)){cambio=+S.toFixed(2);if(Math.abs(S-S0)<S0*0.04)break}prev=t}
const net={};for(const k in c)net[k]=(net[k]||0)+c[k];for(const k in p)net[k]=(net[k]||0)+p[k];
const sec=Object.keys(net).map(Number).filter(k=>k!==muro&&k!==suelo).sort((a,b)=>Math.abs(net[b])-Math.abs(net[a])).slice(0,4).sort((a,b)=>a-b);
const res={precio:S0,muro,suelo,cambio,secundarios:sec,gamma_total_mm:+(total/1e6).toFixed(1),regimen:total>0?'tranquilo':'nervioso',vencimientos:keys.map(k=>k.slice(4)),contratos:all.length,perfil:Object.keys(net).map(Number).sort((a,b)=>a-b).map(k=>[k,+(net[k]/1e6).toFixed(2)])};
keys.forEach(k=>localStorage.removeItem(k));
const s=JSON.stringify(res);s.match(/.{1,900}/g)
