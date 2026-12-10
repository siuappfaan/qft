'use strict';
// All QFA callsigns are normalized numerically. Route matching and filtering
// therefore recognize QFA7, QFA07, QFA007 and QFA0007 as the same flight.
const normalizedFlightNumber = value => {
  const match=String(value||'').trim().toUpperCase().match(/^QFA0*(\d+)$/);
  return match ? Number(match[1]) : null;
};
// The base app uses function declarations; reassign their bindings to retain
// existing aircraft eligibility and dated route selection behaviour.
callNum = normalizedFlightNumber;
const previousMatch = matched;
matched = (p,q) => {
  if(previousMatch(p,q)) return true;
  const requested=normalizedFlightNumber(q);
  return requested!==null && normalizedFlightNumber(p.call)===requested;
};
// Keep the new files cached with the rest of the PWA shell when possible.
if('serviceWorker' in navigator){navigator.serviceWorker.ready.then(()=>caches.open('qft-shell-v1.8').then(cache=>cache.addAll(['./index.html','./v1.8.css','./v1.8.js']).catch(()=>{}))).catch(()=>{});}
