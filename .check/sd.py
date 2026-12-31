import sys; src=open('.check/live.py').read().split('random.seed')[0]; exec(src)
import json,re,csv
W={'/':('2027 special draw schedule','26 Jan 2027','next 26 Jan 2027'),'/ms/':('Jadual cabutan khas 2027','26 Jan 2027','seterusnya 26 Jan 2027'),'/zh/':('2027年特别开彩时间表','2027年1月26日','下一期 2027年1月26日'),'/ta/':('2027 சிறப்புக் குலுக்கல் அட்டவணை','26 ஜன 2027','அடுத்தது 26 ஜன 2027')}
for l,w in W.items():
    c,b,h=get(l+'special-draw/'); t=b.decode(); ck(c==200 and w[0] in t and w[1] in t and '4d.today' not in t and 'data-sd="2027-01-26"' in t,'2027 section live',l,re.search('<title>(.*?)</title>',t)[1],len(b))
    ck(f'<link rel="canonical" href="{S}{l}special-draw/"' in t,'same page address for Google',l)
    ck(w[2] in get(l)[1].decode(),'home page names the next date',l)
j=re.search(r'/assets/app\.\w+\.js',get('/')[1].decode())[0]; a=get(j)[1]; ck(b'"20270126"' in a,'live board knows 26 Jan 2027 is a draw night',j)
for l in W:
    t=get(l)[1].decode(); d=[x[:160] for x in __import__('difflib').unified_diff(re.split(r'(?<=>)',open(D+l+'index.html').read()),re.split(r'(?<=>)',t),n=0,lineterm='')][2:]; d=[x for x in d if x[0] in '+-']; ck(len(d)<=2,'home page as built, apart from the Updated time',l,d[:4])
F={'/':('2 Feb 2027','9 Feb 2027','Listed by Cash Sweep','not yet on Magnum'),'/ms/':('2 Feb 2027','9 Feb 2027','Disenaraikan oleh Cash Sweep','belum dalam kalendar Magnum'),'/zh/':('2027年2月2日','2027年2月9日','砂拉越大万官网已列出','万能的开彩日历还没有列出'),'/ta/':('2 பிப் 2027','9 பிப் 2027','Cash Sweep அதிகாரப்பூர்வ தளத்தில் உள்ளது','Magnum நாட்காட்டியில் இன்னும் இல்லை')}
for l,w in F.items():
    t=get(l+'special-draw/')[1].decode(); ck(all(x in t for x in w),'February dates and source live',l,[x for x in w if x not in t])
ck(b'"20270202"' in a and b'"20270209"' in a,'live board knows 2 and 9 Feb are draw nights')
print('TOTAL 2027 live check problems',bad)
