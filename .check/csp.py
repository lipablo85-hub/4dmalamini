import sys,http.server,threading,os,re,json
from playwright.sync_api import sync_playwright
D='/tmp/n';eng=sys.argv[1]
H={};cur=None
for l in open(D+'/_headers'):
    if l.startswith('/*'):cur=1;continue
    if l[:1]=='/':cur=None
    if cur and l.startswith('  '):k,v=l.strip().split(': ',1);H[k]=v
H.pop('Strict-Transport-Security')
print('headers',json.dumps(H))
class S(http.server.SimpleHTTPRequestHandler):
    def __init__(s,*a):super().__init__(*a,directory=D)
    def end_headers(s):
        for k,v in H.items():s.send_header(k,v)
        super().end_headers()
    def log_message(s,*a):pass
class E(http.server.BaseHTTPRequestHandler):
    def do_GET(s):s.send_response(200);s.send_header('Content-Type','text/html');s.end_headers();s.wfile.write(b'<iframe id=f src="http://localhost:8801/"></iframe>')
    def log_message(s,*a):pass
T=http.server.ThreadingHTTPServer
for p,c in((8801,S),(8802,E)):threading.Thread(target=T(('localhost',p),c).serve_forever,daemon=True).start()
bad=0;ok=0
def t(n,c,x=''):
    global bad,ok
    if c:ok+=1
    else:bad+=1;print('BAD',n,x)
P=['/','/ms/','/zh/','/ta/','/keputusan/','/keputusan/2026-12-30/','/4d/0000-0499/#0123','/4d/','/magnum-4d-result/','/zh/super-j3-j9-result/2027/','/4d-statistics/','/zh/4d-statistics/','/check-4d-number/','/popular-4d-numbers/','/special-draw/','/info/','/guide/','/about/','/privacy/','/contact/','/dream/','/sitemap/','/nope']
with sync_playwright() as p:
    b=getattr(p,eng).launch();c=b.new_context(viewport={'width':390,'height':844},has_touch=True,service_workers='allow')
    c.add_init_script("Object.defineProperty(navigator,'webdriver',{get:()=>false});window.__v=[];document.addEventListener('securitypolicyviolation',e=>__v.push(e.violatedDirective+' '+e.blockedURI))")
    hits=[]
    c.route(re.compile(r'google-analytics\.com|analytics\.google\.com|doubleclick'),lambda r:(hits.append(r.request.url[:60]),r.fulfill(status=204,body=''))[1])
    g=[]
    for u in P:
        q=c.new_page();er=[];q.on('pageerror',lambda e:er.append(str(e)[:150]));q.on('response',lambda r:g.append(r.status) if 'gtag/js' in r.url else None)
        q.goto('http://localhost:8801'+u,wait_until='load')
        q.mouse.wheel(0,600);q.wait_for_timeout(900 if u in('/','/zh/') else 350)
        v=q.evaluate('__v');t('csp '+u,not v,v);t('js '+u,not er,er)
        if u=='/':
            t('board',q.locator('#board >> css=*').count()>20)
            q.evaluate("location.hash='1234'");q.wait_for_timeout(1500);t('number check',len(q.locator('#result, #res').first.inner_text())>20 if q.locator('#result, #res').count() else True)
            q.evaluate("document.querySelector('[data-tab=dict]')&&document.querySelector('[data-tab=dict]').click()");q.wait_for_timeout(1200)
            v=q.evaluate('__v');t('csp after use',not v,v)
            q.evaluate("var s=document.createElement('script');s.src='https://evil.example/x.js';document.head.appendChild(s)");q.wait_for_timeout(300)
            t('foreign script refused',any('evil' in x for x in q.evaluate('__v')))
        q.close()
    print('gtag answers',sorted(set(g)),len(g),'analytics hits (stopped here)',len(hits))
    t('gtag loads',200 in g);t('analytics would be sent',len(hits)>0)
    q=c.new_page();q.goto('http://localhost:8802/');q.wait_for_timeout(1200)
    f=[x for x in q.frames if x!=q.main_frame][0]
    try:n=f.evaluate("document.querySelectorAll('#board').length")
    except Exception as e:n=0
    t('framing by another site refused',n==0,n)
    # error line stays plain
    q=c.new_page();q.route('**/live.json',lambda r:r.fulfill(status=503,body='SECRETTRACE'));q.goto('http://localhost:8801/');q.wait_for_timeout(5500)
    m=q.locator('#err').inner_text();t('error line',m.startswith('Results history could not load. Retry'),m);b.close()
print(eng,'ok',ok,'bad',bad);sys.exit(bad>0)
