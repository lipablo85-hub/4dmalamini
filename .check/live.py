import http.client,glob,re,time,collections
from concurrent.futures import ThreadPoolExecutor
H='www.4dmalamini.com'
def get(u,h={},m='GET',host=H):
    for i in range(3):
        try:
            c=http.client.HTTPSConnection(host,timeout=20); c.request(m,u,headers={'User-Agent':'Mozilla/5.0 site-check',**h}); r=c.getresponse(); b=r.read().decode('utf-8','replace'); return r.status,(r.getheader('Location') or '').replace('https://'+H,''),b,dict(r.getheaders())
        except Exception as e: err=e; time.sleep(1)
    return 0,str(err),'',{}
dates=sorted(p.split('/')[-2] for p in glob.glob('/tmp/dist/keputusan/*/index.html') if re.search(r'/\d{4}-\d\d-\d\d/',p))
P=('/','/ms/','/zh/','/ta/')
J=[(P[k%4]+'?n=%04d'%i,'/4d/%04d/'%i) for k,i in enumerate(range(0,10000,67))]+[(P[k%4]+'?d='+d.replace('-',''),'/keputusan/'+d+'/') for k,d in enumerate(dates[::-13])]
nums=lambda x:re.findall(r'(?<!\d)\d{4}(?!\d)',re.sub(r'<(script|style)\b.*?</\1>','',x,flags=re.S))
def one(j):
    s,l,_,_=get(j[0]); s2,_,b,_=get(l) if s==301 else (0,'','',0); f=open('/tmp/dist'+j[1]+'index.html').read()
    return s==301 and l==j[1],s2==200 and 'rel="canonical" href="https://'+H+j[1]+'"' in b,b==f,nums(b)==nums(f),bool(re.search(r'\?(n|d)=',b))
R=list(ThreadPoolExecutor(6).map(one,J)); print('LIVE old addresses',len(J),'redirect right',sum(r[0] for r in R),'page loads',sum(r[1] for r in R),'identical to build',sum(r[2] for r in R),'numbers same',sum(r[3] for r in R),'pages with old links',sum(r[4] for r in R)); print([(j,r) for j,r in zip(J,R) if not all(r[:4])][:4])
for u,h,m,host in [('/',{},'GET',H),('/ms/',{},'GET',H),('/zh/',{},'GET',H),('/ta/',{},'GET',H),('/zh/?utm_source=share',{},'GET',H),('/?n=12',{},'GET',H),('/?d=20991231',{},'GET',H),('/?tab=dict',{},'GET',H),('/ms/?n=8414&utm_source=share&x=1',{},'GET',H),('/?n=2813',{},'HEAD',H),('/zh/?n=2813',{'Referer':'https://'+H+'/4d/2813/'},'GET',H),('/?n=2813',{},'GET','4dmalamini.com'),('/?n=2813',{'User-Agent':'Mozilla/5.0 (compatible; Googlebot/2.1; +http://www.google.com/bot.html)'},'GET',H),('/api/live',{},'GET',H),('/live.json',{},'GET',H),('/sitemap.xml',{},'GET',H),('/robots.txt',{},'GET',H)]:
    s,l,b,hd=get(u,h,m,host); print('LIVECASE',m,host,u,'ref' if 'Referer' in h else '','bot' if 'User-Agent' in h else '',s,l,re.findall(r'rel="canonical" href="([^"]+)',b),hd.get('Cache-Control',''),b[:90].replace('\n',' ') if u=='/api/live' else '')
s,_,b,_=get('/live.json'); print('LIVE results file same as build',b==open('/tmp/dist/live.json').read())
import sys
for p in P:
    s,_,b,_=get(p); f=open('/tmp/dist'+p+'index.html').read(); st=lambda x:re.sub(r'(</i>)[^<]*MYT','\\1',re.sub(r'\d{1,2}:\d\d ?(?:[ap]m|pg|ptg|mlm) MYT','T',x)); print('LIVEHOME',p,s,'same as build apart from the update time',st(b)==st(f),'numbers',nums(b)==nums(f),len(nums(b)))
_,_,b,_=get('/ms/')
for w in ('(Ahd) 27-Dis-2026','42 kali','8,262 cabutan','Cabutan khas</b>','aria-label="Malam Berbintang"','aria-label="Pergi ke syarikat"','"description":"Keputusan 4D Malaysia dalam Bahasa Melayu','istimewa (special) dan saguhati (consolation) disusun?','ptg MYT','>BM</button>','kamus 4D 万字图'): print('MALAY',w,w in b)
for w in ('(Sun)',' times</span>',' draws</p>','Special draw</b>','Starry Night','Jump to company','Malaysia 4D results in English','4D dictionary','pm MYT'): print('ENGLISH LEFT',w,w in b)
_,_,o,_=get('/'); print('ENGLISH HOME still English','(Sun) 27-Dec-2026' in o,'42 times' in o,'Ahd' not in o)
