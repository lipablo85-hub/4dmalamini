// Where a 4D number lives: 500 numbers a page, /4d/0000-0499/#0123. Same rule as path() in tools/number_groups.py
// (PER must match; tools/check_numbers.py compares them).
export const PER = 500;
export function numHref(n, query = "") {
  const p = x => String(x).padStart(4, "0"), a = Math.floor(+n / PER) * PER;
  return `/4d/${p(a)}-${p(a + PER - 1)}/${query ? "?" + query : ""}#${p(+n)}`;
}
export const TRACK = /^(utm_\w+|gclid|fbclid)$/;   // visit-source tags survive a redirect; everything else is dropped
export const keepTracking = q => new URLSearchParams([...q].filter(([k]) => TRACK.test(k))).toString();
