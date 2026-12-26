import pathlib,re,sys,urllib.request,time
from concurrent.futures import ThreadPoolExecutor
S='https://www.4dmalamini.com/'; D=pathlib.Path('/tmp/dist'); P={'en':'','ms':'ms/','zh':'zh/','ta':'ta/'}; HL={'en':'en','ms':'ms','zh':'zh-Hans','ta':'ta'}
pg=sorted(p.relative_to(D).parent.as_posix()+'/' for p in D.rglob('index.html') if re.search(r'-result(/20\d\d)?/index\.html$',p.as_posix()))
def get(u):
    for i in range(3):
        try:
            r=urllib.request.urlopen(urllib.request.Request(S+u,headers={'User-Agent':'Mozilla/5.0 site-check'}),timeout=20); return r.status,r.read().decode()
        except Exception as e: err=str(e); time.sleep(1)
    return 0,err
def one(u):
    st,h=get(u); b=(D/u/'index.html').read_text(); nav=lambda x:''.join(re.findall(r'<nav class="lng".*?</nav>',x)); nums=lambda x:re.findall(r'class="(?:mono|n)"[^>]*>([^<]+)',x)
    return u,st,h==b,bool(nav(h)) and nav(h)==nav(b),nums(h)==nums(b)
R=list(ThreadPoolExecutor(6).map(one,pg))
print('LIVE pages',len(R),'load',sum(r[1]==200 for r in R),'identical',sum(r[2] for r in R),'buttons ok',sum(r[3] for r in R),'numbers ok',sum(r[4] for r in R))
for r in R:
    if not(r[1]==200 and r[3] and r[4]): print('LIVE bad',r)
from playwright.sync_api import sync_playwright
L={'en':'EN','ms':'BM','zh':'中文','ta':'தமிழ்'}; n=0; bad=[]
with sync_playwright() as p:
    b=p.webkit.launch(); 
    for nm,o in (('phone',p.devices['iPhone 14']),('computer',dict(viewport={'width':1280,'height':900}))):
        c=b.new_context(**o); c.route('**/*',lambda r:r.continue_() if r.request.url.startswith(S) else r.abort()); g=c.new_page()
        for co in ('magnum-4d-result/','super-j3-j9-result/','sports-toto-result/2025/'):
            g.goto(S+co)
            for a in ('ms','zh','ta','en'):
                q=g.locator('.lng a',has_text=L[a]); q.tap() if nm=='phone' else q.click(); T=S+P[a]+co
                try: g.wait_for_url(T,timeout=8000)
                except Exception: pass
                n+=1
                if g.url!=T or g.evaluate('document.documentElement.lang')!=HL[a]: bad.append((nm,co,a,g.url))
    b.close()
print('LIVE presses',n,'bad',bad)
