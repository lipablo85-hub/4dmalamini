const UA="Mozilla/5.0 (Linux; Android 14; Pixel 8) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0 Mobile Safari/537.36";
const text = h => h.replace(/<script[\s\S]*?<\/script>|<style[\s\S]*?<\/style>/gi, " ").replace(/<[^>]+>/g, " ").replace(/&nbsp;/g, " ").replace(/&amp;/g, "&").replace(/&#\d+;/g, " ").replace(/\s+/g, " ");
for (const u of ["https://www.check4d.org/","https://www.live4d2u.net/","https://loto4d.com/"]) {
  try { const r = await fetch(u,{headers:{"User-Agent":UA,Referer:u}}); const h = await r.text(); const t = text(h);
    console.log("=== "+u+" "+r.status+" len "+t.length);
    for (const k of ["SportsToto 4D","SportsToto 5D","SportsToto 6D","Da Ma Cai 1+3D","Da Ma Cai 3+3D","3D Jackpot","Magnum 4D","Magnum Life","Grand Dragon","Perdana","Nine Lotto","Lucky HariHari","6D","Jackpot"]) {
      let i=-1,n=0; while((i=t.indexOf(k,i+1))>=0 && n<3){ console.log("  ["+k+" @"+i+"] "+t.slice(i,i+520)); n++; }
    }
    if (u.includes("check4d")) { const m=[...h.matchAll(/<table[^>]*class="[^"]*"[^>]*>/g)].slice(0,3).map(x=>x[0]); console.log("  tables:",m.join(" ")); const i=h.indexOf("5D"); console.log("  html5D: "+h.slice(i-300,i+1500).replace(/\s+/g," ")); }
  } catch(e){ console.log("ERR "+u+" "+e.message) }
}
