#!/bin/bash
S=https://www.4dmalamini.com
GB="Mozilla/5.0 (Linux; Android 6.0.1; Nexus 5X Build/MMB29P) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0.0.0 Mobile Safari/537.36 (compatible; Googlebot/2.1; +http://www.google.com/bot.html)"
UA="Mozilla/5.0 (Linux; Android 14; Pixel 8) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0 Mobile Safari/537.36"
P="/ /ms/ /zh/ /ta/ /4d/0821/ /4d/1234/ /4d/9999/ /keputusan/2026-11-05/ /keputusan/2023-02-12/ /keputusan/2026/ /magnum-4d-result/ /magnum-4d-result/2025/ /zh/magnum-4d-result/ /dream/snake/ /ms/mimpi/ular/ /info/ /guide/magnum-4d/ /sitemap/ /robots.txt /sitemap.xml /sitemap-numbers.xml /sitemap-results.xml"
echo "== status / time / x-robots / cache (normal UA, then Googlebot UA)"
for p in $P; do
  for a in "$UA" "$GB"; do
    curl -s -o /dev/null -D /tmp/h -w "%{http_code} ttfb=%{time_starttransfer}s size=%{size_download}" -A "$a" "$S$p" > /tmp/w
    printf "%-28s %s %s xr=[%s] cf=[%s]\n" "$p" "$( [ "$a" = "$GB" ] && echo GB || echo UA)" "$(cat /tmp/w)" "$(grep -i '^x-robots-tag' /tmp/h | tr -d '\r' | cut -d' ' -f2-)" "$(grep -i '^cf-cache-status' /tmp/h | tr -d '\r' | cut -d' ' -f2-)"
  done
done
echo "== redirects"
for u in http://4dmalamini.com/ https://4dmalamini.com/ http://www.4dmalamini.com/ https://4dmalamini.com/4d/0821/ http://www.4dmalamini.com/keputusan/2026-11-05/ https://www.4dmalamini.com/4d/0821 https://www.4dmalamini.com/4d/0821/index.html https://www.4dmalamini.com/index.html https://4dmalamini.pages.dev/ https://4d-tonight.pages.dev/ https://4dmalamini.pages.dev/4d/0821/ https://4d-tonight.netlify.app/ https://www.4dmalamini.com/nope-404/; do
  curl -s -o /dev/null -D /tmp/h -w "%{http_code} -> %{redirect_url}" -A "$UA" "$u" > /tmp/w
  printf "%-50s %s xr=[%s]\n" "$u" "$(cat /tmp/w)" "$(grep -i '^x-robots-tag' /tmp/h | tr -d '\r' | cut -d' ' -f2-)"
done
echo "== burst: 40 quick Googlebot-UA requests to number pages (429 check)"
codes=""; for i in $(seq 1000 1039); do codes="$codes $(curl -s -o /dev/null -w '%{http_code}' -A "$GB" "$S/4d/$i/")"; done; echo "$codes" | tr ' ' '\n' | sort | uniq -c
echo "== rendered content check (raw HTML, no JS)"
curl -s -A "$GB" "$S/" | grep -o 'class="rc slip k-M"' | head -1
curl -s -A "$GB" "$S/4d/0821/" | grep -o '<h1[^>]*>[^<]*' | head -1
curl -s -A "$GB" "$S/keputusan/2026-11-05/" | grep -c '<td\|class="n"\|data-n'
