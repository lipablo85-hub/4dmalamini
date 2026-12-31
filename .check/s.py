from playwright.sync_api import sync_playwright
import sys,os,re,datetime as D
en=sys.argv[1]; O,N='http://localhost:8101','http://localhost:8102'; bad=0; os.makedirs('shots',exist_ok=True)
def ck(ok,*i):
    global bad; bad+=not ok; print('ok ' if ok else 'BAD',en,*i,flush=True)
FIT='''()=>{const w=document.documentElement.clientWidth,o=[...document.querySelectorAll('.sdp *')].filter(e=>{const r=e.getBoundingClientRect();return r.width&&(r.right>w+1||r.left<-1)}).length;
 const t=document.querySelector('.yp'),c=t.parentElement.getBoundingClientRect(),r=t.getBoundingClientRect(),cs=[...t.querySelectorAll('i')].filter(e=>e.scrollWidth>e.clientWidth+1).length;
 return[w,document.documentElement.scrollWidth,o,r.right<=c.right+1,cs,t.rows.length,[...t.rows].every(r=>r.cells.length===13)]}'''
CLS='''new PerformanceObserver(l=>{for(const e of l.getEntries())if(!e.hadRecentInput)window.__c=(window.__c||0)+e.value}).observe({type:'layout-shift',buffered:true})'''
with sync_playwright() as p:
    b=getattr(p,en).launch(); dev=p.devices['iPhone 14' if en=='webkit' else 'Pixel 7']
    def new(w=None,at=None,js=True):
        d=dict(dev)
        if w: d['viewport']={'width':w,'height':740}
        c=b.new_context(**d,java_script_enabled=js,service_workers='block',timezone_id='Asia/Kuala_Lumpur')
        c.route('**/*',lambda r:r.fulfill(status=404,body='{}') if '/api/live' in r.request.url else (r.continue_() if r.request.url.startswith((O,N)) else r.abort()))
        g=c.new_page(); g.on('pageerror',lambda e:ck(False,'script error',str(e)))
        if at: g.clock.install(time=at)
        if en=='chromium': g.add_init_script(CLS)
        return c,g
    for l in ('/','/ms/','/zh/','/ta/'):
        for w in (320,360,390,430):
            c,g=new(w); g.goto(N+l+'special-draw/'); g.wait_for_timeout(300); f=g.evaluate(FIT)
            ck(f[1]<=f[0] and f[2]==0 and f[3] and f[4]==0 and f[5]==6 and f[6],'fits',l,w,f,*([] if f[2]==0 else g.evaluate("()=>[...document.querySelectorAll('.sdp *')].filter(e=>{const r=e.getBoundingClientRect();return r.right>innerWidth+1}).slice(0,6).map(e=>e.tagName+'.'+e.className+':'+e.textContent.slice(0,40)+Math.round(e.getBoundingClientRect().right))")))
            if w==390:
                g.screenshot(path=f'shots/{en[0]}{l.strip("/") or "en"}.jpg',type='jpeg',quality=60,clip={'x':0,'y':0,'width':390,'height':1500},full_page=True)
                if en=='chromium': ck(g.evaluate('window.__c||0')<.01,'nothing jumps',l,g.evaluate('window.__c||0'))
                n=g.locator('.lng a').count(); ck(n==4,'language buttons',n)
                s=g.locator('summary').nth(4); s.scroll_into_view_if_needed(); s.tap(); g.wait_for_timeout(150); ck('2027' in g.locator('details[open]').first.inner_text(),'question opens',g.locator('details[open]').first.inner_text()[:90])
                a=g.locator('td a.ok').first; h=a.get_attribute('href'); a.tap(); g.wait_for_timeout(600); ck(g.url==N+h,'date opens its results',g.url)
            c.close()
    for at,want in (('2026-12-31T12:00:00+08:00','26 days'),('2027-01-25T12:00:00+08:00','Tomorrow'),('2027-01-26T12:00:00+08:00','Today')):
        c,g=new(at=at); g.goto(N+'/special-draw/'); g.wait_for_timeout(200); t=g.locator('[data-sd]').inner_text(); ck(want in t,'countdown on',at,t); c.close()
    c,g=new(js=False); g.goto(N+'/special-draw/'); ck('26 Jan 2027' in g.locator('.nx').inner_text(),'works without script'); T=g.locator('.sdp').inner_text(); ck('2 Feb 2027' in T and '9 Feb 2027' in T and 'Listed by Cash Sweep' in T and 'not yet on Magnum' in T,'both February dates and their source'); c.close()
    # the home page: same look as live, the new link line, and 26 Jan 2027 treated as a draw night
    for l in ('/','/ms/','/zh/','/ta/'):
        r=[]
        for B in (O,N):
            c,g=new(); g.goto(B+l); g.wait_for_load_state('networkidle'); g.wait_for_timeout(4000); r.append(g.evaluate("()=>[...document.querySelectorAll('#board .slip a')].map(e=>{const q=e.getBoundingClientRect();return[e.textContent,q.x|0,(q.y+scrollY)|0].join()}).join('|')"))
            if B==N: t=g.evaluate("()=>[...document.querySelectorAll('a')].filter(a=>/special-draw/.test(a.href)&&/2027/.test(a.textContent)).map(a=>a.textContent)"); ck(len(t)==1,'link line',l,t)
            c.close()
        ck(r[0]==r[1] and len(r[0])>2000,'home cards same as live',l,len(r[0]),[(x,y) for x,y in zip(r[0].split('|'),r[1].split('|')) if x!=y][:5])
    for day,nx in (('2027-01-26',1),('2027-02-02',1),('2027-02-09',1),('2027-02-16',0)):
      for B,nm in ((O,'live'),(N,'test copy')):
        if B==O and day!='2027-02-02': continue
        c,g=new(at=day+'T18:58:00+08:00'); g.goto(B+'/'); g.clock.run_for(4000); g.wait_for_timeout(1200)
        t=g.evaluate("()=>[(document.querySelector('#spd')||{}).hidden,(document.querySelector('#spd')||{}).innerText,document.querySelector('#upd').innerText,document.querySelectorAll('.rc.wait').length]+''"); w=g.evaluate("()=>[...document.querySelectorAll('.rc.wait')].map(e=>e.id).join()"); print('NIGHT',nm,day,t.replace('\n',' '),w)
        big=all(k in w for k in ('rc-M','rc-T','rc-D','rc-C','rc-B','rc-H'))
        if B==N: ck(big==bool(nx),'six companies waiting' if nx else 'ordinary Tuesday, six not waiting',day); g.screenshot(path=f'shots/{en[0]}{day}.jpg',type='jpeg',quality=50) if nx and day>'2027-02' and en=='webkit' else None
        c.close()
    b.close()
print('TOTAL BAD',en,bad); sys.exit(bad>0)
