import sys,re,glob
from playwright.sync_api import sync_playwright
eng=sys.argv[1]; O="http://127.0.0.1:8101"; N="http://127.0.0.1:8102"
bad=ok=0
def chk(c,msg):
    global bad,ok
    if c: ok+=1
    else: bad+=1; print("BAD",eng,msg,flush=True)
HIDE="Object.defineProperty(Navigator.prototype,'webdriver',{get:()=>false,configurable:true})"
with sync_playwright() as p:
    b=getattr(p,eng).launch()
    def run(base,path,w,h,act=None,hide=True,touch=False,wait=6500):
        vw,vh=min(w,1600),min(h,900)
        c=b.new_context(viewport={"width":vw,"height":vh},screen={"width":w,"height":h},has_touch=touch,locale="en-MY")
        if hide: c.add_init_script(HIDE)
        hits=[]; errs=[]
        c.route(lambda u:"127.0.0.1" not in u,lambda r:(hits.append(1) if "googletagmanager.com/gtag/js" in r.request.url else None, r.fulfill(status=200,content_type="application/javascript",body="")))
        pg=c.new_page(); pg.on("pageerror",lambda e:errs.append(str(e)[:120]))
        pg.goto(base+path,wait_until="load")
        s=pg.evaluate("[screen.width,screen.height,navigator.webdriver]")
        before=None
        if act:
            pg.wait_for_timeout(5200); before=len(hits)
            if act=="click": pg.mouse.click(5,300)
            if act=="tap": pg.touchscreen.tap(5,300)
            if act=="key": pg.keyboard.press("ArrowDown")
            if act=="wheel": pg.mouse.move(300,300); pg.mouse.wheel(0,400)
            if act=="script": pg.evaluate("window.scrollTo(0,600)")
            if act=="fake": pg.evaluate("dispatchEvent(new Event('pointerdown'));dispatchEvent(new Event('keydown'));dispatchEvent(new Event('wheel'))")
            if act=="script+click": pg.evaluate("window.scrollTo(0,600)"); pg.wait_for_timeout(400); pg.mouse.click(5,300); pg.wait_for_timeout(200); pg.mouse.click(5,310)
            pg.wait_for_timeout(700)
        else: pg.wait_for_timeout(wait)
        dl=pg.evaluate("(window.dataLayer||[]).map(a=>[a[0],typeof a[1]==='string'?a[1]:''].join(':'))")
        txt=pg.evaluate("document.body.innerText.length")
        c.close()
        return dict(s=s,before=before,hits=len(hits),errs=errs,dl=dl,txt=txt)
    pages=["/","/zh/","/ms/","/ta/","/sports-toto-result/2026/","/keputusan/2026-05-23/","/popular-4d-numbers/","/special-draw/","/about/"]
    for path in pages:
        r=run(N,path,800,600); 
        if r["txt"]<50: print("note: no page",path); continue
        chk(r["s"][:2]==[800,600] and not r["s"][2],f"screen not set {r['s']}")
        chk(r["hits"]==0,f"800x600 idle counted {path}"); chk(r["txt"]>300,f"page empty {path}"); chk(not r["errs"],f"{path} {r['errs']}")
        for a in ["wheel","click"]:
            r=run(N,path,800,600,a); chk(r["before"]==0 and r["hits"]==1,f"800x600 {a} {path} {r['before']} {r['hits']}"); chk("config:G-VMHF911ZT1" in r["dl"],f"no page view kept {path} {r['dl']}")
        for (w,h) in [(360,800),(1366,768)]:
            r=run(N,path,w,h); chk(r["hits"]==1,f"{w}x{h} idle not counted {path} {r['hits']}"); chk(not r["errs"],f"{path} {r['errs']}")
    for a,want in [("key",1),("tap",1),("script",0),("fake",0),("script+click",1)]:
        r=run(N,"/",800,600,a,touch=(a=="tap")); chk(r["before"]==0 and r["hits"]==want,f"800x600 {a}: {r['before']} then {r['hits']} want {want}")
        if a=="click" or a=="tap": chk(any("result_view" in d for d in r["dl"]),f"result_view not kept {r['dl']}")
    small=[(320,480),(320,568),(320,712),(350,720),(354,792),(375,667),(375,812),(390,844),(393,876),(430,932),(440,956),(600,800),(600,960),(600,1024),(768,1024),(800,1280),(800,601),(801,600),(960,600),(1024,600),(1024,768),(1093,615),(1364,1024),(1920,1080),(3440,1440)]
    for w,h in small:
        r=run(N,"/",w,h); chk(r["s"][:2]==[w,h],f"screen {r['s']}"); chk(r["hits"]==1,f"{w}x{h} idle not counted")
    for w,h in [(1600,1600),(1366,1366)]:
        r=run(N,"/",w,h,"click"); chk(r["hits"]==0,f"square {w} counted")
    r=run(N,"/",390,844,hide=False); chk(r["s"][2] and r["hits"]==0,"webdriver counted")
    r=run(O,"/",800,600); print(eng,"live code, 800x600, no touch:",r["hits"],"| new:",run(N,"/",800,600)["hits"])
    print(eng,"done ok",ok,"bad",bad)
if eng=="chromium":
    G='go=function(e){if(l||navigator.webdriver||screen.width===screen.height||screen.width===800&&screen.height===600&&!(e&&e.isTrusted&&e.type!=="scroll"))return'
    n=g=same=0
    for f in glob.glob("/tmp/n/**/*.html",recursive=True):
        t=open(f,encoding="utf8").read(); n+=1
        if "googletagmanager.com/gtag/js" in t:
            g+=1
            if G not in t: print("BAD guard",f)
        o=f.replace("/tmp/n/","/tmp/o/",1)
        try: u=open(o,encoding="utf8").read()
        except Exception: print("BAD only in new",f); continue
        z=lambda x:re.sub(r'go=function\(e?\)\{if\(.*?\)return;','',x,count=1).replace('"wheel",','')
        z2=lambda x:re.sub(r'\.[0-9a-f]{8}\.','.H.',re.sub(r'\d\d:\d\d(:\d\d)?','T',z(x)))
        if z2(t)==z2(u): same+=1
        elif n<4000 and same<99999: 
            if 'dif' not in globals(): dif=[]
            dif.append(f)
    print("pages",n,"with analytics",g,"otherwise identical to live code",same,"other",len(globals().get('dif',[])),globals().get('dif',[])[:6])
    import os
    print("home size",os.path.getsize("/tmp/o/index.html"),os.path.getsize("/tmp/n/index.html"))
