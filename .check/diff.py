import sys; sys.argv=['x']
src=open('.check/live.py').read().split('random.seed')[0]; exec(src)
import difflib
norm=lambda b:re.sub(rb'<script[^>]*cloudflareinsights.*?</script>|<!-- Cloudflare.*?-->',b'',b,flags=re.S).strip()
for l in ('/','/ms/'):
    a=re.split(r'(?<=>)',norm(open(D+l+'index.html','rb').read()).decode()); b=re.split(r'(?<=>)',norm(get(l)[1]).decode())
    d=[x[:300] for x in difflib.unified_diff(a,b,'build','live',n=0,lineterm='')]; print('DIFF',l,len(d)); [print('   D',repr(x)) for x in d[:24]]
j=json.loads(get('/api/live')[1]); print('LIVEOPS',{k:(v['d'],v.get('no'),v['top'],sum(map(bool,v['sl'])),sum(map(bool,v['co']))) for k,v in j['ops'].items()})
m=re.search(rb'<article[^>]*id="rc-J".*?</article>',get('/')[1],re.S); print('J3 card',re.sub(rb'<[^>]+>',b' ',m[0]).decode()[:200] if m else None)
