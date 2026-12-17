"""Dream-number pages: one page per dream topic in four languages, plus a hub per language.

    /dream/            /dream/snake/            English
    /ms/mimpi/         /ms/mimpi/ular/          Bahasa Melayu (the words people search: "mimpi ular nombor ekor")
    /zh/dream/         /zh/dream/snake/         中文
    /ta/dream/         /ta/dream/snake/         தமிழ்

Topics and their matching rules live in dream_topics.py; pictures are the packed sheets made by
dream_img.py (dream_img/, served at /img/dream/). Each number card links to its /4d/NNNN/ page and
shows the real win record, and every page says plainly that dream numbers do not win more often.
"""
import datetime as dt, hashlib, json, re
from html import escape as esc
from pathlib import Path

import dream_topics as DT

LANGS = {"en": ("en", ""), "ms": ("ms", "ms/"), "zh": ("zh-Hans", "zh/"), "ta": ("ta", "ta/")}
LI = {"ms": 0, "en": 1, "zh": 2, "ta": 3}          # column of a topic's / category's name per language
NAMES = {"en": "EN", "ms": "BM", "zh": "中文", "ta": "தமிழ்"}
MON = {"en": ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"],
       "ms": ["Jan", "Feb", "Mac", "Apr", "Mei", "Jun", "Jul", "Ogo", "Sep", "Okt", "Nov", "Dis"],
       "ta": ["ஜன", "பிப்", "மார்", "ஏப்", "மே", "ஜூன்", "ஜூலை", "ஆக", "செப்", "அக்", "நவ", "டிச"]}

T = {
 "en": dict(hub="Dream numbers", shb="Share this dream", shok="Copied ✓", shfoot="What number is your dream? Check free at",
            shtxt="🌙 {X} dream? These are its 4D dream numbers:\n{lines}\n\nAll {n} numbers with pictures and win records 👇",
            home="Home", sep=", ",
            title="{X} Dream 4D Numbers: {n} Numbers & Meanings", h1="{X} dream: 4D numbers",
            desc="Dreamt of {x}? All {n} 4D dream numbers for {x}, with pictures, meanings and how often each has won since {s}.",
            sub="{n} 4D numbers from the dream dictionary", sub3=" and {b} 3D numbers",
            ans="The 4D dictionary has <b>{n}</b> numbers for {x} dreams, including {list}. Find the one that matches your dream below.",
            won="Won", last="last", never="not drawn yet", jump="What happened in the dream?",
            rk="{X} numbers that won most often", rks="All 11 operators, {a} to {b}.",
            avg="The average 4D number won about {v} times in this period, so these are no luckier than any other number.",
            bk="3D numbers: Tua Pek Kong and Guan Yin", bks="Play as 3D, or match the last three digits of a 4D number.", tpk="Tua Pek Kong 大伯公", gy="Guan Yin 观音",
            faq="Common questions",
            q1="What number is a {x} dream?", a1="The 4D dictionary lists {n} numbers for {x} dreams, including {list}.",
            q2="Which {x} dream number has won most often?", a2="{top} ({name}): {w} times across all 11 operators since {s}.",
            q3="Do dream numbers win more often?", a3="No. Every number has the same chance in every draw; the average number won about {v} times in this period. The dream dictionary is a tradition, not a prediction.",
            rel="Other dreams", all="All dream numbers",
            note="The dream dictionary is folk tradition and does not predict results. 21+ · Non-Muslims only · Play responsibly.",
            htitle="4D Dream Numbers: Dream Dictionary by Topic", hh1="4D dream numbers",
            hdesc="What 4D number is your dream? {t} dream topics, from snakes to weddings, with pictures, meanings and real win records since {s}.",
            hlead="Pick what you dreamt about to see its 4D numbers, with pictures and real win records. {t} dream topics from three dream dictionary books.",
            cnt="{n} numbers", dict="Search all 10,000 numbers"),
 "ms": dict(hub="Nombor mimpi", shb="Kongsi mimpi ini", shok="Disalin ✓", shfoot="Mimpi anda nombor berapa? Semak percuma di",
            shtxt="🌙 Mimpi {x}? Ini nombor ekor 4D untuk mimpi itu:\n{lines}\n\nKesemua {n} nombor dengan gambar dan rekod menang 👇",
            home="Utama", sep=", ",
            title="Mimpi {X} Nombor Ekor 4D: {n} Nombor & Maksud", h1="Mimpi {x}: nombor ekor 4D",
            desc="Mimpi {x} nombor berapa? Kesemua {n} nombor ekor 4D untuk mimpi {x}, dengan gambar, maksud dan berapa kali ia menang sejak {s}.",
            dshort="Mimpi {x} nombor berapa? {n} nombor ekor 4D untuk mimpi {x}, dengan gambar dan rekod kemenangan sejak {s}.",
            sub="{n} nombor 4D daripada kamus mimpi", sub3=" dan {b} nombor 3D",
            ans="Kamus 4D ada <b>{n}</b> nombor untuk mimpi {x}, termasuk {list}. Cari yang sepadan dengan mimpi anda di bawah.",
            won="Menang", last="terakhir", never="belum keluar", jump="Apa yang berlaku dalam mimpi?",
            rk="Nombor mimpi {x} yang paling kerap menang", rks="Semua 11 syarikat, {a} hingga {b}.",
            avg="Purata nombor 4D menang kira-kira {v} kali dalam tempoh ini, jadi nombor ini tidak lebih bertuah daripada nombor lain.",
            bk="Nombor 3D: Tua Pek Kong dan Guan Yin", bks="Main sebagai 3D, atau padankan dengan tiga digit terakhir nombor 4D.", tpk="Tua Pek Kong 大伯公", gy="Guan Yin 观音",
            faq="Soalan lazim",
            q1="Mimpi {x} nombor berapa?", a1="Kamus 4D menyenaraikan {n} nombor untuk mimpi {x}, termasuk {list}.",
            q2="Nombor mimpi {x} yang mana paling kerap menang?", a2="{top} ({name}): {w} kali dalam semua 11 syarikat sejak {s}.",
            q3="Adakah nombor mimpi lebih kerap menang?", a3="Tidak. Setiap nombor mempunyai peluang yang sama pada setiap cabutan; purata nombor menang kira-kira {v} kali dalam tempoh ini. Kamus mimpi ialah tradisi, bukan ramalan.",
            rel="Mimpi lain", all="Semua nombor mimpi",
            note="Kamus mimpi ialah tradisi rakyat dan tidak meramalkan keputusan. 21+ · Bukan Islam sahaja · Main secara bertanggungjawab.",
            htitle="Nombor Ekor Mimpi 4D: Kamus Mimpi Mengikut Topik", hh1="Nombor ekor mimpi 4D",
            hdesc="Mimpi anda nombor berapa? {t} topik mimpi, daripada ular hingga kahwin, dengan gambar, maksud dan rekod kemenangan sebenar sejak {s}.",
            hlead="Pilih apa yang anda mimpikan untuk melihat nombor 4D, dengan gambar dan rekod kemenangan sebenar. {t} topik mimpi daripada tiga buku kamus mimpi.",
            cnt="{n} nombor", dict="Cari dalam 10,000 nombor"),
 "zh": dict(hub="解梦号码", shb="分享这个梦", shok="已复制 ✓", shfoot="梦见什么买什么号码？免费查询请上",
            shtxt="🌙 梦见{X}？这些是{X}的万字解梦号码：\n{lines}\n\n全部 {n} 个号码，附图片和中奖记录 👇",
            home="首页", sep="、",
            title="梦见{X}买什么万字？{n}个{X}的万字号码", h1="梦见{X}买什么万字",
            desc="梦见{X}是什么号码？{X}的全部 {n} 个万字解梦号码，附图片、含义和{s}以来的中奖次数。",
            sub="万字图里的 {n} 个万字号码", sub3="和 {b} 个 3D 号码",
            ans="万字图里有 <b>{n}</b> 个和{X}有关的号码，包括{list}。在下面找出和你梦境相符的号码。",
            won="中奖", last="最近", never="还没开过", jump="梦里发生了什么？",
            rk="最常中奖的{X}号码", rks="全部 11 家公司，{a} 至 {b}。",
            avg="这段时间里每个万字号码平均中奖约 {v} 次，所以这些号码并不比其他号码更旺。",
            bk="3D 号码：大伯公和观音", bks="可以买 3D，或对照万字号码的后三位。", tpk="大伯公千字图", gy="观音千字图",
            faq="常见问题",
            q1="梦见{X}是什么号码？", a1="万字图里有 {n} 个和{X}有关的号码，包括{list}。",
            q2="哪个{X}号码最常中奖？", a2="{top}（{name}）：{s}以来在全部 11 家公司共中 {w} 次。",
            q3="解梦号码会比较容易中吗？", a3="不会。每一期每个号码的机会都一样；这段时间里每个号码平均中奖约 {v} 次。解梦是传统习俗，不是预测。",
            rel="其他梦境", all="全部解梦号码",
            note="解梦号码属于民间传统，不能预测成绩。仅限21岁或以上非穆斯林 · 理性投注。",
            htitle="解梦万字：按梦境查万字号码", hh1="解梦万字号码",
            hdesc="梦见什么买什么号码？{t} 个梦境主题，从蛇到结婚，附图片、含义和{s}以来的真实中奖记录。",
            hlead="选出你梦见的东西，查看对应的万字号码、图片和真实中奖记录。共 {t} 个梦境主题，来自三本解梦书。",
            cnt="{n} 个号码", dict="搜索全部 10,000 个号码"),
 "ta": dict(hub="கனவு எண்கள்", shb="இந்தக் கனவைப் பகிர்", shok="நகலெடுக்கப்பட்டது ✓", shfoot="உங்கள் கனவுக்கு என்ன எண்? இலவசமாகப் பாருங்கள்",
            shtxt="🌙 {X} கனவா? அதற்கான 4D கனவு எண்கள்:\n{lines}\n\nபடங்கள், வெற்றிப் பதிவுகளுடன் {n} எண்களும் 👇",
            home="முகப்பு", sep=", ",
            title="{X} கனவு 4D எண்கள்: {n} எண்கள், பொருள்", h1="{X} கனவு: 4D எண்கள்",
            desc="{X} கனவுக்கு என்ன எண்? {X} கனவுக்கான {n} 4D எண்கள், படங்கள், பொருள், {s} முதல் வென்ற முறைகள்.",
            sub="கனவு அகராதியில் இருந்து {n} 4D எண்கள்", sub3=", {b} 3D எண்கள்",
            ans="4D அகராதியில் {X} கனவுக்கு <b>{n}</b> எண்கள் உள்ளன; அவற்றில் {list}. உங்கள் கனவுக்குப் பொருந்தும் எண்ணைக் கீழே பாருங்கள்.",
            won="வெற்றி", last="கடைசி", never="இன்னும் வரவில்லை", jump="கனவில் என்ன நடந்தது?",
            rk="அதிகம் வென்ற {X} கனவு எண்கள்", rks="11 நிறுவனங்களும், {a} முதல் {b} வரை.",
            avg="இந்தக் காலத்தில் ஒரு 4D எண் சராசரியாக சுமார் {v} முறை வென்றுள்ளது; எனவே இவை மற்ற எண்களை விட அதிர்ஷ்டமானவை அல்ல.",
            bk="3D எண்கள்: துவா பெக் கோங், குவான் யின்", bks="3D ஆக விளையாடலாம், அல்லது 4D எண்ணின் கடைசி மூன்று இலக்கங்களுடன் ஒப்பிடலாம்.", tpk="Tua Pek Kong 大伯公", gy="Guan Yin 观音",
            faq="அடிக்கடி கேட்கப்படும் கேள்விகள்",
            q1="{X} கனவுக்கு என்ன எண்?", a1="4D அகராதியில் {X} கனவுக்கு {n} எண்கள் உள்ளன; அவற்றில் {list}.",
            q2="{X} கனவு எண்களில் அதிகம் வென்றது எது?", a2="{top} ({name}): {s} முதல் 11 நிறுவனங்களிலும் {w} முறை.",
            q3="கனவு எண்கள் அதிகம் வெல்லுமா?", a3="இல்லை. ஒவ்வொரு குலுக்கலிலும் எல்லா எண்களுக்கும் ஒரே வாய்ப்பு; இந்தக் காலத்தில் ஒரு எண் சராசரியாக சுமார் {v} முறை வென்றுள்ளது. கனவு அகராதி ஒரு மரபு, கணிப்பு அல்ல.",
            rel="மற்ற கனவுகள்", all="அனைத்துக் கனவு எண்கள்",
            note="கனவு அகராதி ஒரு நாட்டுப்புற மரபு; முடிவுகளைக் கணிக்காது. 21+ · முஸ்லிம் அல்லாதவர்கள் மட்டும் · பொறுப்புடன் விளையாடுங்கள்.",
            htitle="4D கனவு எண்கள்: தலைப்பு வாரியாகக் கனவு அகராதி", hh1="4D கனவு எண்கள்",
            hdesc="உங்கள் கனவுக்கு என்ன 4D எண்? பாம்பு முதல் திருமணம் வரை {t} கனவுத் தலைப்புகள்; படங்கள், பொருள், {s} முதல் உண்மையான வெற்றிப் பதிவுகள்.",
            hlead="நீங்கள் கண்ட கனவைத் தேர்ந்தெடுத்து அதன் 4D எண்கள், படங்கள், உண்மையான வெற்றிப் பதிவுகளைப் பாருங்கள். மூன்று கனவு அகராதி நூல்களில் இருந்து {t} கனவுத் தலைப்புகள்.",
            cnt="{n} எண்கள்", dict="10,000 எண்களிலும் தேடுங்கள்"),
}

CSS = """.drm{--mu:#A9B4CC;--cd:#0F1F3D;--ln:#233862;--gold:#E9C46B}
.drm .lng{display:flex;gap:6px;margin:14px 0 0}
.drm .lng a{padding:6px 11px;border-radius:999px;border:1px solid #1D3157;text-decoration:none;font-size:12.5px;font-weight:700;color:#C9D4EA}
.drm .lng a[aria-current]{background:#F8F4E8;color:#07142B;border-color:#F8F4E8}
.drm .bc{margin-top:12px}
.drm .ans{font-size:17px;line-height:1.5;margin:12px 0 0;max-width:62ch}.drm .ans b{color:var(--gold)}
.drm .pk{margin-top:20px}.drm .pk>b{display:block;font-size:15px;margin-bottom:8px}
.drm .pkc{display:flex;flex-wrap:wrap;gap:8px}
.drm .pkc a{display:inline-flex;align-items:center;min-height:44px;padding:0 14px;border-radius:12px;border:1px solid var(--ln);background:var(--cd);color:#F8F4E8;font-weight:700;font-size:14.5px;text-decoration:none}
.drm .pkc small{font-weight:600;opacity:.7;margin-left:5px}
.drm h2{scroll-margin-top:12px}
.drm .grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(150px,1fr));gap:12px;margin-top:16px}
.drm .grid+.grid{content-visibility:auto;contain-intrinsic-size:auto 1500px}
.drm .dc{background:var(--cd);border:1px solid var(--ln);border-radius:16px;overflow:hidden;display:flex;flex-direction:column;text-decoration:none;color:#F8F4E8}
.drm a.dc:hover{border-color:var(--gold);color:#F8F4E8}
.drm .dc>i{display:block;width:100%;aspect-ratio:1/1;background-color:#172A4D;background-repeat:no-repeat}
.drm .dc>div{padding:10px 12px 12px;display:flex;flex-direction:column;gap:2px;flex:1}
.drm .dc .mono{font-size:26px;line-height:1.1;color:var(--gold)}
.drm .dc strong{font-size:14.5px;line-height:1.3}
.drm .dc span{font-size:12.5px;color:var(--mu)}
.drm .dc em{font-style:normal;font-size:12.5px;color:var(--mu);margin-top:auto;padding-top:6px}.drm .dc em b{color:#F8F4E8}
.drm .rk{display:grid;gap:8px}
.drm .rk>a{display:grid;grid-template-columns:58px 1fr 44px;gap:10px;align-items:center;font-size:14px;text-decoration:none;color:#F8F4E8}
.drm .rk i{display:block;height:12px;border-radius:6px;background:var(--gold)}
.drm .rk span{display:block;font-size:12.5px;color:var(--mu);margin-bottom:3px}
.drm .rk b:last-child{text-align:right}
.drm .avg{font-size:13px;color:var(--mu);margin:12px 0 0}
.drm .bks{margin:0;color:var(--mu);font-size:14px}
.drm h3{font-size:15px;margin:18px 0 0;color:var(--mu)}
.drm .bk{display:grid;grid-template-columns:repeat(auto-fill,minmax(104px,1fr));gap:10px;margin-top:10px}
.drm .bk .dc .mono{font-size:22px}
.drm details{border-bottom:1px solid #1A2C50;padding:12px 0}.drm details:last-child{border:0}
.drm summary{font-weight:700;cursor:pointer}.drm details p{margin:8px 0 0;color:#D5DCEB;max-width:62ch}
.drm .note{font-size:13px;color:var(--mu);margin-top:22px;max-width:62ch}
.drm .shr{grid-template-columns:1fr 48px 48px;margin-top:26px}.drm .shr .sb{min-height:50px;font-size:15px;background:var(--gold);border-color:var(--gold);color:#1A1405}
.drm .lead{color:var(--mu);margin:8px 0 0;max-width:62ch}
.drm .hub{display:grid;grid-template-columns:repeat(auto-fill,minmax(104px,1fr));gap:10px}
.drm .hub a{display:flex;flex-direction:column;background:var(--cd);border:1px solid var(--ln);border-radius:14px;overflow:hidden;text-decoration:none;color:#F8F4E8}
.drm .hub a:hover{border-color:var(--gold)}
.drm .hub i{display:block;width:100%;aspect-ratio:1/1;background-color:#172A4D;background-repeat:no-repeat}
.drm .hub b{font-size:14px;line-height:1.25;padding:8px 9px 0}
.drm .hub span{font-size:12px;color:var(--mu);padding:2px 9px 9px}
.drm .more{display:flex;justify-content:center;align-items:center;min-height:48px;margin-top:22px;border-radius:14px;border:1px solid rgba(233,196,107,.4);color:var(--gold);font-weight:700;text-decoration:none}
@media (max-width:400px){.drm .grid{grid-template-columns:repeat(2,minmax(0,1fr))}}
"""

SHARE_JS = r"""(function(){var b=document.querySelector(".drm .shr .sb");if(!b)return;var d=JSON.parse(b.dataset.sh),blob=null,job=null,F='system-ui,-apple-system,"Segoe UI",Roboto,"PingFang SC","Microsoft YaHei","Noto Sans SC","Noto Sans Tamil",sans-serif';
function ga(m){try{gtag("event","share_result",{method:m,content_type:"dream",item_id:d.id})}catch(e){}}
function img(u){return new Promise(function(r){var i=new Image();i.onload=function(){r(i)};i.onerror=function(){r(null)};i.src=u})}
function rr(x,a,c,w,h,q){x.beginPath();x.moveTo(a+q,c);x.arcTo(a+w,c,a+w,c+h,q);x.arcTo(a+w,c+h,a,c+h,q);x.arcTo(a,c+h,a,c,q);x.arcTo(a,c,a+w,c,q);x.closePath()}
function fit(x,t,w,s,min,wt){do{x.font=wt+" "+s+"px "+F;s-=2}while(x.measureText(t).width>w&&s>min);return t}
function clip(x,t,w){if(x.measureText(t).width<=w)return t;while(t.length>1&&x.measureText(t+"…").width>w)t=t.slice(0,-1);return t+"…"}
function make(){return job||(job=Promise.all(d.sheets.map(img)).then(function(S){var W=1080,H=1350,cv=document.createElement("canvas");cv.width=W;cv.height=H;var x=cv.getContext("2d");
 var g=x.createLinearGradient(0,0,0,H);g.addColorStop(0,"#14306B");g.addColorStop(.5,"#0A1832");g.addColorStop(1,"#050C1F");x.fillStyle=g;x.fillRect(0,0,W,H);
 x.fillStyle="rgba(255,255,255,.55)";for(var i=0;i<60;i++)x.fillRect((i*733+7)%W,(i*389+3)%330,3,3);
 x.fillStyle="#F6CE62";x.beginPath();x.arc(968,112,58,0,7);x.fill();x.fillStyle="#12295C";x.beginPath();x.arc(992,96,52,0,7);x.fill();
 x.textAlign="left";x.fillStyle="#F8F4E8";x.font="800 44px "+F;x.fillText("4D Malam Ini",60,96);x.fillStyle="#9FB0D3";x.font="600 28px "+F;x.fillText(d.brand,62,138);
 x.fillStyle="#F8F4E8";x.fillText(fit(x,d.title,860,68,40,"800"),60,236);x.fillStyle="#E9C46B";x.font="700 32px "+F;x.fillText(d.sub,62,288);
 var n=d.items.length,cols=3,rows=Math.ceil(n/cols),B=d.books||[],cw=B.length?268:300,gap=B.length?24:30,ch=cw+(B.length?94:120),y0=B.length?314+(rows<2?180:0):326+(rows<2?215:0);
 function tile(it,o,a,c,w){var im=S[it[o]];if(!im)return;var tw=im.naturalWidth/it[o+1],th=im.naturalHeight/it[o+2];x.save();rr(x,a,c,w,w,w/11);x.clip();x.drawImage(im,(it[o+3]%it[o+1])*tw,Math.floor(it[o+3]/it[o+1])*th,tw,th,a,c,w,w);x.restore()}
 d.items.forEach(function(it,k){var c=k%cols,r=Math.floor(k/cols),inrow=Math.min(cols,n-r*cols),x0=(W-(inrow*cw+(inrow-1)*gap))/2+c*(cw+gap),y=y0+r*(ch+gap);
  x.fillStyle="#0F1F3D";rr(x,x0,y,cw,ch,26);x.fill();x.strokeStyle="#2B4476";x.lineWidth=2;x.stroke();
  tile(it,2,x0,y,cw);
  x.textAlign="center";x.fillStyle="#FFE08A";x.font='800 '+(B.length?54:62)+'px ui-monospace,Menlo,Consolas,"Roboto Mono",monospace';x.fillText(it[0],x0+cw/2,y+cw+(B.length?52:62));
  x.fillStyle="#F8F4E8";x.font="600 "+(B.length?25:27)+"px "+F;x.fillText(clip(x,it[1],cw-24),x0+cw/2,y+cw+(B.length?84:102))});
 var by=y0+rows*ch+(rows-1)*gap+(B.length>1?14:40);
 B.forEach(function(bk,i){var y=by+i*70;x.fillStyle="rgba(233,196,107,.13)";rr(x,48,y,W-96,62,16);x.fill();
  x.textAlign="left";x.fillStyle="#F8F4E8";fit(x,bk[0],236,30,20,"800");x.fillText(bk[0],66,y+42);
  bk[1].forEach(function(e,k){var a=318+k*146;tile(e,1,a,y+5,52);x.fillStyle="#FFE08A";x.font='800 38px ui-monospace,Menlo,Consolas,"Roboto Mono",monospace';x.fillText(e[0],a+60,y+44)})});
 x.textAlign="center";x.fillStyle="#F8F4E8";fit(x,d.foot,980,34,24,"800");x.fillText(d.foot,W/2,1256);
 x.fillStyle="#E9C46B";x.fillRect(0,H-78,W,78);x.fillStyle="#1A1405";x.font="800 42px "+F;x.fillText("www.4dmalamini.com",W/2,H-25);
 return new Promise(function(res){cv.toBlob(function(bl){blob=bl;res(bl)},"image/jpeg",.88)})}).catch(function(){}))}
function idle(){setTimeout(make,500)}if(document.readyState==="complete")idle();else addEventListener("load",idle);
var canF=false;try{canF=!!(navigator.canShare&&typeof File==="function"&&navigator.canShare({files:[new File([""],"a.jpg",{type:"image/jpeg"})]}))}catch(e){}
function plain(){var t=d.text+"\n"+d.url;if(navigator.share)navigator.share({title:d.title,text:d.text,url:d.url}).catch(function(){});
 else if(navigator.clipboard)navigator.clipboard.writeText(t).then(function(){b.textContent=d.ok},function(){})}
function withImg(){var f=new File([blob],d.file,{type:"image/jpeg"});navigator.share({files:[f],title:d.title,text:d.text+"\n"+d.url}).catch(function(e){if(e&&e.name!=="AbortError")plain()})}
/* Share with the picture whenever the phone can send files. The card is drawn right after the page loads; if someone
   taps before it is ready, wait up to 2.5 s for it, then fall back to text and link. */
function share(m){ga(m);if(!canF){plain();return}if(blob){withImg();return}
 Promise.race([make(),new Promise(function(r){setTimeout(r,2500)})]).then(function(){if(blob)withImg();else plain()})}
b.addEventListener("click",function(){share("native")});
document.querySelectorAll(".drm .shr a").forEach(function(a){a.addEventListener("click",function(e){if(canF&&a.className==="wa"){e.preventDefault();share("wa")}else ga(a.className)})})})();
"""

d8 = lambda d: dt.date(int(d[:4]), int(d[4:6]), int(d[6:]))


def paths(t) -> dict:
    """Topic tuple -> page path per language."""
    e = DT.en_slug(t[3])
    return {"en": f"dream/{e}/", "ms": f"ms/mimpi/{t[1]}/", "zh": f"zh/dream/{e}/", "ta": f"ta/dream/{e}/"}


HUB = {"en": "dream/", "ms": "ms/mimpi/", "zh": "zh/dream/", "ta": "ta/dream/"}


def topics_of(site) -> dict:
    """number -> [topic tuple, ...] (used by the /4d/NNNN/ pages to link to their dream pages)."""
    if not hasattr(site, "_dream_of"):
        m = DT.match({n: e["zh"] for n, e in site.dict.items()})
        by = {}
        for t in DT.TOPICS:
            for n in m[t[1]]:
                by.setdefault(n, []).append(t)
        site._dream_of, site._dream_m = by, m
    return site._dream_of


def number_links(site, n: str) -> str:
    """Chips for a Malay-namespace number page: the dream topics this number belongs to."""
    ts = topics_of(site).get(n, [])
    if not ts: return ""
    return ('<h2>Mimpi berkaitan · Related dreams</h2><div class="chips">'
            + "".join(f'<a href="{site.u(paths(t)["ms"])}">Mimpi {esc(t[2].lower())} · {esc(t[4])} ({len(site._dream_m[t[1]])})</a>' for t in ts) + "</div>")


def build(site) -> None:
    root = Path(__file__).resolve().parent.parent
    idx_f = root / "dream_img" / "index.json"
    if not idx_f.exists():
        print("  ! dream pages skipped: run tools/dream_img.py first"); return
    IDX = json.loads(idx_f.read_text())
    topics_of(site); M = site._dream_m
    books = {k: json.loads((root / "dict_books" / f"{k}.json").read_text()) for k in ("tpk", "gy") if (root / "dict_books" / f"{k}.json").exists()}
    css_name = "assets/dr." + hashlib.sha256(CSS.encode()).hexdigest()[:8] + ".css"
    (site.out / "assets").mkdir(exist_ok=True)
    (site.out / css_name).write_text(CSS)
    js_name = "assets/drs." + hashlib.sha256(SHARE_JS.encode()).hexdigest()[:8] + ".js"
    (site.out / js_name).write_text(SHARE_JS)
    head_css = f'<link rel="stylesheet" href="{site.u(css_name)}">'
    from urllib.parse import quote
    WA = '<svg viewBox="0 0 24 24" width="22" height="22" aria-hidden="true"><path d="M12 2.2A9.8 9.8 0 0 0 3.6 17l-1.4 4.8 5-1.3A9.8 9.8 0 1 0 12 2.2z" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linejoin="round"/><path d="M8.4 7.4c.3-.6.6-.6 1-.6h.6c.2 0 .4.1.5.4l.8 1.9c.1.3 0 .5-.1.7l-.6.7c-.1.2-.1.4 0 .6.5 1 1.6 2.1 2.6 2.6.2.1.4.1.6 0l.7-.6c.2-.2.4-.2.7-.1l1.9.8c.3.1.4.3.4.5v.6c0 .3 0 .7-.6 1-.6.4-1.6.6-2.5.3-3-1-5.4-3.4-6.400-6.400-.3-.9-.1-1.9.4-2.400z" fill="currentColor"/></svg>'
    FB = '<svg viewBox="0 0 24 24" width="22" height="22" aria-hidden="true"><path fill="currentColor" d="M13.6 21.5v-8h2.700l.4-3.200h-3.100V8.300c0-.9.3-1.500 1.600-1.500h1.700V4a22 22 0 0 0-2.500-.1c-2.400 0-4.100 1.500-4.100 4.200v2.300H7.600v3.200h2.700v8z"/></svg>'
    s0, s1 = d8(site.dates[0]), d8(site.dates[-1])
    avg = round(site.ndraws * 23 / 10000)
    import seo_pages as SP
    live = [t for t in DT.TOPICS if len(M[t[1]]) >= 3 and t[1] in IDX]

    def bg(slug: str, key: str) -> str:
        si, j = IDX[slug]["tiles"][key]
        name, cols, rows = IDX[slug]["sheets"][si]
        x = 0 if cols == 1 else (j % cols) * 100 / (cols - 1)
        y = 0 if rows == 1 else (j // cols) * 100 / (rows - 1)
        return f'background-image:url({site.u("img/dream/" + name)});background-size:{cols * 100}% {rows * 100}%;background-position:{x:.4g}% {y:.4g}%'

    hsheets, hper = IDX["_hub"]["sheets"], IDX["_hub"]["per"]
    hname = hsheets[0][0]            # only the first hub sheet is preloaded (it holds what shows first)
    hpos = {s: i for i, s in enumerate(IDX["_hub"]["order"])}

    def hbg(slug: str) -> str:
        j = hpos[slug]
        name, hcols, hrows = hsheets[j // hper]; j %= hper
        x = 0 if hcols == 1 else (j % hcols) * 100 / (hcols - 1)
        y = 0 if hrows == 1 else (j // hcols) * 100 / (hrows - 1)
        return f'background-image:url({site.u("img/dream/" + name)});background-size:{hcols * 100}% {hrows * 100}%;background-position:{x:.4g}% {y:.4g}%'

    for lang, x in T.items():
        hl, pre = LANGS[lang]
        li = LI[lang]
        fm = (lambda d: f"{d.year}年{d.month}月") if lang == "zh" else (lambda d: f"{MON[lang][d.month - 1]} {d.year}")
        fd = (lambda d: f"{d.year}年{d.month}月{d.day}日") if lang == "zh" else (lambda d: f"{d.day} {MON[lang][d.month - 1]} {d.year}")
        S = fm(s0)
        nm = lambda n: site.dict[n][lang] or site.dict[n]["en"] or site.dict[n]["zh"]
        lower = (lambda s: s.lower()) if lang in ("en", "ms") else (lambda s: s)

        def card(slug, n):
            hs = site.hits.get(n, [])
            if hs:
                last = max(hs)
                rec = f'{x["won"]} <b>{len(hs)}×</b>, {x["last"]} {fd(d8(last[0]))} ({SP.SHORTN.get(last[1], last[1])})'
            else:
                rec = x["never"]
            zh = "" if lang == "zh" else f'<span lang="zh-Hans">{esc(site.dict[n]["zh"])}</span>'
            return (f'<a class="dc" href="{site.u("4d/" + n + "/")}"><i role="img" aria-label="4D {n} {esc(site.dict[n]["zh"])}" style="{bg(slug, "4d:" + n)}"></i>'
                    f'<div><b class="mono">{n}</b><strong>{esc(nm(n))}</strong>{zh}<em>{rec}</em></div></a>')

        # ---- topic pages ----
        for t in live:
            cat, slug, X = t[0], t[1], t[2 + li]
            xl = lower(X)
            nums = M[slug]
            P = paths(t)
            wins = {n: len(site.hits.get(n, [])) for n in nums}
            lead = [n for n in DT.LEAD.get(slug, []) if n in wins] or sorted(nums, key=lambda n: (len(site.dict[n]["zh"]), n))[:3]
            lst = lambda bold: x["sep"].join((f"<b>{n}</b>" if bold else n) + (f"（{esc(nm(n))}）" if lang == "zh" else f" ({esc(lower(nm(n)))})") for n in lead)
            inc, exc = re.compile(t[6]), re.compile(t[7]) if t[7] else None
            bk = {k: [e for e in books.get(k, []) if f"{k}:{e[0]}" in IDX[slug]["tiles"] and inc.search(e[1]) and not (exc and exc.search(e[1]))] for k in ("tpk", "gy")}
            nb = len({e[0] for k in bk for e in bk[k]})
            alts = "".join(f'<link rel="alternate" hreflang="{LANGS[l][0]}" href="{site.site}{P[l]}">' for l in LANGS) + f'<link rel="alternate" hreflang="x-default" href="{site.site}{P["en"]}">'
            lng = '<nav class="lng" aria-label="Language">' + "".join(f'<a href="{site.u(P[l])}" hreflang="{LANGS[l][0]}"' + (' aria-current="page"' if l == lang else "") + f'>{NAMES[l]}</a>' for l in LANGS) + "</nav>"
            bc, bld = site.crumbs([(x["home"], pre), (x["hub"], HUB[lang]), (X, None)])
            sub = x["sub"].format(n=len(nums)) + (x["sub3"].format(b=nb) if nb else "")
            groups = [(k, lab[li], [n for n in ns if n in wins]) for k, lab, ns in DT.GROUPS.get(slug, [])]
            grouped = {n for _, _, ns in groups for n in ns}
            if groups and grouped == set(nums):
                pk = (f'<div class="pk"><b>{esc(x["jump"])}</b><div class="pkc">'
                      + "".join(f'<a href="#g-{k}">{esc(lab)}<small>{len(ns)}</small></a>' for k, lab, ns in groups) + "</div></div>")
                grid = "".join(f'<h2 id="g-{k}">{esc(lab)}</h2><div class="grid">{"".join(card(slug, n) for n in ns)}</div>' for k, lab, ns in groups)
            else:
                pk = ""
                order = sorted(nums, key=lambda n: (-wins[n], n))
                grid = "".join(f'<div class="grid">{"".join(card(slug, n) for n in order[i:i + 30])}</div>' for i in range(0, len(order), 30))
            top = sorted(nums, key=lambda n: (-wins[n], n))
            mx = max(wins[top[0]], 1)
            rk = (f'<h2>{esc(x["rk"].format(X=X, x=xl))}</h2><div class="card"><div class="rk">'
                  + "".join(f'<a href="{site.u("4d/" + n + "/")}"><b class="mono">{n}</b><div><span>{esc(nm(n))}</span><i style="width:{max(2, round(wins[n] / mx * 100))}%"></i></div><b>{wins[n]}×</b></a>' for n in top[:6])
                  + f'</div><p class="avg">{esc(x["rks"].format(a=fm(s0), b=fm(s1)))} {esc(x["avg"].format(v=avg))}</p></div>')
            bkh = ""
            if nb:
                def bcard(k, e):
                    seg = next((s for s in e[1].split("/") if inc.search(s)), e[1].split("/")[0])
                    return (f'<div class="dc"><i role="img" aria-label="{e[0]} {esc(seg)}" style="{bg(slug, k + ":" + e[0])}"></i>'
                            f'<div><b class="mono">{e[0]}</b><strong lang="zh-Hans">{esc(seg)}</strong><span>{esc(e[3])}</span></div></div>')
                bkh = (f'<h2>{esc(x["bk"])}</h2><p class="bks">{esc(x["bks"])}</p>'
                       + "".join(f'<h3>{esc(x[k])}</h3><div class="bk">{"".join(bcard(k, e) for e in bk[k])}</div>' for k in ("tpk", "gy") if bk[k]))
            fmtq = dict(X=X, x=xl, n=len(nums), s=S, v=avg, top=top[0], name=nm(top[0]), w=wins[top[0]])
            faqs = [(x["q1"].format(**fmtq), x["a1"].format(list=lst(False), **fmtq)), (x["q2"].format(**fmtq), x["a2"].format(**fmtq)), (x["q3"].format(**fmtq), x["a3"].format(**fmtq))]
            faq = f'<h2>{esc(x["faq"])}</h2><div class="card">' + "".join(f"<details><summary>{esc(q)}</summary><p>{a}</p></details>" for q, a in faqs) + "</div>"
            pick = (lead + [n for n in top if n not in lead])[:6]
            TL = IDX[slug]["tiles"]
            bl = {"tpk": "大伯公千字" if lang == "zh" else "Tua Pek Kong 3D", "gy": "观音千字" if lang == "zh" else "Guan Yin 3D"}
            seg = lambda e: next((q for q in e[1].split("/") if inc.search(q)), e[1].split("/")[0])
            sbk = [(k, bk[k][:5]) for k in ("tpk", "gy") if bk[k]]          # the 3D books always go into the share text and picture
            used = sorted({TL["4d:" + n][0] for n in pick} | {TL[f"{k}:{e[0]}"][0] for k, es in sbk for e in es})
            surl = site.site + P[lang] + "?utm_source=share&utm_medium=social&utm_campaign=dream"
            stext = x["shtxt"].format(X=X, x=xl, n=len(nums), lines="\n".join([f"🔢 {n} {lower(nm(n))}" for n in lead]
                                       + [f"📖 {bl[k]}" + ("：" + "、".join(f"{e[0]} {seg(e)}" for e in es) if lang == "zh" else ": " + ", ".join(e[0] for e in es)) for k, es in sbk]))
            sdata = {"id": slug, "title": x["h1"].format(X=X, x=xl), "sub": sub, "brand": x["hub"], "foot": x["shfoot"], "ok": x["shok"], "text": stext, "url": surl,
                     "file": f"4d-dream-{DT.en_slug(t[3])}.jpg",
                     "books": [[bl[k], [[e[0], used.index(TL[f"{k}:{e[0]}"][0]), IDX[slug]["sheets"][TL[f"{k}:{e[0]}"][0]][1], IDX[slug]["sheets"][TL[f"{k}:{e[0]}"][0]][2], TL[f"{k}:{e[0]}"][1]] for e in es]] for k, es in sbk], "sheets": [site.u("img/dream/" + IDX[slug]["sheets"][i][0]) for i in used],
                     "items": [[n, nm(n), used.index(IDX[slug]["tiles"]["4d:" + n][0]), IDX[slug]["sheets"][IDX[slug]["tiles"]["4d:" + n][0]][1],
                                IDX[slug]["sheets"][IDX[slug]["tiles"]["4d:" + n][0]][2], IDX[slug]["tiles"]["4d:" + n][1]] for n in pick]}
            share = (f'<div class="shr"><button type="button" class="sb" data-sh="{esc(json.dumps(sdata, ensure_ascii=False, separators=(",", ":")))}">{esc(x["shb"])}</button>'
                     f'<a class="wa" href="https://api.whatsapp.com/send?text={quote(stext + chr(10) + surl)}" target="_blank" rel="noopener" aria-label="WhatsApp" title="WhatsApp">{WA}</a>'
                     f'<a class="fb" href="https://www.facebook.com/sharer/sharer.php?u={quote(surl)}" target="_blank" rel="noopener" aria-label="Facebook" title="Facebook">{FB}</a></div>'
                     f'<script src="{site.u(js_name)}" defer></script>')
            rel = [o for o in live if o[0] == cat and o[1] != slug][:14]
            relh = (f'<h2>{esc(x["rel"])}</h2><div class="chips">' + "".join(f'<a href="{site.u(paths(o)[lang])}">{esc(o[2 + li])}</a>' for o in rel)
                    + f'</div><a class="more" href="{site.u(HUB[lang])}">{esc(x["all"])} ›</a>')
            body = (f'<div class="drm">{lng}{bc}<h1>{esc(x["h1"].format(X=X, x=xl))}<small>{esc(sub)}</small></h1>'
                    f'<p class="ans">{x["ans"].format(X=esc(X), x=esc(xl), n=len(nums), list=lst(True))}</p>{pk}{grid}{rk}{bkh}{share}{faq}{relh}'
                    f'<p class="note">{esc(x["note"])}</p></div>')
            title = x["title"].format(X=X, x=xl, n=len(nums))
            desc = x["desc"].format(X=X, x=xl, n=len(nums), s=S)
            if len(desc) > 160 and "dshort" in x: desc = x["dshort"].format(X=X, x=xl, n=len(nums), s=S)
            fq = {"@context": "https://schema.org", "@type": "FAQPage", "inLanguage": hl,
                  "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": re.sub(r"<[^>]+>", "", a)}} for q, a in faqs]}
            il = {"@context": "https://schema.org", "@type": "ItemList", "name": title, "inLanguage": hl, "numberOfItems": len(nums),
                  "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": f"{n} {nm(n)}", "url": site.site + f"4d/{n}/"} for i, n in enumerate(top)]}
            lastw = max((h[0] for n in nums for h in site.hits.get(n, [])), default=site.dates[-1])
            pre_img = f'<link rel="preload" as="image" href="{site.u("img/dream/" + IDX[slug]["sheets"][0][0])}" type="image/avif" fetchpriority="high">'
            site.page(P[lang], title + " | 4D Malam Ini" if len(title) <= 55 else title if len(title) <= 70 else x["h1"].format(X=X, x=xl), desc,
                      body, lang=hl, ld=[bld, il, fq], head=head_css + pre_img + alts, lastmod=d8(lastw).isoformat())

        # ---- hub ----
        alts = "".join(f'<link rel="alternate" hreflang="{LANGS[l][0]}" href="{site.site}{HUB[l]}">' for l in LANGS) + f'<link rel="alternate" hreflang="x-default" href="{site.site}{HUB["en"]}">'
        lng = '<nav class="lng" aria-label="Language">' + "".join(f'<a href="{site.u(HUB[l])}" hreflang="{LANGS[l][0]}"' + (' aria-current="page"' if l == lang else "") + f'>{NAMES[l]}</a>' for l in LANGS) + "</nav>"
        bc, bld = site.crumbs([(x["home"], pre), (x["hub"], None)])
        secs = ""
        for ck, cn in DT.CATS.items():
            ts = [t for t in live if t[0] == ck]
            if not ts: continue
            secs += (f'<h2>{esc(cn[li])}</h2><div class="hub">'
                     + "".join(f'<a href="{site.u(paths(t)[lang])}"><i style="{hbg(t[1])}"></i><b>{esc(t[2 + li])}</b><span>{esc(x["cnt"].format(n=len(M[t[1]])))}</span></a>' for t in ts) + "</div>")
        body = (f'<div class="drm">{lng}{bc}<h1>{esc(x["hh1"])}</h1><p class="lead">{esc(x["hlead"].format(t=len(live)))}</p>{secs}'
                f'<a class="more" href="{site.u(pre + "?tab=dict")}">{esc(x["dict"])} ›</a><p class="note">{esc(x["note"])}</p></div>')
        il = {"@context": "https://schema.org", "@type": "ItemList", "name": x["htitle"], "inLanguage": hl, "numberOfItems": len(live),
              "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": t[2 + li], "url": site.site + paths(t)[lang]} for i, t in enumerate(live)]}
        site.page(HUB[lang], x["htitle"] + " | 4D Malam Ini", x["hdesc"].format(t=len(live), s=S), body, lang=hl, ld=[bld, il],
                  head=head_css + f'<link rel="preload" as="image" href="{site.u("img/dream/" + hname)}" type="image/avif" fetchpriority="high">' + alts, lastmod=s1.isoformat())
    print(f"  dream/   {len(live)} topics x 4 languages + 4 hubs")
