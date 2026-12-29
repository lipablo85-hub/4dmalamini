from playwright.sync_api import sync_playwright
import subprocess,time
subprocess.Popen(['python3','-m','http.server','8103','-d','.check/pv'],stdout=-3,stderr=-3); time.sleep(1)
N='http://localhost:8102/'
with sync_playwright() as p:
    for en,dv in (('chromium','Pixel 7'),('webkit','iPhone 14')):
        b=getattr(p,en).launch(); d={**p.devices[dv],'device_scale_factor':1}
        c=b.new_context(**d,service_workers='block'); g=c.new_page(); er=[]; g.on('pageerror',lambda e:er.append(str(e))); g.on('requestfailed',lambda r:er.append(r.url[:80])); g.on('response',lambda r:r.status>399 and er.append((r.status,r.url)))
        for u in (('sabah-sarawak-4d-result/','special-draw/') if en=='chromium' else ('ta/sabah-sarawak-4d-result/','zh/singapore-4d-result/')):
            g.goto(N+u); h=g.evaluate('document.documentElement.scrollHeight'); y=0; i=0
            while y<h and i<6: g.evaluate(f'scrollTo(0,{y})'); g.wait_for_timeout(150); g.screenshot(path=f'shots/p-{en[0]}-{u.strip("/").replace("/","_")[:14]}-{i}.jpg',type='jpeg',quality=60); y+=600; i+=1
        g.goto('http://localhost:8103/'); g.wait_for_timeout(1500); g.screenshot(path=f'shots/pv-{en}.jpg',type='jpeg',quality=60,full_page=True)
        n=g.locator('#pg button').count(); out=[]
        for i in range(n):
            g.locator('#pg button').nth(i).click()
            for j in range(g.locator('#lg button').count()):
                g.locator('#lg button').nth(j).click(); g.wait_for_timeout(200); f=g.frame_locator('#f'); out.append((f.locator('h1').first.inner_text()[:40],g.evaluate("(()=>{const d=document.getElementById('f').contentDocument;return[d.documentElement.scrollWidth,[...d.images].filter(x=>x.complete&&!x.naturalWidth).length]})()")))
        print('PV',en,g.evaluate('[document.documentElement.scrollWidth,innerWidth]'),er[:6],out); b.close()
        if en=='chromium':
            b=p.chromium.launch(); g=b.new_page(viewport={'width':1280,'height':860}); g.goto('http://localhost:8103/'); g.wait_for_timeout(1200); g.screenshot(path='shots/pv-wide.jpg',type='jpeg',quality=60); b.close()
