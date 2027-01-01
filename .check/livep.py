from playwright.sync_api import sync_playwright
import sys,re
en=sys.argv[1]; S='https://www.4dmalamini.com'; bad=0
def ck(ok,*i):
    global bad; bad+=not ok; print('ok ' if ok else 'BAD',en,*i,flush=True)
V="()=>[...document.querySelectorAll('#board .rc')].filter(e=>{const r=e.getBoundingClientRect();return r.bottom>220&&r.top<innerHeight-120}).filter(e=>e.firstElementChild.checkVisibility({contentVisibilityAuto:true})===false).map(e=>e.id)"
with sync_playwright() as p:
    b=getattr(p,en).launch(); dv=p.devices['iPhone 14' if en=='webkit' else 'Pixel 7']
    c=b.new_context(**dv,service_workers='block',timezone_id='Asia/Kuala_Lumpur'); c.route(re.compile('google|gtag|doubleclick'),lambda r:r.abort())
    for path in ('/','/ms/','/zh/','/ta/'):
        g=c.new_page(); er=[]; g.on('pageerror',lambda e:er.append(str(e))); g.goto(S+path); g.wait_for_timeout(3500); u=g.evaluate(V)
        lab=g.locator('#rdlabel').inner_text(); a=g.locator('#board .slip .s3 a[href]:visible').first; v=a.inner_text()
        if path=='/': g.screenshot(path=f'shots/live-{en}-home.jpg',type='jpeg',quality=55); print('   ',en,lab,g.locator('#board .rc').first.inner_text()[:160].replace('\n',' | '))
        ev=g.evaluate("()=>(window.dataLayer||[]).map(a=>Array.from(a)).filter(a=>a[0]==='event').map(a=>[a[1],a[2]||{}])"); ck(any(e[0]=='result_view' and e[1].get('action_source')=='load' for e in ev) and not any('source' in e[1] for e in ev),'visit source kept',path,[e[0] for e in ev])
        ck(g.evaluate("()=>{const h=document.querySelector('#hsa');return h.previousElementSibling.classList.contains('stage')&&(%s?!h.hidden:true)}"%('true' if en=='webkit' else 'false')),'phone screen card after the results',path)
        a.tap(); g.wait_for_timeout(2500); U=g.evaluate('location.pathname+location.hash'); q=g.locator('#q').input_value()
        ck(U==path+'#'+v and q==v and not er and not u,'tap checks the number here',path,U,'undrawn',u,'errors',er[:2])
        g.reload(); g.wait_for_timeout(2000); ck(g.evaluate('document.documentElement.lang')[:2]==(path.strip('/') or 'en') and g.locator('#q').input_value()==v,'reload keeps number and language',path); g.close()
    g=c.new_page()
    for u in [l+s for s in ('sabah-sarawak-4d-result/','sabah-88-4d-result/','singapore-4d-result/','special-draw/','4d-statistics/','check-4d-number/') for l in ('','ms/','zh/','ta/')]+['keputusan/','magnum-4d-result/2026/','zh/magnum-4d-result/2026/','ms/super-j3-j9-result/2026/','ta/sabah-88-4d-result/2025/','keputusan/2026-11-05/','keputusan/2026/12/','about/','guide/','4d/6500-6999/','dream/snake/']+[l+'super-j3-j9-result/' for l in ('','ms/','zh/','ta/')]:
        r=g.goto(S+'/'+u); g.wait_for_timeout(250); w=g.evaluate('[document.documentElement.scrollWidth,innerWidth,[...document.images].filter(x=>x.complete&&!x.naturalWidth).length]'); ok=r.status==200 and w[0]<=w[1] and not w[2]; ck(ok,'page fits',u,w)
        if u=='magnum-4d-result/2026/': g.screenshot(path=f'shots/live-{en}-region.jpg',type='jpeg',quality=55)
    if en=='chromium':
        for path in ('/','/super-j3-j9-result/'):
            c2=b.new_context(**dv,service_workers='block'); c2.route(re.compile('google|gtag|doubleclick'),lambda r:r.abort()); g=c2.new_page(); g.add_init_script('window.__c=0;window.__l=0;new PerformanceObserver(l=>{for(const e of l.getEntries())if(!e.hadRecentInput)window.__c+=e.value}).observe({type:"layout-shift",buffered:true});new PerformanceObserver(l=>{for(const e of l.getEntries())window.__l=e.startTime}).observe({type:"largest-contentful-paint",buffered:true})'); g.goto(S+path); g.wait_for_timeout(4000); print('LIVE SPEED',path,g.evaluate('[window.__c,Math.round(window.__l)]')); c2.close()
    print('TOTAL',en,'live browser problems',bad); b.close()
