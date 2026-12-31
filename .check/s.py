import sys
from playwright.sync_api import sync_playwright
eng=sys.argv[1]; ok=bad=0
P=['super-j3-j9-result/','ms/super-j3-j9-result/','zh/super-j3-j9-result/','ta/super-j3-j9-result/','zh/gd-lotto-result/','magnum-4d-result/','ms/magnum-4d-result/2023/','keputusan/2026-11-05/','keputusan/2026-12-30/','keputusan/2023/05/','keputusan/','dream/snake/','ms/mimpi/','4d/6500-6999/','4d-statistics/','guide/','zh/guide/magnum-4d/','check-4d-number/','special-draw/','info/','sitemap/','privacy/','data-policy/','sabah-sarawak-4d-result/','popular-4d-numbers/']
def t(c,m):
    global ok,bad
    if c: ok+=1
    else: bad+=1; print('BAD',eng,m)
with sync_playwright() as p:
    b=getattr(p,eng).launch()
    for port in (8101,8102):
        pg=b.new_page(viewport={'width':360,'height':780}); pg.goto(f'http://localhost:{port}/4d/6500-6999/'); pg.wait_for_timeout(500)
        print(eng,port,pg.evaluate("""()=>[document.documentElement.scrollWidth-innerWidth,[...document.querySelectorAll('body *')].filter(e=>e.getBoundingClientRect().right>innerWidth+.5).slice(0,6).map(e=>e.tagName+'.'+e.className+' '+e.textContent.slice(0,60)+' '+e.getBoundingClientRect().right)]"""))
print('OKDONE')
