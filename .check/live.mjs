// run old and new /api/live with the real sources, no token, no GitHub call
globalThis.caches={default:{match:async()=>undefined,put:async()=>{}}};
const ctx=q=>({request:new Request("https://x.test/api/live"+q),env:{},waitUntil(p){return p}});
const real=fetch;let gh=0;globalThis.fetch=(u,o)=>{if(String(u).includes("api.github.com")){gh++;return new Response(null,{status:204})}return real(u,o)};
const N=await import("../functions/api/live.js"),O=await import("./old_live.mjs");
const a=await(await O.onRequestGet(ctx(""))).json(),r=await N.onRequestGet(ctx("")),b=await r.json();
console.log("companies old",Object.keys(a.ops).join(),"new",Object.keys(b.ops).join(),"same",JSON.stringify(a.ops)===JSON.stringify(b.ops),"nosniff",r.headers.get("x-content-type-options"),"old err",a.err||"-","new err",b.err||"-");
const c2=q=>({...ctx(q),env:{GH_DISPATCH:"dummy",ASSETS:{fetch:async()=>new Response(JSON.stringify(Object.fromEntries(Object.entries(b.ops).map(([k,v])=>[k==="9"?"N":k,v.d]))))}}});
gh=0;await O.onRequestGet(c2("?selftest"));console.log("old ?selftest job starts:",gh);gh=0;
const w=[];const c=c2("?selftest");c.waitUntil=p=>w.push(p);await N.onRequestGet(c);await Promise.all(w);console.log("new ?selftest job starts:",gh);
// a finished draw that is not saved yet must still start the job
gh=0;const d=c2("");d.env.ASSETS.fetch=async()=>new Response("{}");const w2=[];d.waitUntil=p=>w2.push(p);await N.onRequestGet(d);await Promise.all(w2);console.log("new, unsaved draw, job starts:",gh);
