"""Dream topics for the /dream/ pages: which dictionary entries belong to which dream.

Each topic is matched on the Chinese meaning (the most consistent of the four languages) with an
include pattern and an exclude pattern for look-alike words (熊猫 is not a cat, 牛市 is not a cow).
Every match was read by hand on 12 Dec 2026; re-read a topic's list after changing its patterns:
    python3 tools/dream_topics.py <slug>
"""
import re

# category, ms slug, BM, English, 中文, தமிழ், include, exclude
TOPICS = [
("animal","ular","Ular","Snake","蛇","பாம்பு","蛇","四脚蛇|飞蛇|生蛇|蛇药水"),
("animal","harimau","Harimau","Tiger","老虎","புலி","虎","老虎机|壁虎|虎牌|马虎|老虎鱼|地老虎|虎蛾|虎钳|虎妈|虎牙|虎胶|唐伯虎|虎标|虎闸"),
("animal","anjing","Anjing","Dog","狗","நாய்","狗","热狗|狗仔队|海狗"),
("animal","kucing","Kucing","Cat","猫","பூனை","猫","熊猫|猫头鹰|猫山王|吉蒂猫|猫眼|金丝猫"),
("animal","ikan","Ikan","Fish","鱼","மீன்","鱼","鳄鱼|鱿鱼|章鱼|墨鱼|木鱼|鱼露|鱼蛋|鱼丸|鱼雷|美人鱼|鱼尾狮|鲸鱼|娃娃鱼|人鱼线|鲶鱼效应|鱼油|鱼精油|甲鱼|衣鱼|鲍鱼菇"),
("animal","buaya","Buaya","Crocodile","鳄鱼","முதலை","鳄",""),
("animal","gajah","Gajah","Elephant","大象","யானை","象","海象|四不象|象棋|气象|印象|现象|对象|象征|形象|抽象|想象|景象|迹象|万象|椿象|象牙筷|象眼|白象计划"),
("animal","naga","Naga","Dragon","龙","டிராகன்","龙","龙门|金龙鱼|龙凤胎|龙虾|恐龙|水龙头|龙眼|龙舟|沙龙|尼龙|乌龙|龙卷|九龙|变色龙|龙珠果|火龙果|成龙|龙头|迅猛龙|跑龙套|李小龙|保丽龙|排长龙|车水马龙|赵子龙|龙凤烛"),
("animal","babi","Babi","Pig","猪","பன்றி","猪","猪肉|猪脚|猪油|猪肠|扑满|山猪湖|猪笼草|猪笼饼|猪八戒|咸猪手|笨猪跳"),
("animal","lembu","Lembu","Cow","牛","மாடு","牛","牛奶|牛仔|蜗牛|牛油|牛角包|牛排|牛肉|牛蛙|吹牛|牛顿|犀牛|天牛|牛尾鱼|牛虱|牛皮胶|牛头梗|牛津|牛魔王|牛市|牛脚码|牵牛花"),
("animal","ayam","Ayam","Chicken","鸡","கோழி","鸡","田鸡|鸡尾酒|鸡蛋|炸鸡|鸡饭|鸡肉|火鸡|斗鸡眼|鸡奸|鸡毛扫|鸡公车|鸡旦花|鸡冠花"),
("animal","burung","Burung","Bird","鸟","பறவை","鸟|鹰|鸽|乌鸦|燕子|麻雀|孔雀|鹦鹉","猫头鹰|菜鸟|愤怒鸟|鹰阁|鹰眼|小鸟钟"),
("animal","monyet","Monyet","Monkey","猴子","குரங்கு","猴|猩猩","猩猩丸"),
("animal","kuda","Kuda","Horse","马","குதிரை","骑马|赛马|马车|白马|黑马|野马|马厩|马群|小马|跑马|斗马|战马|马鞍|马上跌下","白马王子"),
("animal","tikus","Tikus","Rat","老鼠","எலி","鼠","袋鼠|松鼠|鼠标|鼠尾草|飞鼠装|打地鼠"),
("animal","kura-kura","Kura-kura","Turtle","乌龟","ஆமை","龟|鳖","龟公|杠龟|龟豆|金龟婿|寿龟糕|金龟车|忍者龟"),
("animal","labah-labah","Labah-labah","Spider","蜘蛛","சிலந்தி","蜘蛛","蜘蛛侠|蜘蛛人"),
("animal","lebah","Lebah","Bee","蜜蜂","தேனீ","蜂","蜂蜜|蜂窝煤|蜂鸟"),
("animal","semut","Semut","Ant","蚂蚁","எறும்பு","蚁",""),
("animal","katak","Katak","Frog","青蛙","தவளை","蛙|蟾","蛙人|青蛙王子"),
("animal","arnab","Arnab","Rabbit","兔子","முயல்","兔",""),
("animal","kambing","Kambing","Goat","羊","ஆடு","羊","羊肉|羊毛|羊城|羊水|羊角豆|代罪羔羊|羊驼|发羊吊|亡羊补牢|数羊"),
("animal","itik","Itik","Duck","鸭","வாத்து","鸭","鸭嘴兽|鸭肉|烤鸭|鸭蛋|鸭舌帽|鸭毛钳|鸭子船|大黄鸭|跛脚鸭|鸭肝肠"),
("animal","singa","Singa","Lion","狮子","சிங்கம்","狮","舞狮|鱼尾狮|狮城"),
("animal","beruang","Beruang","Bear","熊","கரடி","熊","熊猫|熊市"),
("animal","lipan","Lipan","Centipede","蜈蚣","பூரான்","蜈蚣",""),
("people","bayi","Bayi","Baby","婴儿","குழந்தை","婴|宝宝|生孩子|生小孩|生子|分娩|接生","羊生子|狗生子|猫生子"),
("people","kahwin","Kahwin","Wedding","结婚","திருமணம்","结婚|婚礼|新娘|新郎|出嫁|嫁|娶|订婚|婚纱|喜酒","离婚"),
("people","ibu-bapa","Ibu & bapa","Mother & father","父母","அம்மா, அப்பா","父|母亲|妈妈|爸爸|娘|岳母|婆婆|公公|祖母|祖父|外婆|奶奶|爷爷","母鸡|母牛|母猪|母狗|父母官|姑娘|新娘|伴娘|母校|字母|母语|航空母舰|母乳|娘惹|纺织娘|娘娘腔|师父油|神父|红娘|媒"),
("people","kanak-kanak","Kanak-kanak","Children","小孩","சிறுவர்கள்","小孩|孩子|儿童|男孩|女孩|小童","孩子气"),
("people","gigi","Gigi","Teeth","牙齿","பல்","牙","牙刷|牙膏|象牙|蛇牙|西班牙|葡萄牙|牙买加|牙签|月牙|匈牙利|爪牙|狼牙刀|牙轮|尾牙|华都牙也|姜子牙|牙皂"),
("people","rambut","Rambut","Hair","头发","முடி","头发|秃|光头|剃头|剪发|理发|白发|长发|掉发|假发|辫","秃鹫"),
("people","darah","Darah","Blood","血","இரத்தம்","血","血压|血型|混血|血汗|血拼|心血|冷血|血缘|白血病|血癌|血色满月|补血精"),
("people","menangis","Menangis","Crying","哭","அழுகை","哭|流泪|眼泪",""),
("people","bogel","Bogel","Naked","裸体","நிர்வாணம்","裸|脱衣|光身|赤身|没穿",""),
("people","mandi-renang","Mandi & berenang","Bathing & swimming","洗澡游泳","குளியல், நீச்சல்","洗澡|冲凉|游泳|沐浴|泡澡|潜水|溺|没顶|淹死","潜水艇|潜水钟"),
("spirit","mati","Kematian","Death","死亡","மரணம்","死|去世|逝世|丧|葬|棺|尸|遗体","死火|死胡同|该死|敢死队|行尸走肉|电脑死机|死记硬背|死灰复燃|丧心病狂|死穴|死里逃生|装死|丧尸"),
("spirit","kubur","Kubur","Grave","坟墓","கல்லறை","坟|墓|骨灰",""),
("spirit","hantu","Hantu","Ghost","鬼","பேய்","鬼|幽灵|僵尸|妖","酒鬼|烟鬼|赌鬼|鬼佬|魔鬼鱼|小气鬼|胆小鬼|鬼才|妖娆|鬼面蟹|妖魔化|鬼脸|各怀鬼胎|幽灵选民|屠妖节"),
("spirit","dewa","Dewa & tokong","Gods & temples","神佛庙宇","தெய்வம், கோவில்","观音|佛|菩萨|大伯公|土地公|财神|拜神|神像|神庙|庙|关公|妈祖|天后|玉皇|济公","佛罗|佛州|仿佛|佛鲉|公关公司|佛手|莱佛士|佛豆"),
("danger","polis","Polis","Police","警察","காவலர்","警察|警长|警探|警车|警局|刑警|辅警|警犬|海警|庭警|女警|报警",""),
("danger","pencuri","Pencuri & rompakan","Thief & robbery","小偷抢劫","திருடன், கொள்ளை","贼|小偷|偷|抢劫|打劫|抢|劫","乌贼|偷渡|偷懒|抢救|抢修|抢购|抢答|抢险|浩劫|偷拍|偷看|偷吃|偷情|偷窥|偷乐|卖国贼|偷入境|偷工减料|抢饭碗|偷袭|趁火打劫|菜头"),
("danger","gaduh","Bergaduh","Fighting","打架","சண்டை","打架|殴|斗殴|吵架|打人|互殴","打架鱼"),
("danger","kemalangan","Kemalangan","Accident","车祸","விபத்து","车祸|撞车|翻车|相撞|撞|坠机|空难|沉船|翻船|意外|失事","撞球|翻车鱼|防撞栏|撞击测试"),
("danger","api","Kebakaran","Fire","火灾","தீ விபத்து","火灾|失火|着火|火烧|大火|起火|纵火|烧屋|烧毁|焚|救火|火场|放火","焚香|心急如焚|焚化炉"),
("danger","banjir","Banjir","Flood","水灾","வெள்ளம்","水灾|洪水|淹|水淹|泛滥|山洪",""),
("danger","hujan-petir","Hujan & petir","Rain & lightning","下雨打雷","மழை, மின்னல்","下雨|大雨|暴雨|雷|闪电|风雨|淋雨","雷达|地雷|鱼雷|雷射|水雷|雷同|掌心雷|雷人"),
("danger","pisau","Pisau & pedang","Knife & sword","刀剑","கத்தி, வாள்","刀|剑","剑鸟|剑鱼|剃刀党|刀鱼|剑桥|伽玛刀|刀豆|剑兰|剑药水|车床刀"),
("danger","senjata","Senjata api","Gun","枪","துப்பாக்கி","枪|开火|射击|子弹","枪手队|水枪|标枪|核子弹|原子弹|烧焊枪|烟枪|子弹列车|喷漆枪|单枪匹马|酒精枪|枪柄胶套"),
("danger","penjara","Penjara","Prison","监狱","சிறை","监狱|坐牢|囚|牢|被捕|逮捕|手铐|拘留","牢骚|牢记|牢固|亡羊补牢|羊牢"),
("danger","jatuh","Jatuh","Falling","跌倒","விழுதல்","跌|摔|坠|掉进|掉下|滑倒","摔角|跌打|下跌|跌价|坠机|跌停|假摔|耳坠"),
("money","wang","Wang","Money","钱","பணம்","钱|钞|纸币|硬币|金币|银币|红包","钱包|价钱|金钱花|金钱政治|熊猫金币|值钱"),
("money","emas","Emas","Gold","黄金","தங்கம்","黄金|金条|金矿|金链|金戒|金饰|金砖|金块|金子|淘金|金手镯|金项链|金牙|金表","黄金地段|黄金跌价|黄金握别|黄金周|黄金厕纸|黄金月饼"),
("money","loteri","Loteri & judi","Lottery & gambling","中奖赌博","லாட்டரி, சூதாட்டம்","中奖|彩票|万字|赌|麻将|扑克|头奖|大彩|马票","赌气|打赌|扑克脸"),
("thing","kapal-terbang","Kapal terbang","Aeroplane","飞机","விமானம்","飞机|直升机|客机|战机|机场|航班",""),
("thing","kapal","Kapal & bot","Ship & boat","船","கப்பல், படகு","船|舟|艇","宇宙飞船|太空船|船长牌|船矿鱼|飞船|神舟"),
("thing","rumah","Rumah","House","房子","வீடு","屋|房子|新家|搬家|盖房|建房|住宅|洋房|别墅","狗屋|兔屋|糖果屋"),
("thing","telur","Telur","Eggs","蛋","முட்டை","蛋","蛋糕|笨蛋|坏蛋|混蛋|蛋挞|蛋白质|蛋卷|蛋黄酱|皮蛋瘦肉|咸蛋超人|完蛋"),
("thing","pokok","Pokok","Tree","树","மரம்","树","树胶|树脂|树立|建树|树熊|蛋糕|乐高"),
("thing","bunga","Bunga","Flower","花","பூ","鲜花|花朵|开花|花园|玫瑰|兰花|莲花|菊花|牡丹|献花|送花|花圈|花束|花瓶|采花|种花|樱花|梅花|荷花|胡姬","梅花桩|开花结果"),
("thing","hospital","Hospital & doktor","Hospital & doctor","医院医生","மருத்துவமனை, மருத்துவர்","医院|医生|手术|护士|病人|急诊|救护车|住院|开刀",""),
("thing","sekolah","Sekolah & peperiksaan","School & exams","学校考试","பள்ளி, தேர்வு","学校|考试|老师|教师|学生|上课|课室|毕业|校长|测验","驾驶学校|视力测验"),
("thing","tandas","Tandas & najis","Toilet","厕所","கழிப்பறை","厕|屎|粪|大便|小便|尿|马桶","尿布|尿片|糖尿"),
]

CATS = {"animal": ("Haiwan", "Animals", "动物", "விலங்குகள்"), "people": ("Orang & badan", "People & body", "人与身体", "மனிதர்கள், உடல்"),
        "spirit": ("Kematian & alam ghaib", "Death & spirits", "生死鬼神", "மரணம், ஆவிகள்"), "danger": ("Bahaya & jenayah", "Danger & crime", "危险与罪案", "ஆபத்து, குற்றம்"),
        "money": ("Wang & tuah", "Money & luck", "钱财运气", "பணம், அதிர்ஷ்டம்"), "thing": ("Tempat & benda", "Places & things", "地方与物品", "இடங்கள், பொருட்கள்")}

# numbers to name first in a topic's answer line (otherwise the shortest, plainest entries are used)
LEAD = {"ular": ["0821", "4852", "2949"]}

# optional sub-groups: (key, (BM, English, 中文, தமிழ்), [numbers])
GROUPS = {"ular": [
    ("type", ("Jenis ular", "Type of snake", "蛇的种类", "பாம்பு வகை"), ["0821", "4852", "0730", "2949", "0907"]),
    ("attack", ("Ular menyerang atau berlawan", "Snake attacks or fights", "蛇攻击、打斗", "பாம்பு தாக்குதல், சண்டை"), ["5141", "9531", "0003", "0038", "0190", "5392"]),
    ("kill", ("Membunuh ular", "Killing a snake", "打蛇杀蛇", "பாம்பைக் கொல்லுதல்"), ["5502", "5243", "5725"]),
    ("place", ("Tempat ular", "Where the snake was", "蛇出现的地方", "பாம்பு இருந்த இடம்"), ["2222", "1698", "2398"]),
    ("part", ("Telur dan taring", "Eggs and fangs", "蛇蛋和蛇牙", "முட்டை, பல்"), ["3795", "2948"])]}


def en_slug(en: str) -> str:
    return re.sub(r"[^a-z]+", "-", en.lower()).strip("-")


def match(zh_of: dict) -> dict:
    """zh_of: number -> Chinese meaning. Returns ms slug -> sorted list of numbers."""
    out = {}
    for _, slug, _, _, _, _, inc, exc in TOPICS:
        i, x = re.compile(inc), re.compile(exc) if exc else None
        out[slug] = sorted(n for n, z in zh_of.items() if z and i.search(z) and not (x and x.search(z)))
    return out


def load_zh(root) -> dict:
    import glob
    d = {}
    for f in sorted(glob.glob(str(root / "dict_text" / "*.tsv"))):
        for l in open(f, encoding="utf-8"):
            p = l.rstrip("\n").split("\t")
            if len(p) >= 2: d[p[0]] = p[1]
    return d


if __name__ == "__main__":
    import sys
    from pathlib import Path
    zh = load_zh(Path(__file__).resolve().parent.parent)
    m = match(zh)
    for s in sys.argv[1:] or m:
        print(f"{s} {len(m[s])}: " + " ".join(zh[n] for n in m[s]))
