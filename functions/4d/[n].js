// Until 31 Dec 2026 every number had a page of its own, /4d/NNNN/ (10,000 of them), and ten lists /4d/k000-k999/.
// Both now answer 301 to the number's place on its group page. A Function because _redirects stops at 2,100 rules.
// Anything else under /4d/ (the group pages themselves) is served as before.
import { numHref, keepTracking } from "../../lib/numhref.js";

export async function onRequest({ request, next, params }) {
  const n = String(params.n || "");
  const m = /^(\d{4})$/.exec(n) || /^((\d)000)-(?:\2)999$/.exec(n);
  if (!m || !/^(GET|HEAD)$/.test(request.method)) return next();
  const url = new URL(request.url), one = n.length === 4;
  let to = numHref(m[1], keepTracking(url.searchParams));
  if (!one) to = to.split("#")[0];
  if (to.split(/[?#]/)[0] === `/4d/${n}/`) return next();   // the list is itself a group page
  return new Response(null, { status: 301, headers: { Location: url.origin + to, "Cache-Control": "public, max-age=86400" } });
}
