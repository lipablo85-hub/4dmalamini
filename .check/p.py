from playwright.sync_api import sync_playwright
import os
os.makedirs('shots',exist_ok=True); U='file://'+os.path.abspath('.check/preview.html'); L={'en':'EN','ms':'BM','zh':'中文','ta':'தமிழ்'}; H={'en':'en','ms':'ms','zh':'zh-Hans','ta':'ta'}; bad=[]; n=0
with sync_playwright() as p:
    b=p.webkit.launch(); c=b.new_context(**p.devices['iPhone 14']); g=c.new_page(); g.on('pageerror',lambda e:bad.append(str(e)))
    g.goto(U); g.wait_for_timeout(200); g.screenshot(path='shots/pv-start.jpg',type='jpeg',quality=75)
    J='()=>({l:view.lang,h:location.hash,cur:document.querySelector("#view .lng [aria-current]").textContent,ov:document.documentElement.scrollWidth-innerWidth,y:scrollY,h1:document.querySelector("#view h1").textContent})'
    for k in ('','-2026'):
        if k: g.locator('#view .chips.yr a',has_text='2026').first.tap(); g.wait_for_timeout(150)
        for a in list(L)*2:
            g.locator('#view .lng a',has_text=L[a]).tap(); g.wait_for_timeout(120); n+=1; s=g.evaluate(J)
            if s['l']!=H[a] or s['h']!=f'#magnum{k}-{a}' or s['cur']!=L[a] or s['ov']>0 or s['y']!=0: bad.append((k,a,s))
            print(k,a,s['h1'][:60])
            if (k,a) in (('','ta'),('-2026','zh')): g.screenshot(path=f'shots/pv{k}-{a}.jpg',type='jpeg',quality=75)
    g.go_back(); g.wait_for_timeout(150); s=g.evaluate(J); print('back',s['h'])
    g.locator('#view table a').first.tap(); g.wait_for_timeout(150); print('off link',g.locator('#off').inner_text(),g.evaluate('getComputedStyle(off).visibility'),g.evaluate(J)['h']); g.screenshot(path='shots/pv-off.jpg',type='jpeg',quality=75)
    b.close()
print('taps',n,'bad',bad)
