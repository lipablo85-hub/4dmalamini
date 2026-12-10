// GET /api/live : numbers drawn so far tonight (partial while a draw is in progress).
// Reads check4d.org (Magnum, Da Ma Cai, Sports Toto, GD, Singapore, Cash Sweep, Sabah 88, Sandakan) and loto4d.com (9 Lotto, GD backup); cached 15 s at the edge.
const SRC = { c4d: "https://www.check4d.org/", loto: "https://loto4d.com/", gd: "https://gdlotto.net/results/today/" };
const UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130 Safari/537.36";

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
// GD Lotto's own results page: the fastest source for GD (check4d and loto4d copy it, often minutes later).
function parseGD(t) {
  const m = t.match(/(\d{1,2})[\/-](\d{1,2})[\/-](\d{4})/); if (!m) return null;
  const b = t.slice(t.indexOf(m[0]));
  const top = ["1st", "2nd", "3rd"].map(l => { const x = b.match(new RegExp(l + "\\s*Prize\\D{0,40}?(\\d{4}|-{4}|\\*{4})", "i")); return x && /\d/.test(x[1]) ? x[1] : ""; });
  const sp = b.match(/Special(.*?)Consolation/i), co = b.match(/Consolation(.*?)(?:\b6D\b|6\+1D|Jackpot|Special|Draw\s*No|$)/i);
  const sl = sp ? (sp[1].match(TOK) || []).map(x => /\d/.test(x) ? x : "") : [];
  const cn = co ? (co[1].match(TOK) || []).slice(0, 10).map(x => /\d/.test(x) ? x : "") : [];
  if (!top.some(Boolean) && !sl.some(Boolean)) return null;
  const no = (t.match(/Draw\s*No\.?\s*:?\s*([\d/]+)/i) || [])[1] || "";
  return { d: m[3] + m[2].padStart(2, "0") + m[1].padStart(2, "0"), no, top, sl, co: cn };
}
const filled = v => v ? [...v.top, ...v.sl, ...v.co].filter(x => /^\d{4}$/.test(x)).length : 0;
async function grab(url, ctx) {
  const cache = caches.default, key = new Request(url + "#live");
  let r = await cache.match(key);
  if (!r) {
    const up = await fetch(url, { headers: { "User-Agent": UA, Referer: url }, cf: { cacheTtl: 0 } });
    if (!up.ok) return "";
    r = new Response(await up.text(), { headers: { "Cache-Control": "max-age=15" } });
    ctx.waitUntil(cache.put(key, r.clone()));
  }
  return text(await r.text());
}
async function jgrab(ctx) {
  const url = "https://superj3.net/data/data-api.php?op=get_landing_info&api_key=e0a5d3fsdfdsghhg18b0c8bgfdgd7c06e&ao=1";
  const cache = caches.default, key = new Request(url + "#live");
  let r = await cache.match(key);
  if (!r) {
    const up = await fetch(url, { headers: { "User-Agent": UA, Referer: "https://superj3.net/" } });
    if (!up.ok) throw new Error("http " + up.status);
    const body = await up.text();
    if (!/^\s*\{/.test(body)) throw new Error("not json");
    r = new Response(body, { headers: { "Cache-Control": "max-age=15" } });
    ctx.waitUntil(cache.put(key, r.clone()));
  }
  return JSON.parse(await r.text());
}
export async function onRequestGet(ctx) {
  if (new URL(ctx.request.url).searchParams.has("selftest")) return selftest(ctx);
  if (new URL(ctx.request.url).searchParams.get("dbg") === "src") {  // temporary: which GD sources answer from Cloudflare
    const U = ["https://gdlotto.net/results/today/", "https://gdlotto.net/", "https://www.4d2ulive.com/", "https://www.live4d2u.net/", "https://4dmoon.com/", "https://www.4dkingdom.com/", "https://4dresult88.com/"];
    const R = await Promise.all(U.map(async u => { try { const r = await fetch(u, { headers: { "User-Agent": UA, Referer: u } }); const t = text(await r.text()); const i = t.search(/Grand Dragon|GD Lotto|豪龙/i);
      return { u, s: r.status, len: t.length, gd: i < 0 ? "" : t.slice(i, i + 500) }; } catch (e) { return { u, err: String(e) }; } }));
    return new Response(JSON.stringify(R), { headers: { "Content-Type": "application/json", "Cache-Control": "no-store" } });
  }
  const out = { t: Date.now(), ops: {} };
  const [c, l, g] = await Promise.all([SRC.c4d, SRC.loto, SRC.gd].map(u => grab(u, ctx).catch(() => "")));
  if (new URL(ctx.request.url).searchParams.get("dbg") === "gd")
    return new Response(JSON.stringify({ len: g.length, gd: parseGD(g), head: g.slice(0, 1200) }), { headers: { "Content-Type": "application/json", "Cache-Control": "no-store" } });
  const E = ["Advertisements", "Da Ma Cai 1+3D", "SportsToto 4D", "SportsToto 5D", "Da Ma Cai 3+3D", "Magnum Life", "Grand Dragon", "Perdana", "Lucky HariHari", "Nine Lotto", "Magnum 4D", "SINGAPORE", "Sandakan", "4D Jackpot 1 Prize", "-->"];
  // newest date wins; for the same date, the source with more numbers so far wins
  const put = (k, v) => { const o = out.ops[k]; if (v && (!o || v.d > o.d || (v.d === o.d && filled(v) > filled(o)))) out.ops[k] = v; };
  if (g) put("G", parseGD(g));
  if (c) {
    put("M", parse(block(c, "Magnum 4D 萬能", E)));
    put("D", parse(block(c, "Da Ma Cai 1+3D", E)));
    put("T", parse(block(c, "SportsToto 4D", E)));
    put("G", parse(block(c, "Grand Dragon 4D", E)));
    put("S", parse(block(c, "Singapore 4D Date", E.concat(["Singapore Toto"]))));
    put("H", parse(block(c, "Sandakan 4D", E.concat(["Special CashSweep", "Sabah 88"]))));
    put("C", parse(block(c, "Special CashSweep", E.concat(["Sabah 88", "SABAH"]))));
    put("B", parse(block(c, "Sabah 88 4D", E.concat(["Sabah 88 Lotto", "3D 1st Prize", "CAMBODIA"]))));
  }
  if (l) {
    put("G", parse(block(l, "Grand Dragon 4D", E)));
    put("9", parse(block(l, "Nine Lotto Date", E)));
  }
  // Super J3 (3pm) / J9 (9pm): superj3.net JSON feed (key is public, embedded in their page)
  try {
    const r = await jgrab(ctx).catch(e => { out.err = "j3: " + e.message; return null; });
    const lr = (r && r.last_result) || {};
    for (const [id, v] of Object.entries(lr)) {
      if (!v || typeof v !== "object" || !v.DATE) continue;
      const k = v.dt === "15" || v.TIME === "3PM" ? "J" : "K";
      const cell = x => /^\d{4}$/.test(x || "") ? x : "";
      put(k, { d: v.DATE.slice(0, 10).replace(/-/g, ""), no: "", top: [v.FIRST, v.SECOND, v.THIRD].map(cell),
               sl: Object.values(v.SP || {}).map(cell), co: Object.values(v.CS || {}).map(cell) });
    }
  } catch (e) {}
  ctx.waitUntil(autosave(ctx, out.ops).catch(() => {}));
  return new Response(JSON.stringify(out), { headers: { "Content-Type": "application/json", "Cache-Control": "public, max-age=15" } });
}

// Auto-save: when a draw is complete here but not yet in the published site, start the GitHub
// "Nightly 4D results" workflow (needs the Pages secret GH_DISPATCH = a GitHub token with Actions: write).
// At most one start per 10 minutes per edge location; the workflow itself loops until every draw is saved.
const full = v => v && v.top.every(x => /^\d{4}$/.test(x)) && v.co.filter(x => /^\d{4}$/.test(x)).length >= 10;
async function autosave(ctx, ops) {
  const tok = ctx.env && ctx.env.GH_DISPATCH; if (!tok) return;
  const done = Object.entries(ops).filter(([, v]) => full(v)); if (!done.length) return;
  const cache = caches.default, gate = new Request("https://www.4dmalamini.com/__autosave_gate");
  if (await cache.match(gate)) return;
  const res = await ctx.env.ASSETS.fetch(new Request(new URL("/live.json", ctx.request.url)));
  const saved = res.ok ? await res.json() : {};
  const missing = done.filter(([k, v]) => !String(saved[k === "9" ? "N" : k] || "").includes(v.d)).map(([k]) => k);
  if (!missing.length) return;
  await cache.put(gate, new Response("1", { headers: { "Cache-Control": "max-age=600" } }));
  await fetch("https://api.github.com/repos/lipablo85-hub/4dmalamini/actions/workflows/results.yml/dispatches", {
    method: "POST",
    headers: { Authorization: "Bearer " + tok, Accept: "application/vnd.github+json", "User-Agent": "4dmalamini-autosave",
               "X-GitHub-Api-Version": "2022-11-28" },
    body: JSON.stringify({ ref: "main", inputs: { minutes: "30" } })
  });
}

// GET /api/live?selftest : checks the auto-save token by starting the results workflow once
// (it exits in seconds when nothing is due). Shares the 10-minute gate with autosave.
async function selftest(ctx) {
  const tok = ctx.env && ctx.env.GH_DISPATCH, J = o => new Response(JSON.stringify(o), { headers: { "Content-Type": "application/json", "Cache-Control": "no-store" } });
  if (!tok) return J({ ok: false, why: "GH_DISPATCH secret missing" });
  const cache = caches.default, gate = new Request("https://www.4dmalamini.com/__autosave_gate");
  if (await cache.match(gate)) return J({ ok: null, why: "a start was sent less than 10 minutes ago" });
  await cache.put(gate, new Response("1", { headers: { "Cache-Control": "max-age=600" } }));
  const r = await fetch("https://api.github.com/repos/lipablo85-hub/4dmalamini/actions/workflows/results.yml/dispatches", {
    method: "POST",
    headers: { Authorization: "Bearer " + tok, Accept: "application/vnd.github+json", "User-Agent": "4dmalamini-autosave", "X-GitHub-Api-Version": "2022-11-28" },
    body: JSON.stringify({ ref: "main", inputs: { minutes: "1" } })
  });
  return J({ ok: r.status === 204, status: r.status, why: r.status === 204 ? "workflow started" : (await r.text()).slice(0, 200) });
}
