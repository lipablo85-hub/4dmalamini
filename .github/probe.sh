for u in / /zh/ /ms/ /ta/; do
 h=$(curl -s -A "Mozilla/5.0 (iPhone; CPU iPhone OS 18_0 like Mac OS X)" "https://www.4dmalamini.com$u?nc=$RANDOM")
 echo "$u xmas_block=$(echo "$h" | grep -c 'id="xmas"') ny_block=$(echo "$h" | grep -c 'id="ny"') cache=$(curl -sI "https://www.4dmalamini.com$u" | grep -i '^cache-control' | tr -d '\r')"
done
