import sys,re
from playwright.sync_api import sync_playwright
eng=sys.argv[1];S='https://www.4dmalamini.com';bad=ok=0
def t(n,c,x=''):
    global bad,ok
    if c:ok+=1
    else:bad+=1;print('BAD',n,x)
P=['/','/ms/','/zh/','/ta/','/keputusan/2026-12-30/','/4d/0000-0499/#0123','/magnum-4d-result/','/zh/super-j3-j9-result/2027/','/4d-statistics/','/check-4d-number/','/special-draw/','/info/','/contact/','/zh/dream/','/nope-404-test']
with sync_playwright() as p:
    b=getattr(p,eng).launch();c=b.new_context(viewport={'width':390,'height':844},has_touch=True)
    c.add_init_script("Object.defineProperty(navigator,'webdriver',{get:()=>false});window.__v=[];document.addEventListener('securitypolicyviolation',e=>__v.push(e.violatedDirective+' '+e.blockedURI))")
    hits=[];g=[]
    c.route(re.compile(r'google-analytics\.com|analytics\.google\.com|doubleclick'),lambda r:(hits.append(1),r.fulfill(status=204,body=''))[1])
    for u in P:
        q=c.new_page();er=[];q.on('pageerror',lambda e:er.append(str(e)[:150]));q.on('response',lambda r:g.append(r.status) if 'gtag/js' in r.url else None)
        r=q.goto(S+u,wait_until='load');q.mouse.wheel(0,500);q.wait_for_timeout(1500 if u in('/','/zh/') else 400)
        v=q.evaluate('__v');t('refused '+u,not v,v);t('js '+u,not er,er);t('status '+u,r.status==(404 if 'nope' in u else 200),r.status)
        h=r.headers;t('headers '+u,all(k in h for k in('content-security-policy','strict-transport-security','permissions-policy','x-content-type-options')) and ',' not in h['strict-transport-security'],h)
        if u=='/':
            t('board',q.locator('#board >> css=*').count()>20);print('err line:',repr(q.locator('#err').inner_text()))
            q.evaluate("location.hash='1234'");q.wait_for_timeout(2000);t('number check',len(q.locator('#res').first.inner_text())>20 if q.locator('#res').count() else 'n/a');v=q.evaluate('__v');t('refused after use',not v,v)
        q.close()
    print('gtag',sorted(set(g)),'analytics hits stopped here',len(hits));t('gtag',200 in g);b.close()
print(eng,'ok',ok,'bad',bad);sys.exit(bad>0)
