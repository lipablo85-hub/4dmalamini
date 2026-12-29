"""Static, crawlable pages for 4D Malam Ini: one page per 4D number (10,000) and per draw date,
hub pages linking to them, language versions of the home page, sitemap.xml, robots.txt and 404.html.
Called from build.py. Pure standard library."""
import datetime as dt
import html as H
import json
import re
from collections import defaultdict
from pathlib import Path

OPS = [("M", "Magnum 4D", "万能", "#E9C46B"), ("D", "Da Ma Cai", "大马彩", "#4C8DFF"), ("T", "Sports Toto", "多多", "#FF5A5F"), ("G", "GD Lotto", "豪龙", "#F27BA5"), ("N", "9 Lotto", "9 Lotto", "#2EC4B6"), ("S", "Singapore 4D", "新加坡万字", "#38BDF8"), ("C", "Cash Sweep", "砂拉越大万", "#4ADE80"), ("B", "Sabah 88", "沙巴88", "#E5484D"), ("H", "Sandakan 4D", "山打根", "#FACC15"), ("J", "Super J3 3pm", "J3 下午3点", "#A78BFA"), ("K", "Super J9 9pm", "J9 晚上9点", "#FB923C")]
PRIZE = {1: ("Hadiah Pertama", "1st Prize", "头奖"), 2: ("Hadiah Kedua", "2nd Prize", "二奖"), 3: ("Hadiah Ketiga", "3rd Prize", "三奖"),
         4: ("Istimewa", "Special", "特别奖"), 5: ("Saguhati", "Consolation", "安慰奖")}
HC = {"M": "#FFF200", "D": "#000080", "T": "#C00000", "G": "#B0121B", "N": "#0E8F86", "J": "#5B21B6", "K": "#C2410C", "S": "#B91C2C", "C": "#0B7A3B", "B": "#D7141A", "H": "#14532D"}
SHORTN = {"M": "Magnum", "T": "Toto", "D": "Da Ma Cai", "G": "GD Lotto", "N": "9 Lotto", "S": "Singapore", "C": "Cash Sweep", "B": "Sabah 88", "H": "Sandakan", "J": "Super J3", "K": "Super J9"}
CHECK = "check-4d-number/"
LPRE = {"en": "", "zh-Hans": "zh/", "zh": "zh/", "ta": "ta/"}
# section roots that exist in all four languages: Malay-namespace pages (/keputusan/, /4d/) must
# link to the ms/ copy, not the prefix-free English one.
MSROOT = re.compile(r"^(magnum-4d-result|da-ma-cai-result|sports-toto-result|gd-lotto-result|9-lotto-result|"
                    r"singapore-4d-result|cash-sweep-result|sabah-88-4d-result|sandakan-4d-result|sabah-sarawak-4d-result|super-j3-j9-result|info|about|"
                    r"guide|special-draw|4d-statistics|popular-4d-numbers|sitemap)/")


def localize(doc: str, lang: str) -> str:
    """Home and app links (/, /?...) go to the home page in the page's own language; Malay pages also use the
    ms/ copy of sections that have one. Date (keputusan/) and number (4d/) links stay on those static pages in every
    language: until 17 Dec 2026 English/Chinese/Tamil pages linked /?d=YYYYMMDD and /?n=NNNN instead, ~50,000
    links to home-page query URLs that Google crawled and indexed as duplicates of the real date and number pages.
    Links marked rel="nofollow" (the "view in your language" app links) are left as written."""
    if lang not in LPRE and lang != "ms":
        return doc
    pre = "/" + LPRE.get(lang, "ms/")

    def f(m):
        h = re.sub(r"^(https://www\.4dmalamini\.com)?/", "", m.group(2))
        if lang == "ms" and not (h == "" or h.startswith("?")):
            return m.group(1) + "/ms/" + h + m.group(3) if MSROOT.match(h) else m.group(0)
        if h == "" or h.startswith("?"):
            return m.group(1) + pre + h + m.group(3)
        if lang == "ms":
            return m.group(0)
        return m.group(0)
    def tag(t):
        return t.group(0) if "hreflang=" in t.group(0) or 'rel="nofollow"' in t.group(0) else re.sub(r'(\bhref=")([^"]*)(")', f, t.group(0), count=1)
    return re.sub(r"<a\b[^>]*>", tag, doc)


OPSLUG = {"M": "magnum-4d-result", "D": "da-ma-cai-result", "T": "sports-toto-result", "G": "gd-lotto-result", "N": "9-lotto-result", "S": "singapore-4d-result",
          "C": "cash-sweep-result", "B": "sabah-88-4d-result", "H": "sandakan-4d-result", "J": "super-j3-j9-result", "K": "super-j3-j9-result"}
HARI = ["Isnin", "Selasa", "Rabu", "Khamis", "Jumaat", "Sabtu", "Ahad"]
BULAN = ["Januari", "Februari", "Mac", "April", "Mei", "Jun", "Julai", "Ogos", "September", "Oktober", "November", "Disember"]
LANG_META = {
    "en": ("4D Malam Ini — Malaysia 4D Results Tonight, 5-Year History & 4D Dictionary",
           "Tonight's Magnum, Sports Toto and Da Ma Cai 4D results. Check any number against 5 years of draws and look it up in the 万字图 4D dictionary. English, BM, 中文, தமிழ்."),
    "ms": ("4D Malam Ini — Keputusan 4D Malaysia Malam Ini, Sejarah 5 Tahun & Kamus 4D",
           "Keputusan 4D Magnum, Sports Toto dan Da Ma Cai malam ini. Semak mana-mana nombor dengan rekod 5 tahun dan cari maksudnya dalam kamus 4D 万字图."),
    "zh": ("4D Malam Ini — 今晚万字成绩、5年中奖历史与万字图",
           "今晚万能、多多、大马彩万字成绩。查询任何号码过去5年的中奖记录，并在万字图查看号码含义。"),
    "ta": ("4D Malam Ini — இன்றிரவு மலேசியா 4D முடிவுகள், 5 ஆண்டு வரலாறு & 4D அகராதி",
           "இன்றிரவு Magnum, Sports Toto, Da Ma Cai 4D முடிவுகள். எந்த எண்ணையும் 5 ஆண்டு குலுக்கல்களுடன் சரிபார்த்து, 万字图 4D அகராதியில் பொருளைப் பாருங்கள்."),
}
HTML_LANG = {"en": "en", "ms": "ms", "zh": "zh-Hans", "ta": "ta"}

BN_ICONS = ['<svg aria-hidden="true" width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="3" width="7" height="7" rx="1.5"></rect><rect x="14" y="3" width="7" height="7" rx="1.5"></rect><rect x="3" y="14" width="7" height="7" rx="1.5"></rect><rect x="14" y="14" width="7" height="7" rx="1.5"></rect></svg>', '<svg aria-hidden="true" width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><circle cx="11" cy="11" r="7"></circle><path d="m20 20-3.5-3.5"></path></svg>', '<svg aria-hidden="true" width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M4 19.5A2.5 2.5 0 0 1 6.5 17H20V3H6.5A2.5 2.5 0 0 0 4 5.5z"></path><path d="M4 19.5A2.5 2.5 0 0 0 6.5 22H20v-5"></path></svg>', '<svg aria-hidden="true" width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="10"></circle><path d="M12 11v6"></path><path d="M12 7.5h.01"></path></svg>']
BN_LAB = {"ms": ("Keputusan", "Semak nombor", "Kamus", "Info"), "en": ("Results", "Check number", "Dictionary", "Info"),
          "zh-Hans": ("开彩成绩", "查号码", "万字字典", "资讯"), "ta": ("முடிவுகள்", "எண் சரிபார்ப்பு", "அகராதி", "தகவல்")}
LIVEJS = ("<script>(function(){var d=new Date(Date.now()+288e5),m=d.getUTCHours()*60+d.getUTCMinutes();"
          "if((m>=895&&m<930)||(m>=1105&&m<1215)||(m>=1255&&m<1290)){var a=document.querySelector('.bnav a');if(a)a.classList.add('lvn')}})()</script>")
BN_CSS = (".bnav{position:fixed;left:0;right:0;bottom:0;z-index:6;background:rgba(10,24,50,.96);backdrop-filter:blur(10px);-webkit-backdrop-filter:blur(10px);border-top:1px solid #1A2C50;padding:6px 8px calc(8px + env(safe-area-inset-bottom))}"
          ".bnav .bw{max-width:560px;margin:0 auto;display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:4px}"
          ".bnav a{text-decoration:none;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:3px;min-height:54px;border-radius:14px;color:#9AA6C0;font-size:11px;font-weight:800;line-height:1.15;text-align:center;padding:4px}"
          ".bnav a[aria-current]{color:#E9C46B;background:#13254A}.bnav .lvn{color:#FF6B6B!important}.bnav .lvn svg{display:none}.bnav .lvn::before{content:\"LIVE\";display:grid;place-items:center;height:22px;padding:0 7px;border-radius:6px;background:#FF3B3B;color:#fff;font:800 11px/1 system-ui,sans-serif;letter-spacing:.06em;box-shadow:0 0 0 0 rgba(255,59,59,.6);animation:lvb 1.2s ease-in-out infinite}@keyframes lvb{0%,100%{opacity:1;box-shadow:0 0 0 0 rgba(255,59,59,.55)}50%{opacity:.45;box-shadow:0 0 0 6px rgba(255,59,59,0)}}@media (prefers-reduced-motion:reduce){.bnav .lvn::before{animation:none}}body{padding-bottom:calc(80px + env(safe-area-inset-bottom))}")


CSS = """*{box-sizing:border-box}""" + BN_CSS + """body{margin:0;background:#07142B;color:#F8F4E8;font:16px/1.55 system-ui,-apple-system,"Segoe UI",Roboto,"Noto Sans","Noto Sans Tamil","PingFang SC","Microsoft YaHei",sans-serif}
a{color:#E9C46B}a:hover{color:#F3D892}.lst{transform-box:view-box;transform-origin:432px 122px}.lsp{transform-box:fill-box;transform-origin:center;opacity:0}.lgl{opacity:0}@media (prefers-reduced-motion:no-preference){.lst{animation:ltw 3.6s ease-in-out infinite}.lsp{animation:lpop 3.6s ease-in-out infinite}.lsp.s2{animation-delay:1.2s}.lsp.s3{animation-delay:2.3s}.lgl{animation:lgl 3.6s ease-in-out infinite}}@keyframes ltw{0%,100%{transform:scale(1) rotate(0);opacity:1}45%{transform:scale(.72) rotate(-12deg);opacity:.75}55%{transform:scale(1.22) rotate(18deg);opacity:1;filter:drop-shadow(0 0 10px #FFE7A3)}70%{transform:scale(1) rotate(0)}}@keyframes lpop{0%,60%,100%{opacity:0;transform:scale(.2) rotate(0)}70%{opacity:1;transform:scale(1) rotate(45deg)}82%{opacity:0;transform:scale(.3) rotate(90deg)}}@keyframes lgl{0%,50%{stroke-dashoffset:40;opacity:0}55%{opacity:.95}85%{stroke-dashoffset:-360;opacity:.95}90%,100%{stroke-dashoffset:-380;opacity:0}}header svg{overflow:visible}:focus-visible{outline:2px solid #E9C46B;outline-offset:2px}
.w{max-width:720px;margin:0 auto;padding:0 16px 48px}
header{border-bottom:1px solid #1A2C50;background:#0A1832}header .w{display:flex;align-items:center;gap:10px;padding:10px 16px}
header a{display:flex;align-items:center;gap:10px;color:#F8F4E8;text-decoration:none;font-weight:800;font-size:17px}
.bc{font-size:13px;color:#A9B4CC;margin:16px 0 6px}.bc a{color:#A9B4CC}
h1{font-size:26px;line-height:1.2;margin:6px 0 4px;letter-spacing:-.3px}h1 small{display:block;font-size:15px;font-weight:600;color:#A9B4CC;margin-top:4px}
h2{font-size:18px;margin:28px 0 10px}
.mono{font-family:ui-monospace,"SF Mono",Menlo,Consolas,monospace;font-variant-numeric:tabular-nums;font-weight:800}
.card{background:#0F1F3D;border:1px solid #233862;border-radius:18px;padding:16px;margin-top:14px}
.pic{display:block;width:100%;max-width:360px;aspect-ratio:1/1;border-radius:16px;overflow:hidden;background:#172A4D;margin:14px 0}
.pic img{display:block;width:100%;height:100%;object-fit:cover}
.pic .sp{display:block;width:100%;height:100%;background-size:500% 500%;background-repeat:no-repeat}
.shr{display:grid;grid-template-columns:1fr 48px 48px 48px;gap:8px;margin-top:12px}.shr .sb,.shr a{display:flex;align-items:center;justify-content:center;min-height:44px;padding:0 6px;border-radius:12px;border:0;font:inherit;font-size:13px;font-weight:800;color:#fff;text-decoration:none;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;cursor:pointer}.shr .sb{background:#172A4D;border:1px solid #233862;color:#F8F4E8}.shr .wa{background:#177A45}.shr .tg2{background:#1877B8}.shr .wc{background:#07A653}.shr .fb{background:#1B5FC2}
dl{display:grid;grid-template-columns:130px 1fr;gap:8px 12px;margin:0}dt{color:#A9B4CC;font-size:13px;font-weight:700}dd{margin:0}
.btn{display:inline-flex;align-items:center;justify-content:center;min-height:48px;padding:0 18px;border-radius:14px;background:#E9C46B;color:#07142B;font-weight:800;text-decoration:none;margin-top:14px}
.btn:hover{color:#07142B;background:#F3D892}
table{width:100%;border-collapse:collapse;font-size:14px}th,td{text-align:left;padding:9px 6px;border-bottom:1px solid #1A2C50}th{font-size:12px;color:#A9B4CC}
.sum{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:8px}.sum div{background:#172A4D;border-radius:12px;padding:10px;text-align:center}.sum b{display:block;font-size:22px}.sum span{font-size:12px;color:#A9B4CC}
.chips{display:flex;flex-wrap:wrap;gap:8px}.chips a{display:inline-flex;min-height:44px;align-items:center;padding:0 12px;border-radius:10px;background:#172A4D;text-decoration:none;color:#F8F4E8}
.op{border-left:4px solid;padding-left:12px}
.alng{margin:2px 0 12px;font-size:13px;opacity:.85}.alng a{display:inline-block;padding:6px 2px;min-height:24px}
.dnav{display:grid;grid-template-columns:44px 1fr 44px;gap:8px;align-items:center;margin:6px 0 10px}.dnav a,.dnav span{height:44px;border-radius:12px;display:grid;place-items:center;text-decoration:none;background:#0F1F3D;border:1px solid #233862;color:#C9D4EA;font-size:20px}.dnav span{opacity:.35}.dnav b{text-align:center;font-size:14px;line-height:1.25;color:#F8F4E8}.dnav b small{display:block;color:#9FB0D3;font-weight:600;font-size:11.5px}
.jmp{display:flex;gap:6px;overflow-x:auto;padding:2px 0 10px;scrollbar-width:none}.jmp a{flex:none;display:inline-flex;align-items:center;gap:6px;height:36px;padding:0 10px 0 6px;border-radius:999px;background:#0F1F3D;border:1px solid #233862;text-decoration:none;color:#E4EAF6;font-size:13px;font-weight:700}.jmp i{width:22px;height:22px;border-radius:6px;background:url(/img/op/tk11.webp) 0 0/242px 22px no-repeat}
.sl{background:#0F1F3D;border:1px solid #1D3157;border-radius:18px;overflow:hidden;margin:12px 0;scroll-margin-top:70px;position:relative}
.sl::before{content:"";position:absolute;left:0;right:0;top:0;height:3px;background:var(--ac)}
.sl .hd{display:flex;align-items:center;gap:10px;padding:14px 14px 10px}.sl .hd img{width:36px;height:36px;object-fit:contain;flex:none;border-radius:10px;background:#fff;padding:3px}
.sl .hd b,.sl .hd h2{display:block;font-size:16px;line-height:1.2;color:#F8F4E8;margin:0;font-weight:700}.sl .hd b i,.sl .hd h2 i{font-style:normal;color:#9FB0D3;font-weight:600;font-size:13px;margin-left:4px}.sl .hd small{display:block;font-size:12px;color:#9FB0D3}
.sl .hd a{margin-left:auto;flex:none;font-size:12px;font-weight:700;color:#9FB0D3;text-decoration:none}
.sl .t3{display:grid;grid-template-columns:repeat(3,1fr);gap:8px;padding:0 14px}.sl .t3 a{display:flex;flex-direction:column;align-items:center;padding:10px 0 8px;border-radius:12px;background:#07142B;text-decoration:none}
.sl .t3 small{font-size:10.5px;font-weight:800;letter-spacing:.06em;color:#9FB0D3;text-transform:uppercase}.sl .t3 b{font:800 26px/1.15 -apple-system,Roboto,"Segoe UI",Arial,sans-serif;color:#FFE7A3;letter-spacing:.03em}
.sl .t3 a:nth-child(2) b{color:#E4EAF6}.sl .t3 a:nth-child(3) b{color:#F0B98A}
.sl .sb{display:flex;justify-content:space-between;padding:14px 14px 6px;font-size:12px;font-weight:800;color:#C9D4EA}.sl .sb i{font-style:normal;color:#6F80A3;font-weight:600}
.sl .gr{display:grid;grid-template-columns:repeat(5,1fr);gap:4px;padding:0 14px}.sl .gr a{padding:8px 0;text-align:center;border-radius:8px;background:#132648;font:600 15.5px/1.1 -apple-system,Roboto,"Segoe UI",Arial,sans-serif;color:#E4EAF6;text-decoration:none;letter-spacing:.02em}
.sl .gr:last-of-type{padding-bottom:14px}.sl a:active{filter:brightness(1.3)}
.sl .j6{display:flex;justify-content:space-between;align-items:center;margin:10px 14px 14px;padding:8px 12px;border-radius:10px;background:rgba(233,196,107,.1);border:1px solid rgba(233,196,107,.35)}.sl .j6 small{font-weight:800;color:#E9C46B;font-size:11.5px;letter-spacing:.06em}.sl .j6 b{font:800 20px/1 -apple-system,Roboto,Arial,sans-serif;letter-spacing:.12em;color:#FFE7A3}
.arch{display:flex;align-items:center;justify-content:center;gap:6px;height:46px;margin:10px 0 4px;border-radius:999px;border:1px solid rgba(233,196,107,.45);background:rgba(233,196,107,.08);text-decoration:none;font-weight:800;font-size:14px}.top3{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:8px;margin-top:8px}
.top3 a,.g5 a{display:flex;flex-direction:column;align-items:center;justify-content:center;min-height:48px;border-radius:12px;background:#172A4D;text-decoration:none;color:#F8F4E8}
.top3 a .mono{font-size:22px}.top3 small{font-size:11px;color:#A9B4CC}
.g5{display:grid;grid-template-columns:repeat(5,minmax(0,1fr));gap:6px;margin-top:6px}.g5 a{min-height:44px;font-size:15px}
.lbl{font-size:12px;font-weight:800;color:#A9B4CC;margin-top:12px}
.kf{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:8px;margin-top:14px}.kf div{background:#0F1F3D;border:1px solid #233862;border-radius:14px;padding:10px 12px}.kf small{display:block;font-size:11.5px;color:#9FB0D3;font-weight:700}.kf b{display:block;font-size:17px;line-height:1.3;margin-top:2px}.kf a{text-decoration:none}.kf .wd{grid-column:1/-1}.bars{display:grid;gap:7px;margin:10px 0 4px}.bars a,.bars div{display:grid;grid-template-columns:96px 1fr 28px;align-items:center;gap:8px;font-size:13px;color:#C9D4EA;text-decoration:none}.bars i{display:block;height:12px;border-radius:6px;background:var(--c,#E9C46B);min-width:3px}.bars b{text-align:right;color:#F8F4E8}.bars .z i{background:#233862}.chips a small{margin-left:6px;color:#9FB0D3;font-weight:600}.chips a.hot{border:1px solid rgba(233,196,107,.5)}.note{font-size:12.5px;color:#9FB0D3;margin-top:18px}.pol h2{margin-top:26px}.pol li{margin:4px 0}.pol .card p{margin:6px 0}.pn{display:grid;grid-template-columns:1fr 1fr;gap:8px;margin-top:22px}.pn a{min-height:56px;display:flex;flex-direction:column;justify-content:center;padding:8px 12px;border-radius:14px;background:#0F1F3D;border:1px solid #233862;text-decoration:none;color:#F8F4E8;font-size:13.5px;font-weight:700;line-height:1.3}.pn a::before{content:attr(data-l);font-size:11px;font-weight:700;color:#9FB0D3}.pn a:last-child:not(:first-child){text-align:right}.pn span{display:block}
.vfy{display:flex;gap:8px;align-items:flex-start;margin:18px 0 0;padding:10px 12px;background:#0C1A33;border:1px solid #1D3157;border-radius:12px;font-size:12.5px;line-height:1.45;color:#9FB0D3}.vfy svg{flex:none;margin-top:2px;color:#4ADE80}.vfy b{color:#C9D4EA;font-weight:700}.vfy a{color:#E9C46B}.yg,.mg{display:grid;gap:9px;margin:14px 0 4px}.yg{grid-template-columns:repeat(2,minmax(0,1fr))}.mg{grid-template-columns:repeat(3,minmax(0,1fr))}.yg a,.mg a{display:block;padding:12px;border-radius:14px;background:#0F1F3D;border:1px solid #233862;text-decoration:none;color:#F8F4E8}.yg a b,.mg a b{display:block;font-size:19px;line-height:1.1;color:#E9C46B}.mg a b{font-size:15px}.yg a small,.mg a small{display:block;font-size:11.5px;color:#9FB0D3;margin-top:3px;line-height:1.35}.mg span{display:block;padding:12px;border-radius:14px;background:#0C1A33;border:1px solid #16254487;color:#5E6F90}.mg span b{display:block;font-size:15px;line-height:1.1}.dg{display:grid;gap:8px;margin:14px 0 4px}.dg a{display:grid;grid-template-columns:46px 1fr;align-items:center;gap:11px;padding:10px 12px;border-radius:14px;background:#0F1F3D;border:1px solid #233862;text-decoration:none;color:#F8F4E8}.dg a>b{text-align:center;font-size:20px;line-height:1;color:#E9C46B}.dg a>b i{display:block;font-style:normal;font-size:10.5px;color:#9FB0D3;margin-top:2px;font-weight:700}.dg a>span{display:block;min-width:0}.dg a>span u{display:block;text-decoration:none;font-size:13px;font-weight:700;line-height:1.3}.dg a>span em{display:block;font-style:normal;font-size:11.5px;color:#9FB0D3;margin-top:2px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}.list{columns:2;column-gap:18px;padding:0;list-style:none}.list li{break-inside:avoid;padding:5px 0;border-bottom:1px solid #1A2C50;font-size:14px}
.list a{text-decoration:none;color:#F8F4E8}.list .mono{color:#E9C46B;margin-right:8px}
footer{max-width:720px;margin:0 auto;padding:18px 16px 40px;font-size:12px;color:#A9B4CC;border-top:1px solid #1A2C50}.tgi{position:relative;display:grid;place-items:center;width:30px;height:30px;border-radius:50%;background:#fff;color:#1877B8;flex:none}.tgi::after{content:"";position:absolute;inset:0;border-radius:50%;border:2px solid #fff;animation:tgp 2s ease-out infinite}.tgi svg{margin-left:-2px;animation:tgf 3s ease-in-out infinite}@keyframes tgp{0%{transform:scale(1);opacity:.8}100%{transform:scale(1.7);opacity:0}}@keyframes tgf{0%,55%,100%{transform:none;opacity:1}70%{transform:translate(9px,-9px) scale(.6);opacity:0}71%{transform:translate(-9px,9px) scale(.6);opacity:0}85%{transform:none;opacity:1}}@media (prefers-reduced-motion:reduce){.tgi::after,.tgi svg{animation:none}}.tg{display:inline-flex;align-items:center;gap:10px;padding-left:7px!important;margin-top:14px;min-height:44px;padding:0 16px;border-radius:999px;background:#1877B8;color:#fff!important;font-weight:800;font-size:14px;text-decoration:none}
@media(max-width:520px){.list{columns:1}dl{grid-template-columns:110px 1fr}}"""



def esc(s: str) -> str:
    return H.escape(s or "", quote=True)


def d8(s: str) -> dt.date:
    return dt.date(int(s[:4]), int(s[4:6]), int(s[6:8]))


def tier(j: int) -> int:
    return j + 1 if j < 3 else (4 if j < 13 else 5)


class Site:
    def __init__(self, out: Path, site: str, base: str, data: dict, dict_lines: list, mark_svg: str):
        self.out, self.site, self.base = out, site.rstrip("/") + "/", base
        self.mark = mark_svg
        self.draws = {}            # op -> list of (date8, drawno, [23 nums]) oldest first
        for k, v in data.items():
            rows = []
            for r in v.split("|"):
                d, no, dg = r.split(",")
                rows.append((d, no, [dg[i:i + 4] for i in range(0, 92, 4)]))
            self.draws[k] = rows
        self.dates = sorted({r[0] for rows in self.draws.values() for r in rows})
        self.hits = defaultdict(list)  # number -> [(date8, op, drawno, tier)]
        self.ndraws = sum(len(rows) for rows in self.draws.values())
        for k, rows in self.draws.items():
            for d, no, nums in rows:
                for j, n in enumerate(nums):
                    self.hits[n].append((d, k, no, tier(j)))
        self.dict = {}
        for l in dict_lines:
            f = (l.split("|") + [""] * 7)[:7]
            self.dict[f[0]] = {"zh": f[2], "en": f[3], "ms": f[4], "ta": f[5], "img": f[6]}
        self.urls = []             # (path, lastmod)
        self.alts = {}             # canonical URL -> [(hreflang, href)] from the page head

    # ---------- helpers ----------
    def u(self, path: str) -> str:
        return self.base + path.lstrip("/")

    def page(self, path: str, title: str, desc: str, body: str, lang: str = "ms", ld: list | None = None, lastmod: str | None = None, head: str = "", foot: str | None = None) -> None:
        canon = self.site + path.lstrip("/")
        FT = {"ms": ("Rekod tidak rasmi untuk rujukan. Sahkan dengan syarikat sebelum menuntut hadiah. 21+ · Bukan Islam sahaja · Main secara bertanggungjawab.",
                     ("Semak nombor", "Arkib keputusan", "Kamus 4D 万字图", "Info 4D", "Dasar data", "Panduan 4D", "Peta laman"), "Hubungi kami · Telegram"),
              "en": ("Unofficial record for reference. Confirm with the operator before claiming a prize. 21+ · Non-Muslims only · Play responsibly.",
                     ("Check a number", "Results archive", "4D dictionary", "Info", "Data policy", "How to play", "Sitemap"), "Contact us · Telegram"),
              "zh-Hans": ("非官方记录，仅供参考。兑奖前请向公司核实。仅限21岁或以上非穆斯林 · 理性投注。",
                          ("查号码", "成绩记录", "万字图", "资讯", "数据政策", "玩法指南", "网站地图"), "联系我们 · Telegram"),
              "ta": ("அதிகாரப்பூர்வமற்ற குறிப்பு. பரிசு கோருவதற்கு முன் நிறுவனத்திடம் உறுதிப்படுத்துங்கள். 21+ · முஸ்லிம் அல்லாதவர்கள் மட்டும் · பொறுப்புடன் விளையாடுங்கள்.",
                     ("எண் சரிபார்ப்பு", "முடிவுகள் காப்பகம்", "4D அகராதி", "தகவல்", "தரவுக் கொள்கை", "விளையாடும் முறை", "தள வரைபடம்"), "தொடர்பு கொள்ள · Telegram")}
        ft, fl, fc = FT.get(lang, FT["ms"])
        lp = {"en": "", "ms": "ms/", "zh-Hans": "zh/", "ta": "ta/"}.get(lang, "")
        DEFAULT_FOOT = (f"""<footer>{ft}<br>"""
                        f"""<a href="{self.u(lp + CHECK)}">{fl[0]}</a> · <a href="{self.u('keputusan/')}">{fl[1]}</a> · <a href="{self.u('4d/')}">{fl[2]}</a> · <a href="{self.u(lp + 'info/')}">{fl[3]}</a> · <a href="{self.u('data-policy/')}">{fl[4]}</a> · <a href="{self.u(lp + 'guide/')}">{fl[5]}</a> · <a href="{self.u(lp + 'sitemap/')}">{fl[6]}</a><br>"""
                        f"""<a class="tg" href="https://t.me/ssgsales" target="_blank" rel="noopener"><i class="tgi" aria-hidden="true"><svg width="18" height="18" viewBox="0 0 24 24"><path fill="currentColor" d="M21.9 4.3 18.7 19.4c-.2 1-.9 1.3-1.7.8l-4.8-3.6-2.3 2.2c-.3.3-.5.5-1 .5l.3-4.9 8.9-8c.4-.3-.1-.5-.6-.2L6.5 13.1l-4.7-1.5c-1-.3-1-1 .2-1.5L20.5 3c.9-.3 1.6.2 1.4 1.3Z"/></svg></i><span>{fc}</span></a></footer>""")
        lds = "".join(f'<script type="application/ld+json">{json.dumps(x, ensure_ascii=False, separators=(",", ":"))}</script>' for x in (ld or []))
        doc = f"""<!DOCTYPE html><html lang="{lang}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(title)}</title><meta name="description" content="{esc(desc)}"><link rel="canonical" href="{canon}">
<meta name="theme-color" content="#07142B"><link rel="icon" href="{self.u('favicon-96.png')}" sizes="96x96" type="image/png"><link rel="icon" href="{self.u('favicon.svg')}" type="image/svg+xml"><link rel="apple-touch-icon" href="{self.u('apple-touch-icon.png')}">
<link rel="stylesheet" href="{self.u(self.css)}">
<meta property="og:type" content="website"><meta property="og:site_name" content="4D Malam Ini"><meta property="og:title" content="{esc(title)}"><meta property="og:description" content="{esc(desc)}"><meta property="og:url" content="{canon}"><meta property="og:image" content="{self.site}og-image.jpg"><meta name="twitter:card" content="summary_large_image">{head}{lds}<script>window.dataLayer=window.dataLayer||[];function gtag(){{dataLayer.push(arguments)}}gtag("js",new Date());gtag("config","G-VMHF911ZT1");(function(){{var l=0,go=function(){{if(l)return;l=1;var s=document.createElement("script");s.async=1;s.src="https://www.googletagmanager.com/gtag/js?id=G-VMHF911ZT1";document.head.appendChild(s)}};addEventListener("load",function(){{(window.requestIdleCallback||function(f){{setTimeout(f,1500)}})(go,{{timeout:4000}})}});["pointerdown","keydown","scroll"].forEach(function(e){{addEventListener(e,go,{{once:true,passive:true}})}})}})();</script>
</head>
<body><header><div class="w"><a href="{self.u('')}">{self.mark}<span>4D Malam Ini</span></a></div></header>
<main class="w">{body}</main>
{foot if foot is not None else DEFAULT_FOOT}{self.bnav(path, lang)}</body></html>"""
        doc = localize(doc, lang)
        p = self.out / path.lstrip("/")
        if path.endswith("/"):
            p = p / "index.html"
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(doc, encoding="utf-8")
        self.urls.append((canon, lastmod))
        # The page's own hreflang set, repeated in the sitemap (Google reads either; both must match)
        hd = doc.split("</head>", 1)[0]
        alts = re.findall(r'<link rel="alternate" hreflang="([^"]+)" href="([^"]+)"', hd)
        if alts: self.alts[canon] = alts

    def bnav(self, path: str, lang: str) -> str:
        pre = {"en": "", "ms": "ms/", "zh-Hans": "zh/", "ta": "ta/"}.get(lang, "")
        lab = BN_LAB.get(lang, BN_LAB["ms"])
        cur = 3 if ("guide/" in path or "info/" in path or "about/" in path or "special-draw/" in path or "4d-statistics/" in path or "popular-4d-numbers/" in path or "sitemap/" in path) else 2 if (path.startswith("4d/") or "dream/" in path or "mimpi/" in path) else 1 if CHECK in path else 0 if path.startswith("keputusan/") else -1
        hrefs = [self.u(pre), self.u(pre + CHECK), self.u(pre + "?tab=dict"), self.u(pre + "info/")]
        return '<nav class="bnav" aria-label="Main"><div class="bw">' + "".join(
            f'<a href="{h}"' + (' aria-current="page"' if i == cur else "") + f'>{BN_ICONS[i]}<span>{esc(lab[i])}</span></a>' for i, h in enumerate(hrefs)) + "</div></nav>" + LIVEJS

    def crumbs(self, items: list) -> tuple[str, dict]:
        html = " › ".join(f'<a href="{self.u(p)}">{esc(n)}</a>' if p is not None else esc(n) for n, p in items)
        ld = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": i + 1, "name": n, **({"item": self.site + p.lstrip("/")} if p is not None else {})} for i, (n, p) in enumerate(items)]}
        return f'<nav class="bc" aria-label="Breadcrumb">{html}</nav>', ld

    def date_ms(self, d8s: str) -> str:
        d = d8(d8s)
        return f"{HARI[d.weekday()]}, {d.day} {BULAN[d.month - 1]} {d.year}"

    # ---------- pages ----------
    def build(self) -> None:
        self.css = "assets/s." + __import__("hashlib").sha256(CSS.encode()).hexdigest()[:8] + ".css"
        (self.out / "assets").mkdir(exist_ok=True)
        (self.out / self.css).write_text(CSS)
        last = self.dates[-1]
        self.result_pages()
        self.number_pages(last)
        self.policy_page(last)
        self.hubs(last)
        self.not_found()

    def verified(self, when: str, what: str) -> str:
        return ('<p class="vfy"><svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
                'stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
                '<path d="M20 6 9 17l-5-5"/></svg><span>' + what + ' <b>' + when + '</b>. Sumber: laman keputusan rasmi Magnum 4D, '
                'Da Ma Cai dan Super J3/J9; syarikat lain daripada penerbit keputusan bebas (check4d.org, 4d2ulive.com, loto4d.com), '
                'disemak silang. <span lang="en">Sources: the official result services of Magnum 4D, Da Ma Cai and Super J3/J9; '
                'independent results publishers for the others, cross-checked.</span> '
                '<a href="' + self.u("data-policy/") + '">Sumber &amp; pembetulan ›</a></span></p>')

    def date_sh(self, d: str) -> str:
        x = d8(d)
        return f"{HARI[x.weekday()][:3]}, {x.day} {BULAN[x.month - 1][:3]} {x.year}"

    def result_pages(self) -> None:
        # Super J3/J9 publish no draw number (only date + session), so show the session instead of a blank number
        SESS = {"J": " · 3 ptg · 3PM", "K": " · 9 mlm · 9PM"}
        by = {k: {} for k, _, _, _ in OPS}
        by.update({k: {r[0]: r for r in rows} for k, rows in self.draws.items()})
        spd = __import__("special_pages").days(self)
        for i, d in enumerate(self.dates):
            iso, khas = d8(d).isoformat(), d in spd
            body_ops, titles = [], []
            for k, name, zh, col in OPS:
                r = by[k].get(d)
                if not r:
                    continue
                _, no, n = r
                titles.append(name)
                a = lambda x: f'<a href="{self.u(f"4d/{x}/")}">{x}</a>' if x.isdigit() else '<a>----</a>'
                hb = HC.get(k, col)
                logo = "n-s" if k == "N" else k.lower() + ("-n" if k in "DT" else "")
                six = (f'<div class="j6"><small>6D JACKPOT</small><b>{"".join(x[2:] for x in n[:3])}</b></div>' if k in "JK" else "")
                zhs = f" {zh}" if zh and zh != name and not zh.startswith("J") else ""
                t3h = "".join(f'<a href="{self.u(f"4d/{x}/")}"><small>{lab}</small><b>{x}</b></a>' for lab, x in zip(("1st 首奖", "2nd 二奖", "3rd 三奖"), n[:3]))
                body_ops.append(f'<section class="sl" id="r-{k}" style="--ac:{col}"><div class="hd"><img src="{self.u(f"img/op/sm/{logo}.webp")}" alt="" width="36" height="36" loading="lazy">'
                                f'<div><h2>{name}<i>{zhs.strip()}</i></h2><small>{self.date_sh(d)}{SESS.get(k, f" · Cabutan {esc(no)}" if no else "")}</small></div><a href="{self.u(OPSLUG[k] + "/")}">Semua ›</a></div>'
                                f'<div class="t3">{t3h}</div>'
                                f'<div class="sb">Istimewa · Special<i>特别奖</i></div><div class="gr">{"".join(a(x) for x in sorted(n[3:13]))}</div>'
                                f'<div class="sb">Saguhati · Consolation<i>安慰奖</i></div><div class="gr">{"".join(a(x) for x in sorted(n[13:]))}</div>{six}</section>')
            nav, ld = self.crumbs([("4D Malam Ini", ""), ("Keputusan", "keputusan/"), (d[:4], f"keputusan/{d[:4]}/"),
                                   (BULAN[int(d[4:6]) - 1], f"keputusan/{d[:4]}/{d[4:6]}/"), (self.date_sh(d), None)])
            prev = f'<a data-l="‹ Sebelum · Previous" href="{self.u(f"keputusan/{d8(self.dates[i - 1]).isoformat()}/")}">{self.date_sh(self.dates[i - 1])}</a>' if i else "<span></span>"
            nxt = f'<a data-l="Seterusnya · Next ›" href="{self.u(f"keputusan/{d8(self.dates[i + 1]).isoformat()}/")}">{self.date_sh(self.dates[i + 1])}</a>' if i + 1 < len(self.dates) else "<span></span>"
            dd = d8(d)
            ks = [k for k, _, _, _ in OPS if d in by[k]]
            base = f"Keputusan 4D {'Cabutan Khas ' if khas else ''}{dd.day} {BULAN[dd.month - 1][:3]} {dd.year}"
            title, pv = f"{base} · Past Result | 4D Malam Ini", []
            for k in ks:
                t2 = f"{base}: {', '.join(pv + [SHORTN[k]])} Result | 4D Malam Ini"
                if len(t2) > 70:
                    break
                pv.append(SHORTN[k]); title = t2
            desc = f"4D {'special draw ' if khas else ''}result {dd.day} {dd:%b %Y} / keputusan 4D {'cabutan khas ' if khas else ''}{self.date_ms(d)}: " + "; ".join(
                f"{name} {by[k][d][2][0]}, {by[k][d][2][1]}, {by[k][d][2][2]}" for k, name, _, _ in OPS if d in by[k]) + ". Hadiah istimewa dan saguhati."
            desc = desc if len(desc) <= 158 else desc[:155].rsplit(";", 1)[0] + "…"
            pa = f'<a href="{self.u(f"keputusan/{d8(self.dates[i - 1]).isoformat()}/")}" aria-label="{self.date_ms(self.dates[i - 1])}">‹</a>' if i else "<span>‹</span>"
            na = f'<a href="{self.u(f"keputusan/{d8(self.dates[i + 1]).isoformat()}/")}" aria-label="{self.date_ms(self.dates[i + 1])}">›</a>' if i + 1 < len(self.dates) else "<span>›</span>"
            TKI = {"M": 0, "T": 1, "D": 2, "S": 3, "C": 4, "H": 5, "G": 6, "N": 7, "J": 8, "K": 9, "B": 10}
            jmp = '<nav class="jmp" aria-label="Syarikat">' + "".join(f'<a href="#r-{k}"><i style="background-position:{-TKI[k] * 22}px 0"></i>{name}</a>' for k, name, _, _ in OPS if d in by[k]) + "</nav>"
            ld_res = {"@context": "https://schema.org", "@type": "Dataset", "license": "https://creativecommons.org/licenses/by/4.0/", "name": f"Keputusan 4D {self.date_ms(d)}",
                      "description": f"Malaysia 4D results for {dd:%-d %B %Y}: " + ", ".join(titles) + ".",
                      "temporalCoverage": dd.isoformat(), "inLanguage": "ms", "isAccessibleForFree": True,
                      "license": self.site + "data-policy/", "url": self.site + f"keputusan/{dd.isoformat()}/",
                      "datePublished": dd.isoformat(), "dateModified": dd.isoformat(),
                      "creator": {"@type": "Organization", "name": "4D Malam Ini", "url": self.site},
                      "variableMeasured": [{"@type": "PropertyValue", "name": nm, "value": " ".join(by[k][d][2][:3])} for k, nm, _, _ in OPS if d in by[k]]}
            body = (f"{nav}<h1>Keputusan 4D {self.date_ms(d)}<small><span lang='en'>4D results {dd:%A, %-d %B %Y}</span> · <span lang='zh-Hans'>{dd.year}年{dd.month}月{dd.day}日万字成绩</span></small></h1>"
                    f'<div class="dnav">{pa}<b>{self.date_ms(d)}<small>{len(body_ops)} syarikat · companies</small></b>{na}</div>'
                    + (f'<a class="arch" href="{self.u("special-draw/")}">★ Cabutan khas · Special draw · 特别开彩 ›</a>' if khas else "") + f'{self.app_langs("d=" + d)}{jmp}'
                    + "".join(body_ops) + self.verified(self.date_sh(d), "Keputusan disemak") + f'<div class="pn">{prev}{nxt}</div><a class="arch" href="{self.u("keputusan/")}">Arkib keputusan · All past results ›</a>')
            ld_li = {"@context": "https://schema.org", "@type": "ItemList",
                     "name": f"Keputusan 4D {self.date_ms(d)}", "description": f"Keputusan 4D penuh {self.date_ms(d)}.",
                     "itemListOrder": "https://schema.org/ItemListOrderAscending", "numberOfItems": len(ks),
                     "itemListElement": [{"@type": "ListItem", "position": j + 1,
                                          "name": f"{nm} 1st Prize: {by[kk][d][2][0]}",
                                          "url": self.site + f"keputusan/{iso}/#r-{kk}"}
                                         for j, (kk, nm) in enumerate((k2, n2) for k2, n2, _, _ in OPS if d in by[k2])]}
            self.page(f"keputusan/{iso}/", title, desc, body, "ms", [ld, ld_res, ld_li], iso)

    def app_langs(self, q: str) -> str:
        """The same date or number in the home app in English, Chinese or Tamil. rel=nofollow: the static page is
        the one to index. The part after # stays in the browser, so no second address for the same page exists
        (the old /?n= and /?d= addresses redirect to the static pages, see lib/oldlinks.js)."""
        return ('<p class="alng">' + " · ".join(f'<a rel="nofollow" href="/{p}#{q}" hreflang="{h}" lang="{h}">{t}</a>'
                for p, h, t in (("", "en", "English"), ("zh/", "zh-Hans", "中文"), ("ta/", "ta", "தமிழ்"))) + "</p>")

    def number_pages(self, last: str) -> None:
        lo, hi = d8(self.dates[0]), d8(self.dates[-1])
        span = f"{BULAN[lo.month - 1][:3]} {lo.year} – {BULAN[hi.month - 1][:3]} {hi.year}"
        for i in range(10000):
            n = f"{i:04d}"
            e = self.dict.get(n, {"zh": "", "en": "", "ms": "", "ta": "", "img": ""})
            hits = sorted(self.hits.get(n, []), reverse=True)
            r = f"{i // 1000}000-{i // 1000}999"
            nav, ld = self.crumbs([("4D Malam Ini", ""), ("Kamus 4D", "4d/"), (r.replace("-", "–"), f"4d/{r}/"), (n, None)])
            name = " · ".join(x for x in (e["zh"], e["en"]) if x)
            pic = pre = ""
            if e["img"]:
                # The picture is the LCP element, but a background in a style attribute is invisible to the
                # preload scanner: preload it so it downloads with the HTML instead of after layout.
                pre = f'<link rel="preload" as="image" href="{self.u(f"img/d2/400/{int(n) // 25:03d}.avif")}" type="image/avif" fetchpriority="high">'
                alt = esc(f"4D {n} {e['zh']} {e['en']}".strip())
                o = int(n); c = o % 25
                pic = (f'<span class="pic"><i class="sp" role="img" aria-label="{alt}" style="background-image:url({self.u(f"img/d2/400/{o // 25:03d}.avif")});'
                       f'background-position:{c % 5 * 25}% {c // 5 * 25}%"></i></span>')
            dl = "".join(f"<dt>{lab}</dt><dd{att}>{esc(e[k]) or '—'}</dd>" for k, lab, att in
                         (("zh", "中文", ' lang="zh-Hans"'), ("en", "English", ' lang="en"'), ("ms", "Bahasa Melayu", ""), ("ta", "தமிழ்", ' lang="ta"')))
            cnt = defaultdict(int)
            for h in hits:
                cnt["top" if h[3] <= 3 else ("sp" if h[3] == 4 else "co")] += 1
            opn = {k: nm for k, nm, _, _ in OPS}
            opc = {k: c for k, _, _, c in OPS}
            opa = lambda k: f'<a href="{self.u(OPSLUG[k] + "/")}">{opn[k]}</a>'
            rows = "".join(f'<tr><td><a href="{self.u(f"keputusan/{d8(d).isoformat()}/")}">{self.date_ms(d)}</a></td><td>{opa(k)}</td><td>{PRIZE[t][0]} · {PRIZE[t][1]}</td></tr>' for d, k, no, t in hits)
            hist = (f'<div class="sum"><div><b>{len(hits)}</b><span>Jumlah menang</span></div><div><b>{cnt["top"]}</b><span>Hadiah 1–3</span></div>'
                    f'<div><b>{cnt["sp"]}</b><span>Istimewa</span></div><div><b>{cnt["co"]}</b><span>Saguhati</span></div></div>'
                    + (f'<div class="card" style="padding:4px 12px"><table><thead><tr><th>Tarikh</th><th>Syarikat</th><th>Hadiah</th></tr></thead><tbody>{rows}</tbody></table></div>'
                       if hits else f'<p>{n} tidak menang dalam mana-mana syarikat sejak {span}.</p>'))
            perms = sorted({"".join(p) for p in _perms(n)} - {n})
            pc = {p: len(self.hits.get(p, [])) for p in perms}
            box = "".join(f'<a class="mono{" hot" if pc[p] else ""}" href="{self.u(f"4d/{p}/")}">{p}<small>{pc[p]}×</small></a>' for p in perms)
            fam = len(hits) + sum(pc.values())
            exp = self.ndraws * 23 / 10000
            # key facts
            if hits:
                h0 = hits[0]
                kf = (f'<div class="kf"><div class="wd"><small>Menang terakhir · Last won</small><b><a href="{self.u(f"keputusan/{d8(h0[0]).isoformat()}/")}">{self.date_ms(h0[0])}</a> · {opa(h0[1])} · {PRIZE[h0[3]][0]}</b></div>'
                      f'<div><small>Jumlah menang · Times won</small><b>{len(hits)}× <span style="font-size:12px;color:#9FB0D3">(purata ≈ {exp:.0f})</span></b></div>'
                      f'<div><small>Kali pertama · First win</small><b><a href="{self.u(f"keputusan/{d8(hits[-1][0]).isoformat()}/")}">{d8(hits[-1][0]).day} {BULAN[d8(hits[-1][0]).month - 1][:3]} {d8(hits[-1][0]).year}</a></b></div>'
                      f'<div class="wd"><small>Keluarga Box {n} (semua susunan) · Box family</small><b>{fam}× dalam {len(perms) + 1} susunan</b></div></div>')
            else:
                kf = (f'<div class="kf"><div class="wd"><small>Menang terakhir · Last won</small><b>Belum menang sejak {span}</b></div>'
                      f'<div><small>Jumlah menang · Times won</small><b>0× <span style="font-size:12px;color:#9FB0D3">(purata ≈ {exp:.0f})</span></b></div>'
                      f'<div><small>Keluarga Box · Box family</small><b>{fam}×</b></div></div>')
            # frequency charts
            yrs = defaultdict(int)
            for h in hits:
                yrs[h[0][:4]] += 1
            ylist = [str(y) for y in range(int(self.dates[0][:4]), int(self.dates[-1][:4]) + 1)]
            ym = max([yrs[y] for y in ylist] + [1])
            ybars = "".join(f'<div class="{"" if yrs[y] else "z"}"><span>{y}</span><i style="width:{max(2, yrs[y] / ym * 100):.0f}%"></i><b>{yrs[y]}</b></div>' for y in ylist)
            oc = defaultdict(int)
            for h in hits:
                oc[h[1]] += 1
            om = max(list(oc.values()) + [1])
            obars = "".join(f'<a href="{self.u(OPSLUG[k] + "/")}" style="--c:{opc[k]}"><span>{opn[k]}</span><i style="width:{oc[k] / om * 100:.0f}%"></i><b>{oc[k]}</b></a>' for k in sorted(oc, key=lambda k: -oc[k]))
            freq = (f'<h2>Kekerapan {n} · Frequency</h2><div class="card"><b style="font-size:13px;color:#9FB0D3">Ikut tahun · By year</b><div class="bars">{ybars}</div>'
                    + (f'<b style="font-size:13px;color:#9FB0D3;display:block;margin-top:12px">Ikut syarikat · By company</b><div class="bars">{obars}</div>' if obars else "")
                    + f'<p style="font-size:12.5px;color:#9FB0D3;margin:10px 0 0">Setiap nombor dijangka keluar sekitar {exp:.0f} kali dalam {self.ndraws:,} cabutan ({span}). Keputusan lepas tidak meramal cabutan akan datang.</p></div>')
            prev, nxt = f"{(i - 1) % 10000:04d}", f"{(i + 1) % 10000:04d}"
            pn = (f'<div class="pn"><a data-l="‹ {prev}" href="{self.u(f"4d/{prev}/")}">{esc(self.dict.get(prev, {}).get("zh", "")) or prev}</a>'
                  f'<a data-l="{nxt} ›" href="{self.u(f"4d/{nxt}/")}">{esc(self.dict.get(nxt, {}).get("zh", "")) or nxt}</a></div>')
            lastwin = f"Terakhir: {d8(hits[0][0]).day} {BULAN[d8(hits[0][0]).month - 1][:3]} {d8(hits[0][0]).year}, {opn[hits[0][1]]}." if hits else "Belum menang dalam 5 tahun ini."
            mn = " ".join(x for x in (e["en"], e["zh"]) if x)
            title = f"4D {n} Meaning: {mn} · Maksud & Sejarah | 4D Malam Ini" if mn else f"4D {n} Meaning · Maksud & Sejarah Menang | 4D Malam Ini"
            if len(title) > 68:
                title = f"4D {n} Meaning: {mn} | 4D Malam Ini"
            if len(title) > 68:
                m_ = (e["en"] or e["zh"] or e["ms"])
                m_ = m_ if len(m_) <= 30 else m_[:29].rstrip() + "…"
                title = f"4D {n} Meaning: {m_} | 4D Malam Ini"
            mean = ", ".join(x for x in (e["ms"], e["zh"]) if x)
            mean = ", ".join(x for x in (e["en"], e["zh"], e["ms"]) if x)
            desc = (f"4D {n} meaning / maksud" + (f": {mean}." if mean else ".") + f" Menang {len(hits)} kali sejak {span}. {lastwin} Sejarah penuh dan 万字图.")
            if len(desc) > 158:
                m1 = e["en"] or e["zh"] or e["ms"]
                desc = f"4D {n} meaning: {m1}. Menang {len(hits)} kali sejak {span}. {lastwin}"
            if len(desc) > 158:
                desc = f"4D {n} meaning: {m1}. Menang {len(hits)} kali sejak {span}."
            from urllib.parse import quote
            su = self.site + f"4d/{n}/"
            stx = f"4D {n} = " + " ".join(x for x in (e["zh"], e["en"]) if x) + ". Pernah menang? Semak di sini:"
            share = (f'<div class="shr"><button type="button" class="sb" data-u="{su}" data-t="{esc(stx)}">Kongsi · Share</button>'
                     f'<a class="wa" href="https://api.whatsapp.com/send?text={quote(stx + " " + su)}" target="_blank" rel="noopener" aria-label="WhatsApp" title="WhatsApp"><svg viewBox="0 0 24 24" width="22" height="22" aria-hidden="true"><path d="M12 2.2A9.8 9.8 0 0 0 3.6 17l-1.4 4.8 5-1.3A9.8 9.8 0 1 0 12 2.2z" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linejoin="round"/><path d="M8.4 7.4c.3-.6.6-.6 1-.6h.6c.2 0 .4.1.5.4l.8 1.9c.1.3 0 .5-.1.7l-.6.7c-.1.2-.1.4 0 .6.5 1 1.6 2.1 2.6 2.6.2.1.4.1.6 0l.7-.6c.2-.2.4-.2.7-.1l1.9.8c.3.1.4.3.4.5v.6c0 .3 0 .7-.6 1-.6.4-1.6.6-2.5.3-3-1-5.4-3.4-6.4-6.4-.3-.9-.1-1.9.4-2.4z" fill="currentColor"/></svg></a>'
                     f'<button type="button" class="wc" aria-label="WeChat" title="WeChat"><svg viewBox="0 0 24 24" width="22" height="22" aria-hidden="true"><path fill="currentColor" d="M9.2 4C5.2 4 2 6.7 2 10c0 1.9 1 3.6 2.7 4.7L4 17l2.6-1.3c.8.2 1.7.4 2.6.4h.5a5.6 5.6 0 0 1-.2-1.5c0-3.3 3.1-6 7-6h.4C16.2 6 13 4 9.2 4zm-2.5 3.3a.9.9 0 1 1 0 1.8.9.9 0 0 1 0-1.8zm5 0a.9.9 0 1 1 0 1.8.9.9 0 0 1 0-1.8zM16.5 10c-3.3 0-6 2.2-6 5s2.7 5 6 5c.7 0 1.4-.1 2-.3l2.1 1.3-.6-2c1.2-.9 2-2.2 2-3.6 0-2.8-2.5-5.4-5.5-5.4zm-2 2.6a.75.75 0 1 1 0 1.5.75.75 0 0 1 0-1.5zm4 0a.75.75 0 1 1 0 1.5.75.75 0 0 1 0-1.5z"/></svg></button>'
                     f'<a class="fb" href="https://www.facebook.com/sharer/sharer.php?u={quote(su)}" target="_blank" rel="noopener" aria-label="Facebook" title="Facebook"><svg viewBox="0 0 24 24" width="22" height="22" aria-hidden="true"><path fill="currentColor" d="M13.6 21.5v-8h2.7l.4-3.2h-3.1V8.3c0-.9.3-1.5 1.6-1.5h1.7V4a22 22 0 0 0-2.5-.1c-2.4 0-4.1 1.5-4.1 4.2v2.3H7.6v3.2h2.7v8z"/></svg></a></div>'
                     '<script>document.querySelector(".shr .sb").onclick=function(){var b=this,d={title:document.title,text:b.dataset.t,url:b.dataset.u};'
                     'if(navigator.share)navigator.share(d).catch(function(){});else if(navigator.clipboard)navigator.clipboard.writeText(d.text+" "+d.url).then(function(){b.textContent="Pautan disalin · Copied"})};'
                     'document.querySelector(".shr .wc").onclick=function(){var s=document.querySelector(".shr .sb"),x=s.dataset.t+" "+s.dataset.u;'
                     'function ok(){s.textContent="Disalin · 已复制 · buka WeChat";if(/Android|iPhone|iPad|iPod/i.test(navigator.userAgent))setTimeout(function(){location.href="weixin://"},900)}'
                     'if(navigator.clipboard)navigator.clipboard.writeText(x).then(ok,function(){prompt("WeChat",x)});else prompt("WeChat",x)}</script>')
            body = (f"{nav}<h1><span class=\"mono\">{n}</span> {esc(e['zh'])}<small>4D {n} meaning: {esc(e['en'])}{' · maksud: ' + esc(e['ms']) if e['ms'] else ''}</small></h1>{pic}"
                    f'<div class="card"><dl>{dl}</dl></div>'
                    f'<a class="btn" rel="nofollow" href="/ms/#{n}">Semak {n} dalam semua syarikat</a>{self.app_langs(n)}{share}'
                    f"{kf}{freq}<h2>Sejarah menang {n} ({span})</h2>{hist}"
                    + (f"<h2>Susunan digit sama (Box) · {len(perms)}</h2><div class=\"chips\">{box}</div>" if perms else "") + __import__("dream_pages").number_links(self, n) + pn
                    + f'<p class="note">Sumber: keputusan rasmi syarikat, disemak semula. <a href="{self.u("data-policy/")}">Dasar data · Data policy</a></p>')
            lastmod = d8(hits[0][0]).isoformat() if hits else None
            ld_n = {"@context": "https://schema.org", "@type": "Dataset", "license": "https://creativecommons.org/licenses/by/4.0/", "name": f"4D {n} — sejarah menang", "inLanguage": "ms",
                    "description": f"Setiap kali nombor 4D {n} menang di Malaysia sejak {span}: {len(hits)} kali.",
                    "url": self.site + f"4d/{n}/", "isAccessibleForFree": True, "license": self.site + "data-policy/",
                    "dateModified": d8(last).isoformat(), "temporalCoverage": f"{d8(self.dates[0]).isoformat()}/{d8(last).isoformat()}",
                    "creator": {"@type": "Organization", "name": "4D Malam Ini", "url": self.site},
                    "variableMeasured": [{"@type": "PropertyValue", "name": "Jumlah menang", "value": len(hits)},
                                         {"@type": "PropertyValue", "name": "Menang terakhir", "value": d8(hits[0][0]).isoformat()}] if hits else
                                        [{"@type": "PropertyValue", "name": "Jumlah menang", "value": 0}]}
            body += self.verified(self.date_sh(last), "Statistik dikemas kini selepas cabutan")
            self.page(f"4d/{n}/", title, desc, body, "ms", [ld, ld_n], lastmod, head=pre)

    def policy_page(self, last: str) -> None:
        upd = d8(last)
        nav, ld = self.crumbs([("4D Malam Ini", ""), ("Info", "info/"), ("Data policy", None)])
        src = [("Magnum 4D", "magnum4d.my"), ("Sports Toto", "sportstoto.com.my"), ("Da Ma Cai", "damacai.com.my"), ("GD Lotto", "gdlotto.com"), ("9 Lotto", "9lotto.com"),
               ("Super J3 & J9", "superj3.net"), ("Singapore 4D", "singaporepools.com.sg"), ("Cash Sweep", "cashsweep.my"), ("Sabah 88", "diriwan88.com"), ("Sandakan 4D", "stc4d.com")]
        body = (f"{nav}<div class=\"pol\"><h1>Data &amp; editorial policy<small>Dasar data &amp; editorial · 数据与编辑政策</small></h1>"
                "<p>4D Malam Ini is an independent results site. This page explains where our numbers come from, how we check them and what to do if you spot a mistake.</p>"
                "<h2>Where results come from</h2><p>Each operator publishes its own official results:</p><ul>" + "".join(f"<li><b>{a}</b>: {b}</li>" for a, b in src) + "</ul>"
                "<p>We read results from the official site wherever it can be read automatically. For Singapore 4D, Cash Sweep, Sabah 88 and Sandakan, and whenever an official site is unreachable, we read the same draw from independent results publishers (check4d.org, loto4d.com, 4d2ulive.com).</p>"
                "<h2>When results are checked</h2><ul><li>During each draw, the live board refreshes about every 25 seconds.</li>"
                "<li>The live board treats a result as final only after the full set (top 3, Special and Consolation) has been seen twice in a row, unchanged. Results are saved to the history only when complete, usually within minutes of the draw.</li>"
                "<li>Saved results are compared with the source again on later checks; any difference is flagged for a manual review.</li>"
                "<li>Special draw dates are added when they are announced.</li></ul>"
                "<h2>Who maintains the data</h2><p>The 4D Malam Ini team. The history covers November 2021 to today. A few past draws are missing because no source published them (for example 7 Singapore 4D draws in 2025, 16 Cash Sweep draws in Aug–Sep 2023, 1 Sandakan draw in March 2024 and 1 Sabah 88 draw in November 2024); they are not guessed or filled in.</p>"
                "<h2>Corrections</h2><p>If a number on this site differs from the operator's official result, the official result is correct. Tell us through the contact button on the home page with the company, date and number; we check it against the operator and correct the record.</p>"
                "<h2 id=\"licence\">Reusing the data</h2><p>The results history on this site is shared under the <a href=\"https://creativecommons.org/licenses/by/4.0/\" rel=\"license\">Creative Commons Attribution 4.0 licence (CC BY 4.0)</a>. You may copy, share and build on it, including commercially, as long as you credit 4D Malam Ini with a link to https://www.4dmalamini.com/. Operator names and logos belong to their owners and are not covered by this licence.</p>"
                "<h2>What we are not</h2><ul><li>We do not sell tickets, take bets or hold money.</li><li>We are not affiliated with any operator, and we do not predict numbers. Past results do not change the odds of future draws.</li>"
                "<li>4D is for non-Muslims aged 21 and above in Malaysia. Play responsibly: set a budget and never chase losses.</li></ul>"
                "<div class=\"card\"><p><b>Ringkasan (BM):</b> Keputusan diambil daripada laman rasmi syarikat atau penerbit keputusan bebas, dan disemak semula. Kami tidak menjual tiket atau menerima pertaruhan. Jika ada perbezaan, keputusan rasmi syarikat adalah betul; hubungi kami untuk pembetulan.</p>"
                "<p lang=\"zh-Hans\"><b>摘要（中文）：</b>成绩取自各公司官网或独立成绩网站，并会再次核对。本站不卖彩票、不接受投注。如有出入，以官方成绩为准，欢迎联系我们更正。</p></div>"
                f"<p class=\"note\">Last updated {upd.day} {upd:%B %Y}.</p></div>")
        self.page("data-policy/", "Data & Editorial Policy: Sources, Checks, Corrections | 4D Malam Ini",
                  "Where 4D Malam Ini gets Malaysia 4D results, how they are checked, who maintains the data, how corrections work, and why we never sell tickets or take bets.",
                  body, "en", [ld], upd.isoformat())

    def hubs(self, last: str) -> None:
        lastiso = d8(last).isoformat()
        # dictionary hub + range pages
        ranges = []
        for k in range(10):
            r = f"{k}000-{k}999"
            items = "".join(f'<li><a href="{self.u(f"4d/{i:04d}/")}"><span class="mono">{i:04d}</span>{esc(self.dict.get(f"{i:04d}", {}).get("zh", ""))} '
                            f'<span style="color:#A9B4CC">{esc(self.dict.get(f"{i:04d}", {}).get("en", ""))}</span></a></li>' for i in range(k * 1000, k * 1000 + 1000))
            nav, ld = self.crumbs([("4D Malam Ini", ""), ("Kamus 4D", "4d/"), (r.replace("-", "–"), None)])
            self.page(f"4d/{r}/", f"Kamus 4D 万字图 {r.replace('-', '–')} — maksud nombor | 4D Malam Ini",
                      f"Senarai 1,000 nombor 4D {r.replace('-', '–')} dalam 万字图 dengan maksud dalam Bahasa Melayu, English, 中文 dan தமிழ்.",
                      f"{nav}<h1>Kamus 4D 万字图 {r.replace('-', '–')}<small>4D dictionary · 万字图 · 4D அகராதி</small></h1><ul class=\"list\">{items}</ul>", "ms", [ld], lastiso)
            ranges.append(f'<a href="{self.u(f"4d/{r}/")}" class="mono">{r.replace("-", "–")}</a>')
        nav, ld = self.crumbs([("4D Malam Ini", ""), ("Kamus 4D", None)])
        self.page("4d/", "Kamus 4D 万字图 0000–9999 — cari maksud nombor & mimpi | 4D Malam Ini",
                  "Kamus 4D 万字图 lengkap 0000–9999 dengan gambar dan maksud dalam Bahasa Melayu, English, 中文 dan தமிழ். Cari nombor untuk mimpi anda.",
                  f'{nav}<h1>Kamus 4D 万字图 0000–9999<small>4D dictionary · 万字图 · 4D அகராதி</small></h1>'
                  f'<p>10,000 nombor dengan gambar dan maksud dalam empat bahasa. Pilih julat, atau <a href="{self.u("?tab=dict")}">cari dengan perkataan</a>.</p>'
                  f'<div class="chips">{"".join(ranges)}</div>', "ms", [ld], lastiso)
        self.archive(last)

    def archive(self, last: str) -> None:
        """Silo: /keputusan/ (year hubs) -> /keputusan/YYYY/ (month silos) -> /keputusan/YYYY/MM/ -> date pages."""
        lastiso = d8(last).isoformat()
        by_y, by_m, has, fp = defaultdict(list), defaultdict(list), defaultdict(list), defaultdict(list)
        for d in self.dates:
            by_y[d[:4]].append(d)
            by_m[d[:6]].append(d)
        for k, _, _, _ in OPS:
            for d, _no, n in self.draws.get(k, []):
                has[d].append(k)
                if n and n[0].isdigit():
                    fp[d].append(f"{SHORTN[k]} {n[0]}")
        years = sorted(by_y, reverse=True)
        # every company page, the Sabah & Sarawak page and the special draws (until 29 Dec 2026 only five companies were linked)
        pv = "".join(f'<a href="{self.u("ms/" + sl + "/")}">{nm}</a>' for sl, nm in (
            ("magnum-4d-result", "Magnum 4D"), ("sports-toto-result", "Sports Toto"), ("da-ma-cai-result", "Da Ma Cai"),
            ("gd-lotto-result", "GD Lotto"), ("9-lotto-result", "9 Lotto"), ("super-j3-j9-result", "Super J3 &amp; J9"), ("singapore-4d-result", "Singapore 4D"),
            ("cash-sweep-result", "Cash Sweep"), ("sabah-88-4d-result", "Sabah 88"), ("sandakan-4d-result", "Sandakan 4D"),
            (__import__("region_pages").SLUG, "Sabah &amp; Sarawak"), ("special-draw", "Cabutan khas")))

        def daycards(ds):
            out = []
            for d in ds:
                x = d8(d)
                out.append(f'<a href="{self.u(f"keputusan/{x.isoformat()}/")}"><b>{x.day}<i>{HARI[x.weekday()][:3]}</i></b>'
                           f'<span><u>{esc(" · ".join(fp[d][:3])) or "Keputusan penuh"}</u>'
                           f'<em>{len(has[d])} syarikat · {HARI[x.weekday()]}, {x.day} {BULAN[x.month - 1]}</em></span></a>')
            return '<div class="dg">' + "".join(out) + "</div>"

        # ---- month silos ----
        for ym, ds in by_m.items():
            y, mo = ym[:4], int(ym[4:6])
            mn, nx = f"{BULAN[mo - 1]} {y}", None
            keys = sorted(by_m)
            i = keys.index(ym)
            prev = f'<a data-l="‹ Bulan sebelum · Previous" href="{self.u(f"keputusan/{keys[i - 1][:4]}/{keys[i - 1][4:6]}/")}">{BULAN[int(keys[i - 1][4:6]) - 1]} {keys[i - 1][:4]}</a>' if i else "<span></span>"
            nxt = f'<a data-l="Bulan seterusnya · Next ›" href="{self.u(f"keputusan/{keys[i + 1][:4]}/{keys[i + 1][4:6]}/")}">{BULAN[int(keys[i + 1][4:6]) - 1]} {keys[i + 1][:4]}</a>' if i + 1 < len(keys) else "<span></span>"
            ops = sorted({k for d in ds for k in has[d]}, key=lambda k: [o[0] for o in OPS].index(k))
            onames = [nm for k, nm, _, _ in OPS if k in ops]
            nav, ld = self.crumbs([("4D Malam Ini", ""), ("Keputusan", "keputusan/"), (y, f"keputusan/{y}/"), (BULAN[mo - 1], None)])
            title = f"Keputusan 4D {mn} · Magnum, Toto, Da Ma Cai | 4D Malam Ini"
            desc = (f"Arkib keputusan 4D {mn}: {len(ds)} tarikh cabutan, " + ", ".join(onames[:4])
                    + (f" dan {len(onames) - 4} lagi" if len(onames) > 4 else "") + ". Pilih tarikh untuk keputusan penuh.")
            body = (f'{nav}<h1>Keputusan 4D {mn}<small><span lang="en">4D results {BULAN[mo - 1]} {y}</span> · '
                    f'<span lang="zh-Hans">{y}年{mo}月万字成绩</span></small></h1>'
                    f'<p>{len(ds)} tarikh cabutan dalam {mn}. Nombor di bawah ialah hadiah pertama Magnum, Da Ma Cai dan Sports Toto.</p>'
                    + daycards(ds) + f'<div class="pn">{prev}{nxt}</div>'
                    + f'<a class="arch" href="{self.u(f"keputusan/{y}/")}">Semua bulan {y} ›</a>')
            mli = {"@context": "https://schema.org", "@type": "ItemList", "name": f"Keputusan 4D {mn}",
                   "description": desc, "itemListOrder": "https://schema.org/ItemListOrderAscending", "numberOfItems": len(ds),
                   "dateModified": d8(ds[-1]).isoformat(),
                   "itemListElement": [{"@type": "ListItem", "position": j + 1, "name": f"Keputusan 4D {self.date_ms(dd_)}",
                                        "url": self.site + f"keputusan/{d8(dd_).isoformat()}/"} for j, dd_ in enumerate(ds)]}
            self.page(f"keputusan/{y}/{mo:02d}/", title, desc, body, "ms", [ld, mli], d8(ds[-1]).isoformat())

        # ---- year hubs ----
        for j, y in enumerate(years):
            ds = by_y[y]
            cells = []
            for mo in range(1, 13):
                k2 = f"{y}{mo:02d}"
                if k2 in by_m:
                    cells.append(f'<a href="{self.u(f"keputusan/{y}/{mo:02d}/")}"><b>{BULAN[mo - 1]}</b><small>{len(by_m[k2])} cabutan</small></a>')
                else:
                    cells.append(f'<span><b>{BULAN[mo - 1]}</b><small>—</small></span>')
            nxt_y = years[j - 1] if j else None
            prv_y = years[j + 1] if j + 1 < len(years) else None
            prev = f'<a data-l="‹ Tahun sebelum · Previous" href="{self.u(f"keputusan/{prv_y}/")}">{prv_y}</a>' if prv_y else "<span></span>"
            nxt = f'<a data-l="Tahun seterusnya · Next ›" href="{self.u(f"keputusan/{nxt_y}/")}">{nxt_y}</a>' if nxt_y else "<span></span>"
            nav, ld = self.crumbs([("4D Malam Ini", ""), ("Keputusan", "keputusan/"), (y, None)])
            onames = [nm for k, nm, _, _ in OPS if any(k in has[d] for d in ds)]
            title = f"Keputusan 4D {y} · Arkib Past Result Magnum, Toto | 4D Malam Ini"
            desc = (f"Arkib keputusan 4D {y}: {len(ds)} tarikh cabutan dari {self.date_sh(ds[0])} hingga {self.date_sh(ds[-1])}, "
                    + ", ".join(onames[:4]) + (f" dan {len(onames) - 4} lagi" if len(onames) > 4 else "") + ".")
            body = (f'{nav}<h1>Keputusan 4D {y}<small><span lang="en">4D results {y} archive</span> · '
                    f'<span lang="zh-Hans">{y}年万字成绩档案</span></small></h1>'
                    f'<p>{len(ds)} tarikh cabutan, {self.date_ms(ds[0])} – {self.date_ms(ds[-1])}. Pilih bulan:</p>'
                    f'<div class="mg">{"".join(cells)}</div>'
                    f'<h2>Cabutan terakhir {y}</h2>' + daycards(ds[-12:][::-1])
                    + f'<div class="pn">{prev}{nxt}</div><a class="arch" href="{self.u("keputusan/")}">Semua tahun ›</a>')
            ms_ = [m2 for m2 in range(1, 13) if f"{y}{m2:02d}" in by_m]
            yli = {"@context": "https://schema.org", "@type": "ItemList", "name": f"Keputusan 4D {y}", "description": desc,
                   "itemListOrder": "https://schema.org/ItemListOrderAscending", "numberOfItems": len(ms_),
                   "itemListElement": [{"@type": "ListItem", "position": j + 1, "name": f"Keputusan 4D {BULAN[m2 - 1]} {y}",
                                        "url": self.site + f"keputusan/{y}/{m2:02d}/"} for j, m2 in enumerate(ms_)]}
            self.page(f"keputusan/{y}/", title, desc, body, "ms", [ld, yli], d8(ds[-1]).isoformat())

        # ---- top archive hub ----
        ycards = "".join(f'<a href="{self.u(f"keputusan/{y}/")}"><b>{y}</b><small>{len(by_y[y])} tarikh cabutan<br>'
                         f'{self.date_sh(by_y[y][0])[5:]} – {self.date_sh(by_y[y][-1])[5:]}</small></a>' for y in years)
        nav, ld = self.crumbs([("4D Malam Ini", ""), ("Keputusan", None)])
        self.page("keputusan/", "Arkib keputusan 4D Malaysia — Magnum, Toto, Da Ma Cai | 4D Malam Ini",
                  f"Semua keputusan 4D Magnum, Sports Toto dan Da Ma Cai dari {self.date_ms(self.dates[0])} hingga {self.date_ms(last)}. "
                  f"{len(self.dates)} tarikh cabutan, pilih tahun dan bulan.",
                  f'{nav}<h1>Arkib keputusan 4D<small><span lang="en">4D results archive</span> · <span lang="zh-Hans">万字成绩档案</span></small></h1>'
                  f'<p>{len(self.dates)} tarikh cabutan dari {self.date_ms(self.dates[0])} hingga '
                  f'<a href="{self.u(f"keputusan/{lastiso}/")}">{self.date_ms(last)}</a>. Pilih tahun:</p>'
                  f'<div class="yg">{ycards}</div>'
                  f'<h2>Cabutan terkini</h2>' + daycards(self.dates[-10:][::-1])
                  + f'<h2>Keputusan ikut syarikat</h2><div class="chips">{pv}</div>', "ms", [ld], lastiso)

    def not_found(self) -> None:
        body = (f'<h1>Halaman tidak dijumpai<small>Page not found · 找不到页面 · பக்கம் கிடைக்கவில்லை</small></h1>'
                f'<a class="btn" href="{self.u("")}">Semak nombor 4D</a> <a class="btn" href="{self.u("keputusan/")}" style="background:#172A4D;color:#F8F4E8">Arkib keputusan</a>')
        p = self.out / "404.html"
        self.page("404/", "Halaman tidak dijumpai | 4D Malam Ini", "Halaman ini tiada.", body)
        (self.out / "404" / "index.html").rename(p)
        # a not-found page has no canonical address: drop the self-links and keep it out of the index
        h = p.read_text(encoding="utf-8")
        h = re.sub(r'<link rel="canonical"[^>]*>|<meta property="og:url"[^>]*>', "", h)
        h = h.replace("<head>", '<head><meta name="robots" content="noindex">', 1)
        p.write_text(h, encoding="utf-8")
        (self.out / "404").rmdir()
        self.urls.pop()

    # Pages with no data date of their own. Pages that list draws change with the latest draw;
    # written guides change when their generator does (last git commit touching that file).
    _LM_DATA = ("special-draw/",)
    _TEXT_ONLY = ("privacy/", "terms/", "contact/", "data-policy/")
    _TEXT_DATE = {"data-policy/": "2026-11-10"}   # its text lives in seo_pages.py, which changes for other reasons: bump by hand
    _LM_SRC = {"guide/": "guide_pages.py", "info/": "info_pages.py", "about/": "about_pages.py",
               "sitemap/": "sitemap_pages.py", "privacy/": "legal_pages.py", "terms/": "legal_pages.py", "contact/": "legal_pages.py", "data-policy/": "legal_pages.py"}

    def _lastmod_fallback(self, tail: str, lastiso: str):
        if tail.startswith(self._LM_DATA): return lastiso
        for pre, src in self._LM_SRC.items():
            if tail.startswith(pre):
                if src not in self._lm_cache:
                    import subprocess
                    f = Path(__file__).with_name(src)
                    try:
                        d = subprocess.run(["git", "log", "-1", "--format=%cs", "--", str(f)], cwd=f.parent, capture_output=True, text=True, timeout=10).stdout.strip()
                    except Exception:
                        d = ""
                    self._lm_cache[src] = d if re.fullmatch(r"\d{4}-\d{2}-\d{2}", d) else lastiso
                return self._lm_cache[src]
        return lastiso
    _lm_cache: dict = {}

    def sitemap(self, home_alternates: list) -> None:
        """A sitemap index split by content category, so Search Console reports indexing per group: core pages,
        reference pages, results by year, company pages, numbers by thousand, dream pages. lastmod follows the data
        or text a page shows (a draw, a win, a text change), never the build date, so it only moves when the
        page really changed; each index entry carries its file's newest lastmod."""
        import re as _re
        lastiso = d8(self.dates[-1]).isoformat()
        links = "".join(f'<xhtml:link rel="alternate" hreflang="{hl}" href="{href}"/>' for hl, href in home_alternates)
        INFO = ("info/", "guide/", "about/", "privacy/", "terms/", "contact/", "data-policy/", "sitemap/")
        years = sorted({d[:4] for d in self.dates}, reverse=True)
        groups = {"main": [], "info": [], **{f"results-{y}": [] for y in years}, "operators": [],
                  **{f"dictionary-{k}": [] for k in range(10)}, "dreams": []}
        newest = {}
        for hl, href in home_alternates:
            if hl != "x-default":
                groups["main"].append(f"<url><loc>{href}</loc><lastmod>{lastiso}</lastmod>{links}</url>")
                newest["main"] = lastiso
        for loc, lm in self.urls:
            path = loc[len(self.site):]
            tail = _re.sub(r"^(ms|zh|ta)/", "", path)
            dm = _re.match(r"4d/(\d)\d{3}(?:-\d{4})?/$", tail)
            ym = _re.match(r"keputusan/(\d{4})[-/]", tail)
            if dm:
                g = f"dictionary-{dm.group(1)}"
            elif tail.startswith(("dream/", "mimpi/")):
                g = "dreams"
            elif ym and f"results-{ym.group(1)}" in groups:
                g = f"results-{ym.group(1)}"
            elif _re.search(r"-result/", tail):
                g = "operators"
            elif tail.startswith(INFO):
                g = "info"
            else:
                g = "main"
            if tail.startswith(self._TEXT_ONLY):   # text pages: the date their text last changed, not the latest draw
                lm = self._TEXT_DATE.get(tail.split("/")[0] + "/") or self._lastmod_fallback(tail, lastiso)
            lm = lm or self._lastmod_fallback(tail, lastiso)
            if g == "dreams":   # newest win among its numbers, or the last change to the topics themselves
                lm = max(lm or "", __import__("dream_topics").CONTENT_DATE)
            if lm: newest[g] = max(newest.get(g, ""), lm)
            xl = "".join(f'<xhtml:link rel="alternate" hreflang="{hl}" href="{href}"/>' for hl, href in self.alts.get(loc, ()))
            groups[g].append(f"<url><loc>{loc}</loc>" + (f"<lastmod>{lm}</lastmod>" if lm else "") + xl + "</url>")
        names, total = [], 0
        for g, rows in groups.items():
            if not rows:
                continue
            total += len(rows)
            fn = f"sitemap-{g}.xml"
            (self.out / fn).write_text(
                '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" '
                'xmlns:xhtml="http://www.w3.org/1999/xhtml">\n' + "\n".join(rows) + "\n</urlset>", encoding="utf-8")
            names.append((fn, len(rows)))
        (self.out / "sitemap.xml").write_text(
            '<?xml version="1.0" encoding="UTF-8"?>\n<sitemapindex xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
            + "\n".join(f"<sitemap><loc>{self.site}{fn}</loc><lastmod>{newest.get(fn[8:-4], lastiso)}</lastmod></sitemap>" for fn, _ in names)
            + "\n</sitemapindex>", encoding="utf-8")
        (self.out / "robots.txt").write_text(f"User-agent: *\nAllow: /\n\nSitemap: {self.site}sitemap.xml\n")
        self.sitemap_groups = names
        return total


def _perms(n: str):
    if len(n) <= 1:
        yield n
        return
    for i, c in enumerate(n):
        for rest in _perms(n[:i] + n[i + 1:]):
            yield c + rest
