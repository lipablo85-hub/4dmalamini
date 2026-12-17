#!/bin/bash
S=https://www.4dmalamini.com
echo "== canonical by URL"
for q in "/" "/?n=0821" "/zh/?n=0821" "/ta/?d=20261216" "/ms/?d=20261216" "/?d=20991231" "/zh/" "/4d/0821/" "/keputusan/2026-12-16/"; do
  curl -s -D /tmp/h -o /tmp/b -w "%{http_code} ttfb=%{time_starttransfer}" "$S$q" > /tmp/w
  printf "%-24s %s canon=%s alts=%s link=[%s]\n" "$q" "$(cat /tmp/w)" "$(grep -o '<link rel="canonical" href="[^"]*"' /tmp/b | cut -d'"' -f4)" "$(grep -o 'rel="alternate" hreflang' /tmp/b | wc -l)" "$(grep -i '^link:' /tmp/h | tr -d '\r' | cut -c7-)"
done
echo "== /api/live"; curl -s -o /dev/null -w "%{http_code} ttfb=%{time_starttransfer}\n" "$S/api/live"
echo "== home vs operator pages: newest draw shown"
H=$(curl -s "$S/?x=$RANDOM")
for k in M D T G N S C B H J; do printf "home %s=%s  " $k "$(grep -o "data-rs=\"$k|[0-9]*\"" <<<"$H" | head -1 | cut -d'|' -f2 | tr -d '"')"; done; echo
for p in magnum-4d-result da-ma-cai-result sports-toto-result gd-lotto-result 9-lotto-result singapore-4d-result cash-sweep-result sabah-88-4d-result sandakan-4d-result super-j3-j9-result; do
  for l in "" zh/; do
    b=$(curl -s "$S/$l$p/?x=$RANDOM"); printf "%-28s newest date in page: %s  dateModified=%s\n" "$l$p" "$(grep -o '20[0-9][0-9]-[01][0-9]-[0-3][0-9]' <<<"$b" | sort -r | head -1)" "$(grep -o '"dateModified": *"[^"]*"' <<<"$b" | head -1 | cut -d'"' -f4)"
  done
done
echo "== sitemap index"; curl -s "$S/sitemap.xml" | grep -o '<loc>[^<]*' | cut -c6- | tr '\n' ' '; echo
