# real clock (only Date is shifted): do on-screen cards stay blank in WebKit while live results arrive?
from playwright.sync_api import sync_playwright
import sys,json
en,B,name,run=sys.argv[1:5]; fix=len(sys.argv)>5
d='20261229'
def feed(k):
    f=lambda b,n,m:[str(b+i) if i<m else '' for i in range(n)]
    return {'t':k,'ops':{'M':{'d':d,'no':'469/26','top':['1111' if k>5 else '','2222' if k>3 else '','3333' if k>1 else ''],'sl':f(1001,10,min(10,k*2)),'co':f(2001,10,min(10,k*2))},'T':{'d':d,'no':'6200/26','top':['','','4444' if k>2 else ''],'sl':f(5001,10,min(10,k)),'co':f(6001,10,k)}}}
V='''()=>{const H=innerHeight;return[...document.querySelectorAll('#board .rc')].filter(e=>{const r=e.getBoundingClientRect();return r.bottom>150&&r.top<H-120&&r.height>50}).map(e=>{const c=[...e.querySelectorAll('.s3>*')],k=e.firstElementChild;return[e.id,k&&k.checkVisibility?k.checkVisibility({contentVisibilityAuto:true}):null,c.length?Math.round(Math.min(...c.map(x=>x.getBoundingClientRect().height))):null,getComputedStyle(e).contentVisibility]})}'''
with sync_playwright() as p:
    b=getattr(p,en).launch(); c=b.new_context(**p.devices['iPhone 14' if en=='webkit' else 'Pixel 7'],service_workers='block',timezone_id='Asia/Kuala_Lumpur'); st={'k':0,'n':0}
    def rt(r):
        u=r.request.url
        if '/api/live' in u: st['k']+=1; r.fulfill(status=200,content_type='application/json',body=json.dumps(feed(st['k'])))
        elif u.startswith(B): r.continue_()
        else: r.abort()
    c.route('**/*',rt); g=c.new_page()
    g.add_init_script("{const D=Date,o=D.UTC(2026,11,29,11,6)-D.now();window.Date=class extends D{constructor(...a){a.length?super(...a):super(D.now()+o)}static now(){return D.now()+o}}}")
    if fix: g.add_init_script("addEventListener('DOMContentLoaded',()=>{const s=document.createElement('style');s.textContent='.rc.slip{content-visibility:visible!important}';document.head.append(s)})")
    g.goto(B+'/'); blank=0;tot=0;worst=0;cur=0;ex=None
    for i in range(110):
        g.wait_for_timeout(500); v=g.evaluate(V); tot+=1; x=[e for e in v if e[1] is False or e[2]==0]
        cur=cur+1 if x else 0; worst=max(worst,cur); blank+=bool(x); ex=ex or (x and (i,x))
        if cur==3 and not st['n']: st['n']=1; g.screenshot(path=f'shots/cv-{en}-{name}-{run}.jpg',type='jpeg',quality=40)
        if i in (50,80): g.mouse.wheel(0,250) if en!='webkit' else g.evaluate('scrollBy(0,250)')
    print('CV',en,name,'run',run,'polls',st['k'],'looks',tot,'blank',blank,'longest s',worst/2,'first',ex,'last',v[:2],flush=True); b.close()
