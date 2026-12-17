"""Dream topics for the /dream/ pages: which dictionary entries belong to which dream.

Each topic is matched on the Chinese meaning (the most consistent of the four languages) with an
include pattern and an exclude pattern for look-alike words (熊猫 is not a cat, 牛市 is not a cow).
Every 4D match was read by hand on 12 Dec 2026 (63 topics, then 57 more the same day); re-read a topic's list after changing its patterns:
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
# --- 57 more topics, added and hand-read on 12 Dec 2026 (120 in all) ---
("animal","serangga","Serangga","Insects","昆虫","பூச்சிகள்","蚊|蝇|蟑螂|蝴蝶|蛾|虫","书虫|垃圾虫|蝴蝶效应|蝴蝶花|自杀|蝴蝶领结"),
("animal","ketam-udang","Ketam, udang & sotong","Crab, prawn & squid","虾蟹","நண்டு, இறால், கணவாய்","蟹|虾|章鱼|鱿鱼|乌贼|蚌|蚝|田螺|号角螺|贝壳|^螺$",""),
("animal","haiwan-liar","Haiwan liar","Wild animals","野生动物","காட்டு விலங்குகள்","鹿|斑马|河马|犀牛|袋鼠|狼|狐狸|骆驼|鲸|海豚|企鹅|松鼠|熊猫|海豹|海象|羚羊","斑马线|天狼星|狼来了|狼牙刀|狼面人|色狼|飞狐|骆驼虫|熊猫外交|熊猫金币"),
("people","mata","Mata, telinga & hidung","Eyes, ears & nose","眼耳鼻","கண், காது, மூக்கு","眼|耳|鼻","眼镜蛇|眼中钉|耀眼|猫眼|象眼|银眼鱼|鞋眼钉|鹰眼|电眼|眼红|土耳其|大耳窿|木耳|耳目一新|耳机|耳环"),
("people","tangan-kaki","Tangan & kaki","Hands & feet","手脚","கை, கால்","脚|手指|手掌|手臂|断手|怪手","脚车|脚踏车|四脚蛇|三脚铁架|大山脚|牛脚码|猪脚|竹脚|脚踏船|脚凳|脚台|长脚屋|露出马脚|风炉脚|鸡脚|动手动脚|捧大脚|跛脚鸭|^脚踏$|金手指|机器手臂|高脚屋"),
("people","sakit","Sakit","Illness","生病","நோய்","病|癌|咳嗽|感冒|发烧","丧心病狂|电脑病毒|社会病态|病夫|淋病柑|病假"),
("people","tidur","Tidur & katil","Sleep & bed","睡觉与床","தூக்கம், படுக்கை","睡|梦|床","临床|红楼梦|美国梦|苗床|车床|梦想成真|睡棺材|弹床|性关系|床蝨"),
("people","arak","Arak & mabuk","Alcohol & drunkenness","喝酒","மது, போதை","酒|醉","酒店|酒窝|麻醉|酒精枪|酒饼"),
("people","rokok","Rokok","Smoking","抽烟","புகைபிடித்தல்","烟","烟花|烟火|烟霾|人山烟|烟幕弹|甘文烟|烟饼|烟房|烟囱|烟薰|烟熏"),
("people","menari-menyanyi","Menari & menyanyi","Dancing & singing","跳舞唱歌","நடனம், பாடல்","舞|歌|唱","舞弊|鼓舞|谷歌|舞刀|艳舞"),
("people","cinta","Cinta","Love & romance","恋爱","காதல்","恋|情人|情侣|约会|求婚|女友|男友|男朋友|女朋友|离婚|小三|分手|情书|骗情|爱情","男朋友死了|同性恋"),
("people","politik","Raja & pemimpin","Kings & leaders","君王政要","அரசர்கள், தலைவர்கள்","首相|总统|总理|部长|议员|选举|投票|政府|政治|政变|政党|国王|皇帝|皇后|王子|公主|苏丹|元首|女王|摄政王","去苏丹|总统被杀|暗杀总统|白马王子|青蛙王子|非政府组织"),
("spirit","perayaan","Perayaan","Festivals","节日","பண்டிகைகள்","中元节|中秋|丰收节|儿童节|元宵|劳动节|新年|卫塞|圣诞|复活节|大宝森|奔牛节|妇女节|屠妖|开斋|情人节|愚人节|感恩节|教师节|盆舞节|樱花节|母亲节|宋卡节|清明|父亲节|端午|素食节|节礼日|花卉节|音乐节|电影节|年糕|月饼|灯笼|舞狮|舞龙|红包|鞭炮|拜沙日","死人灯笼|鞭炮爆炸"),
("spirit","hari-jadi","Hari jadi","Birthday","生日祝寿","பிறந்தநாள்","生日|寿","寿司"),
("spirit","sembahyang","Sembahyang & tilik nasib","Prayer & fortune telling","拜神算命","வழிபாடு, ஜோதிடம்","拜|祭|祈祷|符咒|神符|算命|风水|占卜|驱魔|占星|问米|碟仙|烧香|上香|念经","拜金|礼拜[一二三四五六日天]|拜沙日"),
("spirit","sihir","Sihir & pari-pari","Magic & fairies","巫术神仙","மாயம், தேவதைகள்","巫师|巫毒|降头|魔|^仙$|仙丹|仙杖|仙姑|八仙|天仙|仙女|天使","妖魔化|牛魔王|谷歌|魔鬼鱼|走火入魔|魔术方块"),
("spirit","makhluk-aneh","Benda & makhluk aneh","Strange things & monsters","怪物怪事","விசித்திர உயிர்கள்","怪","怪咖"),
("danger","bencana","Gempa & ribut","Earthquake & storm","地震风暴","நிலநடுக்கம், புயல்","地震|海啸|火山|山崩|土崩|台风|龙卷风|狂风|风暴|冰雹|暴雪|雪崩|旱灾|干旱|天灾","华人海啸|政治海啸|火山石"),
("danger","letupan","Letupan & bom","Explosion & bomb","爆炸","வெடிப்பு, குண்டு","爆炸|炸弹|炸药|轰炸|炸毁|试炸|炸石|原子弹|地雷|手榴弹","爆炸头"),
("danger","perang","Perang & askar","War & soldiers","战争军人","போர், வீரர்கள்","战|军|兵","冠军|挑战|巴西战舞|枕头战|揭幕战|军棋|女童军|救世军|失业大军|纸上谈兵|夺宝奇兵|招兵买马|青年军|军用脂|背水一战"),
("danger","dadah","Dadah & racun","Drugs & poison","毒品毒药","போதைப்பொருள், விஷம்","毒|海洛英|鸦片|大麻","病毒|巫毒|消毒|防毒软件|排毒|梅毒|肉毒|毒害小孩|大麻烦|自杀"),
("danger","culik-hilang","Culik, hilang & lari","Kidnapped, missing & escaping","绑架失踪","கடத்தல், காணாமல் போதல்","绑架|绑匪|绑票|人质|撕票|失踪|迷路|迷失|走失|逃",""),
("danger","cedera","Cedera","Injury","受伤","காயம்","伤|断|瘫|残废|骨折","垄断|伤风|断血根|断背|断头台|(?<!手指)断了|断剑|断线"),
("danger","mahkamah","Mahkamah & jenayah","Court & crime","法庭罪案","நீதிமன்றம், குற்றம்","法官|法庭|律师|审|判|控告|陪审|上诉|罪","谈判|裁判|判断|审美|得罪|代罪羔羊|赔罪"),
("danger","penipuan","Penipuan & barang palsu","Fraud & fakes","诈骗假货","மோசடி, போலி","假|骗|诈","假期|渡假|度假|病假|长假|暑假|放假|请假|假日|假发|假牙|假睫毛"),
("money","barang-kemas","Barang kemas","Jewellery","珠宝首饰","நகைகள்","手镯|珠宝|玉|珍珠|项链|耳环|钻石|戒指|宝石|翡翠","玉米|玉蜀黍|玉帝诞|珍珠奶茶|珍珠露|琼玉丸|玉兔|玉箫|白玉|良玉|银玉"),
("money","bank-hutang","Bank & hutang","Bank & debt","银行债务","வங்கி, கடன்","银行|贷款|支票|提款|存款|债|破产|借钱|借车","电力银行|银行假期|银行家被杀|食物银行"),
("money","kedai","Kedai & pasar","Shops & markets","商店市场","கடை, சந்தை","店|市场|卖|超市","酒店|卖萌|卖国贼|烧卖|垄断市场|市场前景|非卖品|卖淫|人口|拐卖|卖婴儿|卖器官|卖肾|市场利润|市场调查|贩卖毒药|卖身"),
("money","kerja","Kerja & gaji","Work & salary","工作薪水","வேலை, சம்பளம்","老板|上班|工作|失业|辞职|解雇|工人|薪|升职|办公","性骚扰|救援工作|失业大军|总理辞职"),
("travel","kereta","Kereta & lori","Car & lorry","汽车罗里","கார், லாரி","汽车|卡车|罗里|德士|的士|货车|跑车|驾车|买新车|车撞进|卖车|借车|洗车|泊车|停车","汽车炸弹|自杀|摩多车"),
("travel","bas","Bas","Bus","巴士","பேருந்து","巴士|鸡公车","空中巴士"),
("travel","kereta-api","Kereta api","Train","火车","ரயில்","火车|列车|地铁|电车|轻快铁","救火车"),
("travel","motosikal","Motosikal","Motorcycle","摩多车","மோட்டார் சைக்கிள்","摩多|电单车|摩托","摩多船"),
("travel","basikal","Basikal","Bicycle","脚车","மிதிவண்டி","脚车|脚踏车|自行车|三轮车",""),
("travel","jalan","Jalan & jambatan","Road & bridge","道路桥梁","சாலை, பாலம்","路|桥","电路|剑桥|成功之路|路税|短路|绝路|闭路|造桥虫|半路|子路"),
("travel","melancong","Melancong & hotel","Travel & hotels","旅行酒店","பயணம், விடுதி","旅|酒店|护照|机场|行李|游客","休旅车|被杀|卖酒|椰酒店"),
("nature","gunung","Gunung","Mountain","山","மலை","^山$|富士山|山崖|山崩|山谷|山峰|爬山|登山|撞山|看山地|石山|雪山|高山|升旗山|太平山|山洞|山顶|山坡",""),
("nature","laut","Laut & pantai","Sea & beach","海与沙滩","கடல், கடற்கரை","冲浪|沙滩|^浪$|海浪|激浪|海水|海洋|海滨|海岸|海底|海面|海峡|渡海|过海|填海|出海|深海|海市蜃楼|海神|海葬|海上|热浪岛|岛","海底椰|半岛|岛国|胰岛素"),
("nature","sungai","Sungai & tasik","River & lake","河流湖泊","ஆறு, ஏரி","河|湖|瀑布|溪","河马|江湖|沙河粉|拔河|游车河|双溪大年|山猪湖|仕林河|河官|投湖|河猪"),
("nature","langit","Matahari, bulan & bintang","Sun, moon & stars","日月星辰","சூரியன், நிலா, நட்சத்திரங்கள்","太阳|月亮|圆月|新月|满月|月球|月蚀|赏月|登月|超级月亮|^月$|^星$|星星|北极星|天狼星|小行星|陨星|火星|彩虹|日出|日落|天空|云朵|乌云|白云|^云$|卷积云|散云|外星人|卫星|流星|日蚀|银河","太阳眼镜|太阳能|太阳花|太阳饼|天空酒吧|流星锤|婴儿满月"),
("nature","ais-salji","Ais & salji","Ice & snow","冰雪","பனி, பனிக்கட்டி","冰|雪","冰毒|雪州|雪邦|雪花膏|冰糖|雪茄"),
("thing","telefon","Telefon","Phone","手机电话","தொலைபேசி","手机|电话",""),
("thing","komputer","Komputer & TV","Computer & TV","电脑电视","கணினி, தொலைக்காட்சி","电脑|电视|收音机|相机|互联网|上网","电脑验车"),
("thing","kasut","Kasut & stoking","Shoes & socks","鞋袜","காலணி, காலுறை","鞋|袜",""),
("thing","pakaian","Pakaian & topi","Clothes & hats","衣服帽子","ஆடை, தொப்பி","衣|裙|裤|帽","帽子戏法|便衣|勒紧裤带|绞死|裙带关系|衣食住行|更衣室当食堂|衣鱼"),
("thing","buku","Buku","Books","书本","புத்தகங்கள்","书","上诉书|下战书|书虫|证书|同意书|秘书|请愿书|计划书|面子书|飞鸽传书|情书|家书"),
("thing","pintu","Pintu, tingkap & kunci","Doors, windows & locks","门窗锁","கதவு, ஜன்னல், பூட்டு","门|窗|锁|钥匙","三朝回门|门票|入门班|厦门|澳门|天安门|开门政策|开门红|微软窗口|热门|空窗期|窍门|龙门|门将|门牙|门线技术|闭门|上门服务|封锁|连锁|鬼门关"),
("thing","lampu","Lampu & lilin","Lamps & candles","灯与蜡烛","விளக்கு, மெழுகுவர்த்தி","灯|烛","灯蛾"),
("thing","ubat","Ubat","Medicine","药","மருந்து","药","火药|炸药|自杀|喝农药|迷药|毒药|农药"),
("thing","bola","Bola & sukan","Ball games & sports","球类运动","பந்து விளையாட்டுகள்","足球|篮球|羽球|羽毛球|网球|排球|乒乓|保龄|台球|桌球|壁球|棒球|榄球|槌球|手球|水球|马球|高尔夫|藤球|躲避球|球员|球赛|球拍|球证|乌龙球|铅球|球场|奥运|运动会|马拉松","电影马拉松|马拉松时求婚"),
("thing","muzik","Muzik","Music","音乐乐器","இசை","音乐|琴|吉他|鼓|笛","喇叭花|鼓励|鼓舞|鸣笛|警笛"),
("thing","filem","Filem & permainan","Movies & games","电影游戏","திரைப்படம், விளையாட்டு","电影|演员|明星|戏|游戏","帽子戏法|调戏|山寨明星脸|自杀"),
("food","buah","Buah-buahan","Fruit","水果","பழங்கள்","椰|香蕉|黄梨|木瓜|西瓜|芒果|苹果|荔枝|葡萄|红毛丹|榴|橙|柑|奇异果|火龙果|无花果|人参果|罗汉果|水果|^果$|龙眼|山竹|杨桃|番石榴|柠檬","葡萄牙|去红毛丹|葡萄糖|橙汁鱼油|淋病柑|苹果充电器|苹果平板|苹果智能|苹果电脑|手榴弹"),
("food","nasi-mi","Nasi & mi","Rice & noodles","饭与面","சோறு, நூடுல்ஸ்","米|饭|粥|^面$|拉面|打面|福建面|咖喱面|鸡丝面|寿面|面长面|煮面|面杆|绞面器|粿条|河粉","锡米|玉米|泰米尔|米其林|纳米|虾米|花生米|抢饭碗|米鱼|问米"),
("food","sayur","Sayur & kacang","Vegetables & beans","蔬菜豆类","காய்கறிகள், பயறு","菜|瓜|豆","菜单|西瓜|木瓜|瓜分|瓜子脸|菜鸟|咖啡豆|豆袋椅|豆茶蟹|金瓜锤|豆蔻|龟豆|娘惹菜|炒菜|蒸菜架|盆菜|菜刀|好色|菜橱|菜盖"),
("food","kuih","Kuih & gula-gula","Cakes & sweets","糕饼糖果","பலகாரம், இனிப்புகள்","糕|饼|糖|面包|巧克力","铁饼|烟饼|酒饼|葡萄糖|泻糖|疳积糖|迷药|鱼饼|虾饼"),
("food","minuman","Teh, kopi & susu","Tea, coffee & milk","茶咖啡奶","தேநீர், காபி, பால்","茶|咖啡|奶|汽水","二奶|三奶|四奶|茶花|豆茶蟹|奶牛|咖啡钱|奶奶|茶几|奶罩"),
]

CATS = {"animal": ("Haiwan", "Animals", "动物", "விலங்குகள்"), "people": ("Orang & badan", "People & body", "人与身体", "மனிதர்கள், உடல்"),
        "spirit": ("Kematian & alam ghaib", "Death & spirits", "生死鬼神", "மரணம், ஆவிகள்"), "danger": ("Bahaya & jenayah", "Danger & crime", "危险与罪案", "ஆபத்து, குற்றம்"),
        "money": ("Wang & tuah", "Money & luck", "钱财运气", "பணம், அதிர்ஷ்டம்"), "thing": ("Tempat & benda", "Places & things", "地方与物品", "இடங்கள், பொருட்கள்"),
        "travel": ("Kenderaan & perjalanan", "Vehicles & travel", "交通旅行", "வாகனங்கள், பயணம்"),
        "nature": ("Alam & langit", "Nature & sky", "自然天地", "இயற்கை, வானம்"),
        "food": ("Makanan & minuman", "Food & drink", "饮食", "உணவு, பானம்")}

# numbers to name first in a topic's answer line (otherwise the shortest, plainest entries are used)
# Last change to the topics, their names or their number lists. Sitemap lastmod of a dream page is the later of
# this and the newest win among its numbers; code-only changes (styles, scripts, analytics) do not move it.
CONTENT_DATE = "2026-12-12"

LEAD = {"ular": ["0821", "4852", "2949"],
        # the 57 topics added later lead with their plainest entries (shortest meaning)
        "serangga": ["0814", "0793", "0828"],
        "ketam-udang": ["0641", "0733", "0769"],
        "haiwan-liar": ["0561", "0516", "0523"],
        "mata": ["0833", "0842", "0870"],
        "tangan-kaki": ["0871", "0892", "0853"],
        "sakit": ["5613", "5747", "5366"],
        "tidur": ["1000", "8638", "9709"],
        "arak": ["5123", "1885", "8045"],
        "rokok": ["3113", "0964", "1056"],
        "menari-menyanyi": ["5643", "6850", "6334"],
        "cinta": ["0120", "9834", "8232"],
        "politik": ["0231", "4078", "5673"],
        "perayaan": ["5815", "1173", "3134"],
        "hari-jadi": ["3662", "8208", "3732"],
        "sembahyang": ["6876", "5588", "8159"],
        "sihir": ["0408", "6439", "0438"],
        "makhluk-aneh": ["0920", "4547", "4530"],
        "bencana": ["5364", "2484", "3007"],
        "letupan": ["1889", "1986", "3308"],
        "perang": ["0340", "0333", "0201"],
        "dadah": ["1797", "7109", "1106"],
        "culik-hilang": ["2495", "5263", "0455"],
        "cedera": ["6160", "8526", "4789"],
        "mahkamah": ["0318", "0308", "6100"],
        "penipuan": ["4177", "7302", "6577"],
        "barang-kemas": ["0998", "3128", "3966"],
        "bank-hutang": ["7114", "5457", "7934"],
        "kedai": ["2007", "6262", "2873"],
        "kerja": ["2556", "2880", "5272"],
        "kereta": ["2678", "2727", "1801"],
        "bas": ["7385", "5579", "3300"],
        "kereta-api": ["3324", "2734", "2720"],
        "motosikal": ["1985", "5675", "5342"],
        "basikal": ["1844", "1838", "5480"],
        "jalan": ["6493", "1504", "3011"],
        "melancong": ["1689", "5591", "1102"],
        "gunung": ["3455", "1900", "2318"],
        "laut": ["6065", "3389", "3301"],
        "sungai": ["3333", "3021", "1839"],
        "langit": ["6010", "6464", "1807"],
        "ais-salji": ["3358", "3412", "1206"],
        "telefon": ["1153", "5645", "2372"],
        "komputer": ["1071", "2717", "1073"],
        "kasut": ["0985", "1393", "1058"],
        "pakaian": ["1068", "1047", "0995"],
        "buku": ["1008", "7799", "4356"],
        "pintu": ["1046", "1011", "1012"],
        "lampu": ["1061", "1300", "3409"],
        "ubat": ["0997", "5052", "1217"],
        "bola": ["1193", "1297", "9878"],
        "muzik": ["3456", "1186", "3109"],
        "filem": ["7572", "0322", "6569"],
        "buah": ["3745", "3660", "3695"],
        "nasi-mi": ["3589", "3598", "3694"],
        "sayur": ["6061", "3600", "3565"],
        "kuih": ["3792", "3554", "3605"],
        "minuman": ["3928", "6244", "0982"]}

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
