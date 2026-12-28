import urllib.request,re,csv,json
B='https://www.4dmalamini.com/'
def get(p):
    r=urllib.request.Request(B+p,headers={'User-Agent':'Mozilla/5.0 (X11; Linux x86_64) Chrome/130','Cache-Control':'no-cache'})
    return urllib.request.urlopen(r,timeout=20).read().decode()
P=['live.json','keputusan/2026-12-28/','keputusan/2026-12-27/','4d/5309/','4d/2232/']+[l+x for l in('','ms/','zh/','ta/') for x in('','gd-lotto-result/','magnum-4d-result/','sports-toto-result/')]
last={}
for r in csv.DictReader(open('malaysia_4d_draws_2021-2026.csv',encoding='utf-8-sig')): last[r['operator']]=r
for p in P:
    a=get(p); b=open('dist/'+p+('index.html' if p.endswith('/') or not p else ''),encoding='utf-8').read()
    t=lambda s:re.sub(r'\d{1,2}:\d\d ?([ap]m|PG|PTG|ptg|pg|mlm)?','',s)
    miss=[(o,r[k]) for o,r in last.items() for k in('first','second','third') if r[k] not in a] if p in('','ms/','zh/','ta/') else []
    print('LIVE','/'+p,'same' if a==b else 'same but the clock' if t(a)==t(b) else 'DIFF', 'missing '+str(miss) if miss else '')
print('OPS',{o:(r['date'],r['first'],r['second'],r['third']) for o,r in last.items()})
