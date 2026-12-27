import http.client,glob,re,sys,time,collections
from concurrent.futures import ThreadPoolExecutor
H='localhost:8788'
def get(u,h={},m='GET'):
    for i in range(3):
        try:
            c=http.client.HTTPConnection(H,timeout=20); c.request(m,u,headers=h); r=c.getresponse(); b=r.read().decode('utf-8','replace'); return r.status,(r.getheader('Location') or '').replace('http://'+H,''),b,dict(r.getheaders())
        except Exception as e: err=e; time.sleep(.5)
    return 0,str(err),'',{}
dates=[p.split('/')[-2] for p in glob.glob('/tmp/dist/keputusan/*/index.html') if re.search(r'/\d{4}-\d\d-\d\d/',p)]
J=[(p+'?n=%04d'%i,'/4d/%04d/'%i) for p in ('/','/ms/','/zh/','/ta/') for i in range(0,10000,13)]+[(p+'?d='+d.replace('-',''),'/keputusan/'+d+'/') for i,d in enumerate(dates) for p in (('/','/ms/','/zh/','/ta/')[i%4],)]
t=time.time()
def one(j):
    s,l,_,_=get(j[0]); s2,l2,b,_=get(l) if s==301 else (0,'','',0)
    return s==301 and l==j[1] and s2==200 and 'rel="canonical" href="https://www.4dmalamini.com'+j[1]+'"' in b
R=list(ThreadPoolExecutor(12).map(one,J)); print('HTTP old addresses',len(J),'landed right in one step',sum(R),'dates',len(dates),'%.0fs'%(time.time()-t),[j for j,r in zip(J,R) if not r][:5])
for u,h,m in [('/',{},'GET'),('/ms/',{},'GET'),('/zh/?utm_source=share',{},'GET'),('/?n=12',{},'GET'),('/?n=abcd',{},'GET'),('/?d=20991231',{},'GET'),('/?d=20261345',{},'GET'),('/?tab=dict',{},'GET'),('/ms/?n=8414&utm_source=share&x=1',{},'GET'),('/ms?n=8414',{},'GET'),('/index.html?n=2813',{},'GET'),('/zh/index.html?n=2813',{},'GET'),('/?n=2813',{},'HEAD'),('/zh/?n=2813',{'Referer':'http://'+H+'/4d/2813/'},'GET'),('/api/live',{},'HEAD'),('/magnum-4d-result/?n=2813',{},'GET')]:
    s,l,b,hd=get(u,h,m); c=re.findall(r'rel="canonical" href="([^"]+)',b); print('CASE',m,u,'ref' if h else '',s,l,c,hd.get('Cache-Control',''),hd.get('Vary',''))
for p in ('/','/ms/','/zh/','/ta/'):
    s,_,b,_=get(p); print('HOME',p,s,'identical to built file',b==open('/tmp/dist'+p+'index.html').read())
