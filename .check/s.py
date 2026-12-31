import sys
from playwright.sync_api import sync_playwright
eng=sys.argv[1]; ok=bad=0
P=['about/','keputusan/2026/12/','keputusan/2026/','super-j3-j9-result/','ms/super-j3-j9-result/','zh/super-j3-j9-result/','ta/super-j3-j9-result/','zh/gd-lotto-result/','magnum-4d-result/','ms/magnum-4d-result/2023/','keputusan/2026-11-05/','keputusan/2026-12-30/','keputusan/2023/05/','keputusan/','dream/snake/','ms/mimpi/','4d/6500-6999/','4d-statistics/','guide/','zh/guide/magnum-4d/','check-4d-number/','special-draw/','info/','sitemap/','privacy/','data-policy/','sabah-sarawak-4d-result/','popular-4d-numbers/']
def t(c,m):
    global ok,bad
    if c: ok+=1
    else: bad+=1; print('BAD',eng,m)
with sync_playwright() as p:
    b=getattr(p,eng).launch()
    for w in (360,430,1280):
        c=b.new_context(viewport={'width':w,'height':780},device_scale_factor=2 if w<1000 else 1)
        c.route('**/*',lambda r: r.abort() if 'google' in r.request.url else r.continue_())
        for u in P:
            pg=c.new_page(); er=[]; pg.on('pageerror',lambda e:er.append(str(e)))
            r=pg.goto('http://localhost:8102/'+u); pg.wait_for_timeout(250)
            t(r.status==200,f'{u} status {r.status}')
            d=pg.evaluate("""()=>{const f=document.querySelector('.fco');const L=f?[...f.querySelectorAll('a')]:[];const F=document.querySelector('footer');
             return {n:L.length,ov:document.documentElement.scrollWidth-innerWidth,h:L.length?Math.min(...L.map(a=>a.getBoundingClientRect().height)):99,out:L.filter(a=>a.getBoundingClientRect().right>innerWidth+1).length,
             foot:F&&f?F.getBoundingClientRect().top>=f.getBoundingClientRect().bottom-1:true,href:L.map(a=>a.getAttribute('href')),font:L[0]&&getComputedStyle(L[0]).fontSize}}""")
            t(d['n']==(0 if 'about' in u else 10),f'{u} links {d["n"]}'); t(d['ov']<=0,f'{u} {w} overflow {d["ov"]}'); t(d['h']>=39.5,f'{u} {w} tap {d["h"]}'); t(d['out']==0,f'{u} {w} out'); t(d['foot'],f'{u} {w} footer order'); t(not er,f'{u} {er}')
            if w==360:
                for h in d['href']:
                    t(c.request.get('http://localhost:8102'+h).status==200,h)
            if w==430 and eng=='webkit' or w==1280 and eng=='chromium':
                nm={'keputusan/2026/12/':'month','about/':'about'}.get(u)
                if nm:
                    pg.screenshot(path=f'shots/{nm}-top-{w}.jpg',type='jpeg',quality=60)
                    pg.evaluate("document.querySelector('.fco,footer').scrollIntoView({block:'center'})"); pg.wait_for_timeout(200)
                    pg.screenshot(path=f'shots/{nm}-foot-{w}.jpg',type='jpeg',quality=60)
            pg.close()
        c.close()
    # home pages: same text as the live build, no errors; then a page left open into 1 January
    import re
    for u in ('','ms/','zh/','ta/'):
        T=[]
        for port in (8101,8102):
            c=b.new_context(viewport={'width':390,'height':844}); pg=c.new_page(); er=[]; pg.on('pageerror',lambda e:er.append(str(e)))
            c.route('**/*',lambda r: r.abort() if 'google' in r.request.url else r.fulfill(status=404,body='') if '/api/' in r.request.url else r.continue_())
            pg.goto(f'http://localhost:{port}/{u}'); pg.wait_for_timeout(1500)
            T.append(re.sub(r'\d{1,2}[:.]\d{2}(:\d{2})?|\d+ ?(am|pm|s|m|h)\b','#',pg.evaluate('document.body.innerText'))); t(not er,f'home {u} {port} {er}')
            t(pg.evaluate('document.documentElement.scrollWidth<=innerWidth'),f'home {u} {port} wide'); c.close()
        A,B=[x.splitlines() for x in T]; diff=[(x,y) for x,y in zip(A,B) if x!=y]
        t(len(A)==len(B) and len(diff)<=2,f'home {u} text differs {len(A)} {len(B)} {diff[:4]}'); print('home',u,'lines',len(A),'diff',diff[:3])
    D1=open('.check/fix/live-d1.json').read(); c=b.new_context(viewport={'width':390,'height':844},timezone_id='Asia/Kuala_Lumpur'); pg=c.new_page(); er=[]; pg.on('pageerror',lambda e:er.append(str(e))); new=[0]
    def rt(r):
        q=r.request.url
        if 'google' in q: r.abort()
        elif '/api/' in q: r.fulfill(status=404,body='')
        elif 'live.json' in q and new[0]: r.fulfill(status=200,content_type='application/json',body=D1)
        else: r.continue_()
    c.route('**/*',rt)
    try:
        pg.clock.install(time='2026-12-31T23:50:00+08:00'); pg.goto('http://localhost:8102/'); pg.clock.run_for(3000); new[0]=1
        pg.clock.fast_forward('22:00:00'); pg.evaluate("document.dispatchEvent(new Event('visibilitychange'))"); pg.clock.run_for(5000); pg.wait_for_timeout(800); pg.clock.run_for(3000)
        x=pg.evaluate('document.querySelector("#board").innerText'); t('2027' in x,'open page over New Year shows no 2027: '+x[:200]); t(not er,'newyear '+str(er)); print('newyear',eng,x[:160].replace('\n',' | '))
    except Exception as e: t(False,'newyear test '+str(e)[:300])
    c.close()
    # speed on a slow phone line, old build and new
    if eng=='chromium':
        for port in (8101,8102):
            for u in ('ms/super-j3-j9-result/','keputusan/2026-11-05/'):
                c=b.new_context(viewport={'width':390,'height':780},device_scale_factor=2); pg=c.new_page(); s=c.new_cdp_session(pg)
                c.route('**/*',lambda r: r.abort() if 'google' in r.request.url else r.continue_())
                s.send('Network.emulateNetworkConditions',{'offline':False,'latency':150,'downloadThroughput':200000,'uploadThroughput':90000}); s.send('Emulation.setCPUThrottlingRate',{'rate':4})
                pg.add_init_script("window.L=0;window.C=0;new PerformanceObserver(l=>l.getEntries().forEach(e=>L=e.startTime)).observe({type:'largest-contentful-paint',buffered:true});new PerformanceObserver(l=>l.getEntries().forEach(e=>{if(!e.hadRecentInput)C+=e.value})).observe({type:'layout-shift',buffered:true})")
                pg.goto(f'http://localhost:{port}/{u}'); pg.wait_for_timeout(1500); print(port,u,pg.evaluate("[Math.round(L),+C.toFixed(4)]")); c.close()
    b.close()
print(eng,'ok',ok,'bad',bad)
