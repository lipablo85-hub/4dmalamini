from playwright.sync_api import sync_playwright
import re,os,sys
B='https://www.4dmalamini.com'; bad=[]; n=0; os.makedirs('shots',exist_ok=True)
def ck(ok,*i):
    global n; n+=1
    print('ok ' if ok else 'BAD',*i)
    if not ok: bad.append(i)
CHK='''()=>({u:location.pathname+location.search+location.hash,l:document.documentElement.lang,q:(document.querySelector("#q")||{}).value,check:!(document.querySelector("#p-check")||{hidden:true}).hidden,txt:(document.querySelector("#p-check")||{innerText:""}).innerText.length})'''
NUM='''s=>{const w=document.createTreeWalker(document.querySelector(s),4),o=[];while(w.nextNode())o.push(w.currentNode.data);return[...new Set(o.join(" ").match(/(?<!\\d)\\d{4}(?!\\d)/g)||[])]}'''
with sync_playwright() as p:
  for en,o in [x for x in (('webkit',p.devices['iPhone 14']),('chromium',p.devices['Pixel 7'])) if x[0]==sys.argv[1]]:
    b=getattr(p,en).launch()
    def new():
        c=b.new_context(**o); c.route('**/*',lambda r:r.continue_() if r.request.url.startswith(B) else r.abort()); g=c.new_page(); g.errs=[]; g.on('pageerror',lambda e:bad.append((en,'js',str(e)))); return c,g
    # language buttons + "Semak" button on a number page
    for sel,pre,lang in (('.alng a[lang=en]','/','en'),('.alng a[lang=zh-Hans]','/zh/','zh'),('.alng a[lang=ta]','/ta/','ta'),('a.btn[rel=nofollow]','/ms/','ms')):
        c,g=new(); g.goto(B+'/4d/2813/'); g.locator(sel).first.tap(); g.wait_for_url(lambda u:'#2813' in u,timeout=8000); g.wait_for_timeout(2500); s=g.evaluate(CHK)
        ck(s['u']==pre+'#2813' and s['q']=='2813' and s['check'] and s['txt']>200,en,'number page ->',lang,s)
        if lang=='zh':
            g.screenshot(path=f'shots/{en}-zh-number.jpg',type='jpeg',quality=60)
            g.reload(); g.wait_for_timeout(2000); s=g.evaluate(CHK); ck(s['q']=='2813' and s['check'],en,'reload keeps number',s)
        c.close()
    # language buttons on a result page: same date, same numbers
    for d in ('2026-06-04','2022-03-06'):
      for sel,pre,lang in (('.alng a[lang=en]','/','en'),('.alng a[lang=zh-Hans]','/zh/','zh'),('.alng a[lang=ta]','/ta/','ta')):
        c,g=new(); r=g.goto(B+f'/keputusan/{d}/')
        if r.status!=200: ck(False,en,d,'no page'); c.close(); continue
        A=set(g.evaluate('''()=>[...new Set(document.body.innerText.match(/(?<!\\d)\\d{4}(?!\\d)/g))]'''))-{'2021','2022','2023','2024','2025','2026'}
        g.locator(sel).first.tap(); g.wait_for_url(lambda u:'#d=' in u,timeout=8000); g.wait_for_timeout(4000)
        H=set(g.evaluate(NUM,'#p-results')); s=g.evaluate(CHK); lab=g.locator('#rdlabel').inner_text()
        ck(s['u']==pre+'#d='+d.replace('-','') and len(A&H)/len(A)>.95,en,'date',d,'->',lang,s['u'],lab,f'{len(A&H)}/{len(A)} numbers')
        if lang=='zh' and d[:4]=='2026': g.screenshot(path=f'shots/{en}-zh-date.jpg',type='jpeg',quality=60)
        c.close()
    # the checker
    for pre in ('','ms/','zh/','ta/'):
        c,g=new(); g.goto(B+f'/{pre}check-4d-number/'); g.fill('#cn','2813'); g.locator('#cf button').tap(); T='/4d/2813/' if pre=='ms/' else f'/{pre}#2813'
        try: g.wait_for_url(B+T,timeout=8000)
        except Exception: pass
        g.wait_for_timeout(1500); s=g.evaluate(CHK); ck(s['u']==T and (pre=='ms/' or s['q']=='2813' and s['check']),en,'checker',pre or 'en',s); c.close()
    # dictionary share link: catch what is shared, open it
    for pre in ('','ms/','zh/','ta/'):
        c,g=new(); g.add_init_script('navigator.share=d=>{window.__s=d;return Promise.resolve()};navigator.canShare=()=>false;'); g.goto(B+f'/{pre}'); g.wait_for_timeout(2000)
        u=g.evaluate('''async()=>{const w=ms=>new Promise(r=>setTimeout(r,ms));document.querySelector("#tab-dict,[data-tab=dict]")?.click();await w(1200);const q=document.querySelector("#dq");q.value="2813";q.dispatchEvent(new Event("input",{bubbles:true}));await w(1500);document.querySelector('[data-e="2813"]')?.click();await w(1000);
          await w(1500);const x=document.querySelector('#dsheet [data-sh]')||document.querySelector('[data-sh]');if(!x)return 'no button';x.click();await w(600);const h=k=>decodeURIComponent((document.querySelector('.sic.'+k)||{href:''}).href);return[window.__s&&window.__s.url,h('wa').split(' ').pop().split('%20').pop(),h('fb').split('u=').pop()]}''')
        want='https://www.4dmalamini.com/'+('4d/2813/' if pre=='ms/' else pre+'#2813'); ck(u==[want,want,'https://www.4dmalamini.com/4d/2813/'],en,'dictionary share',pre or 'en',u); c.close()
    # old shared link, and an old saved page that still has the old button
    for u,T in (('/?n=2813','/4d/2813/'),('/zh/?d=20260604','/keputusan/2026-06-04/'),('/ms/?n=8414&utm_source=share','/4d/8414/?utm_source=share')):
        c,g=new(); g.goto(B+u); s=g.evaluate(CHK); ck(s['u']==T,en,'old link',u,'->',s['u']); c.close()
    c,g=new(); g.goto(B+'/4d/2813/'); g.evaluate("()=>{const a=document.querySelector('.alng a[lang=zh-Hans]');a.href='/zh/?n=2813'}"); g.locator('.alng a[lang=zh-Hans]').tap(); g.wait_for_timeout(3000); s=g.evaluate(CHK); ck(s['u']=='/zh/#2813' and s['q']=='2813',en,'old saved page, old button',s)
    g.go_back(); g.wait_for_timeout(1500); ck(g.evaluate(CHK)['u']=='/4d/2813/',en,'Back returns to the number page',g.url); c.close()
    # dates and numbers without a page still open the app
    for u in ('/?n=12','/?d=20991231'):
        c,g=new(); g.goto(B+u); g.wait_for_timeout(2500); ck(g.evaluate(CHK)['u']==u and len(g.evaluate(NUM,'#p-results'))>50,en,'no page for',u,'-> home page with results'); c.close()
    # with the site's offline helper (service worker) installed
    if en=='chromium':
        c,g=new(); g.goto(B+'/'); g.evaluate("async()=>{await navigator.serviceWorker.register('/sw.js');await navigator.serviceWorker.ready}"); g.wait_for_timeout(800); g.goto(B+'/zh/?n=2813'); s=g.evaluate(CHK); ck(s['u']=='/4d/2813/' and g.evaluate('!!navigator.serviceWorker.controller'),en,'old link with offline helper on',s['u']); c.close()
    b.close()
print('BROWSER checks',n,'problems',len(bad)); [print('PROBLEM',x) for x in bad]
