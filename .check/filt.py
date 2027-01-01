
from playwright.sync_api import sync_playwright
import sys
en=sys.argv[1]; S='https://www.4dmalamini.com'; bad=0
with sync_playwright() as p:
    b=getattr(p,en).launch()
    for path in ('/','/ms/','/zh/','/ta/','/super-j3-j9-result/2027/','/about/'):
        for w,h,act,want in ((800,600,None,0),(800,600,'wheel',1),(800,600,'click',1),(360,800,None,1),(1366,768,None,1),(1600,1600,None,0)):
            c=b.new_context(viewport={'width':w,'height':min(h,900)},screen={'width':w,'height':h},service_workers='block'); c.add_init_script("Object.defineProperty(Navigator.prototype,'webdriver',{get:()=>false,configurable:true})")
            n=[]; er=[]
            def rt(r,n=n):
                u=r.request.url
                if 'gtag/js' in u: n.append(1)
                r.fulfill(status=200,content_type='application/javascript',body='') if ('google' in u or 'doubleclick' in u) else r.continue_()
            c.route('**/*',rt); g=c.new_page(); g.on('pageerror',lambda e,er=er:er.append(str(e)[:100])); g.goto(S+path,wait_until='load'); g.wait_for_timeout(5500)
            a=len(n)
            if act=='wheel': g.mouse.move(300,300); g.mouse.wheel(0,300)
            if act=='click': g.mouse.click(4,300)
            g.wait_for_timeout(700); ok=len(n)==want and (not act or a==0) and not er; bad+=not ok
            print('ok ' if ok else 'BAD',en,path,w,h,act,a,len(n),er[:1],flush=True); c.close()
    print('TOTAL',en,'live filter problems',bad)
