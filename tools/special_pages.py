"""Special draw page: /special-draw/ (+ /ms/ /zh/ /ta/).
Upcoming special draw with countdown, that year's confirmed dates, where the last four years' draws fell, last year's results, and an
archive of every past special draw (dates when Magnum drew outside Wed/Sat/Sun), each linking to that day's results.
Dates: tools/special_draws.json. A new date is one line there; the year in titles, tables and FAQ follows the next draw."""
import datetime as dt
import json
from html import escape as esc
from pathlib import Path

LANGS = {"en": ("en", ""), "ms": ("ms", "ms/"), "zh": ("zh-Hans", "zh/"), "ta": ("ta", "ta/")}
MON = {"en": ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"],
       "ms": ["Jan", "Feb", "Mac", "Apr", "Mei", "Jun", "Jul", "Ogo", "Sep", "Okt", "Nov", "Dis"],
       "ta": ["ஜன", "பிப்", "மார்", "ஏப்", "மே", "ஜூன்", "ஜூலை", "ஆக", "செப்", "அக்", "நவ", "டிச"]}
WD = {"en": ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"], "ms": ["Isn", "Sel", "Rab", "Kha", "Jum", "Sab", "Ahd"],
      "zh": ["周一", "周二", "周三", "周四", "周五", "周六", "周日"], "ta": ["தி", "செ", "பு", "வி", "வெ", "ச", "ஞா"]}

T = {
 "en": dict(title="4D Special Draw 2026: Dates, Schedule & Results", crumb="Special draw", home="Home",
            desc="Malaysia 4D special draw dates for 2026 and the next special draw, with results of every past special draw for Magnum, Toto, Da Ma Cai and more.",
            lead="Extra draws on top of the usual Wednesday, Saturday and Sunday, held by Magnum, Sports Toto, Da Ma Cai, Cash Sweep, Sabah 88 and Sandakan at 7pm.",
            nx="Next special draw", days="{n} days to go", tom="Tomorrow", today="Today, 7pm", none="The next special draw dates have not been announced yet.",
            sch="{y} special draw schedule", st=("Date", "Day", "Status"), done="Results", arch="Past special draws", archs="Tap a date to open that night's full results.",
            m1="Magnum 1st", what="What is a 4D special draw?",
            p=["A special draw is an extra draw approved by the Ministry of Finance, usually on a Tuesday. The six companies draw at the same time as a normal night, 7pm Malaysia time, with the same prizes.",
               "GD Lotto, 9 Lotto and Super J3/J9 already draw every day, and Singapore 4D does not take part in Malaysian special draws.",
               "Dates are added here as soon as they are announced. Always confirm with the operator before buying or claiming."],
            fh="Special draw questions",
            faq=[("When is the next 4D special draw?", "{next}"),
                 ("Which companies hold special draws?", "Magnum 4D, Sports Toto, Da Ma Cai, Cash Sweep (Sarawak), Sabah 88 and Sandakan STC 4D. They draw at 7pm Malaysia time."),
                 ("Are special draw prizes different?", "No. Prizes and bet types are the same as a normal draw night. Check each company's official page for jackpot details.")],
            nxs="The next special draw is on {d} at 7pm.", rp="21+ · Non-Muslims only · Play responsibly. 4D Malam Ini does not sell tickets or take bets."),
 "ms": dict(title="Cabutan Khas 4D 2026: Tarikh, Jadual & Keputusan", crumb="Cabutan khas", home="Utama",
            desc="Tarikh cabutan khas 4D Malaysia 2026 dan cabutan khas seterusnya, dengan keputusan setiap cabutan khas lepas untuk Magnum, Toto, Da Ma Cai dan lagi.",
            lead="Cabutan tambahan selain Rabu, Sabtu dan Ahad biasa, oleh Magnum, Sports Toto, Da Ma Cai, Cash Sweep, Sabah 88 dan Sandakan pada 7 malam.",
            nx="Cabutan khas seterusnya", days="{n} hari lagi", tom="Esok", today="Hari ini, 7 mlm", none="Tarikh cabutan khas seterusnya belum diumumkan.",
            sch="Jadual cabutan khas {y}", st=("Tarikh", "Hari", "Status"), done="Keputusan", arch="Cabutan khas lepas", archs="Tekan tarikh untuk membuka keputusan penuh malam itu.",
            m1="Magnum Pertama", what="Apa itu cabutan khas 4D?",
            p=["Cabutan khas ialah cabutan tambahan yang diluluskan oleh Kementerian Kewangan, biasanya pada hari Selasa. Enam syarikat membuat cabutan pada masa biasa, 7 malam waktu Malaysia, dengan hadiah yang sama.",
               "GD Lotto, 9 Lotto dan Super J3/J9 sudah membuat cabutan setiap hari, dan Singapore 4D tidak menyertai cabutan khas Malaysia.",
               "Tarikh ditambah di sini sebaik diumumkan. Sentiasa sahkan dengan syarikat sebelum membeli atau menuntut."],
            fh="Soalan cabutan khas",
            faq=[("Bilakah cabutan khas 4D seterusnya?", "{next}"),
                 ("Syarikat mana yang membuat cabutan khas?", "Magnum 4D, Sports Toto, Da Ma Cai, Cash Sweep (Sarawak), Sabah 88 dan Sandakan STC 4D, pada 7 malam waktu Malaysia."),
                 ("Adakah hadiah cabutan khas berbeza?", "Tidak. Hadiah dan jenis pertaruhan sama seperti malam cabutan biasa. Semak laman rasmi syarikat untuk butiran jackpot.")],
            nxs="Cabutan khas seterusnya pada {d}, 7 malam.", rp="21+ · Bukan Islam sahaja · Main secara bertanggungjawab. 4D Malam Ini tidak menjual tiket atau menerima pertaruhan."),
 "zh": dict(title="2026万字特别开彩：日期、时间表与成绩", crumb="特别开彩", home="首页",
            desc="2026年马来西亚万字特别开彩日期与下一期特别开彩，附万能、多多、大马彩、砂拉越大万、沙巴88、山打根历年特别开彩成绩。",
            lead="在一般星期三、六、日以外的额外开彩，由万能、多多、大马彩、砂拉越大万、沙巴88和山打根在晚上7点开彩。",
            nx="下一期特别开彩", days="还有 {n} 天", tom="明天", today="今天晚上7点", none="下一期特别开彩日期尚未公布。",
            sch="{y}年特别开彩时间表", st=("日期", "星期", "状态"), done="成绩", arch="历年特别开彩", archs="点日期即可查看当晚完整成绩。",
            m1="万能头奖", what="什么是万字特别开彩？",
            p=["特别开彩是经财政部批准的额外开彩，通常在星期二。六家公司和平常一样在马来西亚时间晚上7点开彩，奖金相同。",
               "豪龙、9 Lotto 与 Super J3/J9 本来就每天开彩，新加坡万字不参与马来西亚的特别开彩。",
               "日期一公布就会更新在这里。购买或兑奖前请向公司核实。"],
            fh="特别开彩常见问题",
            faq=[("下一期万字特别开彩是哪天？", "{next}"),
                 ("哪些公司有特别开彩？", "万能、多多、大马彩、砂拉越大万、沙巴88和山打根，马来西亚时间晚上7点开彩。"),
                 ("特别开彩的奖金不一样吗？", "一样。奖金和玩法与平常开彩相同，积宝详情请看各公司官网。")],
            nxs="下一期特别开彩：{d} 晚上7点。", rp="21+ · 仅限非穆斯林 · 理性投注。4D Malam Ini 不卖彩票、不接受投注。"),
 "ta": dict(title="4D சிறப்புக் குலுக்கல் 2026: தேதி & முடிவுகள்", crumb="சிறப்புக் குலுக்கல்", home="முகப்பு",
            desc="2026 மலேசியா 4D சிறப்புக் குலுக்கல் தேதிகள், அடுத்த குலுக்கல், Magnum, Sports Toto, Da Ma Cai கடந்த சிறப்புக் குலுக்கல் முடிவுகள்.",
            lead="வழக்கமான புதன், சனி, ஞாயிறுக்கு மேலாக Magnum, Sports Toto, Da Ma Cai, Cash Sweep, Sabah 88, Sandakan இரவு 7 மணிக்கு நடத்தும் கூடுதல் குலுக்கல்கள்.",
            nx="அடுத்த சிறப்புக் குலுக்கல்", days="இன்னும் {n} நாட்கள்", tom="நாளை", today="இன்று இரவு 7", none="அடுத்த சிறப்புக் குலுக்கல் தேதிகள் இன்னும் அறிவிக்கப்படவில்லை.",
            sch="{y} சிறப்புக் குலுக்கல் அட்டவணை", st=("தேதி", "நாள்", "நிலை"), done="முடிவுகள்", arch="கடந்த சிறப்புக் குலுக்கல்கள்", archs="அன்றிரவு முழு முடிவுகளைக் காண தேதியைத் தட்டுங்கள்.",
            m1="Magnum 1வது", what="4D சிறப்புக் குலுக்கல் என்றால் என்ன?",
            p=["சிறப்புக் குலுக்கல் என்பது நிதி அமைச்சு அங்கீகரிக்கும் கூடுதல் குலுக்கல், பொதுவாக செவ்வாய்க்கிழமை. ஆறு நிறுவனங்களும் வழக்கம் போல் மலேசிய நேரம் இரவு 7 மணிக்கு, அதே பரிசுகளுடன் குலுக்கல் நடத்துகின்றன.",
               "GD Lotto, 9 Lotto, Super J3/J9 ஏற்கனவே தினமும் குலுக்கல் நடத்துகின்றன; Singapore 4D மலேசிய சிறப்புக் குலுக்கல்களில் பங்கேற்பதில்லை.",
               "தேதிகள் அறிவிக்கப்பட்டவுடன் இங்கே சேர்க்கப்படும். வாங்கும் அல்லது பரிசு கோரும் முன் நிறுவனத்திடம் உறுதிப்படுத்துங்கள்."],
            fh="சிறப்புக் குலுக்கல் கேள்விகள்",
            faq=[("அடுத்த 4D சிறப்புக் குலுக்கல் எப்போது?", "{next}"),
                 ("எந்த நிறுவனங்கள் சிறப்புக் குலுக்கல் நடத்துகின்றன?", "Magnum 4D, Sports Toto, Da Ma Cai, Cash Sweep (சரவாக்), Sabah 88, Sandakan STC 4D — மலேசிய நேரம் இரவு 7 மணி."),
                 ("சிறப்புக் குலுக்கல் பரிசுகள் வேறுபடுமா?", "இல்லை. பரிசுகளும் பந்தய வகைகளும் வழக்கமான குலுக்கல் போலவே. ஜாக்பாட் விவரங்களுக்கு அதிகாரப்பூர்வ தளத்தைப் பாருங்கள்.")],
            nxs="அடுத்த சிறப்புக் குலுக்கல்: {d}, இரவு 7 மணி.", rp="21+ · முஸ்லிம் அல்லாதவர்கள் மட்டும் · பொறுப்புடன் விளையாடுங்கள். 4D Malam Ini டிக்கெட் விற்பதோ பந்தயம் ஏற்பதோ இல்லை."),
}

EX = {'en': {'stt100': '{c} special draws since {a}, every one on a Tuesday. Busiest months: {m}.', 'title': '4D Special Draw {y}: Dates, Schedule & Results', 'co': ('Magnum', 'Toto', 'Da Ma Cai'), 'res': '1st prize', 'sh': 'Special draws in numbers', 'stt': '{c} special draws since {a}; {t}% of them on a Tuesday. Busiest months: {m}.', 'cnt': '{c}', 'yq': 'How many special draws are there in a year?', 'ya': '{list}. Dates for the coming year are announced by the companies, usually a few at a time.', 'wq': 'Where can I see special draw results?', 'wa': 'On the night, results appear live on the 4D Malam Ini home page from 7pm. Every past special draw above links to its full results page for all companies.', 'ylist': '{y}: {c}', 'nod': 'No special draw dates for {y} have been announced yet.'}, 'ms': {'stt100': '{c} cabutan khas sejak {a}, semuanya pada hari Selasa. Bulan paling kerap: {m}.', 'title': 'Cabutan Khas 4D {y}: Tarikh, Jadual & Keputusan', 'co': ('Magnum', 'Toto', 'Da Ma Cai'), 'res': 'Hadiah pertama', 'sh': 'Cabutan khas dalam angka', 'stt': '{c} cabutan khas sejak {a}; {t}% pada hari Selasa. Bulan paling kerap: {m}.', 'cnt': '{c}', 'yq': 'Berapa kali cabutan khas setahun?', 'ya': '{list}. Tarikh tahun hadapan diumumkan oleh syarikat, biasanya beberapa tarikh sekali gus.', 'wq': 'Di mana boleh lihat keputusan cabutan khas?', 'wa': 'Pada malam cabutan, keputusan dipaparkan secara langsung di laman utama 4D Malam Ini dari 7 malam. Setiap cabutan khas lepas di atas dipautkan ke halaman keputusan penuh semua syarikat.', 'ylist': '{y}: {c}', 'nod': 'Tiada tarikh cabutan khas {y} diumumkan lagi.'}, 'zh': {'stt100': '自{a}起共 {c} 次特别开彩，全部在星期二。最常见的月份：{m}。', 'title': '{y}万字特别开彩：日期、时间表与成绩', 'co': ('万能', '多多', '大马彩'), 'res': '头奖', 'sh': '特别开彩数据', 'stt': '自{a}起共 {c} 次特别开彩，其中 {t}% 在星期二。最常见的月份：{m}。', 'cnt': '{c} 次', 'yq': '一年有几次特别开彩？', 'ya': '{list}。来年的日期由各公司公布，通常一次公布几期。', 'wq': '特别开彩成绩在哪里看？', 'wa': '开彩当晚7点起，4D Malam Ini 首页会实时显示成绩。上面每一期特别开彩都链接到当晚所有公司的完整成绩页。', 'ylist': '{y}年 {c} 次', 'nod': '{y}年特别开彩日期尚未公布。'}, 'ta': {'stt100': '{a} முதல் {c} சிறப்புக் குலுக்கல்கள், அனைத்தும் செவ்வாய்க்கிழமை. அதிகம் நடந்த மாதங்கள்: {m}.', 'title': '4D சிறப்புக் குலுக்கல் {y}: தேதி & முடிவுகள்', 'co': ('Magnum', 'Toto', 'Da Ma Cai'), 'res': '1வது பரிசு', 'sh': 'சிறப்புக் குலுக்கல் எண்களில்', 'stt': '{a} முதல் {c} சிறப்புக் குலுக்கல்கள்; அவற்றில் {t}% செவ்வாய்க்கிழமை. அதிகம் நடந்த மாதங்கள்: {m}.', 'cnt': '{c}', 'yq': 'ஆண்டுக்கு எத்தனை சிறப்புக் குலுக்கல்கள்?', 'ya': '{list}. வரும் ஆண்டின் தேதிகளை நிறுவனங்கள் அறிவிக்கின்றன, பொதுவாக சில தேதிகள் ஒரே நேரத்தில்.', 'wq': 'சிறப்புக் குலுக்கல் முடிவுகளை எங்கே பார்க்கலாம்?', 'wa': 'அன்றிரவு 7 மணி முதல் 4D Malam Ini முகப்புப் பக்கத்தில் நேரலையாக வரும். மேலே உள்ள ஒவ்வொரு கடந்த சிறப்புக் குலுக்கலும் அனைத்து நிறுவனங்களின் முழு முடிவுப் பக்கத்துக்கு இணைக்கப்பட்டுள்ளது.', 'ylist': '{y}: {c}', 'nod': '{y} சிறப்புக் குலுக்கல் தேதிகள் இன்னும் அறிவிக்கப்படவில்லை.'}}
ZHM = ["1月", "2月", "3月", "4月", "5月", "6月", "7月", "8月", "9月", "10月", "11月", "12月"]
LONGM = {"en": ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"],
         "ms": ["Januari", "Februari", "Mac", "April", "Mei", "Jun", "Julai", "Ogos", "September", "Oktober", "November", "Disember"]}

CSS = """.sdp{--mu:#9DB0D3;--cd:#0F1F3D;--ln:#1D3157;--gold:#E9C46B}.sdp h1{margin:8px 0 6px;text-wrap:balance}.sdp .lead{color:var(--mu);margin:0 0 16px}
.sdp .lng{display:flex;gap:6px;margin:4px 0 10px}.sdp .lng a{padding:5px 10px;border-radius:999px;border:1px solid var(--ln);text-decoration:none;font-size:13px;font-weight:800;color:#C9D4EA}.sdp .lng a[aria-current]{background:#F8F4E8;color:#07142B}
.sdp .nx{display:flex;align-items:center;gap:14px;padding:16px;border-radius:18px;background:linear-gradient(135deg,rgba(233,196,107,.18),rgba(233,196,107,.05));border:1px solid rgba(233,196,107,.5)}
.sdp .cal{flex:none;width:74px;border-radius:14px;overflow:hidden;text-align:center;background:#fff;color:#1a1a1a}.sdp .cal small{display:block;background:#C00000;color:#fff;font:800 12px/1 Roboto,Arial,sans-serif;padding:5px 0;letter-spacing:.08em}
.sdp .cal b{display:block;font:900 32px/1.1 Roboto,Arial,sans-serif;padding:4px 0 0}.sdp .cal span{display:block;font:700 12px/1 Roboto,Arial,sans-serif;color:#555;padding:2px 0 7px}
.sdp .nx small{display:block;color:var(--mu);font-weight:700;font-size:12.5px}.sdp .nx strong{display:block;font-size:20px;color:#FFE7A3;margin:2px 0}.sdp .nx em{font-style:normal;display:inline-block;margin-top:4px;padding:4px 10px;border-radius:999px;background:var(--gold);color:#1A1405;font-weight:900;font-size:13px}
.sdp .lg{display:flex;gap:4px;margin-top:8px}.sdp .lg i{width:22px;height:22px;border-radius:6px;background:url(/img/op/tk11.webp) 0 0/242px 22px no-repeat}
.sdp table{width:100%;border-collapse:collapse;font-size:14px}.sdp th,.sdp td{text-align:left;padding:10px 8px;border-bottom:1px solid var(--ln)}.sdp th{color:var(--mu);font-size:12px}
.sdp .ok{color:#4ADE80;font-weight:800;text-decoration:none}.sdp .ok .mono{color:#F8F4E8;font-family:ui-monospace,Menlo,monospace;letter-spacing:.03em}.sdp td small{display:block;color:var(--mu);font-size:11px;font-weight:600}
.sdp .yc{display:flex;flex-wrap:wrap;gap:8px;margin:8px 0}.sdp .yc span{padding:8px 12px;border-radius:12px;background:var(--cd);border:1px solid #233862;font-weight:800}.sdp .yc span small{color:var(--gold);margin-left:6px}
.sdp .ds small{display:block}.sdp td.dt{white-space:nowrap}.sdp .ok .mono{white-space:nowrap}.sdp .up{color:var(--gold);font-weight:800}.sdp .card{background:var(--cd);border:1px solid #233862;border-radius:18px;padding:6px 12px;margin-top:10px}
.sdp .yr{margin-top:18px}.sdp .yr h3{font-size:15px;margin:0 0 8px;color:#F8F4E8}.sdp .ds{display:grid;grid-template-columns:repeat(auto-fill,minmax(150px,1fr));gap:8px}
.sdp .ds a{display:block;padding:10px 12px;border-radius:12px;background:var(--cd);border:1px solid #233862;text-decoration:none}.sdp .ds b{display:block;color:#F8F4E8;font-size:14px}.sdp .ds small{color:var(--mu);font-size:12px}.sdp .ds span{font-family:ui-monospace,Menlo,monospace;color:#FFE7A3;font-weight:800}
.sdp details{background:var(--cd);border:1px solid #233862;border-radius:14px;padding:12px 14px;margin:8px 0}.sdp summary{font-weight:800;cursor:pointer}.sdp .yp{table-layout:fixed}.sdp .yp th:first-child{width:15%}.sdp .yp th,.sdp .yp td{padding:7px 0;text-align:center;font-size:12px;vertical-align:top}.sdp .yp th:first-child,.sdp .yp td:first-child{text-align:left;font-weight:800;color:#F8F4E8}.sdp .yp i{display:block;font-style:normal;font-weight:800;color:#FFE7A3;line-height:1.5}.sdp .yp .cy i{background:var(--gold);color:#1A1405;border-radius:6px}
@media(max-width:350px){.sdp table{font-size:12.5px}.sdp th,.sdp td{padding:9px 4px}}
.sdp .rp{margin-top:20px;padding:12px 14px;border-radius:14px;background:rgba(255,90,95,.08);border:1px solid rgba(255,90,95,.35);font-size:13px}
"""


# ---- special against normal draws, from the six companies' own archive on this site ----
VS = {
 "en": ("Special draw or normal draw: any difference?", "Same six companies since {a}: {c} special draw nights against {n} normal ones. Share of all winning numbers by type:",
        ("Number type", "Special", "Normal", "By chance"), ("4 different digits", "One pair (like 1123)", "Two pairs or 3 alike", "4 alike"),
        "The types come up about as often as chance says on both kinds of night. A special draw adds a night, not better odds."),
 "ms": ("Cabutan khas atau biasa: ada beza?", "Enam syarikat yang sama sejak {a}: {c} malam cabutan khas berbanding {n} malam biasa. Bahagian semua nombor menang mengikut jenis:",
        ("Jenis nombor", "Khas", "Biasa", "Kebetulan"), ("4 digit berlainan", "Satu pasang (cth. 1123)", "Dua pasang atau 3 sama", "4 sama"),
        "Setiap jenis keluar lebih kurang seperti jangkaan kebetulan pada kedua-dua malam. Cabutan khas menambah satu malam, bukan peluang yang lebih baik."),
 "zh": ("特别开彩和平常开彩有分别吗？", "同样六家公司，自{a}起：{c} 个特别开彩夜，对比 {n} 个平常开彩夜。各类号码占全部中奖号码的比例：",
        ("号码类型", "特别", "平常", "理论值"), ("四个不同数字", "一对（如 1123）", "两对或三个相同", "四个相同"),
        "两种开彩夜的比例都接近理论值。特别开彩只是多一个晚上，机会并没有更高。"),
 "ta": ("சிறப்பு, வழக்கமான குலுக்கல்: வித்தியாசம் உண்டா?", "{a} முதல் அதே ஆறு நிறுவனங்கள்: {c} சிறப்பு இரவுகள், {n} வழக்கமான இரவுகள். வென்ற எண்களின் வகை விகிதம்:",
        ("எண் வகை", "சிறப்பு", "வழக்கமான", "எதிர்பார்ப்பு"), ("4 வெவ்வேறு இலக்கங்கள்", "ஒரு ஜோடி (எ.கா. 1123)", "இரு ஜோடி அல்லது 3 ஒரே", "4 ஒரே இலக்கம்"),
        "இரு வகை இரவுகளிலும் விகிதங்கள் எதிர்பார்ப்பை ஒட்டியே உள்ளன. சிறப்புக் குலுக்கல் ஒரு கூடுதல் இரவு மட்டுமே; வாய்ப்பு அதிகமாகாது."),
}


# ---- the coming year: confirmed dates, how dates come out, and where the last four years' draws fell ----
CO = {"en": {"M": "Magnum", "D": "Da Ma Cai", "T": "Sports Toto", "C": "Cash Sweep", "B": "Sabah 88", "H": "Sandakan"},
      "zh": {"M": "万能", "D": "大马彩", "T": "多多", "C": "砂拉越大万", "B": "沙巴88", "H": "山打根"}}
CNY = {2023: "2023-01-22", 2024: "2024-02-10", 2025: "2025-01-29", 2026: "2026-02-17", 2027: "2027-02-06", 2028: "2028-01-26", 2029: "2029-02-13", 2030: "2030-02-03"}
YR = {
 "en": dict(h1="4D special draw dates {y} & results", conf="Confirmed", by="Listed by {c}", wait="We have seen {d} on the official site of {c}, but not yet on Magnum's calendar. Check with your company before you buy.", res="Date", stat="Status",
            some="{n} date is confirmed for {y} so far.", somes="{n} dates are confirmed for {y} so far.", chk="Last checked {d}.", more="A new date goes up here once a company shows it on its own site.",
            each="{a} to {b} had {n} special draws each. No total for {y} has been published.",
            ph="Where special draws fell, {a} to {b}", pp="This shows past draws, not a forecast for {y}.", cny="Every year had at least {n} within two weeks of Chinese New Year, which falls on {d} in {y}.",
            lt="Every year also had one on the last Tuesday of {m}.", yl="Year", jn=" and of ",
            q1=("How many special draws will there be in {y}?", "{some} {each}"),
            q2=("When are special draw dates announced?", "A few at a time. Each draw needs Finance Ministry approval, and each company then adds it to its own draw calendar. Sports Toto said in December 2022 that it updates its calendar every two months. On 31 December 2026, Magnum's calendar had numbered draws up to 31 January 2027, and Cash Sweep's site listed 26 January, 2 February and 9 February."),
            q3=("Some sites already list every {y} date. Are those right?", "Treat them as unconfirmed. This page shows a date only once a company has it on its own site, so our list can be shorter."),
            descn="Next 4D special draw: {d}, 7pm. Confirmed {y} dates, when more come out, and past special draw results for Magnum, Toto and Da Ma Cai."),
 "ms": dict(h1="Tarikh cabutan khas 4D {y} & keputusan", conf="Disahkan", by="Disenaraikan oleh {c}", wait="Setakat ini kami melihat {d} di laman rasmi {c}, tetapi belum dalam kalendar Magnum. Semak dengan syarikat anda sebelum membeli.", res="Tarikh", stat="Status",
            some="{n} tarikh {y} telah disahkan setakat ini.", somes="{n} tarikh {y} telah disahkan setakat ini.", chk="Kali terakhir disemak pada {d}.", more="Tarikh baharu dimasukkan di sini sebaik sahaja syarikat memaparkannya di laman rasmi mereka.",
            each="Dari {a} hingga {b}, ada {n} cabutan khas setiap tahun. Jumlah untuk {y} belum diumumkan.",
            ph="Bila cabutan khas diadakan, {a} hingga {b}", pp="Ini cabutan lepas, bukan ramalan untuk {y}.", cny="Setiap tahun ada sekurang-kurangnya {n} dalam tempoh dua minggu sebelum atau selepas Tahun Baru Cina, yang jatuh pada {d} dalam tahun {y}.",
            lt="Setiap tahun juga ada satu pada Selasa terakhir bulan {m}.", yl="Tahun", jn=" dan ",
            q1=("Berapa cabutan khas pada tahun {y}?", "{some} {each}"),
            q2=("Bilakah tarikh cabutan khas diumumkan?", "Beberapa tarikh pada satu masa. Setiap cabutan perlu kelulusan Kementerian Kewangan, kemudian setiap syarikat memasukkannya dalam kalendar cabutan sendiri. Sports Toto berkata pada Disember 2022 bahawa kalendarnya dikemas kini setiap dua bulan. Pada 31 Disember 2026, kalendar Magnum mempunyai nombor cabutan hingga 31 Januari 2027, dan laman Cash Sweep menyenaraikan 26 Januari, 2 Februari dan 9 Februari."),
            q3=("Ada laman yang sudah menyenaraikan semua tarikh {y}. Betulkah?", "Anggap tarikh itu belum disahkan. Halaman ini hanya memaparkan tarikh yang sudah ada di laman rasmi syarikat, jadi senarai kami mungkin lebih pendek."),
            descn="Cabutan khas 4D seterusnya: {d}, 7 malam. Tarikh {y} yang disahkan, bila tarikh lain keluar, dan keputusan cabutan khas lepas."),
 "zh": dict(h1="{y}年万字特别开彩日期与成绩", conf="已确认", by="{c}官网已列出", wait="{d}目前见于{c}官网，万能的开彩日历还没有列出。购买前请先向您的公司查询。", res="日期", stat="状态",
            some="{y}年目前已确认 {n} 个日期。", somes="{y}年目前已确认 {n} 个日期。", chk="最后查看日期：{d}。", more="公司在官网列出新日期后，这里就会加上。",
            each="{a}年至{b}年每年各有 {n} 次特别开彩，{y}年的总次数尚未公布。",
            ph="{a}年至{b}年特别开彩落在哪几天", pp="这是过去的记录，不是{y}年的预测。", cny="每年农历新年前后两周内至少有 {n} 次，{y}年农历新年是 {d}。",
            lt="每年{m}的最后一个星期二也都有一次。", yl="年份", jn="和",
            q1=("{y}年会有几次特别开彩？", "{some}{each}"),
            q2=("特别开彩日期什么时候公布？", "每次公布几期。每次特别开彩须经财政部批准，之后各公司把日期加进自己的开彩日历。多多在2022年12月表示，官网日历每两个月更新一次。2026年12月31日查看时，万能日历的开彩期号排到2027年1月31日，砂拉越大万官网列出1月26日、2月2日和2月9日。"),
            q3=("有些网站已列出{y}年全部日期，准确吗？", "请当作未确认。本页只列出公司官网上已有的日期，所以可能比别的网站少。"),
            descn="下一期万字特别开彩：{d} 晚上7点。{y}年已确认日期、其他日期何时公布，以及万能、多多、大马彩历年特别开彩成绩。"),
 "ta": dict(h1="4D சிறப்புக் குலுக்கல் {y}: தேதிகள் & முடிவுகள்", conf="உறுதியானது", by="{c} அதிகாரப்பூர்வ தளத்தில் உள்ளது", wait="{d}: இதுவரை {c} அதிகாரப்பூர்வ தளத்தில் மட்டுமே பார்த்தோம்; Magnum நாட்காட்டியில் இன்னும் இல்லை. வாங்கும் முன் உங்கள் நிறுவனத்திடம் கேளுங்கள்.", res="தேதி", stat="நிலை",
            some="{y}-இன் {n} தேதி இதுவரை உறுதியாகியுள்ளது.", somes="{y}-இன் {n} தேதிகள் இதுவரை உறுதியாகியுள்ளன.", chk="கடைசியாகப் பார்க்கப்பட்டது: {d}.", more="ஒரு நிறுவனம் தன் தளத்தில் புதிய தேதியைக் காட்டியதும் இங்கே சேர்க்கப்படும்.",
            each="{a} முதல் {b} வரை ஒவ்வோர் ஆண்டும் {n} சிறப்புக் குலுக்கல்கள் நடந்தன. {y}-இன் மொத்த எண்ணிக்கை இன்னும் அறிவிக்கப்படவில்லை.",
            ph="{a} முதல் {b} வரை சிறப்புக் குலுக்கல் நடந்த நாட்கள்", pp="இவை கடந்த குலுக்கல்கள்; {y}-க்கான கணிப்பு அல்ல.", cny="ஒவ்வோர் ஆண்டும் சீனப் புத்தாண்டுக்கு முன்பின் இரண்டு வாரங்களில் குறைந்தது {n} நடந்தன; {y}-இல் அது {d}.",
            lt="ஒவ்வோர் ஆண்டும் {m} மாதத்தின் கடைசி செவ்வாய்க்கிழமையிலும் ஒன்று நடந்தது.", yl="ஆண்டு", jn=", ",
            q1=("{y}-இல் எத்தனை சிறப்புக் குலுக்கல்கள்?", "{some} {each}"),
            q2=("சிறப்புக் குலுக்கல் தேதிகள் எப்போது அறிவிக்கப்படும்?", "ஒரு நேரத்தில் சில தேதிகள். ஒவ்வொரு குலுக்கலுக்கும் நிதி அமைச்சின் அனுமதி தேவை; பிறகு ஒவ்வொரு நிறுவனமும் தன் நாட்காட்டியில் சேர்க்கும். தன் நாட்காட்டி இரண்டு மாதங்களுக்கு ஒருமுறை புதுப்பிக்கப்படும் என்று Sports Toto டிசம்பர் 2022-இல் கூறியது. 31 டிசம்பர் 2026 அன்று Magnum நாட்காட்டியில் 31 ஜனவரி 2027 வரை குலுக்கல் எண்கள் இருந்தன; Cash Sweep தளத்தில் 26 ஜனவரி, 2 பிப்ரவரி, 9 பிப்ரவரி இருந்தன."),
            q3=("சில தளங்கள் {y}-இன் எல்லாத் தேதிகளையும் பட்டியலிடுகின்றன. அவை சரியா?", "அவற்றை உறுதியாகாதவை எனக் கருதுங்கள். ஒரு நிறுவனத்தின் சொந்தத் தளத்தில் உள்ள தேதியை மட்டுமே இந்தப் பக்கம் காட்டும்; எனவே எங்கள் பட்டியல் சிறியதாக இருக்கலாம்."),
            descn="அடுத்த 4D சிறப்புக் குலுக்கல்: {d}, இரவு 7. உறுதியான {y} தேதிகள், மற்ற தேதிகள் எப்போது வரும், கடந்த முடிவுகள்."),
}


def dates_file() -> dict:
    return json.loads(Path(__file__).with_name("special_draws.json").read_text(encoding="utf-8"))


def listed(day: dt.date, src: dict) -> str:
    """Letters of the companies we may name for a date: all six once Magnum lists it (they have always drawn together), else only those in src."""
    by = src.get(day.isoformat(), "M")
    return SIX if "M" in by else by


def upcoming():
    """The next special draw date from the list, for pages that only name it (the home page); a draw counts as past from 8:30pm on its night."""
    n = dt.datetime.now(dt.timezone(dt.timedelta(hours=8)))
    k = (n if n.hour * 60 + n.minute < 1230 else n + dt.timedelta(days=1)).date().isoformat()
    return next((dt.date.fromisoformat(d) for d in sorted(dates_file()["dates"]) if d >= k), None)


def versus(site):
    """Share of each number type (4 different digits, one pair, two pairs or three alike, four alike) on both kinds of night."""
    sp = days(site)
    cnt, tot, nights = {0: [0] * 4, 1: [0] * 4}, [0, 0], [set(), set()]
    for k in SIX:
        for d, _, nums in site.draws.get(k, []):
            s = 0 if d in sp else 1
            nights[s].add(d)
            for v in nums:
                cnt[s][4 - len(set(v))] += 1
                tot[s] += 1
    pc = lambda s, i: f"{100 * cnt[s][i] / max(1, tot[s]):.1f}%"
    return len(nights[0]), len(nights[1]), [(pc(0, i), pc(1, i), e) for i, e in enumerate(("50.4%", "43.2%", "6.3%", "0.1%"))]


# ---- labels for the other pages: result dates and the six companies that hold special draws ----
SIX = "MDTCBH"
NOTE = {"en": ("Special draw on {d} at 7pm", "{d} was a special draw", "All special draws"), "ms": ("Cabutan khas pada {d}, 7 malam", "{d} ialah cabutan khas", "Semua cabutan khas"),
        "zh": ("特别开彩：{d} 晚上7点", "{d} 是特别开彩", "全部特别开彩"), "ta": ("சிறப்புக் குலுக்கல்: {d}, இரவு 7 மணி", "{d} சிறப்புக் குலுக்கல் நாள்", "அனைத்து சிறப்புக் குலுக்கல்கள்")}


def days(site) -> set:
    """Every special draw as YYYYMMDD: the announced dates, and past nights Magnum drew outside Wed/Sat/Sun (same rule as the archive below)."""
    if not hasattr(site, "_spdays"):
        s = {d.replace("-", "") for d in dates_file()["dates"]}
        site._spdays = s | {r[0] for r in site.draws.get("M", []) if dt.date(int(r[0][:4]), int(r[0][4:6]), int(r[0][6:])).weekday() not in (2, 5, 6)}
    return site._spdays


def note(site, lang, keys, fd) -> str:
    """One line for a company page: the special draw coming within 10 days, else that its latest result is from one. It
    names the date, never "today", so it stays true until the next build (every saved result rebuilds the site)."""
    if keys[0] not in SIX:
        return ""
    have = {r[0] for r in site.draws[keys[0]]}
    now = dt.datetime.now(dt.timezone(dt.timedelta(hours=8))).date()
    lim = [(now + dt.timedelta(days=n)).strftime("%Y%m%d") for n in (0, 10)]
    src = dates_file().get("src", {})
    nx = next((d for d in sorted(days(site)) if lim[0] <= d <= lim[1] and d not in have and any(k in listed(dt.datetime.strptime(d, "%Y%m%d").date(), src) for k in keys)), None)
    last = max(have)
    if not nx and last not in days(site):
        return ""
    t = NOTE[lang][0].format(d=fd(nx, lang)) if nx else NOTE[lang][1].format(d=fd(last, lang))
    return f'<p style="margin:10px 0;padding:10px 12px;border-radius:12px;background:rgba(233,196,107,.12);border:1px solid rgba(233,196,107,.45)">★ <b>{esc(t)}</b> · <a href="{site.u(LANGS[lang][1] + "special-draw/")}">{esc(NOTE[lang][2])} ›</a></p>'


def build(site) -> None:
    DJ = dates_file()
    spd = [dt.date.fromisoformat(d) for d in DJ["dates"]]
    m = {r[0]: r for r in site.draws.get("M", [])}
    past = sorted({dt.date(int(d[:4]), int(d[4:6]), int(d[6:])) for d in m} - {x for x in []})
    past = [d for d in past if d.weekday() not in (2, 5, 6)]
    allsp = sorted(set(past) | set(spd))
    today = dt.datetime.now(dt.timezone(dt.timedelta(hours=8))).date()
    nxt = next((d for d in allsp if d >= today and d.strftime("%Y%m%d") not in m), None)
    yr = (nxt or today).year
    import hashlib
    css_name = "assets/sd." + hashlib.sha256(CSS.encode()).hexdigest()[:8] + ".css"
    (site.out / "assets").mkdir(exist_ok=True)
    (site.out / css_name).write_text(CSS)
    path = lambda l: LANGS[l][1] + "special-draw/"
    alts = "".join(f'<link rel="alternate" hreflang="{LANGS[l][0]}" href="{site.site}{path(l)}">' for l in LANGS) + f'<link rel="alternate" hreflang="x-default" href="{site.site}special-draw/">'
    names = {"en": "EN", "ms": "BM", "zh": "中文", "ta": "தமிழ்"}
    data = {k: {r[0]: r for r in site.draws.get(k, [])} for k in "MTD"}
    VSD = versus(site)
    for lang, x in T.items():
        hl, pre = LANGS[lang]
        e = EX[lang]
        top3 = lambda k8: [(e["co"][i], data[c].get(k8, (0, 0, ["–"]))[2][0]) for i, c in enumerate("MTD")]

        def fd(d, wd=True):
            if lang == "zh":
                return f"{d.year}年{d.month}月{d.day}日" + (f"（{WD['zh'][d.weekday()]}）" if wd else "")
            return (f"{WD[lang][d.weekday()]}, " if wd else "") + f"{d.day} {MON[lang][d.month - 1]} {d.year}"
        lng = '<nav class="lng" aria-label="Language">' + "".join(f'<a href="{site.u(path(l))}" hreflang="{LANGS[l][0]}"' + (' aria-current="page"' if l == lang else "") + f'>{names[l]}</a>' for l in LANGS) + "</nav>"
        SRC = DJ.get("src", {})
        logos = "".join(f'<i style="background-position:{-i * 22}px 0"></i>' for i, k in ((0, "M"), (1, "T"), (2, "D"), (4, "C"), (10, "B"), (5, "H")) if not nxt or k in listed(nxt, SRC))
        if nxt:
            dd = (nxt - today).days
            cd = x["today"] if dd == 0 else x["tom"] if dd == 1 else x["days"].format(n=dd)
            mo = (f"{nxt.month}月" if lang == "zh" else MON["en" if lang == "ta" else lang][nxt.month - 1].upper())
            nxh = (f'<div class="nx"><div class="cal"><small>{mo}</small><b>{nxt.day}</b><span>{WD[lang][nxt.weekday()]}</span></div>'
                   f'<div><small>{esc(x["nx"])}</small><strong>{esc(fd(nxt, lang != "zh"))}</strong><span style="color:#C9D4EA">7:00pm</span> <em data-sd="{nxt.isoformat()}">{esc(cd)}</em><div class="lg">{logos}</div></div></div>')
            nxs = x["nxs"].format(d=fd(nxt))
        else:
            nxh, nxs = f'<p class="nx">{esc(x["none"])}</p>', x["none"]
        z = YR[lang]
        AND = {"en": " and ", "ms": " dan ", "zh": "和", "ta": ", "}[lang]
        cname = lambda by: AND.join(CO.get(lang, CO["en"])[c] for c in by)

        def sched(y):
            """One year's table: results for draws already held, else that the date is confirmed and on whose calendar."""
            rows, hd = "", {d.strftime("%Y%m%d") in m for d in allsp if d.year == y}   # {True} all held, {False} none yet, both: mixed
            for d in [d for d in allsp if d.year == y]:
                k, by = d.strftime("%Y%m%d"), SRC.get(d.isoformat())
                st = (f'<a class="ok" href="{site.u("keputusan/" + d.isoformat() + "/")}"><span class="mono">{" · ".join(v for _, v in top3(k))}</span><small>{esc(" · ".join(c for c, _ in top3(k)))} ›</small></a>' if k in m
                      else f'<span class="up">{esc(z["conf"])}</span>' + (f'<small>{esc(z["by"].format(c=cname(by)))}</small>' if by else ""))
                rows += f'<tr><td class="dt">{esc(fd(d, False))}<small>{WD[lang][d.weekday()]}</small></td><td>{st}</td></tr>'
            return (f'<h2>{esc(x["sch"].format(y=y))}</h2>' + (f'<div class="card"><table><tr><th>{esc(x["st"][0])}</th><th>{esc(e["res"] if y < yr or len(hd) == 1 and True in hd else x["done"] if len(hd) == 2 else z["stat"])}</th></tr>{rows}</table></div>'
                    if rows else f'<p>{esc(e["nod"].format(y=y))}</p>'))
        sp1 = "" if lang == "zh" else " "
        cnt = {y: sum(d.year == y for d in allsp) for y in range(yr - 4, yr + 1)}
        full = [y for y in range(yr - 4, yr)]
        n4 = {cnt[y] for y in full}
        each = z["each"].format(a=full[0], b=full[-1], n=cnt[full[-1]], y=yr) if len(n4) == 1 and cnt[yr] < cnt[full[-1]] else ""
        some = (z["some"] if cnt[yr] == 1 else z["somes"]).format(n=cnt[yr], y=yr) if cnt[yr] else e["nod"].format(y=yr)
        chk = z["chk"].format(d=fd(dt.date.fromisoformat(DJ["checked"]), False)) if DJ.get("checked") else ""
        # dates that Magnum's calendar does not show yet: say on whose site we saw them
        wait = {}
        for d in allsp:
            if d.year == yr and d >= today and d.strftime("%Y%m%d") not in m and len(listed(d, SRC)) < 6:
                wait.setdefault(SRC[d.isoformat()], []).append(f"{d.month}月{d.day}日" if lang == "zh" else f"{d.day} {MON[lang][d.month - 1]}")
        wtx = sp1.join(z["wait"].format(c=cname(by), d=AND.join(ds)) for by, ds in wait.items())
        sch = sched(yr) + (f"<p>{esc(wtx)}</p>" if wtx else "") + f'<p>{esc(sp1.join(t for t in (some if cnt[yr] else "", each, chk, z["more"]) if t))}</p>'
        # where the last four years' draws fell, month by month, with this year's confirmed dates on top
        lmon = lambda mm: ZHM[mm - 1] if lang == "zh" else (LONGM[lang][mm - 1] if lang in LONGM else MON["ta"][mm - 1])
        last = [mm for mm in range(1, 13) if all(any(d.year == y and d.month == mm and (d + dt.timedelta(days=7)).month != mm for d in allsp) for y in full)]
        near = min((sum(abs((d - dt.date.fromisoformat(CNY[y])).days) <= 14 for d in allsp) for y in full if y in CNY), default=0) if all(y in CNY for y in full + [yr]) else 0
        ptx = [z["pp"].format(y=yr)] + ([z["cny"].format(n=near, y=yr, d=fd(dt.date.fromisoformat(CNY[yr]), False).replace(f"{yr}年", "").replace(f" {yr}", ""))] if near else []) + ([z["lt"].format(m=z["jn"].join(lmon(mm) for mm in last))] if last else [])
        ini = [str(i) for i in range(1, 13)] if lang in ("zh", "ta") else list("JFMAMJJASOND" if lang == "en" else "JFMAMJJOSOND")
        prow = lambda y: f'<tr{" class=cy" if y == yr else ""}><td>{y}</td>' + "".join("<td>" + "".join(f"<i>{d.day}</i>" for d in allsp if d.year == y and d.month == mm) + "</td>" for mm in range(1, 13)) + "</tr>"
        plan = (f'<h2>{esc(z["ph"].format(a=full[0], b=full[-1]))}</h2><p>{esc(sp1.join(ptx))}</p><div class="card"><table class="yp"><tr><th>{esc(z["yl"])}</th>'
                + "".join(f'<th scope="col" abbr="{esc(lmon(i + 1))}">{t}</th>' for i, t in enumerate(ini)) + "</tr>" + "".join(prow(y) for y in range(yr, yr - 5, -1) if cnt[y]) + "</table></div>") if all(cnt[y] for y in full) else ""
        sch += plan + sched(yr - 1)
        # data summary: counts per year, weekday share, busiest months
        held = sorted(d for d in allsp if d.strftime("%Y%m%d") in m)
        per = {}
        for d in held:
            per[d.year] = per.get(d.year, 0) + 1
        mc = {}
        for d in held:
            mc[d.month] = mc.get(d.month, 0) + 1
        mname = lambda mm: ZHM[mm - 1] if lang == "zh" else (LONGM[lang][mm - 1] if lang in LONGM else MON["ta"][mm - 1])
        busy = ("、" if lang == "zh" else ", ").join(f"{mname(mm)} ({mc[mm]})" for mm in sorted(mc, key=lambda mm: (-mc[mm], mm))[:3])
        tue = round(100 * sum(d.weekday() == 1 for d in held) / max(1, len(held)))
        stats = (f'<h2>{esc(e["sh"])}</h2><p>{esc(e["stt100" if tue == 100 else "stt"].format(c=len(held), a=fd(held[0], False), t=tue, m=busy))}</p><div class="yc">'
                 + "".join(f'<span>{y}<small>{esc(e["cnt"].format(c=per[y]))}</small></span>' for y in sorted(per, reverse=True)) + "</div>") if held else ""
        vt, vc, vn, vr = VS[lang], *VSD
        vs = (f'<h2>{esc(vt[0])}</h2><p>{esc(vt[1].format(a=fd(held[0], False), c=vc, n=vn))}</p><div class="card"><table><tr>' + "".join(f"<th>{esc(h)}</th>" for h in vt[2]) + "</tr>"
              + "".join(f"<tr><td>{esc(vt[3][i])}</td><td>{a}</td><td>{b}</td><td>{c}</td></tr>" for i, (a, b, c) in enumerate(vr)) + f"</table></div><p>{esc(vt[4])}</p>") if held else ""
        ylist = ("；" if lang == "zh" else "; ").join(e["ylist"].format(y=y, c=per[y]) for y in sorted(per, reverse=True) if held[0].year < y and (y < yr or (not nxt and today.month == 12)))   # whole years only: the archive starts in Nov 2021
        arch = f'<h2>{esc(x["arch"])}</h2><p class="lead" style="margin:0">{esc(x["archs"])}</p>'
        for y in sorted({d.year for d in past if d.year < yr - 1}, reverse=True):   # yr - 1 has its own table above
            arch += f'<div class="yr"><h3>{y}</h3><div class="ds">' + "".join(
                f'<a href="{site.u("keputusan/" + d.isoformat() + "/")}"><b>{esc(fd(d, False))}</b>' + "".join(f'<small>{esc(c)} <span>{v}</span></small>' for c, v in top3(d.strftime("%Y%m%d"))) + '</a>'
                for d in sorted([d for d in past if d.year == y], reverse=True)) + "</div></div>"
        faq = [(q, a.replace("{next}", nxs)) for q, a in x["faq"]] + [(z["q1"][0].format(y=yr), z["q1"][1].format(some=some, each=each).strip()), z["q2"]] + ([(z["q3"][0].format(y=yr), z["q3"][1])] if cnt[yr] < cnt[full[-1]] else []) + [
               (e["yq"], e["ya"].format(list=ylist)), (e["wq"], e["wa"])]
        faqh = f'<h2>{esc(x["fh"])}</h2>' + "".join(f"<details><summary>{esc(q)}</summary><p>{esc(a)}</p></details>" for q, a in faq)
        what = f'<h2>{esc(x["what"])}</h2>' + "".join(f"<p>{esc(p)}</p>" for p in x["p"])
        js = ('<script>(function(){var e=document.querySelector("[data-sd]");if(!e)return;var t=new Date(Date.now()+288e5),a=Date.UTC(t.getUTCFullYear(),t.getUTCMonth(),t.getUTCDate()),'
              'p=e.dataset.sd.split("-"),b=Date.UTC(+p[0],p[1]-1,+p[2]),n=Math.round((b-a)/864e5);if(n>1)e.textContent=' + json.dumps(x["days"]) + '.replace("{n}",n);'
              'else if(n===1)e.textContent=' + json.dumps(x["tom"]) + ';else if(n===0)e.textContent=' + json.dumps(x["today"]) + '})()</script>')
        bc, bld = site.crumbs([(x["home"], pre), (x["crumb"], None)])
        body = (f'<div class="sdp">{lng}{bc}<h1>{esc(z["h1"].format(y=yr))}</h1><p class="lead">{esc(x["lead"])}</p>{nxh}{sch}{stats}{vs}{what}{arch}{faqh}'
                f'<div class="rp">{esc(x["rp"])}</div></div>{js}')
        fld = {"@context": "https://schema.org", "@type": "FAQPage", "inLanguage": hl,
               "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faq]}
        desc = z["descn"].format(d=fd(nxt), y=yr) if nxt else x["desc"].replace("2026", str(yr))
        site.page(path(lang), e["title"].format(y=yr) + " | 4D Malam Ini", desc, body, lang=hl, ld=[bld, fld],
                  head=f'<link rel="stylesheet" href="{site.u(css_name)}">' + alts)
