// Old addresses /?n=NNNN and /?d=YYYYMMDD (and the same on /ms/ /zh/ /ta/) go to the page that holds the content:
// /4d/NNNN/ or /keputusan/YYYY-MM-DD/. Until 17 Dec 2026 the site linked to them ~50,000 times; Google then kept
// them as copies of the home page. The site itself now opens the app view with /zh/#NNNN and /zh/#d=YYYYMMDD,
// which never reach the server. Anything without a page (bad number, no draw that day) shows the home page as before.
const TRACK = /^(utm_\w+|gclid|fbclid)$/;   // visit-source tags survive the redirect; everything else is dropped

export async function oldLinks({ request, next, env }) {
  const i = request.url.indexOf("?");
  if (i < 0 || !/[?&][nd]=/.test(request.url.slice(i)) || !/^(GET|HEAD)$/.test(request.method)) return next();
  try {
    const url = new URL(request.url), q = url.searchParams, n = q.get("n") || "", d = q.get("d") || "";
    let to = "", hash = "";
    if (/^\d{4}$/.test(n)) { to = `/4d/${n}/`; hash = n; }
    else if (/^\d{8}$/.test(d)) {
      const p = `/keputusan/${d.slice(0, 4)}-${d.slice(4, 6)}-${d.slice(6)}/`;
      if ((await env.ASSETS.fetch(new URL(p, url.origin))).status === 200) { to = p; hash = "d=" + d; }   // draw dates only
    }
    if (!to) return next();
    // A page of ours saved in the visitor's browser before the change can still carry the old language buttons:
    // keep them opening the app in that language.
    if ((request.headers.get("Referer") || "").startsWith(url.origin + "/"))
      return new Response(null, { status: 302, headers: { Location: `${url.origin}${url.pathname}#${hash}`, "Cache-Control": "no-store" } });
    const keep = new URLSearchParams([...q].filter(([k]) => TRACK.test(k))).toString();
    return new Response(null, { status: 301, headers: {
      Location: url.origin + to + (keep ? "?" + keep : ""), "Cache-Control": "public, max-age=86400", Vary: "Referer" } });
  } catch (e) { return next(); }
}
