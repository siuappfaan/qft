// Cloudflare Worker example. Deploy only if approved for your use case.
// OpenSky may block cloud providers or enforce strict limits; this is not a guaranteed live feed.
let cached=null,expires=0;
export default {async fetch(request){const origin=request.headers.get('Origin')||'';const allowed=(globalThis.ALLOWED_ORIGIN||'');
// Configure ALLOWED_ORIGIN by editing this file before deploying, e.g. https://USERNAME.github.io
const site='https://REPLACE-WITH-YOUR-GITHUB-USERNAME.github.io';
const headers={'Content-Type':'application/json','Cache-Control':'public, max-age=60','Access-Control-Allow-Origin':site,'Vary':'Origin'};
if(request.method==='OPTIONS')return new Response(null,{status:204,headers:{...headers,'Access-Control-Allow-Methods':'GET, OPTIONS','Access-Control-Allow-Headers':'Content-Type'}});
if(request.method!=='GET'||new URL(request.url).pathname!=='/aircraft')return new Response('Not found',{status:404});
if(origin&&origin!==site)return new Response('Origin not allowed',{status:403});
if(cached&&Date.now()<expires)return new Response(JSON.stringify(cached),{headers});
try{const response=await fetch('https://opensky-network.org/api/states/all',{headers:{'Accept':'application/json'}});if(!response.ok)throw Error('OpenSky HTTP '+response.status);const data=await response.json();if(!Array.isArray(data.states))throw Error('Invalid OpenSky response');const items=data.states.filter(a=>Array.isArray(a)&&a[5]!=null&&a[6]!=null&&String(a[1]||'').trim().toUpperCase().startsWith('QFA')).map(a=>({hex:String(a[0]||''),call:String(a[1]||'').trim(),registration:null,type:null,lat:Number(a[6]),lon:Number(a[5]),ground:!!a[8],altFt:typeof a[7]==='number'?Math.round(a[7]*3.28084):null,speedKt:typeof a[9]==='number'?Math.round(a[9]*1.943844):null,heading:typeof a[10]==='number'?Math.round(a[10]):null,lastSeen:typeof a[4]==='number'?a[4]*1000:null}));cached={items,warning:'QFA callsign candidates only; Qantas mainline membership and aircraft types are not verified.'};expires=Date.now()+60000;return new Response(JSON.stringify(cached),{headers});}catch(e){return new Response(JSON.stringify({items:[],warning:String(e.message||e)}),{status:503,headers});}}};
