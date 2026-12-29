from playwright.sync_api import sync_playwright
import sys,json,os,re
en,part=sys.argv[1],sys.argv[2]; O,N='http://localhost:8101','http://localhost:8102'; bad=[]; n=0; os.makedirs('shots',exist_ok=True)
def ck(ok,*i):
    global n; n+=1; print('ok ' if ok else 'BAD',en,*i,flush=True)
    if not ok: bad.append(i)
SNAP='''()=>[...document.querySelectorAll('#board .slip .s3>*,#board .slip .s5>*,#freq>*')].map(e=>{const r=e.getBoundingClientRect(),c=getComputedStyle(e),g=document.createRange();g.selectNodeContents(e);const q=g.getBoundingClientRect(),R=x=>Math.round(x);return[e.textContent,R(r.x),R(r.y+scrollY),R(r.width),R(r.height),R(q.x),R(q.y+scrollY),c.color,c.backgroundColor,c.fontSize,c.fontWeight,c.textDecorationLine,c.borderLeftWidth,c.borderBottomWidth,c.boxShadow].join('|')})'''
ST='''()=>({u:location.pathname+location.hash,q:(document.querySelector('#q')||{}).value,check:!(document.querySelector('#p-check')||{hidden:1}).hidden,txt:(document.querySelector('#p-check')||{innerText:''}).innerText.length})'''
with sync_playwright() as p:
    b=getattr(p,en).launch(); dev=p.devices['iPhone 14' if en=='webkit' else 'Pixel 7']
    def new(js=True,ls=None,live=None,at=None,**k):
        c=b.new_context(**{**dev,**k},java_script_enabled=js,service_workers='block',timezone_id='Asia/Kuala_Lumpur'); st={'live':live}
        def rt(r):
            u=r.request.url
            if '/api/live' in u: r.fulfill(status=200 if st['live'] else 404,content_type='application/json',body=json.dumps(st['live'] or {}))
            elif u.startswith((O,N)): r.continue_()
            else: r.abort()
        c.route('**/*',rt); g=c.new_page(); g.on('pageerror',lambda e:bad.append(('js error',str(e)))); g.st=st
        if ls: g.add_init_script('for(const[k,v]of Object.entries(%s))localStorage.setItem(k,v)'%json.dumps(ls))
        if at: g.clock.install(time=at)
        return c,g
    def snap(B,path,wait=2500,**k):
        at=k.get('at'); c,g=new(**k); g.goto(B+path)
        if at: g.clock.run_for(4000)
        g.wait_for_timeout(wait); s=g.evaluate(SNAP); return c,g,s
    def same(name,path,**k):
        c1,g1,a=snap(O,path,**k); c2,g2,z=snap(N,path,**k); d=[(x,y) for x,y in zip(a,z) if x!=y]
        ck(len(a)==len(z)>200 and not d,'home looks the same as live build:',name,len(a),len(z),'cells, different',len(d),d[:2]); return c1,g1,c2,g2
    if part=='home':
        for path in ('/','/ms/','/zh/','/ta/'):
            for js in (True,False):
                c1,g1,c2,g2=same(f'{path} script {"on" if js else "off"}',path,js=js,wait=3000 if js else 600)
                if js and path=='/': g2.screenshot(path=f'shots/{en}-home.jpg',type='jpeg',quality=55)
                c1.close(); c2.close()
        for th in ('day','starry'):
            c1,g1,c2,g2=same('theme '+th,'/',ls={'th':th}); c1.close(); c2.close()
        c1,g1,c2,g2=same('my numbers marked','/',wait=6000,ls={'4dmine':'[{"n":"0188","b":0},{"n":"2622","b":0}]','4dmineop':'["B","C","MKT"]'}); m1,m2=g1.locator('#board .me').count(),g2.locator('#board .me').count(); ck(m1==m2>0,'my numbers marked',m1,m2); c1.close(); c2.close()
    if part=='tap':
        for path in ('/','/ms/','/zh/','/ta/'):
            c,g=new(); g.goto(N+path); g.wait_for_timeout(2500); a=g.locator('#board .slip .s3 a:visible').first; v=a.inner_text(); href=a.get_attribute('href'); a.tap(); g.wait_for_timeout(2500); s=g.evaluate(ST)
            ck(href==f'/4d/{v}/' and s['u']==path+'#'+v and s['q']==v and s['check'] and s['txt']>200,'tap a winning number checks it here',path,v,s)
            g.reload(); g.wait_for_timeout(2000); s=g.evaluate(ST); ck(s['u']==path+'#'+v and s['q']==v and g.evaluate('document.documentElement.lang')[:2]==(path.strip('/') or 'en'),'reload keeps number and language',path,s)
            f=g.locator('#freq .chip:visible').first; w=f.get_attribute('href')[4:8]; f.scroll_into_view_if_needed(); f.tap(); g.wait_for_timeout(1200); s=g.evaluate(ST); ck(s['q']==w and s['check'] and s['u']==path+'#'+w,'tap a popular number',path,w,s); c.close()
        c,g=new(js=False); g.goto(N+'/'); a=g.locator('#board .slip .s5 a:visible').first; v=a.inner_text(); a.tap(); g.wait_for_timeout(1200); ck(g.url==f'{N}/4d/{v}/','without script the link opens the number page',g.url); c.close()
        c,g=new(); g.goto(N+'/'); g.wait_for_timeout(2500); g.locator('#board .slip .s3 a:visible').nth(1).focus(); g.keyboard.press('Enter'); g.wait_for_timeout(1500); ck(g.evaluate(ST)['check'],'keyboard Enter checks it here'); c.close()
        if en=='chromium':
            c,g=new(); g.goto(N+'/'); g.wait_for_timeout(2500); a=g.locator('#board .slip .s3 a:visible').first; v=a.inner_text()
            with c.expect_page() as q: a.click(modifiers=['Control'])
            q.value.wait_for_load_state(); ck(q.value.url==f'{N}/4d/{v}/' and not g.evaluate(ST)['check'],'Ctrl-click opens the number page in a new tab',q.value.url); c.close()
        c,g=new(); g.goto(N+'/'); g.wait_for_timeout(2500); g.locator('#board .rsb:visible').first.tap(); g.wait_for_timeout(1200); ck(not g.evaluate(ST)['check'],'share button on a card still shares'); c.close()
        # company order, date buttons
        c,g=new(); g.goto(N+'/'); g.wait_for_timeout(2500); g.locator('#rprev').tap(); g.wait_for_timeout(4000); k=g.evaluate("()=>[document.querySelector('#rdlabel').textContent,document.querySelectorAll('#board .slip a[href]').length]"); ck(k[1]>100,'previous draw still opens',k); c.close()
        for a_,b_ in (('/check-4d-number/','zh'),('/zh/check-4d-number/','ta'),('/ta/check-4d-number/','ms')):
            c,g=new(); g.goto(N+a_); g.locator(f'.chk .lng a[href="/{b_}/check-4d-number/"]').tap(); g.wait_for_timeout(1200); ck(g.url==f'{N}/{b_}/check-4d-number/','checker language button',a_,g.url); c.close()
        c,g=new(); g.goto(N+'/keputusan/2026-10-27/'); g.locator('a.arch',has_text='Cabutan khas').tap(); g.wait_for_timeout(1200); ck(g.url==N+'/ms/special-draw/','special draw label opens the special draw page',g.url); c.close()
        c,g=new(); g.goto(N+'/keputusan/'); g.locator('.chips a',has_text='Sabah & Sarawak').tap(); g.wait_for_timeout(1200); ck(g.url==N+'/ms/sabah-sarawak-4d-result/','archive opens Sabah & Sarawak',g.url); g.locator('a',has_text='Semua keputusan Sandakan').first.tap(); g.wait_for_timeout(1200); ck(g.url==N+'/ms/sandakan-4d-result/','then Sandakan',g.url); c.close()
    if part=='live':
        d='20261229'; P={'t':1,'ops':{'M':{'d':d,'no':'469/26','top':['','2222','3333'],'sl':['1001','1002','','1004','1005','','','','1009','1010'],'co':['2001','','','','','','','','','']},'H':{'d':d,'no':'163/26','top':['','',''],'sl':['']*10,'co':['3001']+['']*9}}}
        F=json.loads(json.dumps(P)); F['ops']['M']={'d':d,'no':'469/26','top':['1111','2222','3333'],'sl':[str(1001+i) for i in range(10)],'co':[str(2001+i) for i in range(10)]}
        T='2026-12-29T11:06:00Z'; R=[]
        for B in (O,N):
            c,g=new(live=P,at=T); g.goto(B+'/'); g.wait_for_timeout(800); g.clock.run_for(20000); g.wait_for_timeout(1500); s1=g.evaluate(SNAP); part_=g.locator('#board .part').count()
            g.wait_for_timeout(1500); g.screenshot(path=f'shots/{en}-live-{"new" if B==N else "old"}.jpg',type='jpeg',quality=50)
            if B==N: lk=g.evaluate("()=>[document.querySelectorAll('#board .part a[href]').length,document.querySelectorAll('#board .part a:not([href])').length,document.querySelectorAll('#board .wait:not(.part) a[href]').length]"); ck(lk==[10,36,0] ,'half-drawn cards: only drawn numbers are links',lk)
            g.st['live']=F
            for _ in range(6): g.clock.run_for(16000); g.wait_for_timeout(350)
            g.wait_for_timeout(2500)
            s2=g.evaluate(SNAP); h=g.evaluate("()=>[document.querySelector('#rc-M').className,document.querySelector('#rc-M .s3').innerText.replace(/\\s+/g,' '),document.querySelector('#rc-M .s3>*').getAttribute('href')]"); R.append((s1,s2,part_,h)); print('   ',B,part_,h)
            if B==N: g.locator('#rc-M .s3 a').first.tap(); g.wait_for_timeout(500); g.clock.run_for(2000); g.wait_for_timeout(800); ck(g.evaluate(ST)['q']=='1111','tap a number just drawn',g.evaluate(ST))
            c.close()
        for i,nm in ((0,'half-drawn'),(1,'complete')):
            a,z=R[0][i],R[1][i]; x=[(u,v) for u,v in zip(a,z) if u!=v]; ck(len(a)==len(z) and not x,'live board looks the same:',nm,len(a),len(z),'different',len(x),x[:2])
        ck(R[1][2]==2 and '1111' in R[1][3][1],'live numbers arrive',R[1][2:])
    if part=='pages':
        L=('','ms/','zh/','ta/'); S=['sabah-sarawak-4d-result/','sabah-88-4d-result/','singapore-4d-result/','cash-sweep-result/','special-draw/','4d-statistics/','check-4d-number/']
        PG=[l+s for s in S for l in L]+['keputusan/','keputusan/2026-10-27/','keputusan/2026-12-27/','']
        for w in (360,):
            c,g=new(viewport={'width':w,'height':780}); 
            for u in PG:
                r=g.goto(N+'/'+u); g.wait_for_timeout(250); x=g.evaluate("()=>{const W=document.documentElement.clientWidth;return[document.documentElement.scrollWidth,W,[...document.querySelectorAll('main *')].filter(e=>{const r=e.getBoundingClientRect();return r.width&&r.right>W+1&&!e.closest('.jmp,.tabs,.fstrip,.jump')}).slice(0,2).map(e=>e.tagName+'.'+e.className+':'+e.textContent.slice(0,40)),[...document.querySelectorAll('main .chips a,main .lng a')].filter(e=>e.getBoundingClientRect().height<24).length]}"); ck(r.status==200 and x[0]<=x[1] and not x[2] and not x[3],f'fits a {w} px phone','/'+u,x)
                if (en=='webkit' and u in ('ta/sabah-sarawak-4d-result/',)) or (en=='chromium' and u in ('sabah-sarawak-4d-result/','zh/singapore-4d-result/','check-4d-number/','4d-statistics/')): g.screenshot(path=f'shots/{en}-{u.strip("/").replace("/","_")}.jpg',type='jpeg',quality=50,full_page=True)
            c.close()
    if part=='speed' and en=='chromium':
        for path in ('/','/ms/','/sabah-sarawak-4d-result/','/sabah-88-4d-result/'):
            r=[]
            for B in (O,N):
                v=[]
                if B==O and 'sarawak' in path: continue
                for _ in range(3):
                    c,g=new(); g.add_init_script('window.__c=0;window.__l=0;new PerformanceObserver(l=>{for(const e of l.getEntries())if(!e.hadRecentInput)window.__c+=e.value}).observe({type:"layout-shift",buffered:true});new PerformanceObserver(l=>{for(const e of l.getEntries())window.__l=e.startTime}).observe({type:"largest-contentful-paint",buffered:true})')
                    s=c.new_cdp_session(g); s.send('Network.enable'); s.send('Network.emulateNetworkConditions',{'offline':False,'latency':150,'downloadThroughput':200000,'uploadThroughput':93750}); s.send('Emulation.setCPUThrottlingRate',{'rate':4}); g.goto(B+path); g.wait_for_timeout(4000); v.append((round(g.evaluate('window.__c'),4),round(g.evaluate('window.__l')))); c.close()
                r.append((('live build','test copy')[B==N],v))
            print('SPEED (layout shift, ms to largest item)',path,r); ck(all(x[0]<.05 for x in r[-1][1]),'no layout shift',path)
    b.close()
print('TOTAL',en,part,'checks',n,'problems',len(bad)); [print('PROBLEM',x) for x in bad]
