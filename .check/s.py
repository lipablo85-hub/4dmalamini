import sys,json
from playwright.sync_api import sync_playwright
eng=sys.argv[1]; ok=bad=0
def t(c,m):
    global ok,bad
    if c: ok+=1
    else: bad+=1; print('BAD',eng,m)
IOS='Mozilla/5.0 (iPhone; CPU iPhone OS 18_5 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.5 Mobile/15E148 Safari/604.1'
OV="()=>document.documentElement.scrollWidth-innerWidth"
EV="()=>(window.dataLayer||[]).map(a=>Array.from(a)).filter(a=>a[0]==='event').map(a=>[a[1],a[2]||{}])"
CLS="new PerformanceObserver(l=>{for(const e of l.getEntries())if(!e.hadRecentInput)window.__c=(window.__c||0)+e.value}).observe({type:'layout-shift',buffered:true})"
SL=['magnum-4d-result','da-ma-cai-result','sports-toto-result','gd-lotto-result','9-lotto-result','singapore-4d-result','cash-sweep-result','sabah-88-4d-result','sandakan-4d-result','super-j3-j9-result']
with sync_playwright() as p:
    b=getattr(p,eng).launch()
    # home: position, layout shift, errors, events
    for port,nm in ((8101,'live'),(8102,'new')):
        for l in ('','ms/','zh/','ta/'):
            c=b.new_context(viewport={'width':390,'height':844},user_agent=IOS,has_touch=True,**({'is_mobile':True} if eng=='chromium' else {}),device_scale_factor=2)
            pg=c.new_page(); er=[]; pg.on('pageerror',lambda e:er.append(str(e)))
            if eng=='chromium': pg.add_init_script(CLS)
            pg.goto(f'http://localhost:{port}/{l}'); pg.wait_for_timeout(2500)
            r=pg.evaluate("()=>{const h=document.querySelector('#hsa');return [h.hidden,Math.round(h.getBoundingClientRect().top+scrollY),document.documentElement.scrollHeight,document.querySelectorAll('#board .rc').length,window.__c||0]}")
            ev=pg.evaluate(EV); print(eng,nm,'/'+l,'card hidden,top,page height,results,shift',r)
            t(not er,f'{nm} {l} js {er[:2]}'); t(r[3]==11,f'{nm} {l} cards {r[3]}'); t(pg.evaluate(OV)<=0,f'{nm} {l} wide')
            if nm=='new':
                t(not any('source' in e[1] for e in ev),f'source left {ev}'); t(any(e[0]=='result_view' and e[1].get('action_source')=='load' for e in ev),f'no result_view {ev}')
                t(not r[0],'card not shown on iPhone'); t(not any(e[0]=='a2hs_view' for e in ev),'a2hs_view too early')
                pg.evaluate("()=>document.querySelector('#hsa').scrollIntoView({block:'center'})"); pg.wait_for_timeout(500)
                t(any(e[0]=='a2hs_view' for e in pg.evaluate(EV)),'a2hs_view missing')
                if l in('','zh/'): pg.screenshot(path=f'shots/{eng}-home-{l.strip("/") or "en"}.jpg',type='jpeg',quality=60)
                pg.click('#hsb'); pg.wait_for_timeout(200); t(pg.locator('.hss').count()==1,'steps missing'); pg.click('.hss button'); t(pg.evaluate("()=>document.querySelector('#hsa').hidden"),'card stays after Got it')
                pg.evaluate("()=>document.querySelector('#tab-check').click()"); pg.wait_for_timeout(200); pg.fill('#q','1234'); pg.wait_for_timeout(300)
                e2=pg.evaluate(EV); t(any(e[0]=='historical_result_search' and e[1].get('action_source')=='typed' for e in e2),'no typed search'); t(not any('source' in e[1] for e in e2),'source left 2')
            c.close()
    # Analytics loader
    for path in ('','magnum-4d-result/2026/','keputusan/2026-12-27/','about/'):
        for nm,scr,wd,want in (('phone',(390,844),0,1),('robot',(1600,1600),0,0),('test browser',(390,844),1,0)):
            c=b.new_context(viewport={'width':scr[0],'height':scr[1]},screen={'width':scr[0],'height':scr[1]})
            pg=c.new_page(); hit=[]
            pg.route('**/gtag/js*',lambda r:(hit.append(1),r.fulfill(status=200,content_type='text/javascript',body='')))
            if not wd: pg.add_init_script("Object.defineProperty(Navigator.prototype,'webdriver',{get:()=>false})")
            pg.goto(f'http://localhost:8102/{path}'); pg.wait_for_timeout(600); pg.mouse.wheel(0,300); pg.keyboard.press('Shift'); pg.wait_for_timeout(5000)
            sc=pg.evaluate('()=>[screen.width,screen.height]'); t(bool(hit)==bool(want),f'loader /{path} {nm} {sc} hits {len(hit)}'); c.close()
    # year pages
    for w in (360,390,820,1280):
        pg=b.new_page(viewport={'width':w,'height':844})
        for l in ('','ms/','zh/','ta/'):
            for s in SL:
                for y in ('2026','2025') if s not in('super-j3-j9-result','9-lotto-result') else ('2026',):
                    if w not in(360,390) and l: continue
                    u=f'{l}{s}/{y}/'; r=pg.goto(f'http://localhost:8102/{u}'); t(r.status==200,u)
                    t(pg.evaluate(OV)<=0,f'wide {w} {u}')
                    q=pg.evaluate("()=>{const T=[...document.querySelectorAll('table')],f=[...document.querySelectorAll('table a[href*=\"keputusan/\"]')].map(a=>a.getAttribute('href').match(/\\d{4}-\\d\\d-\\d\\d/)[0]);const n=document.querySelector('.nw');return [f[0],f[f.length-1],f.length,n&&n.getBoundingClientRect().bottom,document.querySelectorAll('.nw .top3 a').length]}")
                    t((q[0]>=q[1]) if y=='2026' else (q[0]<=q[1]),f'order {u} {q}'); t(q[4] in(3,6),f'top3 {u} {q}')
                    if w==390 and not l and s in('magnum-4d-result','super-j3-j9-result'): print(eng,u,q)
        pg.close()
    pg=b.new_page(viewport={'width':390,'height':844},device_scale_factor=2)
    for port,nm in ((8101,'live'),(8102,'new')):
        pg.goto(f'http://localhost:{port}/magnum-4d-result/2026/'); pg.wait_for_timeout(500); pg.screenshot(path=f'shots/{eng}-year-{nm}.jpg',type='jpeg',quality=60)
print('DONE',eng,'ok',ok,'bad',bad)
