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
key=[p for p in A if re.search(r'(sabah-sarawak|super-j3-j9|gd-lotto|9-lotto|da-ma-cai|sports-toto|sabah-88|sandakan|cash-sweep|singapore|magnum|special-draw|4d-statistics|check-4d-number)[^/]*/$',p)]+['/','/ms/','/zh/','/ta/','/keputusan/','/keputusan/2026-10-27/','/keputusan/2026-11-05/','/keputusan/2026/','/keputusan/2026/12/','/keputusan/2023/05/','/about/','/zh/about/','/dream/snake/','/ms/mimpi/','/guide/','/super-j3-j9-result/2026/','/data-policy/','/sitemap/']
P=sorted(set(key)|set(random.sample(A,120))|{a for a in A if a.startswith('/4d/')})
norm=lambda b:re.sub(rb'<script[^>]*cloudflareinsights.*?</script>|<!-- Cloudflare.*?-->',b'',b,flags=re.S).strip()
with cf.ThreadPoolExecutor(8) as x: R=dict(zip(P,x.map(get,P)))
nb=[(p,r[0]) for p,r in R.items() if r[0]!=200]; ck(not nb,'pages open',len(P),nb[:5])
df=[p for p,r in R.items() if r[0]==200 and norm(r[1])!=norm(open(D+p+'index.html','rb').read())]; ck(not df,'pages match the build byte for byte',len(P)-len(df),'of',len(P),df[:8])
for p in ('/live.json','/robots.txt','/sitemap.xml'):
    if os.path.exists(D+p): r=get(p); ck(r[0]==200 and r[1].strip()==open(D+p,'rb').read().strip(),'same file',p,r[0],len(r[1]))
for p in [os.path.relpath(f,D) for f in glob.glob(D+'/sitemap-*.xml')]:
    r=get('/'+p); ck(r[0]==200 and r[1].strip()==open(D+'/'+p,'rb').read().strip(),'sitemap file',p)
W={'/super-j3-j9-result/':['Super J3 &amp; J9 Result Today 3PM &amp; 9PM','class="fco"','since 19 Oct 2026'],'/ms/super-j3-j9-result/':['Keputusan Super J3 &amp; J9 3PM &amp; 9PM'],'/zh/gd-lotto-result/':['万字成绩 GD Lotto'],'/keputusan/2026-11-05/':['5/11/2026','Keputusan 4D hari ini · Today'],'/keputusan/2026/12/':['4D results December 2026','Nombor di bawah ialah hadiah pertama'],'/about/':['© 2026 4D']}
for p,w in W.items():
    t=get(p)[1].decode(); ck(all(x in t for x in w),'new wording live',p,[x for x in w if x not in t])
j=re.search(r'/assets/app\.\w+\.js',get('/')[1].decode())[0]; ck(b'newYear' in get(j)[1],'year switch in the live script',j)
for l in ('/','/ms/','/zh/','/ta/'):
    t=get(l)[1].decode(); d=[x for x in __import__('difflib').unified_diff(re.split(r'(?<=>)',open(D+l+'index.html').read()),re.split(r'(?<=>)',t),n=0,lineterm='')][2:]; d=[x[:140] for x in d if x[0] in '+-']; ck(len(d)<=2,'home as built, apart from the Updated time',l,d[:4])
r=get('/sitemap-operators.xml'); ck(r[1].count(b'sabah-sarawak-4d-result')>=4,'new page in the sitemap',r[0])
for p in ('/?n=1234','/?d=20261227','/zh/?n=1234','/no-such-page/'): r=get(p); print('old address',p,r[0],r[2].get('Location') or r[2].get('location'))
r=get('/api/live'); print('api/live',r[0],r[1][:500])
print('TOTAL pages live check problems',bad)
