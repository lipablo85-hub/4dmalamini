"""Sabah & Sarawak results on one page: /sabah-sarawak-4d-result/ (+ /ms/ /zh/ /ta/).
Sabah 88, Sandakan and Cash Sweep side by side, from the draws the site already holds. Called by op_pages.build(),
which lends its card, date and language-button helpers. Who runs each draw and the prizes were read on the companies' own
sites on 29 Dec 2026: diriwan88.com, stc4d.com, cashsweep.my."""
from html import escape as esc

SLUG = "sabah-sarawak-4d-result"
KEYS = ("B", "H", "C")
SITES = {"B": "diriwan88.com", "H": "stc4d.com", "C": "cashsweep.my"}
RUN = {"B": "Lotteries Corporation (Diriwan)", "H": "Sandakan Turf Club", "C": "Natural Avenue · Sarawak Turf Club"}

T = {
 "en": dict(link="Sabah & Sarawak results", h1="Sabah & Sarawak 4D Results Today", title="Sabah & Sarawak 4D Results Today – {d} | 4D Malam Ini", crumb="Sabah & Sarawak",
   desc="Sabah & Sarawak 4D results, {d}. 1st prizes: {tops}. All 23 numbers for all three, live from 7pm.",
   lead="East Malaysia has three 4D draws: Sabah 88 and Sandakan in Sabah, and Cash Sweep in Sarawak. All three draw on Wednesday, Saturday and Sunday at 7pm, so one page covers the night.",
   full="All {n} results", prev="1st prizes, last 10 draw nights", who="Who runs each draw", th=("Draw", "State", "Run by · official site"), st=("Sabah", "Sabah", "Sarawak"),
   same="Same number, same night", samep="Since {a}, a number has come up at two of these three companies on the same night {c} times in {n} nights. Pure chance alone would give about {e}. A win at one company tells you nothing about the others. The latest:",
   fq="Sabah & Sarawak 4D: questions",
   faq=[("What time are the Sabah and Sarawak 4D results out?", "Sabah 88, Sandakan and Cash Sweep draw at 7pm Malaysia time every Wednesday, Saturday and Sunday, plus special draws (usually a Tuesday). The live board shows each number as it is drawn."),
        ("Which 4D companies are in Sabah and Sarawak?", "Sabah has Sabah 88 (Diriwan) and Sandakan 4D (Sandakan Turf Club, STC). Sarawak has Special Cash Sweep, run for the Sarawak Turf Club."),
        ("How much do they pay?", "All three list the same prizes for each RM1. Big: RM2,500, RM1,000 and RM500 for the top three, RM180 for Special and RM60 for Consolation. Small: RM3,500, RM2,000 and RM1,000 for the top three only."),
        ("Are these the official results?", "No. 4D Malam Ini is an independent results site. Confirm with the company before you claim a prize.")]),
 "ms": dict(link="Keputusan Sabah & Sarawak", h1="Keputusan 4D Sabah & Sarawak Hari Ini", title="Keputusan 4D Sabah & Sarawak Hari Ini – {d} | 4D Malam Ini", crumb="Sabah & Sarawak",
   desc="Keputusan 4D Sabah & Sarawak, {d}. Hadiah pertama: {tops}. Semua 23 nombor, langsung dari 7 malam.",
   lead="Malaysia Timur mempunyai tiga cabutan 4D: Sabah 88 dan Sandakan di Sabah, serta Cash Sweep di Sarawak. Ketiga-tiganya membuat cabutan pada Rabu, Sabtu dan Ahad, 7 malam, jadi satu halaman ini cukup untuk semuanya.",
   full="Semua keputusan {n}", prev="Hadiah pertama, 10 malam cabutan lepas", who="Siapa mengendalikan setiap cabutan", th=("Cabutan", "Negeri", "Dikendalikan oleh · laman rasmi"), st=("Sabah", "Sabah", "Sarawak"),
   same="Nombor sama, malam sama", samep="Sejak {a}, nombor yang sama keluar di dua daripada tiga syarikat ini pada malam yang sama sebanyak {c} kali dalam {n} malam. Secara kebetulan sahaja, jangkaannya kira-kira {e} kali. Keputusan satu syarikat tidak memberi petunjuk tentang syarikat lain. Yang terkini:",
   fq="4D Sabah & Sarawak: soalan lazim",
   faq=[("Pukul berapa keputusan 4D Sabah dan Sarawak keluar?", "Sabah 88, Sandakan dan Cash Sweep membuat cabutan pada 7 malam waktu Malaysia setiap Rabu, Sabtu dan Ahad, serta cabutan khas (biasanya hari Selasa). Papan langsung menunjukkan setiap nombor semasa dicabut."),
        ("Syarikat 4D mana di Sabah dan Sarawak?", "Sabah ada Sabah 88 (Diriwan) dan Sandakan 4D (Sandakan Turf Club, STC). Sarawak ada Special Cash Sweep, dikendalikan untuk Sarawak Turf Club."),
        ("Berapa hadiahnya?", "Ketiga-tiganya menyenaraikan hadiah yang sama bagi setiap RM1. Big: RM2,500, RM1,000 dan RM500 untuk tiga hadiah utama, RM180 untuk Istimewa dan RM60 untuk Saguhati. Small: RM3,500, RM2,000 dan RM1,000 untuk tiga hadiah utama sahaja."),
        ("Adakah ini keputusan rasmi?", "Tidak. 4D Malam Ini ialah laman keputusan bebas. Sahkan dengan syarikat sebelum menuntut hadiah.")]),
 "zh": dict(link="沙巴与砂拉越成绩", h1="今日沙巴、砂拉越万字成绩", title="今日沙巴、砂拉越万字成绩（东马4D）– {d} | 4D Malam Ini", crumb="沙巴与砂拉越",
   desc="东马万字成绩 {d}。头奖：{tops}。沙巴88、山打根与砂拉越大万全部23个号码，晚上7点起直播。",
   lead="东马有三家万字：沙巴的沙巴88和山打根，以及砂拉越大万。三家都在星期三、六、日晚上7点开彩，一页就能看完。",
   full="全部{n}成绩", prev="最近10个开彩夜的头奖", who="各家由谁经营", th=("开彩", "州属", "经营者 · 官方网站"), st=("沙巴", "沙巴", "砂拉越"),
   same="同一晚，同一个号码", samep="自{a}起的 {n} 个开彩夜里，同一个号码在同一晚出现在其中两家共 {c} 次。单凭巧合预计约 {e} 次。一家的成绩不能预示另一家。最近几次：",
   fq="沙巴与砂拉越万字：常见问题",
   faq=[("沙巴和砂拉越万字成绩几点开出？", "沙巴88、山打根和砂拉越大万逢星期三、六、日晚上7点（马来西亚时间）开彩，另有特别开彩（通常在星期二）。号码开出时会即时显示在直播成绩板。"),
        ("沙巴和砂拉越有哪些万字公司？", "沙巴有沙巴88（Diriwan）和山打根万字（山打根马会 STC）。砂拉越有大万 Special Cash Sweep，为砂拉越马会经营。"),
        ("奖金是多少？", "三家公布的每 RM1 奖金相同。大字：头奖 RM2,500、二奖 RM1,000、三奖 RM500，特别奖 RM180，安慰奖 RM60。小字：只有前三奖，分别为 RM3,500、RM2,000、RM1,000。"),
        ("这是官方成绩吗？", "不是。4D Malam Ini 是独立成绩网站，兑奖前请向公司确认。")]),
 "ta": dict(link="சபா & சரவாக் முடிவுகள்", h1="இன்றைய சபா & சரவாக் 4D முடிவுகள்", title="சபா & சரவாக் 4D முடிவுகள் – {d} | 4D Malam Ini", crumb="சபா & சரவாக்",
   desc="சபா & சரவாக் 4D முடிவுகள், {d}. முதல் பரிசு: {tops}. மூன்று நிறுவனங்களின் 23 எண்களும், இரவு 7 முதல் நேரலை.",
   lead="கிழக்கு மலேசியாவில் மூன்று 4D குலுக்கல்கள் உள்ளன: சபாவில் Sabah 88, Sandakan; சரவாக்கில் Cash Sweep. மூன்றும் புதன், சனி, ஞாயிறு இரவு 7 மணிக்கு நடைபெறும்; அனைத்தும் இந்த ஒரே பக்கத்தில்.",
   full="அனைத்து {n} முடிவுகள்", prev="கடைசி 10 குலுக்கல் இரவுகளின் முதல் பரிசு", who="ஒவ்வொரு குலுக்கலையும் நடத்துபவர்", th=("குலுக்கல்", "மாநிலம்", "நடத்துபவர் · அதிகாரப்பூர்வ தளம்"), st=("சபா", "சபா", "சரவாக்"),
   same="ஒரே இரவில் ஒரே எண்", samep="{a} முதல் {n} இரவுகளில், இந்த மூன்றில் இரண்டு நிறுவனங்களில் ஒரே இரவில் ஒரே எண் {c} முறை வந்துள்ளது. தற்செயலாக மட்டும் சுமார் {e} முறை எதிர்பார்க்கலாம். ஒரு நிறுவனத்தின் முடிவு மற்றொன்றைக் கணிக்காது. சமீபத்தியவை:",
   fq="சபா & சரவாக் 4D: கேள்விகள்",
   faq=[("சபா, சரவாக் 4D முடிவுகள் எத்தனை மணிக்கு வரும்?", "Sabah 88, Sandakan, Cash Sweep ஒவ்வொரு புதன், சனி, ஞாயிறு இரவு 7 மணிக்கு (மலேசிய நேரம்) குலுக்கல் நடத்துகின்றன; சிறப்புக் குலுக்கல்களும் உண்டு (பொதுவாக செவ்வாய்). எண்கள் வரும்போதே நேரலைப் பலகையில் தோன்றும்."),
        ("சபா, சரவாக்கில் எந்த 4D நிறுவனங்கள் உள்ளன?", "சபாவில் Sabah 88 (Diriwan), Sandakan 4D (Sandakan Turf Club, STC). சரவாக்கில் Sarawak Turf Club-க்காக நடத்தப்படும் Special Cash Sweep."),
        ("பரிசு எவ்வளவு?", "மூன்றும் ஒவ்வொரு RM1-க்கும் ஒரே பரிசுகளைப் பட்டியலிடுகின்றன. Big: முதல் மூன்றுக்கு RM2,500, RM1,000, RM500; சிறப்பு RM180; ஆறுதல் RM60. Small: முதல் மூன்றுக்கு மட்டும் RM3,500, RM2,000, RM1,000."),
        ("இவை அதிகாரப்பூர்வ முடிவுகளா?", "இல்லை. 4D Malam Ini ஒரு சுயாதீன முடிவுத் தளம். பரிசு கோருவதற்கு முன் நிறுவனத்திடம் உறுதிசெய்யுங்கள்.")]),
}


def pairs(site):
    """(date8, number, keys) for every number drawn by two or more of the three on one night, and the nights all three drew."""
    by = {k: {r[0]: r[2] for r in site.draws.get(k, [])} for k in KEYS}
    nights = sorted(set(by["B"]) & set(by["H"]) & set(by["C"]))
    out = []
    for d in nights:
        s = {k: set(by[k][d]) for k in KEYS}
        for n in sorted((s["B"] & s["H"]) | (s["B"] & s["C"]) | (s["H"] & s["C"])):
            out.append((d, n, [k for k in KEYS if n in s[k]]))
    return out, nights


def chips(site, pre, lang, co, cur=None):
    """Links between the three company pages and this one (cur = the page they sit on)."""
    it = [(pre + SLUG + "/", T[lang]["link"])] if cur else []
    it += [(f"{pre}{co[k][0]}/", co[k][2][lang]) for k in KEYS if k != cur]
    return '<div class="chips yr">' + "".join(f'<a href="{site.u(h)}">{esc(t)}</a>' for h, t in it) + "</div>"


def build(site, card, fd, lng, head0, langs, texts, day) -> None:
    import special_pages as SPN
    from op_pages import CO
    from seo_pages import d8
    if not all(site.draws.get(k) for k in KEYS):
        return
    co = {c[1][0]: c for c in CO}
    last = {k: site.draws[k][-1] for k in KEYS}
    d = max(r[0] for r in last.values())
    same, nights = pairs(site)
    by = {k: {r[0]: r[2] for r in site.draws[k]} for k in KEYS}
    allr = sorted({r[0] for k in KEYS for r in site.draws[k]})
    alts = "".join(f'<link rel="alternate" hreflang="{langs[l][0]}" href="{site.site}{langs[l][1]}{SLUG}/">' for l in langs) + f'<link rel="alternate" hreflang="x-default" href="{site.site}{SLUG}/">'
    num = lambda v: f'<a href="{site.u(f"4d/{v}/")}">{v}</a>'
    day_a = lambda v, lang: f'<a href="{site.u(f"keputusan/{d8(v).isoformat()}/")}">{fd(v, lang)}</a>'
    for lang, (hl, pre) in langs.items():
        x, t = T[lang], texts[lang]
        nm = {k: co[k][2][lang] for k in KEYS}
        sn = {k: {"B": "Sabah 88", "H": "Sandakan", "C": "Cash Sweep"}[k] if lang != "zh" else {"B": "沙巴88", "H": "山打根", "C": "砂拉越大万"}[k] for k in KEYS}
        tops = ("、" if lang == "zh" else ", ").join(f"{sn[k]} {last[k][2][0]}" for k in KEYS)
        nav, bld = site.crumbs([(t["home"], pre), (x["crumb"], None)])
        cards = "".join(f'<div class="opp" style="--c:{co[k][3]}">' + card(k, last[k], lang, t, nm[k])
                        + f'<p style="margin:8px 0 0"><a href="{site.u(f"{pre}{co[k][0]}/")}">{esc(x["full"].replace("{n}", nm[k]))} ›</a></p></div>' for k in KEYS)
        prev = (f'<h2>{esc(x["prev"])}</h2><table><tr><th>{t["date"]}</th>' + "".join(f"<th>{esc(sn[k])}</th>" for k in KEYS) + "</tr>"
                + "".join(f"<tr><td>{day_a(v, lang)}</td>" + "".join(f'<td class="n">{num(by[k][v][0]) if v in by[k] else "–"}</td>' for k in KEYS) + "</tr>" for v in allr[-10:][::-1]) + "</table>")
        who = (f'<h2>{esc(x["who"])}</h2><table><tr>' + "".join(f"<th>{esc(h)}</th>" for h in x["th"]) + "</tr>"
               + "".join(f'<tr><td>{esc(sn[k])}</td><td>{esc(x["st"][i])}</td><td>{esc(RUN[k])}<br><small style="color:#A9B4CC">{SITES[k]}</small></td></tr>' for i, k in enumerate(KEYS)) + "</table>")
        e = round(len(nights) * 3 * 23 * 23 / 10000)
        sm = (f'<h2>{esc(x["same"])}</h2><p class="lead">{esc(x["samep"].format(a=fd(nights[0], lang), c=len(same), n=len(nights), e=e))}</p><table>'
              + "".join(f'<tr><td class="n">{num(n)}</td><td>{" + ".join(esc(sn[k]) for k in ks)}</td><td>{day_a(v, lang)}</td></tr>' for v, n, ks in same[-6:][::-1]) + "</table>")
        faq = "".join(f"<details><summary>{esc(q)}</summary><p>{esc(a)}</p></details>" for q, a in x["faq"])
        cta = (f'<div class="cta"><a class="p" href="{site.u(pre)}#rc-B">{t["live"]}</a><a href="{site.u(pre)}">{t["more"]}</a><a href="{site.u("keputusan/")}">{t["archive"]}</a></div>')
        body = (f'<div class="opp">{lng(lang, SLUG + "/")}{nav}<h1>{esc(x["h1"])}<small>{day[lang][d8(d).weekday()]}, {fd(d, lang)}</small></h1><p class="lead">{esc(x["lead"])}</p>{SPN.note(site, lang, KEYS, fd)}'
                f'{cards}{cta}{prev}{sm}{who}<h2>{esc(x["fq"])}</h2>{faq}</div>')
        fql = {"@context": "https://schema.org", "@type": "FAQPage", "inLanguage": hl, "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in x["faq"]]}
        lst = {"@context": "https://schema.org", "@type": "ItemList", "name": x["h1"], "numberOfItems": 3, "itemListElement": [
            {"@type": "ListItem", "position": i + 1, "name": f"{nm[k]}: {last[k][2][0]}", "url": f"{site.site}{pre}{co[k][0]}/"} for i, k in enumerate(KEYS)]}
        site.page(f"{pre}{SLUG}/", x["title"].replace("{d}", fd(d, lang)), x["desc"].replace("{d}", fd(d, lang)).replace("{tops}", tops), body, hl, [bld, fql, lst], d8(d).isoformat(), head=head0 + alts)
