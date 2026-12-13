const UA="Mozilla/5.0 (Linux; Android 14; Pixel 8) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0 Mobile Safari/537.36";
const text = h => h.replace(/<script[\s\S]*?<\/script>|<style[\s\S]*?<\/style>/gi, " ").replace(/<[^>]+>/g, " ")
  .replace(/&nbsp;/g, " ").replace(/&amp;/g, "&").replace(/&#\d+;/g, " ").replace(/\s+/g, " ");

function block(t, title, ends) {
  const i = t.indexOf(title); if (i < 0) return null;
  let j = t.length;
  for (const e of ends) { const k = t.indexOf(e, i + title.length); if (k > 0 && k < j) j = k; }
  return t.slice(i, j);
}
const TOK = /\d{4}|-{4}|\*{4}/g;
function parse(b) {
  if (!b) return null;
  const dm = b.match(/Date:\s*(\d{2})-(\d{2})-(\d{4})/); if (!dm) return null;
  const no = (b.match(/Draw No:\s*([\d/]+)/) || [])[1] || "";
  const top = [1, 2, 3].map(i => { const m = b.match(new RegExp(["1st", "2nd", "3rd"][i - 1] + "(?: Prize)? \\S+ (\\d{4}|-{4}|\\*{4})")); return m && /\d/.test(m[1]) ? m[1] : ""; });
  const t3 = b.search(/3rd/), sp = (t3 > 0 ? b.slice(t3) : b).match(/Special(.*?)Consolation/); const co = b.match(/Consolation(.*)$/);
  const sl = sp ? (sp[1].match(TOK) || []).map(x => /\d/.test(x) ? x : "") : [];
  const cn = co ? (co[1].match(TOK) || []).slice(0, 10).map(x => /\d/.test(x) ? x : "") : [];
  return { d: dm[3] + dm[2] + dm[1], no, top, sl, co: cn };
}
const filled = v => v ? [...v.top, ...v.sl, ...v.co].filter(x => /^\d{4}$/.test(x)).length : 0;

const SRC={c4d:"https://www.check4d.org/",m1:"https://www.4d2ulive.com/",m2:"https://www.live4d2u.net/",loto:"https://loto4d.com/"};
const E=["Advertisements","Da Ma Cai 1+3D","SportsToto 4D","SportsToto 5D","Da Ma Cai 3+3D","Magnum Life","Grand Dragon","Perdana","Lucky HariHari","Nine Lotto","Magnum 4D","SINGAPORE","Sandakan","4D Jackpot 1 Prize","-->"];
const T={M:"Magnum 4D",D:"Da Ma Cai 1+3D",T:"SportsToto 4D"};
const now=()=>new Date(Date.now()+8*3600e3).toISOString().slice(11,19);
async function once(n){
  const row=[now()];
  for(const [k,u] of Object.entries(SRC)){
    try{const r=await fetch(u,{headers:{"User-Agent":UA,Referer:u}});const h=await r.text();const t=text(h);
      const p=Object.entries(T).map(([c,title])=>{const b=block(t,title,E);const v=parse(b);return c+":"+(v?v.d.slice(4)+"/"+filled(v)+"/"+(v.top.join(",")||""):(b?"noparse":"none"))});
      row.push(k+"["+r.status+"] "+p.join(" "));
      if(n===0&&k!=="c4d"){const b=block(t,"Da Ma Cai",E);console.log("  sample "+k+": "+(b||"").slice(0,260))}
    }catch(e){row.push(k+" ERR "+e.message)}
  }
  try{const r=await fetch("https://www.4dmalamini.com/api/live?x="+Date.now());const j=await r.json();
    row.push("LIVE "+["M","D","T"].map(c=>{const v=j.ops[c];return c+":"+(v?v.d.slice(4)+"/"+filled(v)+"/"+v.top.join(","):"none")}).join(" "))}catch(e){row.push("LIVE ERR "+e.message)}
  console.log(row.join(" | "));
}
(async()=>{for(let n=0;n<26;n++){await once(n);await new Promise(r=>setTimeout(r,30000))}})();
