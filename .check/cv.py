# real clock (Date shifted): are on-screen result cards ever left undrawn?
from playwright.sync_api import sync_playwright
import sys,json
en,B,name,live=sys.argv[1:5]; d='20261229'
def feed(k):
    f=lambda b,n,m:[str(b+i) if i<m else '' for i in range(n)]
    o=lambda no,b:{'d':d,'no':no,'top':[str(b+1) if k>5 else '',str(b+2) if k>3 else '',str(b+3) if k>1 else ''],'sl':f(b+101,10,min(10,k*2)),'co':f(b+201,10,min(10,k*2))}
    return {'t':k,'ops':{'M':o('469/26',1000),'T':o('6200/26',2000),'D':o('6200/26',3000),'B':o('4298/26',4000),'H':o('163/26',5000),'C':o('5391',6000)}}
V='''()=>{const H=innerHeight;return[...document.querySelectorAll('#board .rc')].filter(e=>{const r=e.getBoundingClientRect();return r.bottom>220&&r.top<H-120&&r.height>50}).filter(e=>e.firstElementChild.checkVisibility({contentVisibilityAuto:true})===false).map(e=>e.id)}'''
with sync_playwright() as p:
    b=getattr(p,en).launch(); c=b.new_context(**p.devices['iPhone 14' if en=='webkit' else 'Pixel 7'],service_workers='block',timezone_id='Asia/Kuala_Lumpur'); st={'k':0}
    def rt(r):
        u=r.request.url
        if '/api/live' in u: st['k']+=1; r.fulfill(status=200,content_type='application/json',body=json.dumps(feed(st['k']))) if live=='1' else r.fulfill(status=404)
        elif u.startswith(B): r.continue_()
        else: r.abort()
    c.route('**/*',rt); g=c.new_page(); er=[]; g.on('pageerror',lambda e:er.append(str(e)))
    if live=='1': g.add_init_script("{const D=Date,o=D.UTC(2026,11,29,11,6)-D.now();window.Date=class extends D{constructor(...a){a.length?super(...a):super(D.now()+o)}static now(){return D.now()+o}}}")
    out=[]
    def watch(what,n):
        cur=w=0;ids=set()
        for _ in range(n):
            g.wait_for_timeout(250); x=g.evaluate(V); cur=cur+1 if x else 0; w=max(w,cur); ids|=set(x)
        out.append((what,'longest undrawn s',w/4,sorted(ids)))
    g.goto(B+'/'); watch('open',50)
    g.screenshot(path=f'shots/cv-{en}-{name}-{live}.jpg',type='jpeg',quality=40)
    g.evaluate('scrollBy(0,1500)'); watch('scroll',28); g.evaluate('scrollBy(0,2500)'); watch('scroll further',28)
    j=g.locator('#rjump a'); n=j.count(); j.nth(n-1).evaluate('e=>e.click()'); watch('jump to last company',28); j.nth(3).evaluate('e=>e.click()'); watch('jump to 4th',20)
    g.evaluate('scrollTo(0,0)'); g.locator('#rprev').tap(); watch('previous draw',24)
    print('CV',en,name,'live' if live=='1' else 'normal','polls',st['k'],'errors',er,out,flush=True); b.close()
