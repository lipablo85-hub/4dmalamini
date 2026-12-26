import json,sys
from playwright.sync_api import sync_playwright
B='http://127.0.0.1:8123'
CO=['magnum-4d-result','da-ma-cai-result','sports-toto-result','gd-lotto-result','singapore-4d-result','cash-sweep-result','sabah-88-4d-result','sandakan-4d-result','super-j3-j9-result','9-lotto-result']
P={'en':'/','ms':'/ms/','zh':'/zh/','ta':'/ta/'}; LAB={'en':'EN','ms':'BM','zh':'中文','ta':'தமிழ்'}; HL={'en':'en','ms':'ms','zh':'zh-Hans','ta':'ta'}
bad=[];n=0;taps=0;box=[]
with sync_playwright() as p:
    b=p.chromium.launch()
    for name,w,h in [v for v in (('small',320,640),('phone',390,844),('computer',1280,900)) if v[0]==sys.argv[1]]:
        c=b.new_context(viewport={'width':w,'height':h},device_scale_factor=2 if w<500 else 1,has_touch=w<500,is_mobile=w<500)
        c.route('**/*',lambda r:r.continue_() if r.request.url.startswith(B) else r.abort())
        g=c.new_page(); errs=[]; g.on('pageerror',lambda e:errs.append(str(e)))
        for co in CO:
            for l in P:
                for sub in ['','2026/']+(['2021/','2024/'] if co in('magnum-4d-result','gd-lotto-result') else []):
                    u=P[l]+co+'/'+sub; r=g.goto(B+u,wait_until='load'); n+=1
                    m=g.evaluate('''()=>{const N=document.querySelector('.lng'),A=[...N.querySelectorAll('a')].map(a=>{const r=a.getBoundingClientRect();return [a.textContent,Math.round(r.x),Math.round(r.y),Math.round(r.width),Math.round(r.height),a.getAttribute('aria-current')]});
                      const h=document.querySelector('header').getBoundingClientRect(),bc=document.querySelector('.bc').getBoundingClientRect(),n=N.getBoundingClientRect();
                      return {A,ov:document.documentElement.scrollWidth-innerWidth,hb:h.bottom,nt:n.top,nb:n.bottom,bt:bc.top,lang:document.documentElement.lang}}''')
                    if r.status!=200 or m['lang']!=HL[l] or len(m['A'])!=4: bad.append((name,u,'page'))
                    if m['ov']>0: bad.append((name,u,'overflow',m['ov']))
                    if m['nt']<m['hb'] or m['nb']>m['bt']: bad.append((name,u,'overlap',m))
                    if len({a[2] for a in m['A']})!=1 or m['A'][-1][1]+m['A'][-1][3]>w: bad.append((name,u,'row',m['A']))
                    if [a[0] for a in m['A'] if a[5]]!=[LAB[l]]: bad.append((name,u,'current'))
                    if not box or box[-1][0]!=name: box.append((name,m['A']))
                    if name!='small' and (sub in('','2021/') or co=='magnum-4d-result'):
                        for t in P:
                            if t==l: continue
                            g.goto(B+u); q=g.locator('.lng a',has_text=LAB[t]); T=B+P[t]+co+'/'+sub; (q.tap() if w<500 else q.click())
                            try: g.wait_for_url(T,timeout=5000)
                            except Exception: pass
                            taps+=1
                            if g.url!=B+P[t]+co+'/'+sub or g.evaluate('document.documentElement.lang')!=HL[t]: bad.append((name,u,'tap',t,g.url))
        if errs: bad.append((name,'js',errs[:3]))
        for l in P:
            g.goto(B+P[l]+'magnum-4d-result/'); g.wait_for_timeout(300); g.screenshot(path=f'shots/{name}-{l}-magnum.jpg',type='jpeg',quality=80)
        g.goto(B+'/zh/magnum-4d-result/2026/'); g.wait_for_timeout(300); g.screenshot(path=f'shots/{name}-zh-magnum-2026.jpg',type='jpeg',quality=80)
        g.goto(B+'/4d-statistics/'); g.wait_for_timeout(300); g.screenshot(path=f'shots/{name}-en-statistics.jpg',type='jpeg',quality=80)
        c.close()
    b.close()
print(sys.argv[1],'pages opened',n,'button presses',taps,'problems',len(bad)); [print(x) for x in bad[:20]]; [print(x) for x in box]
