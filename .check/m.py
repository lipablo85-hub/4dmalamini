from playwright.sync_api import sync_playwright
import sys,re,json
en=sys.argv[1]; bad=[]
SNAP='''()=>{const q=s=>[...document.querySelectorAll(s)].map(e=>e.textContent.replace(/\\s+/g," ").trim());return{dates:q(".rc .sht small"),chips:q("#freq .chip"),range:q("#range,#range2"),spd:q("#spd").concat((document.querySelector("#spd")||{}).title||""),sec:q(".rc .sec,.rc .lbar span"),nums:[...document.querySelectorAll(".rc [data-n]")].map(e=>e.dataset.n),lab:["#rprev","#rnext","#ops"].map(s=>document.querySelector(s).getAttribute("aria-label")),lcur:q("#lcur")}}'''
TXT='''()=>{const o=[];const w=document.createTreeWalker(document.body,5,{acceptNode:n=>n.nodeType===1?(/^(SCRIPT|STYLE|NOSCRIPT|TEMPLATE)$/.test(n.tagName)?2:3):1});while(w.nextNode()){const s=w.currentNode.data.replace(/\\s+/g," ").trim();if(/[A-Za-z]{3}/.test(s))o.push(s)}document.querySelectorAll("[aria-label],[title],[placeholder]").forEach(e=>["aria-label","title","placeholder"].forEach(a=>e.getAttribute(a)&&o.push("@"+e.getAttribute(a))));return[...new Set(o)]}'''
with sync_playwright() as p:
    b=getattr(p,en).launch(); dev=p.devices['iPhone 14' if en=='webkit' else 'Pixel 7']
    def go(B,path,js=True,slow=False):
        c=b.new_context(**dev,java_script_enabled=js,service_workers='block'); c.route('**/*',lambda r:r.continue_() if r.request.url.startswith(B) else r.abort()); g=c.new_page(); g.on('pageerror',lambda e:bad.append(str(e)))
        if js: g.add_init_script('window.__c=0;try{new PerformanceObserver(l=>{for(const e of l.getEntries())if(!e.hadRecentInput)window.__c+=e.value}).observe({type:"layout-shift",buffered:true})}catch(e){}')
        if slow and en=='chromium':
            s=c.new_cdp_session(g); s.send('Network.enable'); s.send('Network.emulateNetworkConditions',{'offline':False,'latency':150,'downloadThroughput':200000,'uploadThroughput':93750}); s.send('Emulation.setCPUThrottlingRate',{'rate':4})
        g.goto(B+path,wait_until='load'); return c,g
    N='http://localhost:8801'; O='http://localhost:8800'
    c=b.new_context(**dev); g=c.new_page()
    # server text (scripts blocked) against what the script draws
    c1=b.new_context(**dev,service_workers='block'); c1.route('**/*',lambda r:r.abort() if '/assets/' in r.request.url or not r.request.url.startswith(N) else r.continue_()); g1=c1.new_page(); g1.goto(N+'/ms/'); S=g1.evaluate(SNAP); print('SERVER',{k:v[:2] for k,v in S.items()}); g1.screenshot(path=f'shots/{en}-ms-server.jpg',type='jpeg',quality=60)
    c2,g2=go(N,'/ms/'); g2.wait_for_timeout(3500); J=g2.evaluate(SNAP); print('SCRIPT',{k:v[:2] for k,v in J.items()})
    for k in S:
        a,z=(sorted(S[k]),sorted(J[k])) if k in('dates','nums','sec') else (S[k],J[k]); same=a==z; print('MATCH' if same else 'DIFF',en,k,len(a)); 
        if not same: print('   ',[x for x in a if x not in z][:4],'|',[x for x in z if x not in a][:4])
    g2.screenshot(path=f'shots/{en}-ms.jpg',type='jpeg',quality=60)
    # open every tab and sheet, then list text that also appears on the English page
    def all_text(path):
        c,g=go(N,path); g.wait_for_timeout(2500); T=set(g.evaluate(TXT))
        for s in ('check','browse','dict'):
            g.evaluate('s=>{const e=document.querySelector("#tab-"+s)||document.querySelector(`[data-tab="${s}"]`);e&&e.click()}',s); g.wait_for_timeout(1200)
            if s=='check': g.evaluate('()=>{const q=document.querySelector("#q");q.value="2813";q.dispatchEvent(new Event("input",{bubbles:true}))}'); g.wait_for_timeout(2500)
            T|=set(g.evaluate(TXT))
        c.close(); return T
    if en=='chromium':
        M,E=all_text('/ms/'),all_text('/'); print('LEFT',json.dumps(sorted(x for x in M&E if len(x)<140 and not re.search(r'^[\d,. RM]+$|^\d{4} ',x))[:140],ensure_ascii=False))
        for path in ('/ms/','/','/zh/','/ta/'):
            r=[]
            for B in (O,N):
                v=[]
                for _ in range(2):
                    c,g=go(B,path,slow=True); g.wait_for_timeout(5000); v.append(round(g.evaluate('window.__c'),4)); c.close()
                r.append(v)
            print('SHIFT',path,'before',r[0],'after',r[1])
    b.close()
print(en,'script errors',len(bad),bad[:3])
