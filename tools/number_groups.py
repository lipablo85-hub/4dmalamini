"""The 10,000 4D numbers, packed into a few long pages instead of one page each (31 Dec 2026).

/4d/                 hub: every group page, number search
/4d/0000-0499/ ...   PER numbers a page: meaning in four languages, times won, last win; #0123 is the place of one number
/4dh/01.json ...     every win of 100 numbers, read only when a visitor opens a number (never a page for search engines)

Old addresses /4d/NNNN/ and /4d/k000-k999/ answer 301 to the number's place: functions/4d/[n].js.
href(n) below is the ONE rule for a number's address. Two copies of it live outside Python and must change together
with PER: NH() in page.template.html and lib/numhref.js (tools/check_numbers.py compares all three)."""
import hashlib
import json
from collections import Counter
from pathlib import Path

PER = 500


def slug(n) -> str:
    a = int(n) // PER * PER
    return f"{a:04d}-{a + PER - 1:04d}"


def path(n) -> str:
    """Site path of one number's place, e.g. 4d/6500-6999/#6609."""
    return f"4d/{slug(n)}/#{int(n):04d}"


CSS = """.nf{display:flex;gap:8px;margin:14px 0}.nf input{flex:1;min-width:0;height:48px;border-radius:14px;border:1px solid #233862;background:#0F1F3D;color:#F8F4E8;font:800 20px/1 ui-monospace,Menlo,Consolas,monospace;letter-spacing:.2em;text-align:center}.nf input::placeholder{color:#7E8DAE;letter-spacing:.06em;font-size:15px}.nf button{height:48px;padding:0 18px;border:0;border-radius:14px;background:#E9C46B;color:#07142B;font:800 15px/1 inherit;cursor:pointer}
.ng{overflow-anchor:none;list-style:none;margin:0;padding:0}.gs h2{scroll-margin-top:12px}
.ng li{display:grid;grid-template-columns:66px minmax(0,1fr);gap:0 10px;padding:10px 0;border-bottom:1px solid #1A2C50;scroll-margin-top:12px;cursor:pointer}
.ng .n{font:800 21px/1.3 ui-monospace,"SF Mono",Menlo,Consolas,monospace;color:#E9C46B;text-decoration:none;padding:2px 0;min-height:44px}
.ng p{margin:0;font-size:15px;line-height:1.4;overflow-wrap:anywhere}.ng p+p{font-size:13px;color:#A9B4CC}.ng p.r{color:#C9D4EA}
.ng li:target{min-height:1240px;align-content:start}.ng li.on,.ng li:target{background:#0F1F3D;border:1px solid #E9C46B;border-radius:16px;padding:12px;margin:8px 0}.dt .hx{min-height:560px}.dt{cursor:auto}
.dt{grid-column:1/-1;margin-top:10px}.dt .pc{display:block;width:100%;max-width:240px;aspect-ratio:1;border-radius:14px;background:#172A4D no-repeat;background-size:500% 500%}
.dt .sum{margin-top:12px}.dt .sum div{padding:10px 4px}.dt h3{font-size:14px;margin:16px 0 6px}.dt table{font-size:13.5px}.dt td a{display:inline-block;min-height:24px}.dt .mr{width:100%;min-height:44px;margin-top:8px;border-radius:12px;border:1px solid #233862;background:#172A4D;color:#F8F4E8;font:700 14px/1 inherit;cursor:pointer}
.dt .bx{display:flex;flex-wrap:wrap;gap:6px}.dt .bx a{display:inline-flex;align-items:center;min-height:40px;padding:0 10px;border-radius:10px;background:#172A4D;color:#F8F4E8;text-decoration:none;font:700 14px/1 ui-monospace,Menlo,Consolas,monospace}
.dt .sh{display:flex;gap:8px;margin-top:14px}.dt .sh a,.dt .sh button{flex:1;display:flex;align-items:center;justify-content:center;min-height:46px;border-radius:12px;border:0;font:800 14px/1 inherit;color:#fff;text-decoration:none;cursor:pointer;background:#177A45}.dt .sh button{background:#172A4D;border:1px solid #233862}
.f1 td:last-child{white-space:nowrap}@media(max-width:374px){.f1 td{padding-left:3px;padding-right:3px}}.f1 td:first-child a{font:800 17px/1 ui-monospace,Menlo,Consolas,monospace;text-decoration:none}.g20{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:8px}.g20 a,.g20 b{display:flex;align-items:center;justify-content:center;min-height:46px;border-radius:12px;background:#0F1F3D;border:1px solid #233862;color:#F8F4E8;text-decoration:none;font:800 15px/1 ui-monospace,Menlo,Consolas,monospace}.g20 b{border-color:#E9C46B;color:#E9C46B}@media(max-width:350px){.f1 td:last-child{white-space:normal}}@media(min-width:560px){.g20{grid-template-columns:repeat(4,minmax(0,1fr))}}"""

# Runs on the group pages and the hub. A number opens in its own row: picture, every win (from /4dh/NN.json), box, share.
JS = r"""(function(){
var PER=__PER__,OP=__OP__,PZ=["","1st · Pertama","2nd · Kedua","3rd · Ketiga","Special · Istimewa","Consolation · Saguhati"],BM=__BM__,D=document,cache={};
function p4(x){return("000"+x).slice(-4)}
function href(n){var a=Math.floor(+n/PER)*PER;return"/4d/"+p4(a)+"-"+p4(a+PER-1)+"/#"+n}
function day(s){return(+s.slice(6,8))+" "+BM[+s.slice(4,6)-1]+" "+s.slice(0,4)}
function data(n){var k=n.slice(0,2);return cache[k]||(cache[k]=fetch("/4dh/"+k+".json").then(function(r){if(!r.ok)throw 0;return r.json()}).catch(function(e){delete cache[k];throw e}))}
function perms(n){var o={};(function f(a,r){if(!r)o[a]=1;for(var i=0;i<r.length;i++)f(a+r[i],r.slice(0,i)+r.slice(i+1))})("",n);delete o[n];return Object.keys(o).sort()}
function rows(h){return h.map(function(x){var d=x.slice(0,8),k=OP[x[8]];return'<tr><td><a href="/keputusan/'+d.slice(0,4)+"-"+d.slice(4,6)+"-"+d.slice(6)+'/">'+day(d)+"</a></td><td>"+k+"</td><td>"+PZ[+x[9]]+"</td></tr>"}).join("")}
function close(li){li.classList.remove("on");var d=li.querySelector(".dt");if(d)d.remove()}
function open(n){
  var li=D.getElementById(n);if(!li||li.tagName!=="LI")return null;
  if(li.classList.contains("on"))return li;
  D.querySelectorAll(".ng li.on").forEach(close);
  li.classList.add("on");
  var o=+n,c=o%25,u=location.origin+href(n),mean=[].map.call(li.querySelectorAll("p:first-of-type"),function(e){return e.textContent})[0]||"",tx="4D "+n+" = "+mean+". Pernah menang? Semak di sini:";
  var bx=perms(n).map(function(x){return'<a href="'+href(x)+'">'+x+"</a>"}).join("");
  var d=D.createElement("div");d.className="dt";
  d.innerHTML='<i class="pc" role="img" aria-label="4D '+n+'" style="background-image:url(/img/d2/240/'+("00"+Math.floor(o/25)).slice(-3)+'.avif);background-position:'+c%5*25+"% "+Math.floor(c/5)*25+'%"></i>'+
    '<div class="hx"><p>Memuatkan rekod… · Loading…</p></div>'+
    (bx?"<h3>Susunan digit sama (Box)</h3><div class=\"bx\">"+bx+"</div>":"")+
    '<h3>Buka '+n+' dalam semakan · Open in the checker</h3><div class="bx"><a href="/ms/#'+n+'">BM</a><a href="/#'+n+'">English</a><a href="/zh/#'+n+'">中文</a><a href="/ta/#'+n+'">தமிழ்</a></div>'+
    '<div class="sh"><button type="button">Kongsi · Share</button><a target="_blank" rel="noopener" href="https://api.whatsapp.com/send?text='+encodeURIComponent(tx+" "+u)+'">WhatsApp</a></div>';
  li.appendChild(d);
  d.querySelector(".sh button").onclick=function(){var b=this;if(navigator.share)navigator.share({title:"4D "+n,text:tx,url:u}).catch(function(){});else if(navigator.clipboard)navigator.clipboard.writeText(tx+" "+u).then(function(){b.textContent="Pautan disalin · Copied"})};
  var hx=d.querySelector(".hx");
  data(n).then(function(j){
    var h=(j[+n.slice(2)]||"").match(/.{10}/g)||[],t=0,s=0,m=10;
    h.forEach(function(x){+x[9]<4?t++:x[9]==="4"&&s++});
    hx.innerHTML='<div class="sum"><div><b>'+h.length+"</b><span>Menang</span></div><div><b>"+t+"</b><span>1st–3rd</span></div><div><b>"+s+"</b><span>Istimewa</span></div><div><b>"+(h.length-t-s)+"</b><span>Saguhati</span></div></div>"+
      (h.length?"<h3>Sejarah menang · Every win</h3><table><tbody>"+rows(h.slice(0,m))+"</tbody></table>"+(h.length>m?'<button type="button" class="mr">Tunjuk semua '+h.length+" · Show all</button>":""):"");
    var b=hx.querySelector(".mr");if(b)b.onclick=function(){hx.querySelector("tbody").innerHTML=rows(h);b.remove()}
  }).catch(function(){hx.innerHTML='<p><a href="/ms/#'+n+'">Lihat sejarah penuh '+n+" · Full history ›</a></p>"});
  return li}
function go(){var n=location.hash.slice(1);if(!/^\d{4}$/.test(n))return;var li=open(n);if(li){li.scrollIntoView();requestAnimationFrame(function(){requestAnimationFrame(function(){li.scrollIntoView()})})}}
function tap(e){
  var li=e.target.closest&&e.target.closest(".ng li");if(!li||e.ctrlKey||e.metaKey||e.shiftKey)return;
  var a=e.target.closest("a,button");if(a&&a.className!=="n")return;
  if(e.target.closest(".dt"))return;
  if(a)e.preventDefault();
  if(li.classList.contains("on")){close(li);history.replaceState(null,"",location.pathname)}else{var y=li.getBoundingClientRect().top;open(li.id);scrollBy(0,li.getBoundingClientRect().top-y);history.replaceState(null,"","#"+li.id)}}
/* on each list, not on the document: Safari on iPhone only turns a tap on plain text into a click when a parent element listens */
D.querySelectorAll(".ng").forEach(function(u){u.addEventListener("click",tap)});
D.querySelectorAll(".nf").forEach(function(f){var i=f.querySelector("input");
  i.addEventListener("input",function(){i.value=i.value.replace(/\D/g,"").slice(0,4)});
  f.addEventListener("submit",function(e){e.preventDefault();if(!/^\d{4}$/.test(i.value)){i.focus();return}i.blur();
    var u=href(i.value);if(u.split("#")[0]===location.pathname&&location.hash==="#"+i.value)go();else location.href=u})});
addEventListener("hashchange",go);go()})();"""

FORM = ('<form class="nf" action="/ms/" method="get" role="search"><input name="n" inputmode="numeric" pattern="[0-9]{4}" maxlength="4" required autocomplete="off" '
        'placeholder="cth. 6609" aria-label="Cari nombor 4 digit · Find a 4-digit number"><button type="submit">Cari · Find</button></form>')


def build(site, last: str) -> None:
    from seo_pages import BULAN, OPS, PRIZE, SHORTN, d8, esc
    B3 = [b[:3] for b in BULAN]
    js = (JS.replace("__PER__", str(PER)).replace("__OP__", json.dumps({k: SHORTN[k] for k, _, _, _ in OPS}, separators=(",", ":")))
          .replace("__BM__", json.dumps(B3, separators=(",", ":"))))
    cn = "assets/ng." + hashlib.sha256(CSS.encode()).hexdigest()[:8] + ".css"
    jn = "assets/ng." + hashlib.sha256(js.encode()).hexdigest()[:8] + ".js"
    (site.out / cn).write_text(CSS, encoding="utf-8")
    (site.out / jn).write_text(js, encoding="utf-8")
    head = f'<link rel="stylesheet" href="{site.u(cn)}"><script defer src="{site.u(jn)}"></script>'
    # arriving at one number (#6609): start its picture with the page instead of after the script
    head += ('<script>(function(){var h=location.hash.slice(1);if(/^\\d{4}$/.test(h)){var l=document.createElement("link");l.rel="preload";l.as="image";l.type="image/avif";'
             'l.setAttribute("fetchpriority","high");l.href="/img/d2/240/"+("00"+Math.floor(h/25)).slice(-3)+".avif";document.head.appendChild(l)}})()</script>')

    nums = [f"{i:04d}" for i in range(10000)]
    hits = {n: sorted(site.hits.get(n, []), key=lambda h: h[0], reverse=True) for n in nums}
    dm = lambda s: f"{d8(s).day} {B3[d8(s).month - 1]} {d8(s).year}"
    dl = lambda s: f'<a href="{site.u(f"keputusan/{d8(s).isoformat()}/")}">{dm(s)}</a>'
    since = f"{B3[d8(site.dates[0]).month - 1]} {d8(site.dates[0]).year}"
    nl = lambda n: f'<a href="{site.num(n)}">{n}</a>'

    # every win, 100 numbers a file: YYYYMMDD + company letter + prize 1-5, newest first
    hd = site.out / "4dh"
    hd.mkdir(exist_ok=True)
    for k in range(100):
        (hd / f"{k:02d}.json").write_text(json.dumps(["".join(h[0] + h[1] + str(h[3]) for h in hits[f"{k:02d}{j:02d}"]) for j in range(100)], separators=(",", ":")))

    def row(n):
        e, h = site.dict.get(n, {}), hits[n]
        a = " ".join(x for x in (f'<span lang="zh-Hans">{esc(e.get("zh"))}</span>' if e.get("zh") else "", esc(e.get("en"))) if x)
        b = " · ".join(x for x in (esc(e.get("ms")), f'<span lang="ta">{esc(e.get("ta"))}</span>' if e.get("ta") else "") if x)
        w = f'Menang {len(h)}× · terakhir {dl(h[0][0])}, {SHORTN[h[0][1]]}, {PRIZE[h[0][3]][0]}' if h else f"Belum menang sejak {since}"
        return f'<li id="{n}"><a class="n" href="#{n}">{n}</a><div><p>{a}</p><p>{b}</p><p class="r">{w}</p></div></li>'

    import dream_pages as DP
    tof = DP.topics_of(site)
    groups = [nums[a:a + PER] for a in range(0, 10000, PER)]
    dash = lambda g: f"{g[0]}–{g[-1]}"
    nav20 = lambda cur: '<div class="g20">' + "".join(
        f"<b aria-current=\"page\">{dash(g)}</b>" if g is cur else f'<a href="{site.u("4d/" + slug(g[0]) + "/")}">{dash(g)}</a>' for g in groups) + "</div>"
    for gi, g in enumerate(groups):
        r, tot = dash(g), sum(len(hits[n]) for n in g)
        most = sorted(g, key=lambda n: (-len(hits[n]), n))[:10]
        cold = sorted((n for n in g if hits[n]), key=lambda n: (hits[n][0][0], n))[:10]
        firsts = sorted(((h[0], h[1], n) for n in g for h in hits[n] if h[3] == 1), reverse=True)
        fc = Counter(n for _, _, n in firsts)
        rep = sorted((n for n in fc if fc[n] > 1), key=lambda n: (-fc[n], n))[:12]
        # the dream topics that have most of their numbers here
        tc = Counter(t[1] for n in g for t in tof.get(n, []))
        tt = {t[1]: t for n in g for t in tof.get(n, [])}
        dreams = "".join(f'<a href="{site.u(DP.paths(tt[k])["ms"])}">Mimpi {esc(tt[k][2])}<small>{c} nombor</small></a>' for k, c in tc.most_common(8) if len(site._dream_m[k]) >= 3)
        nav, ld = site.crumbs([("4D Malam Ini", ""), ("Kamus 4D", "4d/"), (r, None)])
        chips = lambda ns, f: '<div class="chips">' + "".join(f'<a class="mono" href="{site.num(n)}">{n}<small>{f(n)}</small></a>' for n in ns) + "</div>"
        days = (d8(last) - d8(hits[cold[0]][0][0])).days
        jump = '<div class="chips">' + "".join(f'<a class="mono" href="#s{g[a]}">{g[a]}–{g[a + 99]}</a>' for a in range(0, PER, 100)) + "</div>"
        secs = "".join(f'<section class="gs"><h2 id="s{g[a]}">{g[a]}–{g[a + 99]}</h2><ul class="ng">{"".join(row(n) for n in g[a:a + 100])}</ul></section>' for a in range(0, PER, 100))
        ft = "".join(f"<tr><td>{nl(n)}</td><td>{esc(site.dict.get(n, {}).get('ms') or '')}</td><td>{SHORTN[k]}</td><td>{dl(d)}</td></tr>" for d, k, n in firsts[:6])
        m0 = most[0]
        body = (f'{nav}<h1>Nombor 4D {r}: maksud &amp; rekod menang<small><span lang="en">4D numbers {r}: meanings and past wins</span> · <span lang="zh-Hans">万字图 {r} 号码含义与中奖记录</span></small></h1>{FORM}'
                f'<p>{PER} nombor daripada {g[0]} hingga {g[-1]} menang {tot:,} kali sejak {since} di 11 syarikat. Paling kerap ialah <b>{m0}</b> ({len(hits[m0])} kali). '
                f'Paling lama menunggu ialah <b>{cold[0]}</b>, {days} hari sejak {dm(hits[cold[0]][0][0])}. Ketik mana-mana nombor untuk gambar dan semua tarikh menang.</p>'
                f'<p lang="en">These {PER} numbers won {tot:,} times since {d8(site.dates[0]):%b %Y}. The most drawn is {m0} ({len(hits[m0])} times). {cold[0]} has waited longest, {days} days. Tap a number for its picture and every winning date.</p>'
                f'<p lang="zh-Hans">这 {PER} 个号码自{d8(site.dates[0]).year}年{d8(site.dates[0]).month}月以来共中奖 {tot:,} 次。最常开出的是 {m0}（{len(hits[m0])} 次），最久没开的是 {cold[0]}（{days} 天）。点号码可看图片和全部中奖日期。</p>'
                f'<h2>Terus ke · Jump to</h2>{jump}'
                f'<h2>Hadiah pertama terkini · Latest 1st prizes</h2><table class="f1"><tbody>{ft}</tbody></table>'
                f'<h2>Paling kerap menang · Most drawn</h2>{chips(most, lambda n: f"{len(hits[n])}×")}'
                f'<h2>Paling lama tidak menang · Longest wait</h2>{chips(cold, lambda n: f"{(d8(last) - d8(hits[n][0][0])).days} hari")}'
                + (f'<h2>Hadiah pertama lebih sekali · Repeat 1st prize</h2>{chips(rep, lambda n: f"{fc[n]}×")}' if rep else "")
                + secs
                + (f'<h2>Mimpi dalam kumpulan ini · Dreams in this group</h2><div class="chips">{dreams}</div>' if dreams else "")
                + f'<h2>Nombor lain · Other numbers</h2>{nav20(g)}'
                f'<p class="note">Keputusan lepas tidak mengubah peluang cabutan akan datang. <span lang="en">Past results do not change the odds of future draws.</span></p>'
                + site.verified(site.date_sh(last), "Statistik dikemas kini selepas cabutan"))
        data = {"@context": "https://schema.org", "@type": "Dataset", "name": f"Nombor 4D {r}: maksud dan rekod menang", "inLanguage": ["ms", "en", "zh-Hans", "ta"],
                "description": f"Maksud dalam empat bahasa, jumlah menang dan kemenangan terakhir bagi {PER} nombor 4D daripada {g[0]} hingga {g[-1]}, daripada cabutan Malaysia sejak {since}.",
                "url": site.site + f"4d/{slug(g[0])}/", "isAccessibleForFree": True, "license": "https://creativecommons.org/licenses/by/4.0/",
                "dateModified": d8(last).isoformat(), "temporalCoverage": f"{d8(site.dates[0]).isoformat()}/{d8(last).isoformat()}",
                "creator": {"@type": "Organization", "name": "4D Malam Ini", "url": site.site}}
        lm = max(hits[n][0][0] for n in g if hits[n])
        site.page(f"4d/{slug(g[0])}/", f"Nombor 4D {r}: Maksud 万字图 & Rekod Menang | 4D Malam Ini",
                  f"Maksud {PER} nombor 4D {r} dalam 万字图 (BM, English, 中文, தமிழ்), berapa kali setiap satu menang sejak {since} dan tarikh menang terakhir.",
                  body, "ms", [ld, data], d8(lm).isoformat(), head=head)

    allf = sorted(((h[0], h[1], n) for n in nums for h in hits[n] if h[3] == 1), reverse=True)[:10]
    nav, ld = site.crumbs([("4D Malam Ini", ""), ("Kamus 4D", None)])
    ft = "".join(f"<tr><td>{nl(n)}</td><td>{esc(site.dict.get(n, {}).get('ms') or '')}</td><td>{SHORTN[k]}</td><td>{dl(d)}</td></tr>" for d, k, n in allf)
    site.page("4d/", "Kamus 4D 万字图 0000–9999: cari maksud nombor & mimpi | 4D Malam Ini",
              "Kamus 4D 万字图 lengkap 0000–9999 dengan gambar dan maksud dalam Bahasa Melayu, English, 中文 dan தமிழ். Cari nombor untuk mimpi anda.",
              f'{nav}<h1>Kamus 4D 万字图 0000–9999<small>4D dictionary · 万字图 · 4D அகராதி</small></h1>{FORM}'
              f'<p>10,000 nombor dengan gambar, maksud dalam empat bahasa dan rekod menang sejak {since}. Taip nombor, pilih kumpulan, atau <a href="{site.u("?tab=dict")}">cari dengan perkataan</a>.</p>'
              f'<p lang="en">All 10,000 numbers with a picture, a meaning in four languages and their winning record. Type a number or pick a group.</p>'
              f'{nav20(None)}<h2>Hadiah pertama terkini · Latest 1st prizes</h2><table class="f1"><tbody>{ft}</tbody></table>', "ms", [ld], d8(last).isoformat(), head=head)
