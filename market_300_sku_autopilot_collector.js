/**
 * =========================================================================
 * 🚀 天猫市场最新 30 天 TOP 300 床垫 1.8米全量 SKU 平台加补到手价【全自动巡航采集器】
 * =========================================================================
 * 
 * 使用方法：
 * 1. 在天猫任意已登录的商品页面按 F12 打开控制台 (Console)；
 * 2. 粘贴本脚本全部代码并回车；
 * 3. 浏览器将自动巡航采集全部 300 款商品在 1800mm*2000mm 下的所有 SKU 到手价与原价；
 * 4. 采集完毕后自动下载 JSON 与 CSV 文件！
 */
(async function runMarket300AutoPilotSkuCollector() {
    const STORAGE_KEY = 'MARKET_300_SKU_TASK_DATA';
    const ALL_TARGETS = [
  {
    "rank": 1,
    "itemId": "685133214740",
    "shop": "源氏木语官方旗舰店",
    "title": "源氏木语进口天然乳胶0胶水床垫家用空气纤维卧室垫元气老爸测评",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=685133214740&sku_properties=21433:50753460"
  },
  {
    "rank": 2,
    "itemId": "613686385609",
    "shop": "喜临门官方旗舰店",
    "title": "【白骑士Plus+】喜临门官方A类席梦思乳胶黄麻弹簧厚床垫Pros0胶",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=613686385609&sku_properties=21433:50753460"
  },
  {
    "rank": 3,
    "itemId": "633899833522",
    "shop": "蓝盒子官方旗舰店",
    "title": "蓝盒子Z1床垫独立袋装弹簧软硬适中家用厚席梦思小石头Z1pro",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=633899833522&sku_properties=21433:50753460"
  },
  {
    "rank": 4,
    "itemId": "626426464362",
    "shop": "喜临门官方旗舰店",
    "title": "【塔利亚Pro】喜临门官方A类厚席梦思偏硬薄垫乳胶黄麻弹簧床垫子",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=626426464362&sku_properties=21433:50753460"
  },
  {
    "rank": 5,
    "itemId": "1047088294624",
    "shop": "源氏木语官方旗舰店",
    "title": "源氏木语0胶水羊毛床垫特拉蕾乳胶护脊山棕透气垫独立弹簧垫朴朴",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=1047088294624&sku_properties=21433:50753460"
  },
  {
    "rank": 6,
    "itemId": "836501541416",
    "shop": "源氏木语官方旗舰店",
    "title": "源氏木语零胶水护脊床垫家用黄麻垫家居乳胶垫自然派独立弹簧厚垫",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=836501541416&sku_properties=21433:50753460"
  },
  {
    "rank": 7,
    "itemId": "735591355625",
    "shop": "源氏木语官方旗舰店",
    "title": "源氏木语零胶水防螨床垫乳胶天然黄麻垫弹簧席梦思硬垫厚垫子麻豆",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=735591355625&sku_properties=21433:50753460"
  },
  {
    "rank": 8,
    "itemId": "978756604989",
    "shop": "源氏木语官方旗舰店",
    "title": "源氏木语0胶水床垫美满抗敏防螨透气垫家用竹炭绵垫独立弹簧厚垫",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=978756604989&sku_properties=21433:50753460"
  },
  {
    "rank": 9,
    "itemId": "608354792601",
    "shop": "源氏木语官方旗舰店",
    "title": "源氏木语0胶水床垫棕垫天然椰棕硬垫子乳胶弹簧席梦思垫椰椰",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=608354792601&sku_properties=21433:50753460"
  },
  {
    "rank": 10,
    "itemId": "1024188563619",
    "shop": "喜临门官方旗舰店",
    "title": "【呼呼AI智能床垫】喜临门线下同款H100H300乳胶气囊电动智能床垫",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=1024188563619&sku_properties=21433:50753460"
  },
  {
    "rank": 11,
    "itemId": "674419050367",
    "shop": "源氏木语官方旗舰店",
    "title": "源氏木语天然乳胶0胶水床垫抗菌防螨黄麻硬垫家用卧室1.8米薄垫子",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=674419050367&sku_properties=21433:50753460"
  },
  {
    "rank": 12,
    "itemId": "655841117705",
    "shop": "栖作官方旗舰店",
    "title": "栖作坚果床垫可拆洗独立袋装弹簧记忆棉护脊硬儿童卧室家用席梦思",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=655841117705&sku_properties=21433:50753460"
  },
  {
    "rank": 13,
    "itemId": "40316470216",
    "shop": "金橡树官方旗舰店",
    "title": "【云端】金橡树天然乳胶床垫泰国橡胶家用0胶水护脊软硬垫可定制",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=40316470216&sku_properties=21433:50753460"
  },
  {
    "rank": 14,
    "itemId": "973602877186",
    "shop": "喜临门官方旗舰店",
    "title": "【店播专享】【白骑士plus】喜临门席梦思乳胶软垫黄麻弹簧床垫",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=973602877186&sku_properties=21433:50753460"
  },
  {
    "rank": 15,
    "itemId": "820208829398",
    "shop": "喜临门官方旗舰店",
    "title": "【白骑士Pros0胶】喜临门A类可拆洗席梦思乳胶透气四叶草弹簧床垫",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=820208829398&sku_properties=21433:50753460"
  },
  {
    "rank": 16,
    "itemId": "684267229066",
    "shop": "蓝盒子官方旗舰店",
    "title": "蓝盒子Z1Pro床垫五星酒店双层弹簧双人厚垫透气家用席梦思加硬",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=684267229066&sku_properties=21433:50753460"
  },
  {
    "rank": 17,
    "itemId": "1047573933531",
    "shop": "蓝盒子官方旗舰店",
    "title": "蓝盒子 出乎款/Z+床垫记忆棉独立袋装弹簧床垫单双人卧室席梦思",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=1047573933531&sku_properties=21433:50753460"
  },
  {
    "rank": 18,
    "itemId": "681034575545",
    "shop": "蓝盒子官方旗舰店",
    "title": "蓝盒子Z1小石头床垫记忆棉独立袋装弹簧偏硬双人家用卧室厚席梦思",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=681034575545&sku_properties=21433:50753460"
  },
  {
    "rank": 19,
    "itemId": "579469019207",
    "shop": "雅兰官方旗舰店",
    "title": "【有度旗舰】雅兰床垫国家补贴官方5A乳胶弹簧硬垫0胶黄麻席梦思",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=579469019207&sku_properties=21433:50753460"
  },
  {
    "rank": 20,
    "itemId": "1046616090321",
    "shop": "蓝盒子官方旗舰店",
    "title": "【李佳琦直播间双12生活节】蓝盒子升级款Z+记忆绵弹簧床垫",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=1046616090321&sku_properties=21433:50753460"
  },
  {
    "rank": 21,
    "itemId": "977828424168",
    "shop": "喜临门官方旗舰店",
    "title": "【净眠M25MAX】喜临门直营同款3D材料透气舒脊七区独袋弹簧床垫",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=977828424168&sku_properties=21433:50753460"
  },
  {
    "rank": 22,
    "itemId": "1040968732168",
    "shop": "金可儿旗舰店",
    "title": "【加购12月8号李佳琦双12生活节】金可儿护脊3.0AIR-S双面版床垫",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=1040968732168&sku_properties=21433:50753460"
  },
  {
    "rank": 23,
    "itemId": "670584464704",
    "shop": "亚朵星球官方旗舰店",
    "title": "亚朵星球升级记忆棉加厚床垫软垫榻榻米垫子软硬双面两用弹簧床垫",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=670584464704&sku_properties=21433:50753460"
  },
  {
    "rank": 24,
    "itemId": "688436280249",
    "shop": "源氏木语官方旗舰店",
    "title": "源氏木语乳胶0胶水床垫卧室护脊弹簧椰棕护脊垫家用椰椰Pro厚垫子",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=688436280249&sku_properties=21433:50753460"
  },
  {
    "rank": 25,
    "itemId": "825215102865",
    "shop": "林氏家居官方旗舰店",
    "title": "林氏家居乳胶床垫国家补贴0胶水甲醛0超家用弹簧护脊180x200木业",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=825215102865&sku_properties=21433:50753460"
  },
  {
    "rank": 26,
    "itemId": "574955915424",
    "shop": "慕思官方旗舰店",
    "title": "【睡眠精灵】慕思官方0胶水天然乳胶床垫席梦思弹簧厚床垫子慕斯",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=574955915424&sku_properties=21433:50753460"
  },
  {
    "rank": 27,
    "itemId": "917436417979",
    "shop": "蓝盒子官方旗舰店",
    "title": "蓝盒子方块床垫记忆棉独立袋装弹簧透气家用卧室双人厚垫席梦思",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=917436417979&sku_properties=21433:50753460"
  },
  {
    "rank": 28,
    "itemId": "606160220072",
    "shop": "全友家居官方旗舰店",
    "title": "全友家居席梦思椰岛弹簧硬床垫180x200卧室家用椰棕床垫国家补贴",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=606160220072&sku_properties=21433:50753460"
  },
  {
    "rank": 29,
    "itemId": "762305889158",
    "shop": "麻大师旗舰店",
    "title": "麻大师豆7床垫 国家补贴薄款黄麻乳胶榻榻米儿童硬垫子护脊可定制",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=762305889158&sku_properties=21433:50753460"
  },
  {
    "rank": 30,
    "itemId": "1042703383518",
    "shop": "月光岛旗舰店",
    "title": "【月光岛PRO】独立弹簧床垫护脊支撑深睡透气家用偏软30cm厚床垫",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=1042703383518&sku_properties=21433:50753460"
  },
  {
    "rank": 31,
    "itemId": "679598949615",
    "shop": "麻大师旗舰店",
    "title": "麻大师豆芽黄麻护脊床垫厚国家补贴双人硬垫子乳胶弹簧席梦思家用",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=679598949615&sku_properties=21433:50753460"
  },
  {
    "rank": 32,
    "itemId": "901610879296",
    "shop": "喜临门官方旗舰店",
    "title": "【净眠M60+】喜临门官方正品线下同款厚席梦思0胶可拆洗弹簧床垫",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=901610879296&sku_properties=21433:50753460"
  },
  {
    "rank": 33,
    "itemId": "37479800159",
    "shop": "源氏木语官方旗舰店",
    "title": "源氏木语小椰0胶水床垫可家用天然椰棕护脊硬垫弹簧乳胶软垫",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=37479800159&sku_properties=21433:50753460"
  },
  {
    "rank": 34,
    "itemId": "972910586185",
    "shop": "喜临门官方旗舰店",
    "title": "【店播专享】喜临门诺蓝青少年儿童床垫乳胶黄麻舒脊A类薄偏硬",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=972910586185&sku_properties=21433:50753460"
  },
  {
    "rank": 35,
    "itemId": "793633908199",
    "shop": "金可儿旗舰店",
    "title": "【直播专享】金可儿护脊软硬垫五星酒店弹簧乳胶床垫官方 护脊2.0",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=793633908199&sku_properties=21433:50753460"
  },
  {
    "rank": 36,
    "itemId": "922357752103",
    "shop": "喜临门官方旗舰店",
    "title": "【新】喜临门官方席梦思家用适配智能床（电动床垫）",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=922357752103&sku_properties=21433:50753460"
  },
  {
    "rank": 37,
    "itemId": "961849609415",
    "shop": "大自然家具官方旗舰店",
    "title": "【李佳琦直播间双12好物节】大自然防螨山棕床垫护脊椎可拆家用A1",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=961849609415&sku_properties=21433:50753460"
  },
  {
    "rank": 38,
    "itemId": "673717376032",
    "shop": "喜临门官方旗舰店",
    "title": "【漾Pro+】喜临门官方正品主卧双人席梦思乳胶mini簧七区弹簧床垫",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=673717376032&sku_properties=21433:50753460"
  },
  {
    "rank": 39,
    "itemId": "594047048962",
    "shop": "源氏木语官方旗舰店",
    "title": "源氏木语棕垫天然椰棕0胶水床垫家用乳胶垫子榻榻米椰椰海绵硬垫",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=594047048962&sku_properties=21433:50753460"
  },
  {
    "rank": 40,
    "itemId": "596263974964",
    "shop": "芝华仕官方旗舰店",
    "title": "【芝华仕D026】家用弹簧乳胶床垫卧室席梦思酒店厚床垫子180x200",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=596263974964&sku_properties=21433:50753460"
  },
  {
    "rank": 41,
    "itemId": "972907294650",
    "shop": "喜临门官方旗舰店",
    "title": "【店播专享】喜临门白骑士slim床垫乳胶黄麻记忆棉偏硬薄床垫H",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=972907294650&sku_properties=21433:50753460"
  },
  {
    "rank": 42,
    "itemId": "602097991418",
    "shop": "金可儿旗舰店",
    "title": "金可儿护脊软硬床垫五星酒店独立袋弹簧乳胶床垫国家补贴 护脊2.0",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=602097991418&sku_properties=21433:50753460"
  },
  {
    "rank": 43,
    "itemId": "602942107845",
    "shop": "金可儿旗舰店",
    "title": "国家补贴 | 金可儿乳胶弹簧床垫 深睡宝护脊厚垫软垫子 繁星A+",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=602942107845&sku_properties=21433:50753460"
  },
  {
    "rank": 44,
    "itemId": "828505569709",
    "shop": "喜临门官方旗舰店",
    "title": "【重磅达人推荐】喜临门弹簧床垫白骑士0胶2.0",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=828505569709&sku_properties=21433:50753460"
  },
  {
    "rank": 45,
    "itemId": "675142171103",
    "shop": "Serta舒达官方旗舰店",
    "title": "【门店同款】Serta/舒达 妙享 乳胶弹簧床垫国家补贴软硬家用床垫",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=675142171103&sku_properties=21433:50753460"
  },
  {
    "rank": 46,
    "itemId": "20719504509",
    "shop": "moonlightfamily旗舰店",
    "title": "月光之家乳胶床垫家用独立弹簧软垫儿童黄麻棕硬护腰席梦思1.8米",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=20719504509&sku_properties=21433:50753460"
  },
  {
    "rank": 47,
    "itemId": "673840812833",
    "shop": "喜临门官方旗舰店",
    "title": "【新】喜临门官方正品透气乳胶七区独袋弹簧床垫",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=673840812833&sku_properties=21433:50753460"
  },
  {
    "rank": 48,
    "itemId": "725486206427",
    "shop": "梦百合官方旗舰店",
    "title": "门店同款梦百合快充2.0护脊0压记忆棉弹簧床垫家用卧室酒店席梦思",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=725486206427&sku_properties=21433:50753460"
  },
  {
    "rank": 49,
    "itemId": "719788224123",
    "shop": "喜临门官方旗舰店",
    "title": "【云朗ProS 0胶】喜临门官方席梦思偏硬舒脊黄麻乳胶三区弹簧床垫",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=719788224123&sku_properties=21433:50753460"
  },
  {
    "rank": 50,
    "itemId": "620582274780",
    "shop": "思骄旗舰店",
    "title": "床垫椰棕垫天然棕榈硬垫子家用1.5米定制1.8儿童床垫护腰脊席梦思",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=620582274780&sku_properties=21433:50753460"
  },
  {
    "rank": 51,
    "itemId": "828106635062",
    "shop": "喜临门官方旗舰店",
    "title": "【新】喜临门舒压软垫家用席梦思独袋弹簧卷装记忆棉床垫",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=828106635062&sku_properties=21433:50753460"
  },
  {
    "rank": 52,
    "itemId": "688548091932",
    "shop": "喜临门官方旗舰店",
    "title": "【新】喜临门官方正品独袋弹簧亲肤透气乳胶床垫",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=688548091932&sku_properties=21433:50753460"
  },
  {
    "rank": 53,
    "itemId": "742899395365",
    "shop": "喜临门官方旗舰店",
    "title": "【新】喜临门官方正品独袋弹簧软硬适中乳胶床垫",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=742899395365&sku_properties=21433:50753460"
  },
  {
    "rank": 54,
    "itemId": "537752847336",
    "shop": "雅兰官方旗舰店",
    "title": "【深睡尊享】雅兰5A级床垫国家补贴乳胶床垫官方1.8m弹簧家用厚垫",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=537752847336&sku_properties=21433:50753460"
  },
  {
    "rank": 55,
    "itemId": "986140397293",
    "shop": "源氏木语官方旗舰店",
    "title": "源氏木语0胶水床垫卧室0压记忆棉垫3D芯材厚垫家用独立弹簧垫吐司",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=986140397293&sku_properties=21433:50753460"
  },
  {
    "rank": 56,
    "itemId": "974246528539",
    "shop": "喜临门官方旗舰店",
    "title": "【店播专享】喜临门塔利亚床垫A类面料主卧乳胶舒脊独袋弹簧床垫",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=974246528539&sku_properties=21433:50753460"
  },
  {
    "rank": 57,
    "itemId": "559827776917",
    "shop": "金橡树官方旗舰店",
    "title": "【明星同款泰享】金橡树泰国进口乳胶床垫天然橡胶家用榻榻米薄垫",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=559827776917&sku_properties=21433:50753460"
  },
  {
    "rank": 58,
    "itemId": "734639776446",
    "shop": "栖作官方旗舰店",
    "title": "栖作旷野2代床垫政府补贴0胶水弹簧硅胶海绵可洗软垫家用软硬适中",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=734639776446&sku_properties=21433:50753460"
  },
  {
    "rank": 59,
    "itemId": "972902298908",
    "shop": "喜临门官方旗舰店",
    "title": "【店播专享】喜临门漾pro床垫记忆绵透气席梦思七区独袋弹簧床垫H",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=972902298908&sku_properties=21433:50753460"
  },
  {
    "rank": 60,
    "itemId": "644816479592",
    "shop": "林氏家居官方旗舰店",
    "title": "金棕林氏家居官方椰棕床垫180x200黄麻家用弹簧护脊棕榈垫子木业",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=644816479592&sku_properties=21433:50753460"
  },
  {
    "rank": 61,
    "itemId": "969291574167",
    "shop": "林氏家居官方旗舰店",
    "title": "林氏家居卷包独立弹簧床垫护脊家用卧室双人床垫林氏木业CDE610A",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=969291574167&sku_properties=21433:50753460"
  },
  {
    "rank": 62,
    "itemId": "653721783543",
    "shop": "源氏木语官方旗舰店",
    "title": "源氏木语抗菌防螨天然黄麻0胶水床垫家用护脊薄垫榻榻米海绵硬垫",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=653721783543&sku_properties=21433:50753460"
  },
  {
    "rank": 63,
    "itemId": "674541974623",
    "shop": "喜临门官方旗舰店",
    "title": "【新】喜临门官方正品双核抗菌防螨家用乳胶床垫",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=674541974623&sku_properties=21433:50753460"
  },
  {
    "rank": 64,
    "itemId": "1082140536783",
    "shop": "喜临门官方旗舰店",
    "title": "【工学Pro0胶】喜临门A类控温可拆洗三区乳胶舒脊黄麻双弹簧床垫",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=1082140536783&sku_properties=21433:50753460"
  },
  {
    "rank": 65,
    "itemId": "849786889759",
    "shop": "岶兰海马家具直销店",
    "title": "岶兰海马五星级希尔顿酒店乳胶床垫独立弹簧压缩家用超软加厚软垫",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=849786889759&sku_properties=21433:50753460"
  },
  {
    "rank": 66,
    "itemId": "1070138855669",
    "shop": "林氏家居官方旗舰店",
    "title": "金麻林氏家居官方黄麻床垫20cm厚独立弹簧家用护脊硬垫棕垫CDS311",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=1070138855669&sku_properties=21433:50753460"
  },
  {
    "rank": 67,
    "itemId": "522648528552",
    "shop": "丝涟旗舰店",
    "title": "【揽月】Sealy丝涟爆款揽月奢享系列升级美姿弹簧乳胶床垫席梦思",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=522648528552&sku_properties=21433:50753460"
  },
  {
    "rank": 68,
    "itemId": "665056457391",
    "shop": "喜临门官方旗舰店",
    "title": "【光年护脊3.0】喜临门主卧透气席梦思偏硬舒脊黄麻独袋弹簧床垫",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=665056457391&sku_properties=21433:50753460"
  },
  {
    "rank": 69,
    "itemId": "876154059604",
    "shop": "林氏家居官方旗舰店",
    "title": "黑骑士林氏家居乳胶床垫国家补贴家用护脊独立弹簧硬180x200木业",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=876154059604&sku_properties=21433:50753460"
  },
  {
    "rank": 70,
    "itemId": "991965876138",
    "shop": "Serta舒达官方旗舰店",
    "title": "【达人直播】舒达 妙享one记忆绵弹簧床垫护脊",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=991965876138&sku_properties=21433:50753460"
  },
  {
    "rank": 71,
    "itemId": "740790624566",
    "shop": "雅兰官方旗舰店",
    "title": "【加购12月8号李佳琦双12生活节】雅兰三区弹簧床垫 深睡舒脊Plus",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=740790624566&sku_properties=21433:50753460"
  },
  {
    "rank": 72,
    "itemId": "681141376007",
    "shop": "麻大师旗舰店",
    "title": "麻大师软床垫加硬神器 0胶水黄麻护脊薄款偏硬板棕榈床垫变硬家用",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=681141376007&sku_properties=21433:50753460"
  },
  {
    "rank": 73,
    "itemId": "711206131982",
    "shop": "喜临门官方旗舰店",
    "title": "【新】喜临门官方正品家用独袋弹簧柔感乳胶床垫",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=711206131982&sku_properties=21433:50753460"
  },
  {
    "rank": 74,
    "itemId": "932114148051",
    "shop": "大自然家具官方旗舰店",
    "title": "大自然【云堡H7】山棕护脊床垫抑菌防螨厚垫家庭卧室床垫可拆卸",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=932114148051&sku_properties=21433:50753460"
  },
  {
    "rank": 75,
    "itemId": "1037692835710",
    "shop": "金橡树官方旗舰店",
    "title": "金橡树泰国进口乳胶床垫天然橡胶家用0胶水榻榻米薄垫子 泰享-玺",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=1037692835710&sku_properties=21433:50753460"
  },
  {
    "rank": 76,
    "itemId": "1067815470608",
    "shop": "喜临门官方旗舰店",
    "title": "【李佳琦直播间双12美妆节】喜临门HelloKitty0胶弹簧床垫",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=1067815470608&sku_properties=21433:50753460"
  },
  {
    "rank": 77,
    "itemId": "828062195107",
    "shop": "喜临门家居旗舰店",
    "title": "【大白垫】城市爱情席梦思弹簧软硬两用乳胶椰棕家用乳胶床垫",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=828062195107&sku_properties=21433:50753460"
  },
  {
    "rank": 78,
    "itemId": "852428204978",
    "shop": "林氏家居官方旗舰店",
    "title": "林氏家居官方人体工学分区独立弹簧床垫家用透气偏硬厚垫子CDT550",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=852428204978&sku_properties=21433:50753460"
  },
  {
    "rank": 79,
    "itemId": "1026991064778",
    "shop": "源氏木语官方旗舰店",
    "title": "源氏木语0胶水护脊床垫家用弹簧厚垫塔塔三层海绵垫防螨椰棕垫子",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=1026991064778&sku_properties=21433:50753460"
  },
  {
    "rank": 80,
    "itemId": "919782554946",
    "shop": "BATNIGHT海外旗舰店",
    "title": "全自动智能电动床垫黑科技震动按摩多功能零重力床分体家用1米8床",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=919782554946&sku_properties=21433:50753460"
  },
  {
    "rank": 81,
    "itemId": "743464268293",
    "shop": "喜临门官方旗舰店",
    "title": "【新】喜临门官方正品舒脊黄麻双核抗菌椰棕床垫",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=743464268293&sku_properties=21433:50753460"
  },
  {
    "rank": 82,
    "itemId": "742623979453",
    "shop": "喜临门官方旗舰店",
    "title": "【新】喜临门官方正品舒压透气乳胶弹簧床垫",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=742623979453&sku_properties=21433:50753460"
  },
  {
    "rank": 83,
    "itemId": "1080298756215",
    "shop": "栖作官方旗舰店",
    "title": "【新品】栖作旷野裸感床垫0胶可拆洗软硬适中独立袋弹簧卧室家用",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=1080298756215&sku_properties=21433:50753460"
  },
  {
    "rank": 84,
    "itemId": "39187765503",
    "shop": "源氏木语官方旗舰店",
    "title": "源氏木语0胶水床垫天然椰棕环保家用棕垫双人硬垫小椰薄款",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=39187765503&sku_properties=21433:50753460"
  },
  {
    "rank": 85,
    "itemId": "973606809400",
    "shop": "喜临门官方旗舰店",
    "title": "【店播专享】喜临门伊菲床垫椰棕儿童A类面料加硬神器薄垫榻榻米H",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=973606809400&sku_properties=21433:50753460"
  },
  {
    "rank": 86,
    "itemId": "717776425199",
    "shop": "喜临门官方旗舰店",
    "title": "【新】喜临门官方正品舒脊云感舒眠弹簧床垫",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=717776425199&sku_properties=21433:50753460"
  },
  {
    "rank": 87,
    "itemId": "755867221660",
    "shop": "亚朵星球官方旗舰店",
    "title": "亚朵星球深睡控温床垫护脊软硬适中人体工学支撑独立袋装弹簧卧室",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=755867221660&sku_properties=21433:50753460"
  },
  {
    "rank": 88,
    "itemId": "616851999134",
    "shop": "龙凤床垫旗舰店",
    "title": "龙凤云睡国补席梦思床垫厚乳胶家用护脊护腰0胶黄麻弹簧硬垫双人",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=616851999134&sku_properties=21433:50753460"
  },
  {
    "rank": 89,
    "itemId": "985183758776",
    "shop": "源氏木语官方旗舰店",
    "title": "源氏木语0胶水床垫家用大豆纤维垫卧室独立弹簧垫麻豆Pro乳胶厚垫",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=985183758776&sku_properties=21433:50753460"
  },
  {
    "rank": 90,
    "itemId": "697607895940",
    "shop": "林氏家居官方旗舰店",
    "title": "泰国天然乳胶床垫林氏家居家用卧室独立弹簧天然乳胶床垫护脊",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=697607895940&sku_properties=21433:50753460"
  },
  {
    "rank": 91,
    "itemId": "1027492173124",
    "shop": "喜临门官方旗舰店",
    "title": "【白骑士Plus+】喜临门A类席梦思乳胶黄麻偏硬垫子三区弹簧厚床垫",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=1027492173124&sku_properties=21433:50753460"
  },
  {
    "rank": 92,
    "itemId": "718972119101",
    "shop": "林氏家居官方旗舰店",
    "title": "金棕林氏家居官方天然椰棕床垫加硬神器薄款家用折叠棕榈垫子木业",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=718972119101&sku_properties=21433:50753460"
  },
  {
    "rank": 93,
    "itemId": "892940840440",
    "shop": "梦百合官方旗舰店",
    "title": "【李佳琦直播间双12美妆节】梦百合快充小蓝钻护脊0压记忆棉床垫",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=892940840440&sku_properties=21433:50753460"
  },
  {
    "rank": 94,
    "itemId": "676435752637",
    "shop": "睡眠骑士床垫官方店",
    "title": "睡眠骑士梦舒乳胶五星级酒店床垫席梦思记忆棉加厚30cm厚家用软垫",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=676435752637&sku_properties=21433:50753460"
  },
  {
    "rank": 95,
    "itemId": "587017600971",
    "shop": "Serta舒达官方旗舰店",
    "title": "【门店同款】Serta/舒达 杜克护脊偏硬弹簧双人主卧软硬双面床垫",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=587017600971&sku_properties=21433:50753460"
  },
  {
    "rank": 96,
    "itemId": "658398567065",
    "shop": "蓝盒子官方旗舰店",
    "title": "蓝盒子小蓝垫T2Pro记忆棉床垫薄垫家用软垫酒店专用宿舍榻榻米垫",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=658398567065&sku_properties=21433:50753460"
  },
  {
    "rank": 97,
    "itemId": "902603820136",
    "shop": "喜临门官方旗舰店",
    "title": "【白骑士slim0胶】喜临门儿童房舒脊黄麻记忆棉乳胶榻榻米薄床垫",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=902603820136&sku_properties=21433:50753460"
  },
  {
    "rank": 98,
    "itemId": "45109973571",
    "shop": "大自然家具官方旗舰店",
    "title": "【尚悦】大自然官方家庭用护脊棕榈床垫乳胶防螨1.8米软硬可拆卸",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=45109973571&sku_properties=21433:50753460"
  },
  {
    "rank": 99,
    "itemId": "574575426373",
    "shop": "慕思官方旗舰店",
    "title": "【奢享】慕思旗舰店十大名牌Smart双层弹簧乳胶床垫席梦思偏软垫",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=574575426373&sku_properties=21433:50753460"
  },
  {
    "rank": 100,
    "itemId": "742695785196",
    "shop": "喜临门官方旗舰店",
    "title": "【新】喜临门官方正品家用舒压助眠柔感乳胶床垫",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=742695785196&sku_properties=21433:50753460"
  },
  {
    "rank": 101,
    "itemId": "911248167755",
    "shop": "喜临门官方旗舰店",
    "title": "【净眠M80】喜临门官方正品线下同款家用席梦思电动卧室乳胶床垫",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=911248167755&sku_properties=21433:50753460"
  },
  {
    "rank": 102,
    "itemId": "743712386351",
    "shop": "喜临门官方旗舰店",
    "title": "【新】喜临门官方正品舒爽透气独袋弹簧床垫",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=743712386351&sku_properties=21433:50753460"
  },
  {
    "rank": 103,
    "itemId": "786713219934",
    "shop": "喜临门官方旗舰店",
    "title": "【白骑士喜礼】喜临门主卧席梦思加厚乳胶偏硬黄麻七区弹簧床垫",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=786713219934&sku_properties=21433:50753460"
  },
  {
    "rank": 104,
    "itemId": "1013393968376",
    "shop": "Hey Sleep家具旗舰店",
    "title": "【山隐】HEY马尾毛手工床垫0胶水软硬适中高端品牌弹簧家用厚床垫",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=1013393968376&sku_properties=21433:50753460"
  },
  {
    "rank": 105,
    "itemId": "674877371647",
    "shop": "喜临门官方旗舰店",
    "title": "【新】喜临门官方正品七区感应独袋弹簧床垫",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=674877371647&sku_properties=21433:50753460"
  },
  {
    "rank": 106,
    "itemId": "794351928494",
    "shop": "金可儿旗舰店",
    "title": "【直播专享】金可儿套床卧室家用 床垫+床架套购",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=794351928494&sku_properties=21433:50753460"
  },
  {
    "rank": 107,
    "itemId": "1071439116436",
    "shop": "喜临门官方旗舰店",
    "title": "【漾Ace0胶】喜临门官方正品记忆棉Mini簧四叶草独袋弹簧床垫",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=1071439116436&sku_properties=21433:50753460"
  },
  {
    "rank": 108,
    "itemId": "1028710339784",
    "shop": "喜临门官方旗舰店",
    "title": "【漾Pura0胶】喜临门官方家用主卧席梦思记忆棉四叶草弹簧床垫",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=1028710339784&sku_properties=21433:50753460"
  },
  {
    "rank": 109,
    "itemId": "798223490486",
    "shop": "SMAN森眠旗舰店",
    "title": "森眠Q3 天然乳胶床垫泰国进口橡胶180x200家用卧室新型软乳胶垫子",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=798223490486&sku_properties=21433:50753460"
  },
  {
    "rank": 110,
    "itemId": "18842339279",
    "shop": "喜临门官方旗舰店",
    "title": "【伊菲】喜临门学生硬垫椰棕A类面料乳胶加硬神器榻榻米薄床垫",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=18842339279&sku_properties=21433:50753460"
  },
  {
    "rank": 111,
    "itemId": "691105276997",
    "shop": "海马亦言床垫企业店",
    "title": "海马亦言盒子乳胶床垫补贴席梦思压缩家用独立弹簧软垫厚酒店名牌",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=691105276997&sku_properties=21433:50753460"
  },
  {
    "rank": 112,
    "itemId": "854197101651",
    "shop": "乐吾手工床垫企业店",
    "title": "【羊毛】乐吾手工床垫阿正整床无胶水独立袋弹簧席梦思家用双人垫",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=854197101651&sku_properties=21433:50753460"
  },
  {
    "rank": 113,
    "itemId": "750965667387",
    "shop": "喜临门官方旗舰店",
    "title": "【工学Pro0胶】喜临门A类控温可拆洗三区乳胶舒脊黄麻双弹簧床垫",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=750965667387&sku_properties=21433:50753460"
  },
  {
    "rank": 114,
    "itemId": "913038445756",
    "shop": "慕思官方旗舰店",
    "title": "【小黑盒】慕思今晚盒子床垫卷包独立弹簧天然乳胶0胶水不塌边厚",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=913038445756&sku_properties=21433:50753460"
  },
  {
    "rank": 115,
    "itemId": "768690854698",
    "shop": "梦百合官方旗舰店",
    "title": "梦百合M2智能床垫0压记忆棉电动零重力全自动多功能夫妻双人情侣",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=768690854698&sku_properties=21433:50753460"
  },
  {
    "rank": 116,
    "itemId": "823199668749",
    "shop": "栖作官方旗舰店",
    "title": "栖作奇遇黄麻床垫儿童小硬垫子可拆洗榻榻米折叠床垫薄垫软加硬",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=823199668749&sku_properties=21433:50753460"
  },
  {
    "rank": 117,
    "itemId": "1080525503771",
    "shop": "栖作官方旗舰店",
    "title": "栖作坚果硬核床垫独立袋装可拆洗护脊硬儿童卧室家用记忆棉席梦思",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=1080525503771&sku_properties=21433:50753460"
  },
  {
    "rank": 118,
    "itemId": "617746601334",
    "shop": "梦百合官方旗舰店",
    "title": "梦百合床垫软垫子学生宿舍榻榻米家用记忆棉租房加厚10cm定制舒梦",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=617746601334&sku_properties=21433:50753460"
  },
  {
    "rank": 119,
    "itemId": "1067418658877",
    "shop": "林氏家居官方旗舰店",
    "title": "金麻林氏家居官方乳胶床垫独立弹簧黄麻护脊1米8偏硬厚垫CDS320",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=1067418658877&sku_properties=21433:50753460"
  },
  {
    "rank": 120,
    "itemId": "972506571525",
    "shop": "源氏木语官方旗舰店",
    "title": "源氏木语0胶水床垫铃兰独立弹簧厚垫卧室记忆棉垫家用防螨乳胶垫",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=972506571525&sku_properties=21433:50753460"
  },
  {
    "rank": 121,
    "itemId": "742260672031",
    "shop": "喜临门官方旗舰店",
    "title": "【新】喜临门官方正品家用舒适助眠弹簧床垫",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=742260672031&sku_properties=21433:50753460"
  },
  {
    "rank": 122,
    "itemId": "41827761069",
    "shop": "慕思官方旗舰店",
    "title": "【护脊版】慕思0胶水床垫十大慕斯名牌椰棕护脊弹簧棕榈硬黄麻",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=41827761069&sku_properties=21433:50753460"
  },
  {
    "rank": 123,
    "itemId": "923381236283",
    "shop": "峻泽旗舰店",
    "title": "椰棕床垫天然棕榈硬垫子家用1.5米1.8米经济型护腰护脊席梦思床垫",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=923381236283&sku_properties=21433:50753460"
  },
  {
    "rank": 124,
    "itemId": "1041867057318",
    "shop": "喜临门官方旗舰店",
    "title": "【漾Pro+】喜临门官方正品主卧双人席梦思乳胶mini簧七区弹簧床垫",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=1041867057318&sku_properties=21433:50753460"
  },
  {
    "rank": 125,
    "itemId": "1085014690035",
    "shop": "梦百合官方旗舰店",
    "title": "梦百合屿眠实木智能床垫AI电动实木睡眠监测多功能夫妻双人情侣",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=1085014690035&sku_properties=21433:50753460"
  },
  {
    "rank": 126,
    "itemId": "533678597780",
    "shop": "雅兰官方旗舰店",
    "title": "【梦寐】雅兰弹簧床垫国家补贴乳胶护脊椰棕硬垫儿童家用席梦思",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=533678597780&sku_properties=21433:50753460"
  },
  {
    "rank": 127,
    "itemId": "743706874408",
    "shop": "喜临门官方旗舰店",
    "title": "【新】喜临门官方正品舒脊助眠自适应弹簧床垫",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=743706874408&sku_properties=21433:50753460"
  },
  {
    "rank": 128,
    "itemId": "643525164031",
    "shop": "梦百合官方旗舰店",
    "title": "【门店同款】梦百合YLCD护脊释压记忆棉弹簧床垫卧室家用席梦思",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=643525164031&sku_properties=21433:50753460"
  },
  {
    "rank": 129,
    "itemId": "984167511186",
    "shop": "帕沙曼官方旗舰店",
    "title": "帕沙曼 独立弹簧床垫家用儿童床垫180x200乳胶黄麻床垫护脊席梦思",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=984167511186&sku_properties=21433:50753460"
  },
  {
    "rank": 130,
    "itemId": "1087706704492",
    "shop": "喜临门官方旗舰店",
    "title": "【工学Ace0胶】喜临门A类透气乳胶舒脊大豆纤维四叶草弹簧床垫",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=1087706704492&sku_properties=21433:50753460"
  },
  {
    "rank": 131,
    "itemId": "973606985441",
    "shop": "喜临门官方旗舰店",
    "title": "【店播专享】喜临门云朗pro床垫席梦思舒脊黄麻乳胶独袋弹簧床垫H",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=973606985441&sku_properties=21433:50753460"
  },
  {
    "rank": 132,
    "itemId": "775750528964",
    "shop": "Royal vip泰国乳胶总部",
    "title": "泰国乳胶床垫正品官方旗舰店家用10cm厚5学生宿舍软全橡胶薄垫子",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=775750528964&sku_properties=21433:50753460"
  },
  {
    "rank": 133,
    "itemId": "702725506857",
    "shop": "梦百合官方旗舰店",
    "title": "门店同款梦百合三体智能电动床垫零重力多功能ai睡眠监测夫妻双人",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=702725506857&sku_properties=21433:50753460"
  },
  {
    "rank": 134,
    "itemId": "569845999690",
    "shop": "顾家家居官方旗舰店",
    "title": "顾家家居天然椰棕黄麻乳胶席梦思床垫0胶弹簧卧室护脊护腰贝果Pro",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=569845999690&sku_properties=21433:50753460"
  },
  {
    "rank": 135,
    "itemId": "577954512043",
    "shop": "雅兰官方旗舰店",
    "title": "【硬核】雅兰床垫国家补贴椰棕黄麻护脊薄垫榻榻米成人学生儿童",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=577954512043&sku_properties=21433:50753460"
  },
  {
    "rank": 136,
    "itemId": "1045264952721",
    "shop": "全友家居官方旗舰店",
    "title": "【白月光pro】全友家居席梦思弹簧床垫硬垫子卧室护脊垫国家补贴",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=1045264952721&sku_properties=21433:50753460"
  },
  {
    "rank": 137,
    "itemId": "972396467849",
    "shop": "喜临门官方旗舰店",
    "title": "【店播专享】喜临门白骑士kids青少年儿童舒脊席梦思独袋弹簧床垫",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=972396467849&sku_properties=21433:50753460"
  },
  {
    "rank": 138,
    "itemId": "717362336175",
    "shop": "喜临门官方旗舰店",
    "title": "【新】喜临门官方正品舒适支撑弹簧乳胶床垫",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=717362336175&sku_properties=21433:50753460"
  },
  {
    "rank": 139,
    "itemId": "1094385991943",
    "shop": "Serta舒达官方旗舰店",
    "title": "直播专属免单【封顶免4999元】",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=1094385991943&sku_properties=21433:50753460"
  },
  {
    "rank": 140,
    "itemId": "1098535931482",
    "shop": "慕思智慧睡眠旗舰店",
    "title": "【经典】慕思智慧睡眠AI床垫电动智能床垫席梦思多功能床垫-T11SE",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=1098535931482&sku_properties=21433:50753460"
  },
  {
    "rank": 141,
    "itemId": "644654302043",
    "shop": "大自然家具官方旗舰店",
    "title": "【V23】大自然2合1自由拆装分体多睡感软硬护脊乳胶山棕床垫防螨",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=644654302043&sku_properties=21433:50753460"
  },
  {
    "rank": 142,
    "itemId": "956333517534",
    "shop": "慕思官方旗舰店",
    "title": "【李佳琦双12全品类超好价】慕思旗舰店睡眠精灵撑腰版乳胶",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=956333517534&sku_properties=21433:50753460"
  },
  {
    "rank": 143,
    "itemId": "1092413598815",
    "shop": "梦百合官方旗舰店",
    "title": "【门店专用】梦百合智能床邮费专用链接联系客服拍下单拍不发",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=1092413598815&sku_properties=21433:50753460"
  },
  {
    "rank": 144,
    "itemId": "45590433293",
    "shop": "铂马仕旗舰店",
    "title": "铂马仕独立弹簧床垫乳胶席梦思软垫椰棕垫护脊偏硬家用双人1.8米",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=45590433293&sku_properties=21433:50753460"
  },
  {
    "rank": 145,
    "itemId": "968349160470",
    "shop": "宝康杰家居旗舰店",
    "title": "天然椰棕榈床垫硬垫子儿童护脊乳胶黄麻棕垫床家用卧室榻榻米定制",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=968349160470&sku_properties=21433:50753460"
  },
  {
    "rank": 146,
    "itemId": "968892500055",
    "shop": "KBN家居13年老店品质第一",
    "title": "纯手工拉扣无胶水无甲醛软硬适中护腰护脊a类母婴级羊绒环保床垫",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=968892500055&sku_properties=21433:50753460"
  },
  {
    "rank": 147,
    "itemId": "1000667598371",
    "shop": "林氏家居官方旗舰店",
    "title": "云氧【门店同款】林氏家居独立弹簧床垫记忆棉家用双人透气CDT505",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=1000667598371&sku_properties=21433:50753460"
  },
  {
    "rank": 148,
    "itemId": "731492021945",
    "shop": "蓝盒子官方旗舰店",
    "title": "蓝盒子智能电动床垫床架独立袋装弹簧全自动升降多功能双人席梦思",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=731492021945&sku_properties=21433:50753460"
  },
  {
    "rank": 149,
    "itemId": "917007702246",
    "shop": "雅兰官方旗舰店",
    "title": "【雅兰60周年】雅兰国家补贴乳胶高端弹簧床垫卧室家用席梦思名牌",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=917007702246&sku_properties=21433:50753460"
  },
  {
    "rank": 150,
    "itemId": "994905259801",
    "shop": "源氏木语官方旗舰店",
    "title": "源氏木语0胶水床垫家用深睡双层垫四季通用三层独立袋弹簧垫双栖",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=994905259801&sku_properties=21433:50753460"
  },
  {
    "rank": 151,
    "itemId": "819177025301",
    "shop": "全友家居官方旗舰店",
    "title": "全友家居席梦思弹簧床垫国家补贴卧室家用1.5米硬椰棕床垫180x200",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=819177025301&sku_properties=21433:50753460"
  },
  {
    "rank": 152,
    "itemId": "972390075138",
    "shop": "喜临门官方旗舰店",
    "title": "【店播专享】喜临门光年护脊3.0床垫席梦思舒脊黄麻独袋弹簧床垫H",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=972390075138&sku_properties=21433:50753460"
  },
  {
    "rank": 153,
    "itemId": "539395409756",
    "shop": "香榭柏兰床垫",
    "title": "天然椰棕榈床垫硬垫子家用卧室护脊乳胶婴儿童棕垫厚薄榻榻米定制",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=539395409756&sku_properties=21433:50753460"
  },
  {
    "rank": 154,
    "itemId": "746683178170",
    "shop": "yarges悠梦思旗舰店",
    "title": "悠梦思乳胶床垫独立弹簧1.5米1.8五星酒店席梦思软硬两用厚款定制",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=746683178170&sku_properties=21433:50753460"
  },
  {
    "rank": 155,
    "itemId": "532699395603",
    "shop": "香港海马家具国际集团有限公司",
    "title": "补贴15%禧海马弹簧椰棕席梦床垫十大名官方牌思乳胶软垫家用卧室",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=532699395603&sku_properties=21433:50753460"
  },
  {
    "rank": 156,
    "itemId": "594327913928",
    "shop": "佰舒顿BOIRSDOL家具",
    "title": "床垫子1米5x2米家庭用软垫卧室静音弹簧180x200出租房专用20cm厚",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=594327913928&sku_properties=21433:50753460"
  },
  {
    "rank": 157,
    "itemId": "45688759130",
    "shop": "大自然家具官方旗舰店",
    "title": "【爆款A1】大自然5A级家用山棕床垫非椰棕黄麻护脊椎棕榈硬可拆卸",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=45688759130&sku_properties=21433:50753460"
  },
  {
    "rank": 158,
    "itemId": "715174186279",
    "shop": "金可儿旗舰店",
    "title": "国家补贴|金可儿乳胶床垫硬垫子弹簧床垫家用席梦思1898典藏版",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=715174186279&sku_properties=21433:50753460"
  },
  {
    "rank": 159,
    "itemId": "937887614532",
    "shop": "喜临门官方旗舰店",
    "title": "【漾Pros0胶】喜临门透气主卧席梦思四叶草独袋弹簧记忆绵床垫",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=937887614532&sku_properties=21433:50753460"
  },
  {
    "rank": 160,
    "itemId": "1077195939274",
    "shop": "喜临门官方旗舰店",
    "title": "【达人推荐】喜临门进口黑胡桃木床白骑士套餐",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=1077195939274&sku_properties=21433:50753460"
  },
  {
    "rank": 161,
    "itemId": "568092089747",
    "shop": "慕思官方旗舰店",
    "title": "【云栖】慕思天然乳胶床垫0胶水家用泰国进口橡胶榻榻米垫薄垫",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=568092089747&sku_properties=21433:50753460"
  },
  {
    "rank": 162,
    "itemId": "953047458999",
    "shop": "峻泽旗舰店",
    "title": "床垫加硬神器天然黄麻护腰护脊席梦思软床垫变硬垫子母婴超薄家用",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=953047458999&sku_properties=21433:50753460"
  },
  {
    "rank": 163,
    "itemId": "734987613271",
    "shop": "城市爱情家具旗舰店",
    "title": "【大白垫】城市爱情席梦思弹簧乳胶椰棕软硬两用床垫主卧国家补贴",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=734987613271&sku_properties=21433:50753460"
  },
  {
    "rank": 164,
    "itemId": "568174570294",
    "shop": "慕思官方旗舰店",
    "title": "【净棕】慕思旗舰店0胶水天然椰棕硬床垫慕斯榻榻米乳胶十大名牌",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=568174570294&sku_properties=21433:50753460"
  },
  {
    "rank": 165,
    "itemId": "828560473259",
    "shop": "林芃家品旗舰店",
    "title": "林芃云宿pro3代床垫独立袋装弹簧席梦思家用卧室0胶水护腰护脊硬",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=828560473259&sku_properties=21433:50753460"
  },
  {
    "rank": 166,
    "itemId": "570592905368",
    "shop": "simmons席梦思旗舰店",
    "title": "美国simmons席梦思床垫官方旗舰店品牌弹簧护脊1米5 1.8m 新曙光",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=570592905368&sku_properties=21433:50753460"
  },
  {
    "rank": 167,
    "itemId": "857252159552",
    "shop": "林氏家居官方旗舰店",
    "title": "【门店同款0胶】林氏家居竹麻弹簧床垫家用卧室抑菌护脊厚硬垫子",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=857252159552&sku_properties=21433:50753460"
  },
  {
    "rank": 168,
    "itemId": "996517826280",
    "shop": "源氏木语官方旗舰店",
    "title": "源氏木语0胶水床垫3d透气厚垫双层独立袋弹簧护脊垫云立方防螨垫",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=996517826280&sku_properties=21433:50753460"
  },
  {
    "rank": 169,
    "itemId": "1079215059560",
    "shop": "喜临门官方旗舰店",
    "title": "【工学Max0胶】喜临门偏软款记忆棉Mini簧三区四叶草独袋弹簧床垫",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=1079215059560&sku_properties=21433:50753460"
  },
  {
    "rank": 170,
    "itemId": "886858980989",
    "shop": "麻大师旗舰店",
    "title": "麻大师豆芽4.0黄麻床垫0胶水可全拆水洗独立弹簧记忆棉席梦思家用",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=886858980989&sku_properties=21433:50753460"
  },
  {
    "rank": 171,
    "itemId": "1001465397942",
    "shop": "林氏家居官方旗舰店",
    "title": "云氧【门店同款】林氏家居独立弹簧床垫家用双人乳胶绵厚垫CDT570",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=1001465397942&sku_properties=21433:50753460"
  },
  {
    "rank": 172,
    "itemId": "701732482427",
    "shop": "香港海马家具国际集团有限公司",
    "title": "补贴15%禧海马十大压缩卷包盒子床垫家用卧室弹簧乳胶席梦官方思",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=701732482427&sku_properties=21433:50753460"
  },
  {
    "rank": 173,
    "itemId": "1056945508810",
    "shop": "Hey Sleep家具旗舰店",
    "title": "【山隐HEY】马尾毛超软床垫纯手工0胶水独立弹簧十大名牌高端床垫",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=1056945508810&sku_properties=21433:50753460"
  },
  {
    "rank": 174,
    "itemId": "864214347290",
    "shop": "乐吾手工床垫企业店",
    "title": "【马尾毛】乐吾手工马尾毛阿正床垫整床无胶水独立袋弹簧席梦思",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=864214347290&sku_properties=21433:50753460"
  },
  {
    "rank": 175,
    "itemId": "704475125539",
    "shop": "海马亦言床垫企业店",
    "title": "海马亦言国家补贴儿童床垫家用0胶水薄款独立弹簧软硬12/15CM定制",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=704475125539&sku_properties=21433:50753460"
  },
  {
    "rank": 176,
    "itemId": "966357138382",
    "shop": "香港岶兰海马家具床垫",
    "title": "岶兰海马席梦思乳胶弹簧压缩床垫家庭用卧室软垫30cm厚护腰1米5",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=966357138382&sku_properties=21433:50753460"
  },
  {
    "rank": 177,
    "itemId": "715104818947",
    "shop": "香港床垫家俱佛山直销",
    "title": "乳胶席记忆棉压缩卷包盒子梦思床垫软垫家用独立弹簧床垫名牌厚20",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=715104818947&sku_properties=21433:50753460"
  },
  {
    "rank": 178,
    "itemId": "936929713080",
    "shop": "雅兰官方旗舰店",
    "title": "【梦谣】雅兰薄款弹簧床垫国家补贴15cm乳胶儿童席梦思榻榻米垫",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=936929713080&sku_properties=21433:50753460"
  },
  {
    "rank": 179,
    "itemId": "599052536341",
    "shop": "穗宝官方旗舰店",
    "title": "【东方梦】穗宝乳胶床垫席梦思弹簧家用加厚1.8米天然椰棕垫子",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=599052536341&sku_properties=21433:50753460"
  },
  {
    "rank": 180,
    "itemId": "1044373033003",
    "shop": "月光岛旗舰店",
    "title": "【月光岛经典】独立弹簧床垫3D透气家用护脊支撑深睡偏硬24cm厚",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=1044373033003&sku_properties=21433:50753460"
  },
  {
    "rank": 181,
    "itemId": "1085032783127",
    "shop": "栖作官方旗舰店",
    "title": "【新品】栖作大师云顶床垫可拆卸羊毛乳胶棉0胶水弹簧席梦思家用",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=1085032783127&sku_properties=21433:50753460"
  },
  {
    "rank": 182,
    "itemId": "918260203050",
    "shop": "栖作官方旗舰店",
    "title": "【M】栖作顽石透气床垫偏硬护脊独立袋装弹簧双人卧室家用可水洗",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=918260203050&sku_properties=21433:50753460"
  },
  {
    "rank": 183,
    "itemId": "641695639040",
    "shop": "林芃家品旗舰店",
    "title": "林芃云宿2代席梦思床垫硬垫厚20cm家用0胶弹簧独立乳胶护腰旗舰店",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=641695639040&sku_properties=21433:50753460"
  },
  {
    "rank": 184,
    "itemId": "1053844828986",
    "shop": "源氏木语官方旗舰店",
    "title": "源氏木语五重奏0胶水床垫分区独立弹簧厚垫特拉蕾乳胶垫海绵软垫",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=1053844828986&sku_properties=21433:50753460"
  },
  {
    "rank": 185,
    "itemId": "930562214289",
    "shop": "林氏家居官方旗舰店",
    "title": "大白垫林氏家居官方独立弹簧床垫家用180x200乳胶绵偏硬厚垫木业",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=930562214289&sku_properties=21433:50753460"
  },
  {
    "rank": 186,
    "itemId": "921904956684",
    "shop": "Serta舒达官方旗舰店",
    "title": "妙享乳胶 床垫弹簧软硬两面席梦思家用床垫卧室【直播专属】",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=921904956684&sku_properties=21433:50753460"
  },
  {
    "rank": 187,
    "itemId": "616722065751",
    "shop": "龙凤床垫旗舰店",
    "title": "龙凤黄麻床垫天然护脊0胶椰棕棕榈榻榻米乳胶儿童薄加硬垫子定制",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=616722065751&sku_properties=21433:50753460"
  },
  {
    "rank": 188,
    "itemId": "1042310211509",
    "shop": "慕思智慧睡眠旗舰店",
    "title": "鸿蒙智选慕思AI智能床垫睡眠慕斯床垫Pro H-DESIGN华为赋能新体验",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=1042310211509&sku_properties=21433:50753460"
  },
  {
    "rank": 189,
    "itemId": "1004958757080",
    "shop": "朗宅家居旗舰店",
    "title": "朗宅蚕大师Pro3弹簧床垫乳胶床垫席梦思180x200床垫手工家庭床垫",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=1004958757080&sku_properties=21433:50753460"
  },
  {
    "rank": 190,
    "itemId": "1004645121590",
    "shop": "Hey Sleep家具旗舰店",
    "title": "【山脉】HEY护腰护脊床垫马尾毛手工家用弹簧十大名牌0胶水硬床垫",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=1004645121590&sku_properties=21433:50753460"
  },
  {
    "rank": 191,
    "itemId": "899802210610",
    "shop": "喜临门家居旗舰店",
    "title": "【大白垫升级2.0】城市爱情官方店席梦思弹簧软硬两用乳胶0胶黄麻",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=899802210610&sku_properties=21433:50753460"
  },
  {
    "rank": 192,
    "itemId": "837933218269",
    "shop": "韩悦旗舰店",
    "title": "天然椰棕棕榈床垫家用卧室180x200护腰护脊硬垫名牌儿童折叠床垫",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=837933218269&sku_properties=21433:50753460"
  },
  {
    "rank": 193,
    "itemId": "1076085668225",
    "shop": "喜临门官方旗舰店",
    "title": "【净眠M70】喜临门直营同款抗静电舒脊七区乳胶七区独袋弹簧床垫",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=1076085668225&sku_properties=21433:50753460"
  },
  {
    "rank": 194,
    "itemId": "696509197499",
    "shop": "喜临门官方旗舰店",
    "title": "【工学Fit】喜临门舒脊黄麻乳胶7区独袋弹簧床垫原飞跃尊享3.0",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=696509197499&sku_properties=21433:50753460"
  },
  {
    "rank": 195,
    "itemId": "855631347737",
    "shop": "环保棕垫厂家",
    "title": "床垫天然椰棕家用卧室10cm棕榈硬垫子儿童护腰护脊棕垫可折叠定制",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=855631347737&sku_properties=21433:50753460"
  },
  {
    "rank": 196,
    "itemId": "723653768843",
    "shop": "全友旗舰店",
    "title": "全友家居席梦思1米5单人弹簧乳胶床垫国家补贴180x200椰岛硬垫子",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=723653768843&sku_properties=21433:50753460"
  },
  {
    "rank": 197,
    "itemId": "593656653896",
    "shop": "Serta舒达官方旗舰店",
    "title": "Serta/舒达 88经典乳胶独立袋弹簧床垫酒店深睡双人静音成人床垫",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=593656653896&sku_properties=21433:50753460"
  },
  {
    "rank": 198,
    "itemId": "926345139540",
    "shop": "雅兰官方旗舰店",
    "title": "【深睡×净界Pro】雅兰乳胶床垫0胶可拆洗透气卧室独袋弹簧席梦思",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=926345139540&sku_properties=21433:50753460"
  },
  {
    "rank": 199,
    "itemId": "1054143546307",
    "shop": "源氏木语官方旗舰店",
    "title": "源氏木语0胶水床垫分区独立弹簧厚垫特拉蕾乳胶垫记忆棉垫月光曲",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=1054143546307&sku_properties=21433:50753460"
  },
  {
    "rank": 200,
    "itemId": "839290903241",
    "shop": "西屋家居旗舰店",
    "title": "西屋M2PRO电动智能床加硬三分区独立弹簧床垫全自动多功能零重力",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=839290903241&sku_properties=21433:50753460"
  },
  {
    "rank": 201,
    "itemId": "654813993187",
    "shop": "林氏家居官方旗舰店",
    "title": "林氏家居官方独立袋装弹簧床垫租房1米5家用20cm黄麻偏硬厚垫木业",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=654813993187&sku_properties=21433:50753460"
  },
  {
    "rank": 202,
    "itemId": "680533058839",
    "shop": "麻大师旗舰店",
    "title": "麻大师豆角黄麻床垫 乳胶棕垫1.5米老人硬垫护脊椎薄款硬垫子国补",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=680533058839&sku_properties=21433:50753460"
  },
  {
    "rank": 203,
    "itemId": "1035570670949",
    "shop": "梦百合官方旗舰店",
    "title": "门店同款黑天鹅0压电动智能床垫国家补贴零重力双人护脊升降夫妻",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=1035570670949&sku_properties=21433:50753460"
  },
  {
    "rank": 204,
    "itemId": "609863484066",
    "shop": "慕思官方旗舰店",
    "title": "【绿野山棕】慕思天然山棕床垫护脊硬垫家用薄垫榻榻米席梦思慕斯",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=609863484066&sku_properties=21433:50753460"
  },
  {
    "rank": 205,
    "itemId": "1057445814548",
    "shop": "AT0R睡眠体验馆",
    "title": "亚朵星球床垫深睡控温护脊软硬适中人体工学支撑独立袋装弹簧卧室",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=1057445814548&sku_properties=21433:50753460"
  },
  {
    "rank": 206,
    "itemId": "819134649416",
    "shop": "林氏家居官方旗舰店",
    "title": "林氏家居官方黄麻棕榈床垫加硬神器薄椰棕180x200硬垫子家用护脊",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=819134649416&sku_properties=21433:50753460"
  },
  {
    "rank": 207,
    "itemId": "988712168257",
    "shop": "shims席夢思品牌床垫生活馆",
    "title": "五星级酒店记忆棉乳胶独立袋装弹簧压缩床垫家用卧室超软加厚软垫",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=988712168257&sku_properties=21433:50753460"
  },
  {
    "rank": 208,
    "itemId": "668929774065",
    "shop": "丝涟旗舰店",
    "title": "【揽月Pro】Sealy丝涟双层乳胶美姿弹簧偏硬厚款床软垫家用席梦思",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=668929774065&sku_properties=21433:50753460"
  },
  {
    "rank": 209,
    "itemId": "1018646174103",
    "shop": "芝华仕睡眠旗舰店",
    "title": "【芝华仕D026】独袋弹簧乳胶床垫席梦思护脊厚垫软硬卧室双人家用",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=1018646174103&sku_properties=21433:50753460"
  },
  {
    "rank": 210,
    "itemId": "1066598375344",
    "shop": "林氏家居官方旗舰店",
    "title": "云撑林氏家居官方独立弹簧床垫分区乳胶180x200纤维护腰加厚木业",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=1066598375344&sku_properties=21433:50753460"
  },
  {
    "rank": 211,
    "itemId": "900205276337",
    "shop": "佰舒顿BOIRSDOL家具",
    "title": "席梦思床垫1米5家用卧室独立弹簧厚20cm乳胶软垫180x200租房专用",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=900205276337&sku_properties=21433:50753460"
  },
  {
    "rank": 212,
    "itemId": "899242297888",
    "shop": "林氏家居官方旗舰店",
    "title": "【门店同款】林氏家居官方乳胶独立弹簧床垫子人体工学分区CDT510",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=899242297888&sku_properties=21433:50753460"
  },
  {
    "rank": 213,
    "itemId": "800178426566",
    "shop": "麻大师旗舰店",
    "title": "麻大师豆腐块天然黄麻偏硬垫子独立弹簧家用席梦思15cm厚床垫国补",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=800178426566&sku_properties=21433:50753460"
  },
  {
    "rank": 214,
    "itemId": "530279113407",
    "shop": "香港海马家具国际集团有限公司",
    "title": "补贴15%禧海马儿童棕垫天然椰棕床垫护脊家用卧室十大官方榈学生",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=530279113407&sku_properties=21433:50753460"
  },
  {
    "rank": 215,
    "itemId": "611571704159",
    "shop": "IKEA宜家家居官方旗舰店",
    "title": "IKEA宜家VALEVAG瓦勒沃格袋装弹簧床垫分区定点支撑席梦思硬垫子",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=611571704159&sku_properties=21433:50753460"
  },
  {
    "rank": 216,
    "itemId": "655633184102",
    "shop": "栖作官方旗舰店",
    "title": "【坚果蹦蹦】栖作儿童床垫加厚透气偏硬护脊席梦思弹簧少年家用",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=655633184102&sku_properties=21433:50753460"
  },
  {
    "rank": 217,
    "itemId": "579413531554",
    "shop": "梦百合官方旗舰店",
    "title": "【门店同款】梦百合朗怡零压记忆棉弹簧床垫席梦思家用卧室两用",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=579413531554&sku_properties=21433:50753460"
  },
  {
    "rank": 218,
    "itemId": "41233159726",
    "shop": "乐仕家具旗舰店",
    "title": "棕垫天然椰棕床垫儿童硬棕榈家用1.35厚薄1.8m1.5米1.2可定做折叠",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=41233159726&sku_properties=21433:50753460"
  },
  {
    "rank": 219,
    "itemId": "697411560199",
    "shop": "香港海马集团商城企业店",
    "title": "记忆棉乳胶独立弹簧床垫卷包压缩盒子席梦海思马拆洗家用卧室软硬",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=697411560199&sku_properties=21433:50753460"
  },
  {
    "rank": 220,
    "itemId": "833622515666",
    "shop": "麻大师旗舰店",
    "title": "麻大师旗舰店豆芽3.0 席梦思硬床垫天然黄麻护20cm厚垫子卧室家用",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=833622515666&sku_properties=21433:50753460"
  },
  {
    "rank": 221,
    "itemId": "609562319127",
    "shop": "云赞床垫品牌店",
    "title": "护脊腰椎椰棕榈改硬垫子超薄婴儿天然黄麻床垫加硬神器太软变硬板",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=609562319127&sku_properties=21433:50753460"
  },
  {
    "rank": 222,
    "itemId": "688770729508",
    "shop": "源氏木语官方旗舰店",
    "title": "源氏木语零胶水护脊床垫卧室家用弹簧护脊垫子抗菌抑味竹炭棕垫子",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=688770729508&sku_properties=21433:50753460"
  },
  {
    "rank": 223,
    "itemId": "839074566596",
    "shop": "sths舒坦豪氏旗舰店",
    "title": "可拆卸调节0胶水床垫 全拆独立弹簧席梦思软硬适中分体式卧室家用",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=839074566596&sku_properties=21433:50753460"
  },
  {
    "rank": 224,
    "itemId": "751772952995",
    "shop": "麻大师旗舰店",
    "title": "麻大师蚕豆0胶水床垫卧室S型黄麻床垫透气可拆洗羊毛床垫家用硬垫",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=751772952995&sku_properties=21433:50753460"
  },
  {
    "rank": 225,
    "itemId": "715156849802",
    "shop": "栖作官方旗舰店",
    "title": "栖作麦浪床垫乳胶卧室家用独立袋弹簧双人床垫席梦思厚海绵可水洗",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=715156849802&sku_properties=21433:50753460"
  },
  {
    "rank": 226,
    "itemId": "1033255960173",
    "shop": "林氏家居官方旗舰店",
    "title": "金麻林氏家居S型黄麻床垫护脊乳胶弹簧棕垫硬180x200老人家用木业",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=1033255960173&sku_properties=21433:50753460"
  },
  {
    "rank": 227,
    "itemId": "17535831686",
    "shop": "sweetnight甜秘密官方旗舰店",
    "title": "甜秘密可拆洗独立弹簧床垫记忆棉席梦思卧室家用定制乳胶硬垫护脊",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=17535831686&sku_properties=21433:50753460"
  },
  {
    "rank": 228,
    "itemId": "1021369500860",
    "shop": "慕思官方旗舰店",
    "title": "【大白】慕思床垫天然乳胶黄麻独立筒席梦思家用主卧独立筒软垫子",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=1021369500860&sku_properties=21433:50753460"
  },
  {
    "rank": 229,
    "itemId": "1052515247569",
    "shop": "叙造旗舰店",
    "title": "叙造/云下山床垫手工马尾毛0胶水床垫黄麻1.8米双人床垫家用卧室",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=1052515247569&sku_properties=21433:50753460"
  },
  {
    "rank": 230,
    "itemId": "931121829085",
    "shop": "林氏家居官方旗舰店",
    "title": "林氏家居黄麻床垫护脊学生专用家用卧室双人榻榻米薄款10cm硬垫子",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=931121829085&sku_properties=21433:50753460"
  },
  {
    "rank": 231,
    "itemId": "943742495983",
    "shop": "栀眠旗舰店",
    "title": "床垫椰棕垫羊绒天然棕榈硬垫子1.5米1.8儿童黄麻床垫双面护腰脊垫",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=943742495983&sku_properties=21433:50753460"
  },
  {
    "rank": 232,
    "itemId": "703098767139",
    "shop": "雅兰官方旗舰店",
    "title": "【大小姐】雅兰5A级0胶加厚乳胶床垫独立弹簧软硬垫家用席梦思",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=703098767139&sku_properties=21433:50753460"
  },
  {
    "rank": 233,
    "itemId": "769686559596",
    "shop": "顾家家居官方旗舰店",
    "title": "顾家家居天然乳胶椰棕席梦思床垫偏硬垫子0胶弹簧护脊护腰撑腰垫",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=769686559596&sku_properties=21433:50753460"
  },
  {
    "rank": 234,
    "itemId": "891773422566",
    "shop": "佰舒顿BOIRSDOL家具",
    "title": "床垫子180x200独立弹簧1米5高质量家庭用卧室乳胶席梦思加厚20cm",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=891773422566&sku_properties=21433:50753460"
  },
  {
    "rank": 235,
    "itemId": "783167304430",
    "shop": "麻师傅家具旗舰店",
    "title": "麻师傅全拆薄S形天然黄麻床垫1.8米家用10cm儿童老人护脊加硬椰棕",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=783167304430&sku_properties=21433:50753460"
  },
  {
    "rank": 236,
    "itemId": "830411175812",
    "shop": "SMAN森眠旗舰店",
    "title": "森眠[云榻]床垫硬垫子软床垫加硬神器黄麻床垫薄护腰家用软床变硬",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=830411175812&sku_properties=21433:50753460"
  },
  {
    "rank": 237,
    "itemId": "39755395176",
    "shop": "雅兰官方旗舰店",
    "title": "雅兰AAAAA级五区护脊床垫奢华弹簧天然乳胶软酒店家用席梦思宫殿",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=39755395176&sku_properties=21433:50753460"
  },
  {
    "rank": 238,
    "itemId": "1100603421687",
    "shop": "慕思智慧睡眠旗舰店",
    "title": "【经典】慕思智慧睡眠智能床垫电动智能床垫席梦思多功能床垫T11+",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=1100603421687&sku_properties=21433:50753460"
  },
  {
    "rank": 239,
    "itemId": "559960280555",
    "shop": "海德兰床垫品牌店",
    "title": "海德兰天然椰棕榈床垫儿童护腰护脊硬棕垫家用0胶水薄乳胶可定制",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=559960280555&sku_properties=21433:50753460"
  },
  {
    "rank": 240,
    "itemId": "972396987890",
    "shop": "喜临门官方旗舰店",
    "title": "【店播专享】喜临门诺蓝kids青少年儿童独袋弹簧床垫舒脊席梦思",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=972396987890&sku_properties=21433:50753460"
  },
  {
    "rank": 241,
    "itemId": "1045246615425",
    "shop": "御碧园家具旗舰店",
    "title": "弹簧床垫家用席梦思床垫乳胶独立弹簧床垫黄麻棕芯防塌陷加厚床垫",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=1045246615425&sku_properties=21433:50753460"
  },
  {
    "rank": 242,
    "itemId": "616342010591",
    "shop": "金可儿旗舰店",
    "title": "国家补贴 | 金可儿凝胶弹簧乳胶床垫子 软垫五星酒店官方繁星C",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=616342010591&sku_properties=21433:50753460"
  },
  {
    "rank": 243,
    "itemId": "892627413258",
    "shop": "梦百合官方旗舰店",
    "title": "【达人推荐】梦百合朗怡20周年0压记忆棉弹簧床垫家用席梦思",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=892627413258&sku_properties=21433:50753460"
  },
  {
    "rank": 244,
    "itemId": "986243811377",
    "shop": "雅兰官方旗舰店",
    "title": "【有度×净界Pro】雅兰独袋弹簧0胶可拆洗黄麻偏硬护脊床垫席梦思",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=986243811377&sku_properties=21433:50753460"
  },
  {
    "rank": 245,
    "itemId": "921503953938",
    "shop": "喜临门官方旗舰店",
    "title": "【MD1】白骑士典藏 喜临门乳胶弹簧床垫【正面适中 反面偏硬】",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=921503953938&sku_properties=21433:50753460"
  },
  {
    "rank": 246,
    "itemId": "520910503497",
    "shop": "爱舒旗舰店",
    "title": "【政府补贴】爱舒上海之恋席梦思护脊腰椰棕独立弹簧偏硬卧室床垫",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=520910503497&sku_properties=21433:50753460"
  },
  {
    "rank": 247,
    "itemId": "718857128236",
    "shop": "Serta舒达官方旗舰店",
    "title": "Serta/舒达 MIRA COIL弹簧乳胶床垫席梦思双人床国家补贴 舒芙蕾",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=718857128236&sku_properties=21433:50753460"
  },
  {
    "rank": 248,
    "itemId": "528741046742",
    "shop": "nedenkev旗舰店",
    "title": "乳胶床垫家用泰国天然橡胶卧室5cm厚床垫子国补软垫榻榻米定制",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=528741046742&sku_properties=21433:50753460"
  },
  {
    "rank": 249,
    "itemId": "820641438679",
    "shop": "全友家居官方旗舰店",
    "title": "全友家居0胶水儿童专用护脊椰棕床垫卧室家用1米5单人弹簧硬垫子",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=820641438679&sku_properties=21433:50753460"
  },
  {
    "rank": 250,
    "itemId": "1000667446092",
    "shop": "林氏家居官方旗舰店",
    "title": "云氧【门店同款】林氏家居独立弹簧床垫家用双人偏硬护脊垫CDT500",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=1000667446092&sku_properties=21433:50753460"
  },
  {
    "rank": 251,
    "itemId": "715600385027",
    "shop": "佰家新尚床垫企业店",
    "title": "床垫180x200家用卧室独立弹簧乳胶软垫20cm厚1米5租房专用硬椰棕",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=715600385027&sku_properties=21433:50753460"
  },
  {
    "rank": 252,
    "itemId": "540959293008",
    "shop": "慕思官方旗舰店",
    "title": "【双面派】慕思进口乳胶床垫十大名牌席梦思护脊硬垫家用棕垫慕斯",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=540959293008&sku_properties=21433:50753460"
  },
  {
    "rank": 253,
    "itemId": "15290005941",
    "shop": "moonlightfamily旗舰店",
    "title": "月光之家天然黄麻床垫子家用儿童硬薄全拆乳胶椰棕1.8m榻榻米定制",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=15290005941&sku_properties=21433:50753460"
  },
  {
    "rank": 254,
    "itemId": "916999800461",
    "shop": "林芃家品旗舰店",
    "title": "林芃庄生晓梦3代手工马尾毛独立弹簧床垫家用席梦思护脊防螨0胶水",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=916999800461&sku_properties=21433:50753460"
  },
  {
    "rank": 255,
    "itemId": "1082685166214",
    "shop": "喜临门官方旗舰店",
    "title": "【云朗ProS 0胶】喜临门官方家用主卧席梦思偏硬黄麻乳胶弹簧床垫",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=1082685166214&sku_properties=21433:50753460"
  },
  {
    "rank": 256,
    "itemId": "1076054640639",
    "shop": "喜临门官方旗舰店",
    "title": "【净眠M50】喜临门直营同款0胶透气双专利七区乳胶独袋弹簧床垫",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=1076054640639&sku_properties=21433:50753460"
  },
  {
    "rank": 257,
    "itemId": "1089401658298",
    "shop": "Serta舒达官方旗舰店",
    "title": "【达人推荐】Serta/舒达 妙享0胶 家用弹簧床垫可调节睡感护脊",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=1089401658298&sku_properties=21433:50753460"
  },
  {
    "rank": 258,
    "itemId": "679581542842",
    "shop": "棕二叔",
    "title": "棕二叔手工山棕床垫硬椰棕垫天然护脊棕榈儿童榻榻米无胶折叠定制",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=679581542842&sku_properties=21433:50753460"
  },
  {
    "rank": 259,
    "itemId": "1074067117871",
    "shop": "大自然家具官方旗舰店",
    "title": "【门店同款】梦境Z-Classic山棕偏硬床垫护脊透气抗菌防螨席梦思",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=1074067117871&sku_properties=21433:50753460"
  },
  {
    "rank": 260,
    "itemId": "527212547555",
    "shop": "慕思官方旗舰店",
    "title": "【经典版】慕思天然乳胶床垫十大慕斯名牌独立筒弹簧厚硬垫子家用",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=527212547555&sku_properties=21433:50753460"
  },
  {
    "rank": 261,
    "itemId": "898040606679",
    "shop": "梦百合官方旗舰店",
    "title": "梦百合快充薄垫学生宿舍记忆棉床垫租房专用床垫子单人褥子榻榻米",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=898040606679&sku_properties=21433:50753460"
  },
  {
    "rank": 262,
    "itemId": "769486565805",
    "shop": "香港海馬家俱(國際)企业店",
    "title": "真空压缩卷包盒子床垫弹簧乳胶厚20cm席梦思记忆棉家用卧室硬床垫",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=769486565805&sku_properties=21433:50753460"
  },
  {
    "rank": 263,
    "itemId": "572250608782",
    "shop": "金可儿旗舰店",
    "title": "【国家补贴】金可儿弹簧床垫席梦思酒店护脊乳胶床垫 世茂喜来登",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=572250608782&sku_properties=21433:50753460"
  },
  {
    "rank": 264,
    "itemId": "745365351482",
    "shop": "香榭柏兰床垫",
    "title": "S型精细黄麻床垫子硬纯家用婴儿童护脊天然椰棕榈乳胶m榻榻米定制",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=745365351482&sku_properties=21433:50753460"
  },
  {
    "rank": 265,
    "itemId": "1028772146238",
    "shop": "喜临门官方旗舰店",
    "title": "【白骑士Lite+】喜临门A类席梦思三区记忆棉海绵三区独袋弹簧床垫",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=1028772146238&sku_properties=21433:50753460"
  },
  {
    "rank": 266,
    "itemId": "765582900396",
    "shop": "雅兰官方旗舰店",
    "title": "雅兰床垫定制专拍（定制价格为实付到手价）",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=765582900396&sku_properties=21433:50753460"
  },
  {
    "rank": 267,
    "itemId": "708607304937",
    "shop": "芭蕉果旗舰店",
    "title": "芭蕉果三明治pro床垫硬垫家用弹簧加硬护脊护腰0胶可拆洗软硬可调",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=708607304937&sku_properties=21433:50753460"
  },
  {
    "rank": 268,
    "itemId": "35253522719",
    "shop": "穗宝官方旗舰店",
    "title": "【堪培拉】穗宝弹簧1.8米家用成人双人床席梦思防螨护脊1米5床垫",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=35253522719&sku_properties=21433:50753460"
  },
  {
    "rank": 269,
    "itemId": "618321261105",
    "shop": "慕思官方旗舰店",
    "title": "【零压】慕思旗舰店床垫席梦思弹簧垫0压记忆棉软硬慕斯名牌软垫",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=618321261105&sku_properties=21433:50753460"
  },
  {
    "rank": 270,
    "itemId": "1084027620518",
    "shop": "梦百合官方旗舰店",
    "title": "【门店同款】梦百合菲尔-KS124床垫零压记忆棉弹簧家用卧室",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=1084027620518&sku_properties=21433:50753460"
  },
  {
    "rank": 271,
    "itemId": "647659276748",
    "shop": "海马牌旗舰店",
    "title": "海马牌官方旗舰店床垫V-HARD2床垫一面特硬一面适中可定制硬床垫",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=647659276748&sku_properties=21433:50753460"
  },
  {
    "rank": 272,
    "itemId": "628921920766",
    "shop": "棕大叔床垫品牌店",
    "title": "席梦思太软加硬垫3e椰棕硬床垫护脊超薄3cm棕榈垫1.8米榻榻米定做",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=628921920766&sku_properties=21433:50753460"
  },
  {
    "rank": 273,
    "itemId": "25956076042",
    "shop": "moonlightfamily旗舰店",
    "title": "月光之家乳胶床垫超薄款家庭用15cm软硬独立弹簧席梦思10厘米1.8m",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=25956076042&sku_properties=21433:50753460"
  },
  {
    "rank": 274,
    "itemId": "1082678165505",
    "shop": "栖作官方旗舰店",
    "title": "【新品】栖作大师系列黄麻床垫偏硬护脊可拆0胶透气家用卧室双人",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=1082678165505&sku_properties=21433:50753460"
  },
  {
    "rank": 275,
    "itemId": "600561204911",
    "shop": "慕思官方旗舰店",
    "title": "【柔氧睡】慕思旗舰店十大名牌席梦思天然乳胶垫护脊家用弹簧床垫",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=600561204911&sku_properties=21433:50753460"
  },
  {
    "rank": 276,
    "itemId": "1083157855012",
    "shop": "RL皇室品牌乳胶直销店",
    "title": "泰国天然乳胶床垫进口180x200家用高端10cm厚5橡胶学生宿舍薄定制",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=1083157855012&sku_properties=21433:50753460"
  },
  {
    "rank": 277,
    "itemId": "703825777106",
    "shop": "香港海马集团商城企业店",
    "title": "记忆棉盒子独立弹簧床垫家用卧室12/15CM卷包压缩乳胶酒店软薄垫",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=703825777106&sku_properties=21433:50753460"
  },
  {
    "rank": 278,
    "itemId": "1086501789842",
    "shop": "爱舒旗舰店",
    "title": "【乘风】爱舒0胶水3D环绕透气弹簧床垫三层自由调节双人卧室床垫",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=1086501789842&sku_properties=21433:50753460"
  },
  {
    "rank": 279,
    "itemId": "789493172852",
    "shop": "芝华仕官方旗舰店",
    "title": "【爆款乳胶】政府补贴床垫芝华仕弹簧乳胶床垫席梦思卧室厚垫子",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=789493172852&sku_properties=21433:50753460"
  },
  {
    "rank": 280,
    "itemId": "744070442107",
    "shop": "梦百合官方旗舰店",
    "title": "【门店同款】梦百合圆梦零压记忆棉席梦思床垫独立弹簧家用卧室",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=744070442107&sku_properties=21433:50753460"
  },
  {
    "rank": 281,
    "itemId": "1030590656589",
    "shop": "城市爱情家具旗舰店",
    "title": "【大白垫升级2.0】城市爱情0胶黄麻轻音弹簧乳胶软硬两用床垫国补",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=1030590656589&sku_properties=21433:50753460"
  },
  {
    "rank": 282,
    "itemId": "972391255888",
    "shop": "喜临门官方旗舰店",
    "title": "【店播专享】喜临门工学Fit床垫舒脊独袋弹簧黄麻乳胶床垫H",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=972391255888&sku_properties=21433:50753460"
  },
  {
    "rank": 283,
    "itemId": "969996685431",
    "shop": "Royal vip泰国乳胶总部",
    "title": "泰国进口乳胶床垫学生宿舍定制单人10cm厚5全正品薄垫软1.8m家用",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=969996685431&sku_properties=21433:50753460"
  },
  {
    "rank": 284,
    "itemId": "923046346663",
    "shop": "Serta舒达官方旗舰店",
    "title": "【门店同款】Serta/舒达E100智能床电动床双人零重力语音遥控床垫",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=923046346663&sku_properties=21433:50753460"
  },
  {
    "rank": 285,
    "itemId": "1084443689186",
    "shop": "zomani旗舰店",
    "title": "左曼尼三明治cpro护脊床垫家用硬垫子可拆0胶水黄麻硅胶弹簧床垫",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=1084443689186&sku_properties=21433:50753460"
  },
  {
    "rank": 286,
    "itemId": "1078539337567",
    "shop": "喜临门官方旗舰店",
    "title": "【三丽鸥官方授权】喜临门工学HelloKitty联名记忆棉0胶弹簧床垫",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=1078539337567&sku_properties=21433:50753460"
  },
  {
    "rank": 287,
    "itemId": "787775701579",
    "shop": "金可儿旗舰店",
    "title": "金可儿偏硬弹簧乳胶床垫家用主卧国家补贴硬垫官方护脊侠3.0AIR-S",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=787775701579&sku_properties=21433:50753460"
  },
  {
    "rank": 288,
    "itemId": "601825752073",
    "shop": "香港海马家具国际集团有限公司",
    "title": "补贴15%禧海马泰国乳胶床垫进口十大官方天然橡胶软垫家用学生宿",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=601825752073&sku_properties=21433:50753460"
  },
  {
    "rank": 289,
    "itemId": "606697058294",
    "shop": "全友旗舰店",
    "title": "全友家居卧室家用椰岛垫180x200弹簧硬棕床垫护脊席梦思乳胶床垫",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=606697058294&sku_properties=21433:50753460"
  },
  {
    "rank": 290,
    "itemId": "1031482994207",
    "shop": "海马集盒官方店",
    "title": "国家补贴五星级酒店床垫希尔顿专用乳胶独立弹簧压缩家用超软加厚",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=1031482994207&sku_properties=21433:50753460"
  },
  {
    "rank": 291,
    "itemId": "523212494530",
    "shop": "全友家居官方旗舰店",
    "title": "全友家居0胶水棕垫天然椰棕床垫硬垫子卧室家用榻榻米床垫180x200",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=523212494530&sku_properties=21433:50753460"
  },
  {
    "rank": 292,
    "itemId": "983057419951",
    "shop": "慕思智慧睡眠旗舰店",
    "title": "鸿蒙智选慕思多功能电动床慕斯静音智能床垫睡魔方华为赋能新体验",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=983057419951&sku_properties=21433:50753460"
  },
  {
    "rank": 293,
    "itemId": "707347627185",
    "shop": "栖作官方旗舰店",
    "title": "栖作大师系列黄麻床垫0胶水弹簧可拆洗偏硬护脊家用卧室双人透气",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=707347627185&sku_properties=21433:50753460"
  },
  {
    "rank": 294,
    "itemId": "691510768993",
    "shop": "睡眠骑士床垫官方店",
    "title": "睡眠骑士乳胶床垫五星级酒店薄款独立弹簧10cm席梦思15cm家用公分",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=691510768993&sku_properties=21433:50753460"
  },
  {
    "rank": 295,
    "itemId": "529712183806",
    "shop": "三足鸟品牌家居自营",
    "title": "三足鸟海绵床垫家用加厚高密度硬垫租房学生宿舍记忆棉软垫褥子",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=529712183806&sku_properties=21433:50753460"
  },
  {
    "rank": 296,
    "itemId": "972389303054",
    "shop": "喜临门官方旗舰店",
    "title": "【店播专享】喜临门白骑士喜礼床垫黄麻乳胶七区独袋弹簧席梦思H",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=972389303054&sku_properties=21433:50753460"
  },
  {
    "rank": 297,
    "itemId": "689332623631",
    "shop": "源氏木语官方旗舰店",
    "title": "源氏木语椰棕抗菌0胶水床垫乳胶透气垫子家用环保竹炭棕可可薄垫",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=689332623631&sku_properties=21433:50753460"
  },
  {
    "rank": 298,
    "itemId": "1048436050589",
    "shop": "喜临门官方旗舰店",
    "title": "喜临门官方A类厚席梦思偏硬垫乳胶黄麻弹簧床垫塔利亚新款",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=1048436050589&sku_properties=21433:50753460"
  },
  {
    "rank": 299,
    "itemId": "618622727293",
    "shop": "全友家居官方旗舰店",
    "title": "全友家居进口乳胶床垫卧室软硬适中双人椰棕席梦思180x200床垫子",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=618622727293&sku_properties=21433:50753460"
  },
  {
    "rank": 300,
    "itemId": "752186069375",
    "shop": "Shimes品牌商城",
    "title": "独立弹簧记忆棉压缩卷包盒子软垫卧室家用五星级酒店加厚床垫1.8",
    "url": "https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=752186069375&sku_properties=21433:50753460"
  }
];

    let taskState = null;
    try {
        const raw = sessionStorage.getItem(STORAGE_KEY);
        if (raw) taskState = JSON.parse(raw);
    } catch (e) {}

    if (!taskState || !taskState.running) {
        const ok = confirm(`🚀 准备启动天猫最新 30 天市场 TOP 300 床垫 1.8米全量 SKU 自动巡航采集？\n• 共计目标：${ALL_TARGETS.length} 款市场前 300 强床垫\n• 规格锁定：1800mm*2000mm\n• 采集项：每个 SKU 款式名称、优惠前原价、平台加补后到手价\n\n点击【确定】立即开始自动巡航采集！`);
        if (!ok) return;

        taskState = {
            running: true,
            currentIndex: 0,
            results: []
        };
        sessionStorage.setItem(STORAGE_KEY, JSON.stringify(taskState));
    }

    const sleep = ms => new Promise(r => setTimeout(r, ms));
    const curIdx = taskState.currentIndex;
    const total = ALL_TARGETS.length;

    let hud = document.getElementById('market-300-autopilot-hud');
    if (hud) hud.remove();
    hud = document.createElement('div');
    hud.id = 'market-300-autopilot-hud';
    hud.style.cssText = `
        position: fixed; top: 20px; right: 20px; z-index: 999999999;
        background: rgba(15, 23, 42, 0.95); color: #fff; padding: 18px 22px;
        border-radius: 12px; box-shadow: 0 15px 45px rgba(0,0,0,0.7);
        border: 1px solid rgba(56, 189, 248, 0.7); font-family: sans-serif;
        min-width: 380px; backdrop-filter: blur(10px);
    `;
    hud.innerHTML = `
        <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 8px;">
            <b style="font-size: 15px; color: #38bdf8;">🏷️ 市场300款 1.8m SKU 巡航采集</b>
            <span style="font-size: 13px; color: #34d399; font-weight: bold;">${curIdx + 1} / ${total}</span>
        </div>
        <div style="height: 6px; background: rgba(255,255,255,0.1); border-radius: 3px; overflow: hidden; margin-bottom: 10px;">
            <div style="width: ${Math.round(((curIdx + 1) / total) * 100)}%; height: 100%; background: linear-gradient(90deg, #38bdf8, #34d399);"></div>
        </div>
        <div style="font-size: 12px; color: #cbd5e1; margin-bottom: 4px;" id="hud-status">正在分析当前商品 SKU 与到手价...</div>
        <div style="font-size: 11px; color: #94a3b8; white-space: nowrap; overflow: hidden; text-overflow: ellipsis;">#${ALL_TARGETS[curIdx] ? ALL_TARGETS[curIdx].rank : ''} [${ALL_TARGETS[curIdx] ? ALL_TARGETS[curIdx].shop : ''}] ${ALL_TARGETS[curIdx] ? ALL_TARGETS[curIdx].title : ''}</div>
        <div style="display: flex; gap: 8px; margin-top: 10px;">
            <button id="btn-stop-mkt-task" style="background: #ef4444; color: #fff; border: none; padding: 5px 12px; border-radius: 4px; font-size: 11px; cursor: pointer;">⏹️ 暂停任务并导出已有数据</button>
        </div>
    `;
    document.body.appendChild(hud);

    function readPagePrices() {
        let bannerPrice = null;
        let origPrice = null;
        let isStart = false;

        const allSpans = Array.from(document.querySelectorAll('span, div, b, strong, em, p'));
        for (const el of allSpans) {
            if (el.children.length === 0 && el.innerText) {
                const t = el.innerText.trim();
                if (t.includes('平台加补后') || t.includes('补贴到手') || t.includes('券后') || t.includes('到手价')) {
                    let p = el.parentElement;
                    for (let k = 0; k < 5 && p; k++) {
                        const m = p.innerText.match(/(?:平台加补后|补贴到手价|预估到手价|券后到手价|券后价|到手价)[^\d]*¥?\s*([\d\.]+)\s*(起)?/);
                        if (m) {
                            bannerPrice = parseFloat(m[1]);
                            if (m[2] === '起' || p.innerText.includes('起')) isStart = true;
                            break;
                        }
                        p = p.parentElement;
                    }
                }
                if (t.includes('优惠前') || t.includes('原价') || t.includes('吊牌价')) {
                    let p = el.parentElement;
                    for (let k = 0; k < 5 && p; k++) {
                        const m = p.innerText.match(/(?:优惠前|原价|吊牌价)[^\d]*¥?\s*([\d\.]+)/);
                        if (m) {
                            origPrice = parseFloat(m[1]);
                            break;
                        }
                        p = p.parentElement;
                    }
                }
            }
            if (bannerPrice && origPrice) break;
        }

        if (!bannerPrice) {
            const bigPrice = document.querySelector('[class*="bannerPrice"], [class*="priceText"], [class*="highlightPrice"], [class*="PromotionPrice"], [class*="promoPrice"]');
            if (bigPrice && bigPrice.innerText) {
                const m = bigPrice.innerText.match(/([\d\.]+)/);
                if (m) bannerPrice = parseFloat(m[1]);
            }
        }

        return { bannerPrice, origPrice, isStart };
    }

    function finishAndDownload(results) {
        const jsonStr = JSON.stringify({
            meta: {
                title: '天猫市场TOP300床垫1800mm*2000mm全量SKU到手价数据库',
                total_target_count: ALL_TARGETS.length,
                completed_count: results.length,
                spec: '1800mm*2000mm',
                tag: '平台加补后',
                updated_at: new Date().toISOString()
            },
            products: results
        }, null, 2);

        // 下载 JSON
        const blobJson = new Blob([jsonStr], { type: 'application/json;charset=utf-8;' });
        const urlJson = URL.createObjectURL(blobJson);
        const aJson = document.createElement('a');
        aJson.href = urlJson;
        aJson.download = `market_mattress_300_18m_skus_${new Date().toISOString().slice(0, 10)}.json`;
        document.body.appendChild(aJson);
        aJson.click();
        document.body.removeChild(aJson);
        URL.revokeObjectURL(urlJson);

        // 下载 CSV
        const csvRows = ['排名,商品ID,所属店铺,商品标题,1.8米起步最低价(元),SKU款型名称,平台加补后到手价(元),优惠前原价(元),价格标签,1.8米直达链接'];
        for (const item of results) {
            for (const s of (item.skus || [])) {
                const row = [
                    item.rank,
                    item.itemId,
                    `"${(item.shop || '').replace(/"/g, '""')}"`,
                    `"${(item.title || '').replace(/"/g, '""')}"`,
                    item.min_price || '',
                    `"${(s.name || '').replace(/"/g, '""')}"`,
                    s.price || '',
                    s.orig || '',
                    `"${(s.tag || '平台加补后').replace(/"/g, '""')}"`,
                    `"${(item.link || '').replace(/"/g, '""')}"`
                ];
                csvRows.push(row.join(','));
            }
        }
        const blobCsv = new Blob([csvRows.join('\r\n')], { type: 'text/csv;charset=utf-8;' });
        const urlCsv = URL.createObjectURL(blobCsv);
        const aCsv = document.createElement('a');
        aCsv.href = urlCsv;
        aCsv.download = `market_mattress_300_18m_skus_${new Date().toISOString().slice(0, 10)}.csv`;
        document.body.appendChild(aCsv);
        aCsv.click();
        document.body.removeChild(aCsv);
        URL.revokeObjectURL(urlCsv);

        alert(`🎉 恭喜！已完成采集，累计提取 ${results.length} 款床垫全量 1.8m SKU！\n数据已自动下载为 JSON 与 CSV 文件！`);
    }

    document.getElementById('btn-stop-mkt-task').onclick = () => {
        finishAndDownload(taskState.results);
        sessionStorage.removeItem(STORAGE_KEY);
        hud.remove();
    };

    await sleep(1500);

    const currentTarget = ALL_TARGETS[curIdx];
    
    // 锁定 1800mm*2000mm 尺寸
    const allGroups = Array.from(document.querySelectorAll('div[class*="skuItem--"], [class*="sku-item"], [class*="propItem"]'));
    let sizeGroup = null;
    let colorGroup = null;
    for (const g of allGroups) {
        const header = (g.innerText || '').slice(0, 40);
        if (header.includes('尺寸') || header.includes('规格') || header.includes('长*宽')) {
            sizeGroup = g;
        } else if (header.includes('颜色分类') || header.includes('款式') || (!header.includes('尺寸') && !header.includes('规格') && !header.includes('1800'))) {
            if (!colorGroup) colorGroup = g;
        }
    }

    if (sizeGroup) {
        const sizeBtns = Array.from(sizeGroup.querySelectorAll('div[class*="valueItem--"], button, [role="radio"]'));
        const btn18m = sizeBtns.find(b => {
            const txt = (b.innerText || '').toLowerCase();
            return (txt.includes('1800') && txt.includes('2000')) ||
                   (txt.includes('1.8') && (txt.includes('2.0') || txt.includes('2米') || txt.includes('床') || txt.includes('双人'))) ||
                   (txt.includes('180') && txt.includes('200'));
        });
        if (btn18m) {
            const cls = btn18m.className || '';
            const isSelected = cls.includes('isSelected--') || cls.includes('selected') || btn18m.getAttribute('aria-checked') === 'true';
            if (!isSelected && !cls.includes('isDisabled--')) {
                btn18m.click();
                await sleep(100);
            }
        }
    }

    const initialPrice = readPagePrices();
    const skus = [];

    if (colorGroup) {
        const allValueItems = Array.from(colorGroup.querySelectorAll('div[class*="valueItem--"], button, [role="radio"]'));
        const validItems = allValueItems.filter(el => {
            const cls = el.className || '';
            if (cls.includes('isDisabled--') || el.hasAttribute('disabled')) return false;
            const txt = (el.innerText || '').trim();
            if (txt.includes('*') || txt.includes('mm') || txt.includes('米') || txt.includes('1800') || txt.includes('1500') || txt.includes('1200') || txt.includes('2000*2200')) return false;
            if (txt.includes('系列：') || txt.includes('系列:') || txt.includes('切换大图') || txt.includes('更多') || txt.includes('加入购物车') || txt.includes('立即购买')) return false;
            if (txt.length < 2) return false;
            return true;
        });

        for (const item of validItems) {
            const skuName = (item.innerText || '').replace(/\s+/g, ' ').trim();
            try {
                item.click();
                await sleep(80);
            } catch (e) {}
            const curP = readPagePrices();
            skus.push({
                name: skuName,
                price: curP.bannerPrice || initialPrice.bannerPrice,
                orig: curP.origPrice || initialPrice.origPrice,
                isStart: curP.isStart,
                tag: '平台加补后'
            });
        }
    }

    if (skus.length === 0 && initialPrice.bannerPrice) {
        skus.push({
            name: '1800mm*2000mm 标准配置款',
            price: initialPrice.bannerPrice,
            orig: initialPrice.origPrice,
            isStart: initialPrice.isStart,
            tag: '平台加补后'
        });
    }

    const validP = skus.map(s => s.price).filter(p => typeof p === 'number' && !isNaN(p) && p > 0);
    const minPrice = validP.length > 0 ? Math.min(...validP) : (initialPrice.bannerPrice || null);
    const maxPrice = validP.length > 0 ? Math.max(...validP) : (initialPrice.bannerPrice || null);
    validP.sort((a, b) => a - b);
    const medianPrice = validP.length > 0 ? validP[Math.floor(validP.length / 2)] : minPrice;
    const meanPrice = validP.length > 0 ? parseFloat((validP.reduce((a, b) => a + b, 0) / validP.length).toFixed(2)) : minPrice;

    const itemRecord = {
        rank: currentTarget.rank,
        itemId: currentTarget.itemId,
        shop: currentTarget.shop,
        title: currentTarget.title,
        link: `https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id=${currentTarget.itemId}`,
        min_price: minPrice,
        max_price: maxPrice,
        median_price: medianPrice,
        mean_price: meanPrice,
        sku_count: skus.length,
        skus: skus
    };

    taskState.results.push(itemRecord);
    console.log(`✅ [${curIdx + 1}/${total}] 采集完成:`, itemRecord);

    if (curIdx + 1 >= total) {
        finishAndDownload(taskState.results);
        sessionStorage.removeItem(STORAGE_KEY);
        hud.remove();
        return;
    }

    taskState.currentIndex = curIdx + 1;
    sessionStorage.setItem(STORAGE_KEY, JSON.stringify(taskState));

    const nextItem = ALL_TARGETS[taskState.currentIndex];
    const nextUrl = nextItem.url;
    document.getElementById('hud-status').innerText = `准备跳转第 ${curIdx + 2}/${total} 款: #${nextItem.rank} ${nextItem.title.slice(0, 16)}...`;
    
    await sleep(600);
    window.location.href = nextUrl;
})();
