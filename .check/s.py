import sys
from playwright.sync_api import sync_playwright
eng=sys.argv[1]; ok=bad=0
P=['super-j3-j9-result/','ms/super-j3-j9-result/','zh/super-j3-j9-result/','ta/super-j3-j9-result/','zh/gd-lotto-result/','magnum-4d-result/','ms/magnum-4d-result/2023/','keputusan/2026-11-05/','keputusan/2026-12-30/','keputusan/2023/05/','keputusan/','dream/snake/','ms/mimpi/','4d/6500-6999/','4d-statistics/','guide/','zh/guide/magnum-4d/','check-4d-number/','special-draw/','info/','sitemap/','privacy/','data-policy/','sabah-sarawak-4d-result/','popular-4d-numbers/']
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
             return {n:L.length,ov:document.documentElement.scrollWidth-innerWidth,h:Math.min(...L.map(a=>a.getBoundingClientRect().height)),out:L.filter(a=>a.getBoundingClientRect().right>innerWidth+1).length,
             foot:F?F.getBoundingClientRect().top>=f.getBoundingClientRect().bottom-1:true,href:L.map(a=>a.getAttribute('href')),font:L[0]&&getComputedStyle(L[0]).fontSize}}""")
            t(d['n']==10,f'{u} links {d["n"]}'); t(d['ov']<=0,f'{u} {w} overflow {d["ov"]}'); t(d['h']>=39.5,f'{u} {w} tap {d["h"]}'); t(d['out']==0,f'{u} {w} out'); t(d['foot'],f'{u} {w} footer order'); t(not er,f'{u} {er}')
            if w==360:
                for h in d['href']:
                    t(c.request.get('http://localhost:8102'+h).status==200,h)
            if w==430 and eng=='webkit' or w==1280 and eng=='chromium':
                nm={'ms/super-j3-j9-result/':'j3','keputusan/2026-11-05/':'date','guide/':'guide'}.get(u)
                if nm:
                    pg.screenshot(path=f'shots/{nm}-top-{w}.jpg',type='jpeg',quality=60)
                    pg.evaluate("document.querySelector('.fco').scrollIntoView({block:'center'})"); pg.wait_for_timeout(200)
                    pg.screenshot(path=f'shots/{nm}-foot-{w}.jpg',type='jpeg',quality=60)
            pg.close()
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
