// Home pages opened with ?n=NNNN or ?d=YYYYMMDD show the same number or draw as the static pages
// /4d/NNNN/ and /keputusan/YYYY-MM-DD/. Google crawled thousands of these query URLs (from old internal
// links and shared links) and indexed them as separate pages (Search Console, 17 Dec 2026: 88 of 353
// indexed URLs). For those requests only, point the canonical at the static page and drop the home
// page's hreflang set. Nothing is redirected or noindexed; visitors see the same app as before.
const SITE = "https://www.4dmalamini.com";

export async function canonParams(ctx) {
  const { request, next, env } = ctx;
  let target = null;
  try {
    const url = new URL(request.url);
    const n = url.searchParams.get("n"), d = url.searchParams.get("d");
    if (n && /^\d{4}$/.test(n)) target = `/4d/${n}/`;
    else if (d && /^\d{8}$/.test(d)) {
      const p = `/keputusan/${d.slice(0, 4)}-${d.slice(4, 6)}-${d.slice(6)}/`;
      const r = await env.ASSETS.fetch(new URL(p, url.origin));   // only draw dates have a page
      if (r.status === 200) target = p;
    }
  } catch (e) { target = null; }
  const res = await next();
  if (!target || !(res.headers.get("content-type") || "").includes("text/html")) return res;
  try {
    const href = SITE + target;
    const out = new HTMLRewriter()
      .on('link[rel="canonical"]', { element(e) { e.setAttribute("href", href); } })
      .on('link[rel="alternate"][hreflang]', { element(e) { e.remove(); } })
      .transform(res);
    const h = new Headers(out.headers);
    h.set("Link", `<${href}>; rel="canonical"`);
    return new Response(out.body, { status: out.status, headers: h });
  } catch (e) { return res; }
}
