import urllib.request,random,hashlib,re,json,glob,os,sys,concurrent.futures as cf
S='https://www.4dmalamini.com'; D='/tmp/n'; bad=0
def ck(ok,*i):
    global bad; bad+=not ok; print('ok ' if ok else 'BAD',*i,flush=True)
class NR(urllib.request.HTTPRedirectHandler):
    def redirect_request(self,*a): return None
O=urllib.request.build_opener(NR)
def get(p):
    try: r=O.open(urllib.request.Request(S+p,headers={'User-Agent':'Mozilla/5.0 site-check','Cache-Control':'no-cache'}),timeout=25); return r.status,r.read(),dict(r.headers)
    except urllib.error.HTTPError as e: return e.code,e.read(),dict(e.headers)
    except Exception as e: return 0,str(e).encode(),{}
random.seed(4); A=['/'+os.path.relpath(f,D)[:-10] for f in glob.glob(D+'/**/index.html',recursive=True)]; A=['/' if a=='/' else a for a in A]
key=[p for p in A if re.search(r'(sabah-sarawak|super-j3-j9|gd-lotto|9-lotto|da-ma-cai|sports-toto|sabah-88|sandakan|cash-sweep|singapore|magnum|special-draw|4d-statistics|check-4d-number)[^/]*/$',p)]+['/','/ms/','/zh/','/ta/','/privacy/','/ms/about/','/keputusan/','/keputusan/2026-10-27/','/keputusan/2026-11-05/','/keputusan/2026/','/keputusan/2026/12/','/keputusan/2023/05/','/about/','/zh/about/','/dream/snake/','/ms/mimpi/','/guide/','/super-j3-j9-result/2026/','/data-policy/','/sitemap/']
P=sorted(set(key)|set(random.sample(A,120))|{a for a in A if a.startswith('/4d/')})
norm=lambda b:re.sub(rb'<script[^>]*cloudflareinsights.*?</script>|<!-- Cloudflare.*?-->',b'',b,flags=re.S).strip()
with cf.ThreadPoolExecutor(8) as x: R=dict(zip(P,x.map(get,P)))
nb=[(p,r[0]) for p,r in R.items() if r[0]!=200]; ck(not nb,'pages open',len(P),nb[:5])
df=[p for p,r in R.items() if r[0]==200 and norm(r[1])!=norm(open(D+p+'index.html','rb').read())]; ck(not df,'pages match the build byte for byte',len(P)-len(df),'of',len(P),df[:8])
for p in ('/live.json','/robots.txt','/sitemap.xml'):
    if os.path.exists(D+p): r=get(p); ck(r[0]==200 and r[1].strip()==open(D+p,'rb').read().strip(),'same file',p,r[0],len(r[1]))
for p in [os.path.relpath(f,D) for f in glob.glob(D+'/sitemap-*.xml')]:
    r=get('/'+p); ck(r[0]==200 and r[1].strip()==open(D+'/'+p,'rb').read().strip(),'sitemap file',p)
YP=[p for p in A if re.search(r'-result/20\d\d/$',p)]
with cf.ThreadPoolExecutor(8) as x: Y=dict(zip(YP,x.map(get,YP)))
ck(all(r[0]==200 for r in Y.values()),'year pages open',len(YP))
no=[p for p,r in Y.items() if b'class="card op nw"' not in r[1] or r[1].index(b'class="card op nw"')>r[1].index(b'<table')]; ck(not no,'latest result on top of every year page',len(YP)-len(no),no[:4])
ds=lambda b:re.findall(rb'keputusan/(\d{4}-\d\d-\d\d)/',b[b.index(b'<table'):b.rindex(b'</table>')])
od=[p for p,r in Y.items() if ds(r[1])!=sorted(ds(r[1]),reverse=p.endswith('/2026/'))]; ck(not od,'2026 newest first, older years January first',od[:4])
ck(all('max-age=600' in (r[2].get('Cache-Control') or r[2].get('cache-control') or '') for r in Y.values()),'year pages kept 10 minutes')
G=b'if(l||navigator.webdriver||screen.width===screen.height)return'; ng=[p for p,r in R.items() if r[0]==200 and G not in r[1]]; ck(not ng,'robots not counted, on every page read',len(P)-len(ng),ng[:5])
js=get(re.search(r'/assets/app\.\w+\.js',get('/')[1].decode())[0])[1].decode(); ck('a2hs_view' in js and js.count('action_source')==3 and not re.search(r'[,{]source:',js),'visit source fix in the live script',js.count('action_source'))
for l in ('/','/ms/','/zh/','/ta/'):
    t=get(l)[1].decode(); d=[x for x in __import__('difflib').unified_diff(re.split(r'(?<=>)',open(D+l+'index.html').read()),re.split(r'(?<=>)',t),n=0,lineterm='')][2:]; d=[x[:140] for x in d if x[0] in '+-']; ck(len(d)<=2,'home as built, apart from the Updated time',l,d[:4])
r=get('/sitemap-operators.xml'); ck(r[1].count(b'sabah-sarawak-4d-result')>=4,'new page in the sitemap',r[0])
for p in ('/?n=1234','/?d=20261227','/zh/?n=1234','/no-such-page/'): r=get(p); print('old address',p,r[0],r[2].get('Location') or r[2].get('location'))
r=get('/api/live'); print('api/live',r[0],r[1][:500])
print('TOTAL pages live check problems',bad)
