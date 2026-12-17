# -*- coding: utf-8 -*-
"""
=============================================================================
2026-12-07 最新30天市场 TOP 300 床垫汇总、逐 SKU 涨跌价对比与交互分析大屏构建器
=============================================================================
核心功能：
1. 读取最新采集的 2026-12-07 TOP 300 1800mm*2000mm 全量 SKU 到手价；
2. 自动匹配上期（2026-10-26 9月榜单）及更早历史快照中的同商品同 SKU 价格；
3. 为每一个 SKU 精准计算：上期价、本期价、涨跌金额、涨跌幅(%)、变动标签（涨价/降价/持平/新增SKU/新晋上榜）；
4. 修复历史按 rank 错配主图与 OCR 的问题，严格按 itemId 精确匹配；
5. 导出：
   - sku_price_comparison_20261207.csv / .json（逐 SKU 涨跌价明细报告）
   - market_company_combined_analysis.json / .csv（最新融合主库）
   - index.html 与 床垫300款排名与SKU价格交互分析大屏.html（内嵌逐 SKU 涨跌展示与一键筛选）
=============================================================================
"""
import os
import sys
if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')
import json
import re
import csv
import glob
import time
from difflib import SequenceMatcher

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MKT_SKU_FILE = os.path.join(BASE_DIR, "market_mattress_300_18m_skus.json")
MKT_CATALOG_FILE = os.path.join(BASE_DIR, "market_top300_products_catalog.json")
MKT_CATEGORY_FILE = os.path.join(BASE_DIR, "market_300_categories.json")
COMP_FILE = os.path.join(BASE_DIR, "company_mattress_full_integrated_analysis.json")
MAIN_IMAGE_FILE = os.path.join(BASE_DIR, "main_images_full_analysis.json")
MAIN_IMAGE_LATEST_FILE = os.path.join(BASE_DIR, "main_images_full_analysis_20261207.json")
OLD_SEP20_FILE = os.path.join(BASE_DIR, "claude_deep_analysis", "dataset.json")

OUT_COMBINED_JSON = os.path.join(BASE_DIR, "market_company_combined_analysis.json")
OUT_COMBINED_CSV = os.path.join(BASE_DIR, "market_company_combined_analysis.csv")
OUT_DIFF_JSON = os.path.join(BASE_DIR, "sku_price_comparison_20261207.json")
OUT_DIFF_CSV = os.path.join(BASE_DIR, "sku_price_comparison_20261207.csv")

INDEX_HTML = os.path.join(BASE_DIR, "index.html")
DASHBOARD_HTML = os.path.join(BASE_DIR, "床垫300款排名与SKU价格交互分析大屏.html")


def extract_height(sku_name, title=''):
    s_text = sku_name or ''
    matches = re.findall(r'(\d+(?:\.\d+)?)\s*(?:cm|CM|厘米|公分|厚)', s_text)
    if matches:
        valid_nums = [float(x) for x in matches if 2 <= float(x) <= 55]
        if valid_nums:
            h = max(valid_nums)
            return int(h) if h.is_integer() else h
    m2 = re.findall(r'(?:厚度|厚|高|总高)\s*[:：]?\s*(\d+(?:\.\d+)?)', s_text)
    if m2:
        valid_nums = [float(x) for x in m2 if 2 <= float(x) <= 55]
        if valid_nums:
            h = max(valid_nums)
            return int(h) if h.is_integer() else h

    t_text = title or ''
    t_matches = re.findall(r'(\d+(?:\.\d+)?)\s*(?:cm|CM|厘米|公分|厚)', t_text)
    if t_matches:
        valid_nums = [float(x) for x in t_matches if 2 <= float(x) <= 55]
        if valid_nums:
            h = max(valid_nums)
            return int(h) if h.is_integer() else h
    return None


def synthesize_selling_points(title, keywords):
    text = (title + " " + (keywords or "")).lower()
    sp = []
    if "乳胶" in text: sp.append("天然乳胶")
    if "黄麻" in text: sp.append("环保黄麻")
    elif "椰棕" in text or "棕" in text: sp.append("环保椰棕")
    if "弹簧" in text or "独立袋" in text or "席梦思" in text: sp.append("独立袋装弹簧")
    if "护脊" in text or "护腰" in text or "偏硬" in text or "加硬" in text: sp.append("护脊偏硬支撑")
    if "记忆棉" in text: sp.append("释压记忆棉")
    if "可拆" in text: sp.append("整垫0胶可拆洗")
    if "智能" in text or "电动" in text or "气囊" in text: sp.append("AI智能电动调节")
    if "儿童" in text or "学生" in text or "宿舍" in text: sp.append("青少年儿童适用")
    if "酒店" in text or "希尔顿" in text or "五星" in text: sp.append("五星级酒店睡感")
    if not sp: sp = ["高质价比爆款"]
    return sp[:3]


def synthesize_marketing_text(title, keywords, shop):
    text = (title + " " + (keywords or "") + " " + shop).lower()
    mt = []
    if "补贴" in text or "国补" in text: mt.append("平台/政府大额补贴")
    if "官方" in text or "旗舰" in text: mt.append("官方正品权威背书")
    if "爆款" in text or "热销" in text or "第1" in text or "第一" in text: mt.append("热销爆款背书")
    if "试睡" in text: mt.append("免费试睡保障")
    if "0胶" in text or "零胶" in text or "环保" in text: mt.append("0胶水环保健康")
    if not mt: mt = ["官方正品背书", "热销优选品质"]
    return mt


def norm_sku_name(name):
    s = (name or "").strip().lower()
    s = re.sub(r'\s+', '', s)
    s = s.replace('（', '(').replace('）', ')').replace('【', '[').replace('】', ']')
    s = s.replace('丨', '|').replace('▪', '').replace('·', '').replace('•', '')
    return s


def strip_promo_noise(name):
    s = norm_sku_name(name)
    for noise in ['店长主推', '门店热销款', '热销爆款', '主推款', '主推升级款', '爆款推荐', '新品', '热卖', '限时特惠']:
        s = s.replace(noise, '')
    return s


def load_historical_baselines():
    """
    按时间倒序加载历史基准 SKU 库：
    1. 最新一期备份（2026-10-26 采集的 9 月大盘数据，由 --reset 自动备份为 backup_20261207_*.json）
    2. 2026-10-26 早前备份（2026-09-27 期）
    3. claude_deep_analysis/dataset.json（2026-09-20 期）
    """
    baselines = []

    backups = sorted(
        glob.glob(os.path.join(BASE_DIR, "market_mattress_300_18m_skus_backup_*.json")),
        key=lambda p: os.path.getmtime(p),
        reverse=True
    )
    for bpath in backups:
        try:
            with open(bpath, "r", encoding="utf-8") as f:
                bd = json.load(f)
            prods = bd.get("products", [])
            if not prods:
                continue
            updated_at = bd.get("meta", {}).get("updated_at", "")
            label = updated_at[:10] if updated_at else os.path.basename(bpath)
            prod_map = {}
            for p in prods:
                iid = str(p.get("itemId", "")).strip()
                if iid:
                    prod_map[iid] = p
            baselines.append({
                "label": label,
                "source_file": os.path.basename(bpath),
                "products": prod_map
            })
        except Exception as e:
            print(f"⚠️ 读取历史备份失败 {bpath}: {e}")

    if os.path.exists(OLD_SEP20_FILE):
        try:
            with open(OLD_SEP20_FILE, "r", encoding="utf-8") as f:
                od = json.load(f)
            prod_map = {}
            for p in od.get("products", []):
                m = re.search(r'id=(\d+)', p.get('link', ''))
                if m:
                    prod_map[m.group(1)] = p
            if prod_map:
                baselines.append({
                    "label": "2026-09-20",
                    "source_file": "claude_deep_analysis/dataset.json",
                    "products": prod_map
                })
        except Exception as e:
            print(f"⚠️ 读取 2026-09-20 历史数据失败: {e}")

    return baselines


def match_prev_sku(cur_sku_name, cur_sku_count, prev_skus):
    """在历史 SKU 列表中匹配当前 SKU，返回 (matched_prev_sku, match_method)"""
    if not prev_skus:
        return None, None

    cur_norm = norm_sku_name(cur_sku_name)
    # 1. 精确规范化匹配
    for ps in prev_skus:
        if norm_sku_name(ps.get("name", "")) == cur_norm:
            return ps, "exact"

    # 2. 去除促销修饰词后精确匹配
    cur_clean = strip_promo_noise(cur_sku_name)
    if cur_clean:
        for ps in prev_skus:
            if strip_promo_noise(ps.get("name", "")) == cur_clean:
                return ps, "clean_exact"

    # 3. 单规格兜底
    if cur_sku_count == 1 and len(prev_skus) == 1:
        return prev_skus[0], "single_spec"

    # 4. 高相似度模糊匹配（防止商家微调文案如加减“升级/爆款”字样导致漏匹配）
    best_ps = None
    best_ratio = 0.0
    for ps in prev_skus:
        p_clean = strip_promo_noise(ps.get("name", ""))
        if not p_clean or not cur_clean:
            continue
        ratio = SequenceMatcher(None, cur_clean, p_clean).ratio()
        if ratio > best_ratio:
            best_ratio = ratio
            best_ps = ps
    if best_ps is not None and best_ratio >= 0.78:
        return best_ps, f"fuzzy({best_ratio:.2f})"

    return None, None


def fmt_money(val):
    if val is None:
        return ""
    if float(val).is_integer():
        return str(int(val))
    return f"{val:.2f}".rstrip('0').rstrip('.')


def main():
    print("=" * 72)
    print("🚀 [1/5] 载入 2026-12-07 最新采集数据与历史基准库...")
    print("=" * 72)

    with open(MKT_SKU_FILE, "r", encoding="utf-8") as f:
        mkt_sku_data = json.load(f)
    with open(MKT_CATALOG_FILE, "r", encoding="utf-8") as f:
        mkt_cat_data = json.load(f)

    baselines = load_historical_baselines()
    if not baselines:
        print("⚠️ 警告：未找到任何历史基准数据文件！")
    else:
        for idx, b in enumerate(baselines):
            print(f"  - 历史基准 #{idx+1}: [{b['label']}] ({b['source_file']}, 共 {len(b['products'])} 款)")

    primary_baseline_label = baselines[0]["label"] if baselines else "无历史基准"

    # 建立自营店铺与自营商品清单
    comp_shops = set()
    comp_item_map = {}
    if os.path.exists(COMP_FILE):
        with open(COMP_FILE, "r", encoding="utf-8") as f:
            comp_d = json.load(f)
            for p in comp_d.get("products", []):
                sh = p.get("shop", "").strip()
                if sh:
                    comp_shops.add(sh)
                iid = str(p.get("itemId", "")).strip()
                if iid:
                    comp_item_map[iid] = p

    comp_shops.update([
        "睡眠骑士床垫官方店", "睡眠骑士床垫企业店", "moonlightfamily旗舰店",
        "铂马仕旗舰店", "yarges悠梦思旗舰店", "麻师傅家具旗舰店",
        "麻师傅诺隆专卖店", "麻师傅舒梦专卖店", "派乐熊旗舰店",
        "派乐熊儿童床垫品牌店", "PARELER BEAR旗舰店", "甜蜜睡眠旗舰店",
        "rozo家具旗舰店", "品味布帆家居旗舰店", "CEFALU旗舰店",
        "布莱轩尼旗舰店", "凯菲露家具旗舰店", "棕葆王国品牌店",
        "优群家居正品商城", "梦织葆家居品牌店", "佛山享睡床垫品牌店"
    ])

    # 按 itemId 建立最新真实主图 RapidOCR 映射（优先使用 2026-12-07 真实主图全量解析库，绝不按 rank 错配！）
    ocr_by_item = {}
    if os.path.exists(MAIN_IMAGE_LATEST_FILE):
        try:
            with open(MAIN_IMAGE_LATEST_FILE, "r", encoding="utf-8") as f:
                latest_img_db = json.load(f)
            for iid, v in (latest_img_db.get("items") or {}).items():
                ocr_by_item[str(iid)] = {
                    "ocr_real": True,
                    "ocr_raw": v.get("ocr_raw", ""),
                    "ocr_lines": v.get("ocr_lines", []),
                    "primary_selling_points": v.get("primary_selling_points", []),
                    "secondary_selling_points": v.get("secondary_selling_points", []),
                    "selling_points": v.get("selling_points", []),
                    "primary_marketing_text": v.get("primary_marketing_text", []),
                    "secondary_marketing_text": v.get("secondary_marketing_text", []),
                    "marketing_text": v.get("marketing_text", []),
                    "tag_evidence": v.get("tag_evidence", {}),
                    "visual_format": v.get("visual_format", []),
                    "price_analysis": v.get("price_analysis", {})
                }
            print(f"  - 已载入 2026-12-07 最新真实主图 OCR 解析库: {len(ocr_by_item)} 款 ({os.path.basename(MAIN_IMAGE_LATEST_FILE)})")
        except Exception as e:
            print(f"  ⚠️ 读取最新主图 OCR 库失败: {e}")

    if not ocr_by_item and os.path.exists(OLD_SEP20_FILE):
        try:
            with open(OLD_SEP20_FILE, "r", encoding="utf-8") as f:
                od = json.load(f)
            for p in od.get("products", []):
                m = re.search(r'id=(\d+)', p.get('link', ''))
                if m and p.get("ocr_raw"):
                    ocr_by_item[m.group(1)] = {
                        "ocr_raw": p.get("ocr_raw", ""),
                        "ocr_lines": p.get("ocr_lines", []),
                        "selling_points": p.get("selling_points", []),
                        "marketing_text": p.get("marketing_text", []),
                        "visual_format": p.get("visual_format", []),
                        "price_analysis": p.get("price_analysis", {})
                    }
        except Exception:
            pass

    cat_map = {str(p["itemId"]): p for p in mkt_cat_data.get("products", [])}
    sku_by_item = {str(p["itemId"]): p for p in mkt_sku_data.get("products", [])}

    # 读取商品一/二/三级（叶子）类目库
    category_by_item = {}
    if os.path.exists(MKT_CATEGORY_FILE):
        try:
            with open(MKT_CATEGORY_FILE, "r", encoding="utf-8") as f:
                cat_db = json.load(f)
            for c in cat_db.get("products", []):
                ciid = str(c.get("itemId", "")).strip()
                if ciid:
                    category_by_item[ciid] = c
            print(f"  - 已载入商品一二三级类目库: {len(category_by_item)} 款 ({os.path.basename(MKT_CATEGORY_FILE)})")
        except Exception as e:
            print(f"  ⚠️ 读取类目库失败: {e}")

    # 按最新目录排名 1..300 排序
    ordered_catalog = sorted(mkt_cat_data.get("products", []), key=lambda x: x.get("rank", 999))

    print("\n🚀 [2/5] 执行逐商品、逐 SKU 历史价格对比计算...")
    processed_products = []
    main_image_data_dict = {}
    sku_diff_rows = []

    company_count = 0
    competitor_count = 0

    # 全局涨跌统计
    stat_up_skus = 0
    stat_down_skus = 0
    stat_same_skus = 0
    stat_new_skus = 0
    stat_new_prod_skus = 0
    up_diffs = []
    up_pcts = []
    down_diffs = []
    down_pcts = []
    prods_with_up = 0
    prods_with_down = 0
    prods_matched_prev = 0

    for cat_p in ordered_catalog:
        rank = cat_p.get("rank")
        item_id = str(cat_p.get("itemId"))
        p = sku_by_item.get(item_id, {})
        cat_p = cat_p
        shop = (cat_p.get("shop") or p.get("shop") or "").strip()
        title = (cat_p.get("title") or p.get("title") or "").strip()
        cinfo = category_by_item.get(item_id, {})
        root_cat_id = cinfo.get("root_category_id") or p.get("root_category_id") or ""
        root_cat_name = cinfo.get("root_category_name") or p.get("root_category_name") or ""
        parent_cat_id = cinfo.get("parent_category_id") or p.get("parent_category_id") or ""
        parent_cat_name = cinfo.get("parent_category_name") or p.get("parent_category_name") or ""
        leaf_cat_id = cinfo.get("leaf_category_id") or p.get("leaf_category_id") or ""
        leaf_cat_name = cinfo.get("leaf_category_name") or p.get("leaf_category_name") or "未分类"
        cat_path = cinfo.get("category_path") or p.get("category_path") or ""

        is_my_company = (shop in comp_shops) or (item_id in comp_item_map)
        if is_my_company:
            company_count += 1
            source_type = "company"
            source_name = "我方自营"
            source_badge = "🏢 我方在榜自营"
        else:
            competitor_count += 1
            source_type = "competitor"
            source_name = "市场竞品"
            source_badge = "🌐 市场竞品"

        # 查找该商品在历史基准中的最近记录
        prev_prod = None
        prev_period_label = None
        for b in baselines:
            if item_id in b["products"]:
                prev_prod = b["products"][item_id]
                prev_period_label = b["label"]
                break

        if prev_prod is not None:
            prods_matched_prev += 1
        prev_skus = prev_prod.get("skus", []) if prev_prod else []
        prev_rank = prev_prod.get("rank") if prev_prod else None

        raw_skus = p.get("skus", [])
        skus = []
        p_up = 0
        p_down = 0
        p_same = 0
        p_new = 0

        for s in raw_skus:
            s_name = s.get("name", "")
            h = s.get("height")
            if h is None:
                h = extract_height(s_name, title)
            price = round(float(s.get("price")), 2) if s.get("price") not in (None, "", 0) else 0.0
            orig = round(float(s["orig"]), 2) if s.get("orig") not in (None, "", 0) else None

            prev_price = None
            price_diff = None
            price_diff_pct = None
            price_trend = "new_product"
            price_trend_label = "✨ 新晋上榜"
            match_method = None
            matched_prev_name = ""

            if prev_prod is None:
                stat_new_prod_skus += 1
                p_new += 1
            else:
                matched_ps, match_method = match_prev_sku(s_name, len(raw_skus), prev_skus)
                if matched_ps and matched_ps.get("price") not in (None, "", 0):
                    prev_price = round(float(matched_ps["price"]), 2)
                    matched_prev_name = matched_ps.get("name", "")
                    if price > 0 and prev_price > 0:
                        price_diff = round(price - prev_price, 2)
                        price_diff_pct = round((price_diff / prev_price) * 100, 1)
                        if abs(price_diff) < 0.01:
                            price_trend = "same"
                            price_trend_label = "➖ 持平"
                            stat_same_skus += 1
                            p_same += 1
                        elif price_diff > 0:
                            price_trend = "up"
                            price_trend_label = f"📈 涨价 +￥{fmt_money(price_diff)} (+{price_diff_pct:.1f}%)"
                            stat_up_skus += 1
                            p_up += 1
                            up_diffs.append(price_diff)
                            up_pcts.append(price_diff_pct)
                        else:
                            price_trend = "down"
                            price_trend_label = f"📉 降价 -￥{fmt_money(abs(price_diff))} ({price_diff_pct:.1f}%)"
                            stat_down_skus += 1
                            p_down += 1
                            down_diffs.append(abs(price_diff))
                            down_pcts.append(abs(price_diff_pct))
                    else:
                        price_trend = "no_price"
                        price_trend_label = "无对比价"
                else:
                    price_trend = "new_sku"
                    price_trend_label = "🆕 新增SKU"
                    stat_new_skus += 1
                    p_new += 1

            sku_obj = {
                "name": s_name,
                "price": price,
                "orig": orig,
                "tag": s.get("tag", "平台加补后"),
                "height": h,
                "isStart": s.get("isStart", False),
                "prev_price": prev_price,
                "price_diff": price_diff,
                "price_diff_pct": price_diff_pct,
                "price_trend": price_trend,
                "price_trend_label": price_trend_label,
                "prev_period": prev_period_label or "",
                "matched_prev_name": matched_prev_name,
                "match_method": match_method or ""
            }
            skus.append(sku_obj)

            sku_diff_rows.append({
                "本期排名": f"No.{rank}",
                "上期排名": f"No.{prev_rank}" if prev_rank else "新上榜",
                "榜单排名变化": cat_p.get("rank_change", ""),
                "商品分类归属": "我方自营" if is_my_company else "市场竞品",
                "一级类目": root_cat_name,
                "二级类目": parent_cat_name,
                "叶子类目": leaf_cat_name,
                "叶子类目ID": leaf_cat_id,
                "完整类目路径": cat_path,
                "店铺名称": shop,
                "商品ID": item_id,
                "商品标题": title,
                "SKU款型名称(1.8m)": s_name,
                "厚度(cm)": h if h is not None else "",
                "本期到手价(2026-12-07)": price if price > 0 else "",
                "上期到手价": prev_price if prev_price is not None else "",
                "涨跌金额(元)": price_diff if price_diff is not None else "",
                "涨跌幅(%)": f"{price_diff_pct:+.1f}%" if price_diff_pct is not None else "",
                "涨跌状态": {
                    "up": "涨价",
                    "down": "降价",
                    "same": "持平",
                    "new_sku": "新增SKU",
                    "new_product": "新晋上榜",
                    "no_price": "无报价"
                }.get(price_trend, ""),
                "对比基准期": prev_period_label or "无(新上榜)",
                "匹配历史SKU名": matched_prev_name,
                "优惠前原价(元)": orig if orig is not None else "",
                "天猫1.8米直达链接": f"https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id={item_id}&sku_properties=21433:50753460"
            })

        if p_up > 0:
            prods_with_up += 1
        if p_down > 0:
            prods_with_down += 1

        heights = sorted(list(set(s["height"] for s in skus if s["height"] is not None)))
        h_min = min(heights) if heights else None
        h_max = max(heights) if heights else None
        h_disp = f"{h_min}cm" if h_min == h_max else (f"{h_min}~{h_max}cm" if h_min and h_max else "未标注")

        valid_prices = [s["price"] for s in skus if s.get("price") and s["price"] > 0]
        valid_prices_sorted = sorted(valid_prices)
        min_p_val = valid_prices_sorted[0] if valid_prices_sorted else 0.0
        max_p_val = valid_prices_sorted[-1] if valid_prices_sorted else 0.0
        med_p_val = valid_prices_sorted[len(valid_prices_sorted) // 2] if valid_prices_sorted else 0.0
        mean_p_val = round(sum(valid_prices_sorted) / len(valid_prices_sorted), 2) if valid_prices_sorted else 0.0

        prev_min_price = None
        if prev_prod and prev_prod.get("min_price") not in (None, "", 0):
            prev_min_price = round(float(prev_prod["min_price"]), 2)
        min_price_diff = round(min_p_val - prev_min_price, 2) if (prev_min_price and min_p_val > 0) else None

        # 商品级价格变动摘要
        trend_parts = []
        if p_up: trend_parts.append(f"📈{p_up}涨")
        if p_down: trend_parts.append(f"📉{p_down}降")
        if p_same: trend_parts.append(f"➖{p_same}平")
        if p_new: trend_parts.append(f"🆕{p_new}新")
        price_trend_summary = " / ".join(trend_parts) if trend_parts else "无数据"

        # 严格按 itemId 匹配主图 OCR（若无历史 OCR，则基于当前标题关键词自动合成）
        img_info = ocr_by_item.get(item_id)
        if not img_info:
            img_info = {
                "ocr_raw": f"{title} | {shop} 官方品质",
                "ocr_lines": [title[:24], shop],
                "selling_points": synthesize_selling_points(title, cat_p.get("keywords", "")),
                "marketing_text": synthesize_marketing_text(title, cat_p.get("keywords", ""), shop),
                "visual_format": ["品质实拍展示型"],
                "price_analysis": {
                    "main_image_price": min_p_val if min_p_val > 0 else None,
                    "sku_min_price": min_p_val if min_p_val > 0 else None,
                    "closest_target": "SKU最低价",
                    "attraction_ratio": 100.0 if min_p_val > 0 else None,
                    "attraction_level": "🎯 精准对标引流"
                }
            }

        img_url = cat_p.get("main_img_url") or p.get("main_img_url") or ""

        prod_obj = {
            "unique_id": f"mkt_{rank}_{item_id}",
            "itemId": item_id,
            "rank": rank,
            "market_rank": rank,
            "market_rank_latest": rank,
            "market_rank_prev": prev_rank,
            "display_rank": f"No.{rank}",
            "snapshots": ["latest", "all_dedup"],
            "source": source_type,
            "source_type": source_type,
            "source_name": source_name,
            "is_company": is_my_company,
            "is_market": not is_my_company,
            "is_cross_listed": is_my_company,
            "source_badge": source_badge,
            "root_category_id": root_cat_id,
            "root_category_name": root_cat_name,
            "parent_category_id": parent_cat_id,
            "parent_category_name": parent_cat_name,
            "leaf_category_id": leaf_cat_id,
            "leaf_category_name": leaf_cat_name,
            "category_path": cat_path,
            "shop": shop,
            "title": title,
            "link": f"https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id={item_id}&sku_properties=21433:50753460",
            "min_price": min_p_val,
            "max_price": max_p_val,
            "median_price": med_p_val,
            "mean_price": mean_p_val,
            "prev_min_price": prev_min_price,
            "min_price_diff": min_price_diff,
            "prev_period": prev_period_label or "",
            "sku_up_count": p_up,
            "sku_down_count": p_down,
            "sku_same_count": p_same,
            "sku_new_count": p_new,
            "price_trend_summary": price_trend_summary,
            "sku_count": len(skus),
            "heights": heights,
            "height_min": h_min,
            "height_max": h_max,
            "height_display": h_disp,
            "skus": skus,
            "ocr_raw": img_info.get("ocr_raw", ""),
            "ocr_lines": img_info.get("ocr_lines", []),
            "primary_selling_points": img_info.get("primary_selling_points", []),
            "secondary_selling_points": img_info.get("secondary_selling_points", []),
            "selling_points": img_info.get("selling_points", []),
            "primary_marketing_text": img_info.get("primary_marketing_text", []),
            "secondary_marketing_text": img_info.get("secondary_marketing_text", []),
            "marketing_text": img_info.get("marketing_text", []),
            "tag_evidence": img_info.get("tag_evidence", {}),
            "visual_format": img_info.get("visual_format", []),
            "price_analysis": img_info.get("price_analysis", {}),
            "main_img_url": img_url,
            "local_img_path": "",
            "pay_buyers_range": str(cat_p.get("pay_buyers_range", "")).strip(),
            "visitors_range": str(cat_p.get("visitors_range", "")).strip(),
            "keywords": str(cat_p.get("keywords", "")).strip(),
            "rank_change": str(cat_p.get("rank_change", "")).strip(),
            "rank_change_text": str(cat_p.get("rank_change", "")).strip() or "-",
            "lifecycle_status": "company" if is_my_company else "competitor"
        }
        processed_products.append(prod_obj)

        main_image_data_dict[str(rank)] = {
            "rank": rank,
            "itemId": item_id,
            "has_image": bool(img_url),
            "local_path": "",
            "ocr_raw": img_info.get("ocr_raw", ""),
            "ocr_lines": img_info.get("ocr_lines", []),
            "primary_selling_points": img_info.get("primary_selling_points", []),
            "secondary_selling_points": img_info.get("secondary_selling_points", []),
            "selling_points": img_info.get("selling_points", []),
            "primary_marketing_text": img_info.get("primary_marketing_text", []),
            "secondary_marketing_text": img_info.get("secondary_marketing_text", []),
            "marketing_text": img_info.get("marketing_text", []),
            "tag_evidence": img_info.get("tag_evidence", {}),
            "visual_format": img_info.get("visual_format", []),
            "price_analysis": img_info.get("price_analysis", {})
        }

    # 汇总宏观统计
    all_skus_list = [s for p in processed_products for s in p['skus']]
    total_skus_cnt = len(all_skus_list)
    total_prods_cnt = len(processed_products)

    all_prices = sorted([s['price'] for s in all_skus_list if s.get('price') and s['price'] > 0])
    med_price = round(all_prices[len(all_prices)//2], 2) if all_prices else 0
    mean_price = round(sum(all_prices) / len(all_prices), 2) if all_prices else 0

    compared_skus_cnt = stat_up_skus + stat_down_skus + stat_same_skus
    price_change_summary = {
        "current_period": "2026-12-07",
        "baseline_period": primary_baseline_label,
        "total_products": total_prods_cnt,
        "matched_products": prods_matched_prev,
        "new_products": total_prods_cnt - prods_matched_prev,
        "prods_with_up": prods_with_up,
        "prods_with_down": prods_with_down,
        "total_skus": total_skus_cnt,
        "compared_skus": compared_skus_cnt,
        "up_skus": stat_up_skus,
        "down_skus": stat_down_skus,
        "same_skus": stat_same_skus,
        "new_skus": stat_new_skus,
        "new_product_skus": stat_new_prod_skus,
        "new_total_skus": stat_new_skus + stat_new_prod_skus,
        "avg_up_amount": round(sum(up_diffs) / len(up_diffs), 2) if up_diffs else 0,
        "avg_up_pct": round(sum(up_pcts) / len(up_pcts), 1) if up_pcts else 0,
        "avg_down_amount": round(sum(down_diffs) / len(down_diffs), 2) if down_diffs else 0,
        "avg_down_pct": round(sum(down_pcts) / len(down_pcts), 1) if down_pcts else 0
    }

    print(f"\n📊 2026-12-07 市场 TOP 300 汇总 & 逐 SKU 价格涨跌统计：")
    print(f"  ✅ 合计商品总数: {total_prods_cnt} 款 (🌐 市场竞品 {competitor_count} 款 / 🏢 我方自营 {company_count} 款)")
    print(f"  🏷️ 1.8m SKU 总数: {total_skus_cnt} 条 (有效报价 {len(all_prices)} 条, 中位价 ￥{med_price}, 均价 ￥{mean_price})")
    print(f"  🔄 成功匹配历史商品: {prods_matched_prev} / {total_prods_cnt} 款 (对比主基准: {primary_baseline_label})")
    print(f"  📈 涨价 SKU: {stat_up_skus} 条 (均涨 +￥{price_change_summary['avg_up_amount']} / +{price_change_summary['avg_up_pct']}%, 涉及 {prods_with_up} 款商品)")
    print(f"  📉 降价 SKU: {stat_down_skus} 条 (均降 -￥{price_change_summary['avg_down_amount']} / -{price_change_summary['avg_down_pct']}%, 涉及 {prods_with_down} 款商品)")
    print(f"  ➖ 持平 SKU: {stat_same_skus} 条")
    print(f"  🆕 新增/新上榜 SKU: {stat_new_skus + stat_new_prod_skus} 条 (老品新增SKU {stat_new_skus} + 新晋商品SKU {stat_new_prod_skus})")

    # 价格带统计
    band_defs = [
        ('band_under_300', '300元以下', '学生宿舍/简易薄垫/超低客单', 0, 299.99),
        ('band_300_800', '300~800元', '平价走量/租房自用/无胶椰棕', 300, 799.99),
        ('band_800_1500', '800~1,500元', '入门护脊/天然乳胶薄垫/电商爆款主力', 800, 1499.99),
        ('band_1500_2000', '1,500~2,000元', '主流腰部核心主力/独立袋+黄麻乳胶', 1500, 1999.99),
        ('band_2000_3000', '2,000~3,000元', '中高端品质/主卧升级/软硬双睡感', 2000, 2999.99),
        ('band_3000_5000', '3,000~5,000元', '高端品质/五星级酒店睡感/新锐DTC', 3000, 4999.99),
        ('band_5000_10000', '5,000~10,000元', '高奢大牌/国际名品/深睡科技护脊', 5000, 9999.99),
        ('band_over_10000', '10,000元以上', '超高端智能AI气囊/电动升降套购', 10000, 999999)
    ]

    price_bands_stats = []
    for b_id, b_lbl, b_sub, b_min, b_max in band_defs:
        b_skus = [s for s in all_skus_list if s.get('price') and b_min <= s['price'] <= b_max]
        b_prods = [p for p in processed_products if any(s.get('price') and b_min <= s['price'] <= b_max for s in p['skus'])]
        b_prices = sorted([s['price'] for s in b_skus])
        p_med = b_prices[len(b_prices)//2] if b_prices else 0
        p_mean = round(sum(b_prices)/len(b_prices), 2) if b_prices else 0
        b_ranks = sorted([p['rank'] for p in b_prods if p.get('rank')])
        r_med = b_ranks[len(b_ranks)//2] if b_ranks else 0
        r_mean = round(sum(b_ranks)/len(b_ranks), 1) if b_ranks else 0
        r_best = b_ranks[0] if b_ranks else '-'
        price_bands_stats.append({
            'id': b_id, 'label': b_lbl, 'sub': b_sub, 'min': b_min, 'max': b_max,
            'sku_count': len(b_skus),
            'sku_pct': round(len(b_skus)/total_skus_cnt*100, 1) if total_skus_cnt else 0,
            'prod_count': len(b_prods),
            'prod_pct': round(len(b_prods)/total_prods_cnt*100, 1) if total_prods_cnt else 0,
            'comp_prod_count': len([p for p in b_prods if p['is_company']]),
            'mkt_prod_count': len([p for p in b_prods if not p['is_company']]),
            'comp_sku_count': len([s for p in b_prods if p['is_company'] for s in p['skus'] if s.get('price') and b_min <= s['price'] <= b_max]),
            'mkt_sku_count': len([s for p in b_prods if not p['is_company'] for s in p['skus'] if s.get('price') and b_min <= s['price'] <= b_max]),
            'price_median': p_med, 'price_mean': p_mean,
            'rank_median': r_med, 'rank_mean': r_mean, 'best_rank': r_best
        })

    # 排名梯队统计
    rank_tier_defs = [
        ('tier_1_10', 'Top 1 - 10', '头部顶流标杆 (GMV核心支柱)', 1, 10),
        ('tier_11_30', 'Top 11 - 30', '腰部领头爆款 (主卧核心成交盘)', 11, 30),
        ('tier_31_50', 'Top 31 - 50', '腰部主力品牌款 (高质价比截流)', 31, 50),
        ('tier_51_100', 'Top 51 - 100', '潜力腰部黑马 (细分功能突围)', 51, 100),
        ('tier_101_200', 'Top 101 - 200', '中长尾密集竞争区 (活动大促混战)', 101, 200),
        ('tier_201_300', 'Top 201 - 300', '长尾基底白牌盘 (机海参数轰炸)', 201, 300)
    ]
    rank_tiers_stats = []
    for r_id, r_lbl, r_sub, r_min, r_max in rank_tier_defs:
        t_prods = [p for p in processed_products if r_min <= p['rank'] <= r_max]
        t_skus = [s for p in t_prods for s in p['skus'] if s.get('price')]
        t_prices = sorted([s['price'] for s in t_skus if s['price'] > 0])
        t_ranks = sorted([p['rank'] for p in t_prods])
        rank_tiers_stats.append({
            'id': r_id, 'label': r_lbl, 'sub': r_sub, 'min_rank': r_min, 'max_rank': r_max,
            'sku_count': len(t_skus),
            'sku_pct': round(len(t_skus)/total_skus_cnt*100, 1) if total_skus_cnt else 0,
            'prod_count': len(t_prods),
            'prod_pct': round(len(t_prods)/total_prods_cnt*100, 1) if total_prods_cnt else 0,
            'price_median': t_prices[len(t_prices)//2] if t_prices else 0,
            'price_mean': round(sum(t_prices)/len(t_prices), 2) if t_prices else 0,
            'rank_median': t_ranks[len(t_ranks)//2] if t_ranks else 0,
            'rank_mean': round(sum(t_ranks)/len(t_ranks), 1) if t_ranks else 0
        })

    # 店铺品牌统计
    shop_stats = {}
    for p in processed_products:
        sh = p['shop']
        if sh not in shop_stats:
            shop_stats[sh] = {'shop': sh, 'prod_count': 0, 'sku_count': 0, 'is_company': p['is_company'], 'prices': [], 'ranks': []}
        shop_stats[sh]['prod_count'] += 1
        shop_stats[sh]['sku_count'] += p['sku_count']
        shop_stats[sh]['prices'].extend([s['price'] for s in p['skus'] if s.get('price') and s['price'] > 0])
        if p.get('rank'):
            shop_stats[sh]['ranks'].append(p['rank'])

    top_shops = []
    for sh, v in sorted(shop_stats.items(), key=lambda x: -x[1]['prod_count']):
        prices = sorted(v['prices'])
        ranks = sorted(v['ranks'])
        top_shops.append({
            'shop': sh, 'is_company': v['is_company'],
            'count': v['prod_count'], 'prod_count': v['prod_count'],
            'prod_pct': round(v['prod_count']/total_prods_cnt*100, 1) if total_prods_cnt else 0,
            'sku_count': v['sku_count'],
            'sku_pct': round(v['sku_count']/total_skus_cnt*100, 1) if total_skus_cnt else 0,
            'price_median': round(prices[len(prices)//2], 2) if prices else 0,
            'price_mean': round(sum(prices)/len(prices), 2) if prices else 0,
            'rank_median': ranks[len(ranks)//2] if ranks else 0,
            'rank_mean': round(sum(ranks)/len(ranks), 1) if ranks else 0,
            'min_price': prices[0] if prices else 0,
            'max_price': prices[-1] if prices else 0
        })

    # 类目分布统计（按叶子类目聚合）
    cat_stats_map = {}
    for p in processed_products:
        cname = p.get('leaf_category_name') or '未分类'
        if cname not in cat_stats_map:
            cat_stats_map[cname] = {
                'leaf_category_name': cname,
                'leaf_category_id': p.get('leaf_category_id', ''),
                'parent_category_name': p.get('parent_category_name', ''),
                'root_category_name': p.get('root_category_name', ''),
                'category_path': p.get('category_path', ''),
                'prod_count': 0,
                'sku_count': 0
            }
        cat_stats_map[cname]['prod_count'] += 1
        cat_stats_map[cname]['sku_count'] += p.get('sku_count', 0)
    category_stats = sorted(cat_stats_map.values(), key=lambda x: (-x['prod_count'], -x['sku_count']))

    combined_db = {
        'meta': {
            'title': '天猫床垫 2026-12-07 最近30天市场 TOP300 与 1.8m 全量 SKU 价格涨跌分析大屏',
            'report_source': '2026-12-7最近30天数据.html',
            'baseline_period': primary_baseline_label,
            'updated_at': time.strftime("%Y-%m-%d %H:%M:%S"),
            'total_products': total_prods_cnt,
            'company_products_count': company_count,
            'competitor_products_count': competitor_count,
            'total_skus': total_skus_cnt,
            'overall_price_median': med_price,
            'overall_price_mean': mean_price
        },
        'price_change_summary': price_change_summary,
        'category_stats': category_stats,
        'total_products': total_prods_cnt,
        'total_skus': total_skus_cnt,
        'overall_price_median': med_price,
        'overall_price_mean': mean_price,
        'price_bands_stats': price_bands_stats,
        'rank_tiers_stats': rank_tiers_stats,
        'top_shops_stats': top_shops,
        'products': processed_products
    }

    print("\n🚀 [3/5] 导出结构化 JSON 与 Excel CSV 报告...")
    with open(OUT_COMBINED_JSON, "w", encoding="utf-8") as f:
        json.dump(combined_db, f, ensure_ascii=False, indent=2)

    # 同步把类目字段回写至 market_mattress_300_18m_skus.json 与 market_top300_products_catalog.json
    if category_by_item:
        cat_fields = [
            "root_category_id", "root_category_name",
            "parent_category_id", "parent_category_name",
            "leaf_category_id", "leaf_category_name", "category_path"
        ]
        for prod in mkt_sku_data.get("products", []):
            ci = category_by_item.get(str(prod.get("itemId", "")))
            if ci:
                for cf in cat_fields:
                    prod[cf] = ci.get(cf, "")
        with open(MKT_SKU_FILE, "w", encoding="utf-8") as f:
            json.dump(mkt_sku_data, f, ensure_ascii=False, indent=2)

        for prod in mkt_cat_data.get("products", []):
            ci = category_by_item.get(str(prod.get("itemId", "")))
            if ci:
                for cf in cat_fields:
                    prod[cf] = ci.get(cf, "")
        with open(MKT_CATALOG_FILE, "w", encoding="utf-8") as f:
            json.dump(mkt_cat_data, f, ensure_ascii=False, indent=2)

    with open(OUT_COMBINED_CSV, "w", encoding="utf-8-sig", newline="") as f:
        writer = csv.writer(f)
        writer.writerow([
            '市场大盘排名', '上期排名', '商品分类归属', '一级类目', '二级类目', '叶子类目', '叶子类目ID', '完整类目路径',
            '店铺名称', '商品标题', '商品ID',
            '1.8米最低到手价', '1.8米最高到手价', '中位数到手价', '均价',
            '厚度区间', 'SKU款型名称', '本期SKU加补到手价', '上期SKU到手价', '涨跌金额(元)', '涨跌幅(%)', '涨跌状态', '对比基准期', '优惠前原价', '天猫直达链接'
        ])
        for p in processed_products:
            for s in p['skus']:
                writer.writerow([
                    f"No.{p['rank']}",
                    f"No.{p['market_rank_prev']}" if p.get('market_rank_prev') else "新上榜",
                    "我方自营" if p['is_company'] else "外部竞品",
                    p.get('root_category_name', ''),
                    p.get('parent_category_name', ''),
                    p.get('leaf_category_name', ''),
                    p.get('leaf_category_id', ''),
                    p.get('category_path', ''),
                    p['shop'],
                    p['title'],
                    p['itemId'],
                    p['min_price'],
                    p['max_price'],
                    p['median_price'],
                    p['mean_price'],
                    p['height_display'],
                    s['name'],
                    s['price'],
                    s['prev_price'] if s.get('prev_price') is not None else '',
                    s['price_diff'] if s.get('price_diff') is not None else '',
                    f"{s['price_diff_pct']:+.1f}%" if s.get('price_diff_pct') is not None else '',
                    s['price_trend_label'],
                    s['prev_period'],
                    s['orig'] if s['orig'] is not None else '',
                    p['link']
                ])

    with open(OUT_DIFF_JSON, "w", encoding="utf-8") as f:
        json.dump({
            "summary": price_change_summary,
            "skus": sku_diff_rows
        }, f, ensure_ascii=False, indent=2)

    if sku_diff_rows:
        with open(OUT_DIFF_CSV, "w", encoding="utf-8-sig", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=list(sku_diff_rows[0].keys()))
            writer.writeheader()
            writer.writerows(sku_diff_rows)

    print(f"  ✅ 已导出逐 SKU 涨跌价对比表: {os.path.basename(OUT_DIFF_CSV)} ({len(sku_diff_rows)} 条)")
    print(f"  ✅ 已导出融合分析主表:        {os.path.basename(OUT_COMBINED_CSV)}")

    print("\n🚀 [4/5] 注入最新数据与逐 SKU 涨跌价交互模块至大屏 HTML...")
    db_str = json.dumps(combined_db, ensure_ascii=False)
    mid_str = json.dumps(main_image_data_dict, ensure_ascii=False)

    # 价格变动徽章 CSS 与辅助函数
    price_diff_css = """
        /* 📈📉 逐 SKU 价格变动徽章样式 (2026-12-07 vs 上期) */
        .price-diff-bar {
            display: flex;
            align-items: center;
            justify-content: space-between;
            gap: 10px;
            flex-wrap: wrap;
            margin: 10px 0 14px 0;
            padding: 10px 16px;
            background: linear-gradient(135deg, rgba(15, 23, 42, 0.92), rgba(30, 41, 59, 0.85));
            border: 1px solid rgba(56, 189, 248, 0.25);
            border-radius: 10px;
        }
        .price-diff-pills {
            display: flex;
            align-items: center;
            gap: 8px;
            flex-wrap: wrap;
        }
        .price-diff-pill {
            padding: 5px 12px;
            border-radius: 999px;
            font-size: 12px;
            font-weight: 600;
            cursor: pointer;
            border: 1px solid #334155;
            background: rgba(15, 23, 42, 0.7);
            color: #cbd5e1;
            transition: all 0.18s ease;
        }
        .price-diff-pill:hover { border-color: #38bdf8; color: #fff; }
        .price-diff-pill.active { background: #0284c7; border-color: #38bdf8; color: #fff; box-shadow: 0 0 10px rgba(56,189,248,0.35); }
        .price-diff-pill.pill-up.active { background: #dc2626; border-color: #f87171; box-shadow: 0 0 10px rgba(248,113,113,0.35); }
        .price-diff-pill.pill-down.active { background: #059669; border-color: #34d399; box-shadow: 0 0 10px rgba(52,211,153,0.35); }
        .price-diff-pill.pill-same.active { background: #475569; border-color: #94a3b8; }
        .price-diff-pill.pill-new.active { background: #7c3aed; border-color: #a78bfa; }

        .sku-diff-badge {
            display: inline-flex;
            align-items: center;
            gap: 4px;
            padding: 2px 7px;
            border-radius: 4px;
            font-size: 11px;
            font-weight: 700;
            font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
            white-space: nowrap;
        }
        .sku-diff-up { background: rgba(239, 68, 68, 0.18); color: #f87171; border: 1px solid rgba(239, 68, 68, 0.45); }
        .sku-diff-down { background: rgba(16, 185, 129, 0.18); color: #34d399; border: 1px solid rgba(16, 185, 129, 0.45); }
        .sku-diff-same { background: rgba(148, 163, 184, 0.14); color: #94a3b8; border: 1px solid rgba(148, 163, 184, 0.3); }
        .sku-diff-new { background: rgba(139, 92, 246, 0.18); color: #c4b5fd; border: 1px solid rgba(139, 92, 246, 0.45); }
        .sku-prev-price-sub {
            font-size: 10px;
            color: #94a3b8;
            margin-left: 4px;
            font-family: ui-monospace, monospace;
        }
    """

    # 生成叶子类目分布快捷筛选按钮 HTML
    cat_pills_html_parts = [
        f'<button class="cat-pill-btn active" data-cat="all" onclick="setCategoryFilter(\'all\')">全部类目 ({total_prods_cnt}款)</button>'
    ]
    for cs in category_stats:
        cname = cs['leaf_category_name']
        cnt = cs['prod_count']
        cpath = cs.get('category_path') or cname
        cid = cs.get('leaf_category_id') or ''
        safe_cname = cname.replace("'", "\\'")
        title_tip = f"{cpath} (叶子ID: {cid}) · 共 {cnt} 款 / {cs['sku_count']} 条SKU" if cid else f"{cname} · 共 {cnt} 款"
        cat_pills_html_parts.append(
            f'<button class="cat-pill-btn" data-cat="{cname}" onclick="setCategoryFilter(\'{safe_cname}\')" title="{title_tip}">{cname} ({cnt})</button>'
        )
    cat_pills_html = "\n                ".join(cat_pills_html_parts)
    cat_covered_cnt = sum(1 for p in processed_products if p.get('leaf_category_id'))

    top_bar_replacement = f"""<!-- 🌐 2026-12-07 最新30天市场 TOP 300 榜单·自营与竞品分类切换栏 -->
    <div class="source-filter-bar">
        <div style="display: flex; align-items: center; gap: 10px; flex-wrap: wrap;">
            <span style="font-size: 13px; font-weight: 700; color: #cbd5e1; display: flex; align-items: center; gap: 6px;">
                <span>🎯 12月榜单分类筛选:</span>
            </span>
            <div class="source-pills">
                <button class="source-pill-btn active" id="src-btn-all" onclick="setSourceFilter('all')">
                    <span>🌟 全部最新30天大盘 ({total_prods_cnt}款 / {total_skus_cnt:,} SKU)</span>
                </button>
                <button class="source-pill-btn btn-market" id="src-btn-mkt" onclick="setSourceFilter('market')">
                    <span>🌐 仅看市场外部竞品 ({competitor_count}款)</span>
                </button>
                <button class="source-pill-btn btn-company" id="src-btn-comp" onclick="setSourceFilter('company')">
                    <span>🏢 仅看我方在榜自营 ({company_count}款)</span>
                </button>
            </div>
        </div>
        <div style="display: flex; align-items: center; gap: 8px; flex-wrap: wrap;">
            <span style="font-size: 12px; color: #34d399; font-weight: 600; background: rgba(52, 211, 153, 0.1); border: 1px solid rgba(52, 211, 153, 0.3); padding: 5px 12px; border-radius: 6px;">
                📊 2026-12-07 最近30天生参榜单 (No.1 ~ No.300 · 1800×2000mm)
            </span>
            <button class="btn btn-sm" id="btn-top-compare-modal" onclick="openSideBySideModal()" style="display: none; background: linear-gradient(135deg, #0284c7, #2563eb); border: none; color: #fff; font-weight: 700; padding: 6px 14px; border-radius: 6px; box-shadow: 0 0 10px rgba(56,189,248,0.4); cursor: pointer;">
                <span>⚖️ 打开横向对比工作台 (<span id="dock-btn-badge">0</span>/5)</span>
            </button>
        </div>
    </div>

    <!-- 📈📉 逐 SKU 价格变动对比快捷筛选栏 (2026-12-07 vs {primary_baseline_label}) -->
    <div class="price-diff-bar">
        <div style="display: flex; align-items: center; gap: 10px; flex-wrap: wrap;">
            <span style="font-size: 12px; font-weight: 700; color: #38bdf8;">
                📈📉 逐 SKU 涨跌价对比 (较上期 {primary_baseline_label}):
            </span>
            <div class="price-diff-pills" id="price-diff-pills">
                <button class="price-diff-pill active" id="pdiff-btn-all" onclick="setPriceChangeFilter('all')">
                    全部 SKU ({total_skus_cnt:,})
                </button>
                <button class="price-diff-pill pill-up" id="pdiff-btn-up" onclick="setPriceChangeFilter('up')">
                    📈 涨价 ({stat_up_skus:,} 条 · 均涨 +￥{price_change_summary['avg_up_amount']})
                </button>
                <button class="price-diff-pill pill-down" id="pdiff-btn-down" onclick="setPriceChangeFilter('down')">
                    📉 降价 ({stat_down_skus:,} 条 · 均降 -￥{price_change_summary['avg_down_amount']})
                </button>
                <button class="price-diff-pill pill-same" id="pdiff-btn-same" onclick="setPriceChangeFilter('same')">
                    ➖ 持平 ({stat_same_skus:,})
                </button>
                <button class="price-diff-pill pill-new" id="pdiff-btn-new" onclick="setPriceChangeFilter('new')">
                    🆕 新增 / 新上榜 ({stat_new_skus + stat_new_prod_skus:,})
                </button>
            </div>
        </div>
        <div style="font-size: 11px; color: #94a3b8;">
            已比对商品 <b style="color:#e2e8f0;">{prods_matched_prev}</b>/{total_prods_cnt} 款 · 涨价涉及 <b style="color:#f87171;">{prods_with_up}</b> 款 · 降价涉及 <b style="color:#34d399;">{prods_with_down}</b> 款
        </div>
    </div>

    <!-- 🏷️ 官方叶子类目分布快捷筛选栏 (v7.0 五重引擎采集覆盖 {cat_covered_cnt}/{total_prods_cnt} 款) -->
    <div class="cat-filter-bar">
        <div style="display: flex; align-items: center; gap: 8px; flex-wrap: wrap;">
            <span style="font-size: 12px; font-weight: 700; color: #a78bfa; white-space: nowrap;">
                🏷️ 商品叶子类目筛选 ({len(category_stats)} 类):
            </span>
            <div class="cat-pills" id="cat-filter-pills">
                {cat_pills_html}
            </div>
        </div>
    </div>"""

    price_diff_js_helper = """
        var currentPriceChangeFilter = 'all';

        function setPriceChangeFilter(val) {
            currentPriceChangeFilter = val || 'all';
            document.querySelectorAll('#price-diff-pills .price-diff-pill').forEach(b => b.classList.remove('active'));
            const btnMap = { all: 'pdiff-btn-all', up: 'pdiff-btn-up', down: 'pdiff-btn-down', same: 'pdiff-btn-same', new: 'pdiff-btn-new' };
            const targetBtn = document.getElementById(btnMap[currentPriceChangeFilter] || 'pdiff-btn-all');
            if (targetBtn) targetBtn.classList.add('active');
            const sel = document.getElementById('v2-pdiff-filter');
            if (sel) sel.value = currentPriceChangeFilter;
            runCustomFilter();
        }

        function renderSkuPriceDiffBadge(s) {
            if (!s) return '<span class="sku-diff-badge sku-diff-same">-</span>';
            const t = s.price_trend;
            const prevStr = (s.prev_price !== null && s.prev_price !== undefined) ? `<span class="sku-prev-price-sub" title="对比基准期: ${s.prev_period || '上期'}">上期￥${s.prev_price}</span>` : '';
            if (t === 'up') {
                const diffStr = s.price_diff !== null ? `+￥${s.price_diff}` : '';
                const pctStr = s.price_diff_pct !== null ? ` (+${s.price_diff_pct}%)` : '';
                return `<span class="sku-diff-badge sku-diff-up" title="较 ${s.prev_period || '上期'} 涨价 ${diffStr}${pctStr}">📈 ${diffStr}${pctStr}</span>${prevStr}`;
            } else if (t === 'down') {
                const diffStr = s.price_diff !== null ? `-￥${Math.abs(s.price_diff)}` : '';
                const pctStr = s.price_diff_pct !== null ? ` (${s.price_diff_pct}%)` : '';
                return `<span class="sku-diff-badge sku-diff-down" title="较 ${s.prev_period || '上期'} 降价 ${diffStr}${pctStr}">📉 ${diffStr}${pctStr}</span>${prevStr}`;
            } else if (t === 'same') {
                return `<span class="sku-diff-badge sku-diff-same" title="较 ${s.prev_period || '上期'} 价格持平">➖ 持平</span>${prevStr}`;
            } else if (t === 'new_sku') {
                return `<span class="sku-diff-badge sku-diff-new" title="同商品本期新增 1.8m SKU">🆕 新增SKU</span>`;
            } else if (t === 'new_product') {
                return `<span class="sku-diff-badge sku-diff-new" title="本期新晋入榜商品">✨ 新上榜</span>`;
            }
            return `<span class="sku-diff-badge sku-diff-same">-</span>`;
        }
    """

    for target_file in [INDEX_HTML, DASHBOARD_HTML]:
        if not os.path.exists(target_file):
            continue
        with open(target_file, "r", encoding="utf-8") as f:
            content = f.read()

        # 1. 注入 CSS（幂等防重复）
        if "/* 📈📉 逐 SKU 价格变动徽章样式" not in content:
            content = content.replace("    </style>\n</head>", price_diff_css + "\n    </style>\n</head>", 1)

        # 2. 更新页面标题与顶部横幅信息
        content = re.sub(
            r'<title>.*?</title>',
            f'<title>天猫床垫 2026-12-07 TOP300 排名与 1.8m SKU 涨跌价交互分析大屏</title>',
            content, count=1
        )
        content = re.sub(
            r'<div class="header-title">.*?</div>\s*<div class="header-stats">',
            f"""<div class="header-title">
            <h1 style="display: flex; align-items: center; gap: 10px; flex-wrap: wrap;">
                <span>天猫床垫 2026-12-07 最近30天市场 TOP300 与 1.8m SKU 涨跌价分析大屏</span>
                <span style="font-size: 12px; background: linear-gradient(135deg, #059669, #2563eb); color: #fff; padding: 3px 10px; border-radius: 20px; font-weight: 600;">2026-12-07 最新版 · 逐SKU涨跌对比</span>
            </h1>
            <p>已采集 2026-12-07 最新30天大盘前 {total_prods_cnt} 款床垫（共 {total_skus_cnt:,} 个 1800mm×2000mm 规格 SKU），并与上期（{primary_baseline_label}）逐 SKU 自动比对涨跌价：📈 {stat_up_skus} 条涨价 · 📉 {stat_down_skus} 条降价 · ➖ {stat_same_skus} 条持平 · 🆕 {stat_new_skus + stat_new_prod_skus} 条新增</p>
        </div>
        <div class="header-stats">""",
            content, count=1, flags=re.DOTALL
        )

        # 更新初始 KPI 静态数字
        content = re.sub(r'id="stat-header-prod">[^<]*<', f'id="stat-header-prod">{total_prods_cnt} 款<', content, count=1)
        content = re.sub(r'id="stat-header-sku">[^<]*<', f'id="stat-header-sku">{total_skus_cnt:,} 条<', content, count=1)
        content = re.sub(r'id="stat-header-med">[^<]*<', f'id="stat-header-med">￥{med_price:.2f}<', content, count=1)
        content = re.sub(r'id="stat-header-mean">[^<]*<', f'id="stat-header-mean">￥{mean_price:.2f}<', content, count=1)

        # 3. 替换顶部来源筛选栏 + 清理历史残留断裂的 snapshot-pills DOM + 插入逐 SKU 涨跌筛选栏
        bar_pattern = r'<!-- 🌐.*?<div class="nav-tabs">'
        content = re.sub(
            bar_pattern,
            lambda m: top_bar_replacement + '\n    \n    <div class="nav-tabs">',
            content, count=1, flags=re.DOTALL
        )

        # 4. 替换 DB 与 MAIN_IMAGE_DATA
        content = re.sub(r'const DB = \{.*?\};', lambda m: f'const DB = {db_str};', content, count=1, flags=re.DOTALL)
        content = re.sub(r'const MAIN_IMAGE_DATA = \{.*?\};', lambda m: f'const MAIN_IMAGE_DATA = {mid_str};', content, count=1, flags=re.DOTALL)

        # 5. 注入 JS 辅助函数（幂等）
        if "function renderSkuPriceDiffBadge" not in content:
            content = content.replace(
                "var currentLifecycleFilter = 'all';",
                "var currentLifecycleFilter = 'all';\n" + price_diff_js_helper,
                1
            )

        # 6. 在 runCustomFilter 中接入 currentPriceChangeFilter 逐 SKU 过滤
        if "inPriceChange" not in content:
            content = content.replace(
                "if (inPrice && skuKwMatch && inHeight) {",
                """let inPriceChange = true;
                    if (typeof currentPriceChangeFilter !== 'undefined' && currentPriceChangeFilter !== 'all') {
                        if (currentPriceChangeFilter === 'up') inPriceChange = (s.price_trend === 'up');
                        else if (currentPriceChangeFilter === 'down') inPriceChange = (s.price_trend === 'down');
                        else if (currentPriceChangeFilter === 'same') inPriceChange = (s.price_trend === 'same');
                        else if (currentPriceChangeFilter === 'new') inPriceChange = (s.price_trend === 'new_sku' || s.price_trend === 'new_product');
                    }

                    if (inPrice && skuKwMatch && inHeight && inPriceChange) {""",
                1
            )

        # 7. 在商品卡片中展示每个商品的价格变动汇总 & 每个 SKU 的涨跌列
        if "较上期涨跌" not in content:
            # 卡片顶部 stats strip 增加涨跌汇总标签
            content = content.replace(
                '<div class="stat-highlight">1.8m SKU: <b>${p.sku_count} 个</b></div>',
                '<div class="stat-highlight">1.8m SKU: <b>${p.sku_count} 个</b></div>\n                            ${p.price_trend_summary ? `<div class="stat-item" style="background: rgba(56,189,248,0.1); border-color: rgba(56,189,248,0.3);">较上期: <b>${p.price_trend_summary}</b></div>` : \'\'}',
                1
            )
            # 卡片 SKU 表格增加 较上期涨跌 列
            content = content.replace(
                '<th style="width: 140px;">活动到手价 (1.8m)</th>\n                                    <th style="width: 110px;">日常标价</th>',
                '<th style="width: 140px;">活动到手价 (1.8m)</th>\n                                    <th style="width: 210px;">较上期涨跌 (vs上期)</th>\n                                    <th style="width: 110px;">日常标价</th>',
                1
            )
            # mSkus 行增加单元格
            content = content.replace(
                """        </button>
    </td>
                                        <td><span class="sku-origin-price">${(s.orig || s.origin_price) ? '￥' + (s.orig || s.origin_price) : '-'}</span></td>""",
                """        </button>
    </td>
                                        <td>${renderSkuPriceDiffBadge(s)}</td>
                                        <td><span class="sku-origin-price">${(s.orig || s.origin_price) ? '￥' + (s.orig || s.origin_price) : '-'}</span></td>""",
                1
            )
            # oSkus 行增加单元格
            content = content.replace(
                """                                                    </button>
                                                </td>
                                                <td><span class="sku-origin-price">${(s.orig || s.origin_price) ? '￥' + (s.orig || s.origin_price) : '-'}</span></td>""",
                """                                                    </button>
                                                </td>
                                                <td>${renderSkuPriceDiffBadge(s)}</td>
                                                <td><span class="sku-origin-price">${(s.orig || s.origin_price) ? '￥' + (s.orig || s.origin_price) : '-'}</span></td>""",
                1
            )

        # 8. 在宽表 (renderCustomSkuTable) 中接入每个 SKU 的涨跌数据、表头排序+筛选与单元格渲染
        if "price_diff_val:" not in content:
            content = content.replace(
                "orig: orig,\n                        height: h,",
                """orig: orig,
                        prev_price: s.prev_price,
                        price_diff_val: (s.price_diff !== null && s.price_diff !== undefined) ? s.price_diff : null,
                        price_diff_pct: s.price_diff_pct,
                        price_trend: s.price_trend,
                        prev_period: s.prev_period || '',
                        height: h,""",
                1
            )
            content = content.replace(
                '<th data-col="price" style="width: 110px;" onclick="sortTab1Table(\'price\')">券后价 ↕</th>',
                """<th data-col="price" style="width: 110px;" onclick="sortTab1Table('price')">券后价 ↕</th>
                                <th data-col="price_diff_val" style="width: 185px;" onclick="event.stopPropagation()">
                                    <div style="display: flex; align-items: center; justify-content: space-between; gap: 4px;">
                                        <span onclick="sortTab1Table('price_diff_val')" style="font-weight: 700; color: #fbbf24;">较上期涨跌 ↕</span>
                                        <select class="th-filter-select" id="v2-pdiff-filter" onchange="setPriceChangeFilter(this.value)" onclick="event.stopPropagation()">
                                            <option value="all" ${currentPriceChangeFilter === 'all' ? 'selected' : ''}>全部</option>
                                            <option value="up" ${currentPriceChangeFilter === 'up' ? 'selected' : ''}>📈 涨价</option>
                                            <option value="down" ${currentPriceChangeFilter === 'down' ? 'selected' : ''}>📉 降价</option>
                                            <option value="same" ${currentPriceChangeFilter === 'same' ? 'selected' : ''}>➖ 持平</option>
                                            <option value="new" ${currentPriceChangeFilter === 'new' ? 'selected' : ''}>🆕 新增</option>
                                        </select>
                                    </div>
                                </th>""",
                1
            )
            content = content.replace(
                """                        <!-- 券后到手价强化 (16px 醒目绿大字号) -->
                        <td>
                            <span class="v2-badge-price"><span class="v2-price-symbol">¥</span>${s.price !== null ? s.price : '无报价'}</span>
                        </td>""",
                """                        <!-- 券后到手价强化 (16px 醒目绿大字号) -->
                        <td>
                            <span class="v2-badge-price"><span class="v2-price-symbol">¥</span>${s.price !== null ? s.price : '无报价'}</span>
                        </td>

                        <!-- 较上期价格变动 (涨/降/平/新) -->
                        <td>
                            ${renderSkuPriceDiffBadge({price_trend: s.price_trend, price_diff: s.price_diff_val, price_diff_pct: s.price_diff_pct, prev_price: s.prev_price, prev_period: s.prev_period})}
                        </td>""",
                1
            )

        # 9. 更新表头下拉菜单中的竞品/自营数量和标题提示
        content = re.sub(
            r'<option value="all" \$\{currentLifecycleFilter === \'all\' \? \'selected\' : \'\'\}>全部 \(\d+\)</option>',
            f'<option value="all" ${{currentLifecycleFilter === \'all\' ? \'selected\' : \'\'}}>全部 ({total_prods_cnt})</option>',
            content
        )
        content = re.sub(
            r'<option value="competitor" \$\{currentLifecycleFilter === \'competitor\' \? \'selected\' : \'\'\}>🌐 市场竞品 \(\d+\)</option>',
            f'<option value="competitor" ${{currentLifecycleFilter === \'competitor\' ? \'selected\' : \'\'}}>🌐 市场竞品 ({competitor_count})</option>',
            content
        )
        content = re.sub(
            r'<option value="company" \$\{currentLifecycleFilter === \'company\' \? \'selected\' : \'\'\}>🏢 我方自营 \(\d+\)</option>',
            f'<option value="company" ${{currentLifecycleFilter === \'company\' ? \'selected\' : \'\'}}>🏢 我方自营 ({company_count})</option>',
            content
        )
        content = content.replace("天猫9月官方排名", "2026-12-07 官方排名").replace("天猫9月市场外部竞品", "2026-12-07 市场外部竞品")

        # 10. 修复 updateHeaderStatsUI 确保 300 款统计不误过滤
        content = content.replace(
            "if (currentSnapshotFilter && currentSnapshotFilter !== 'all_dedup') {\n                curProds = curProds.filter(p => (p.snapshots || []).includes(currentSnapshotFilter) || (p.is_company && currentSourceFilter !== 'market'));\n            }",
            "// 最新单期全量 300 款模式，无需按旧快照二次截断"
        )

        # 11. 注入【产品ID聚合视图】CSS、切换栏、渲染引擎、行内SKU详情展开及产品级CSV导出
        content = re.sub(
            r'占全盘 [\d,]+ 条: <b id="kpi-sku-pct">',
            f'占全盘 {total_skus_cnt:,} 条: <b id="kpi-sku-pct">',
            content
        )

        prod_agg_css = """
        /* 📦 产品ID聚合视图与行内SKU详情展开样式 */
        .tab1-agg-switcher {
            display: inline-flex;
            align-items: center;
            gap: 4px;
            background: rgba(15, 23, 42, 0.9);
            border: 1px solid rgba(56, 189, 248, 0.35);
            border-radius: 8px;
            padding: 3px 6px;
        }
        .tab1-agg-switcher .agg-label {
            font-size: 11px;
            color: #94a3b8;
            font-weight: 700;
            padding: 0 4px;
        }
        .agg-pill-btn {
            border: 1px solid transparent;
            background: transparent;
            color: #cbd5e1;
            font-size: 12px;
            font-weight: 600;
            padding: 5px 11px;
            border-radius: 6px;
            cursor: pointer;
            transition: all 0.16s ease;
            white-space: nowrap;
        }
        .agg-pill-btn:hover {
            color: #fff;
            background: rgba(51, 65, 85, 0.6);
        }
        .agg-pill-btn.active {
            background: linear-gradient(135deg, #0284c7, #2563eb);
            color: #fff;
            border-color: #38bdf8;
            box-shadow: 0 0 10px rgba(56, 189, 248, 0.35);
        }
        .agg-prod-row {
            cursor: pointer;
            transition: background 0.15s ease;
        }
        .agg-prod-row:hover {
            background: rgba(56, 189, 248, 0.08) !important;
        }
        .agg-prod-row.expanded {
            background: rgba(37, 99, 235, 0.14) !important;
        }
        .agg-sku-count-pill {
            display: inline-flex;
            align-items: center;
            gap: 4px;
            padding: 3px 9px;
            border-radius: 999px;
            background: rgba(56, 189, 248, 0.16);
            border: 1px solid rgba(56, 189, 248, 0.45);
            color: #7dd3fc;
            font-size: 12px;
            font-weight: 700;
            font-family: ui-monospace, monospace;
            white-space: nowrap;
        }
        .agg-price-range-main {
            color: #34d399;
            font-weight: 800;
            font-size: 14px;
            font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
            white-space: nowrap;
        }
        .agg-price-range-sub {
            font-size: 11px;
            color: #94a3b8;
            margin-top: 2px;
            font-family: ui-monospace, monospace;
            white-space: nowrap;
        }
        .agg-expand-btn {
            display: inline-flex;
            align-items: center;
            gap: 4px;
            padding: 4px 10px;
            border-radius: 6px;
            border: 1px solid rgba(56, 189, 248, 0.5);
            background: rgba(2, 132, 199, 0.18);
            color: #7dd3fc;
            font-size: 11px;
            font-weight: 700;
            cursor: pointer;
            white-space: nowrap;
            transition: all 0.15s ease;
        }
        .agg-expand-btn:hover, .agg-expand-btn.open {
            background: #0284c7;
            color: #fff;
            border-color: #38bdf8;
        }
        .agg-drawer-row td {
            padding: 0 !important;
            background: rgba(10, 17, 32, 0.96) !important;
            border-bottom: 2px solid rgba(56, 189, 248, 0.35) !important;
        }
        .agg-drawer-box {
            padding: 12px 16px 14px 28px;
            border-left: 3px solid #38bdf8;
        }
        .agg-drawer-head {
            display: flex;
            align-items: center;
            justify-content: space-between;
            flex-wrap: wrap;
            gap: 8px;
            margin-bottom: 8px;
            font-size: 12px;
            color: #cbd5e1;
        }
        .agg-sub-table {
            width: 100%;
            border-collapse: collapse;
            font-size: 12px;
            background: rgba(15, 23, 42, 0.75);
            border: 1px solid rgba(51, 65, 85, 0.7);
            border-radius: 6px;
            overflow: hidden;
        }
        .agg-sub-table th {
            background: rgba(30, 41, 59, 0.9);
            color: #94a3b8;
            font-weight: 600;
            text-align: left;
            padding: 7px 10px;
            border-bottom: 1px solid #334155;
            font-size: 11px;
        }
        .agg-sub-table td {
            padding: 7px 10px !important;
            border-bottom: 1px solid rgba(51, 65, 85, 0.45) !important;
            color: #e2e8f0;
            vertical-align: middle;
        }
        .agg-sub-table tr:hover td {
            background: rgba(56, 189, 248, 0.08) !important;
        }
        .agg-trend-chip {
            display: inline-block;
            padding: 1px 6px;
            border-radius: 4px;
            font-size: 11px;
            font-weight: 700;
            margin-right: 3px;
            font-family: ui-monospace, monospace;
        }
        .agg-chip-up { background: rgba(239,68,68,0.18); color: #f87171; border: 1px solid rgba(239,68,68,0.4); }
        .agg-chip-down { background: rgba(16,185,129,0.18); color: #34d399; border: 1px solid rgba(16,185,129,0.4); }
        .agg-chip-same { background: rgba(148,163,184,0.15); color: #94a3b8; border: 1px solid rgba(148,163,184,0.3); }
        .agg-chip-new { background: rgba(139,92,246,0.18); color: #c4b5fd; border: 1px solid rgba(139,92,246,0.4); }
        """

        if "/* 📦 产品ID聚合视图与行内SKU详情展开样式 */" not in content:
            content = content.replace("    </style>\n</head>", prod_agg_css + "\n    </style>\n</head>", 1)

        # 替换 Tab 1 右侧操作栏，加入三态【聚合维度切换器】
        old_toolbar_block = """            <div style="display: flex; align-items: center; justify-content: flex-end; gap: 8px; flex-wrap: wrap;">
                <button class="btn-export" id="btn-tab1-view-mode" onclick="toggleTab1ViewMode()" style="background: rgba(37,99,235,0.2); border: 1px solid #3b82f6; color: #60a5fa;" title="切换紧凑单行宽表或展开主图标签">⚡ 模式：紧凑纯净宽表</button>
                <button class="btn-export" id="btn-tab1-card-toggle" onclick="toggleTab1CardMode()" style="background: rgba(148,163,184,0.12); border: 1px solid var(--border); color: #cbd5e1;" title="在透视大宽表与传统大卡片视图间切换">🗂️ 切换为传统大卡片</button>
                <button class="btn-export" onclick="resetColumnWidths()" style="background: rgba(15,23,42,0.8); border: 1px solid var(--border); color: #94a3b8;" title="恢复各列默认初始宽度">↔️ 恢复默认列宽</button>
                <button class="btn-export" onclick="exportCurrentCSV()">📥 导出当前结果为 CSV</button>
            </div>"""

        new_toolbar_block = """            <div style="display: flex; align-items: center; justify-content: flex-end; gap: 8px; flex-wrap: wrap;">
                <div class="tab1-agg-switcher" role="group" aria-label="聚合展示维度">
                    <span class="agg-label">聚合维度:</span>
                    <button class="agg-pill-btn active" id="btn-agg-sku" onclick="setTab1ViewType('table')" title="按单个 1.8m SKU 明细逐行展示">📋 SKU级别明细</button>
                    <button class="agg-pill-btn" id="btn-agg-product" onclick="setTab1ViewType('product')" title="按商品ID聚合展示：最低~最高价格段、命中SKU数量，支持点击展开每个产品的SKU详情">📦 产品ID聚合</button>
                    <button class="agg-pill-btn" id="btn-agg-card" onclick="setTab1ViewType('card')" title="按商品大卡片展开展示">🗂️ 卡片视图</button>
                </div>
                <button class="btn-export" id="btn-prod-expand-all" onclick="toggleAllProductDrawers()" style="display: none; background: rgba(16,185,129,0.16); border: 1px solid #10b981; color: #34d399;" title="一键展开或收起当前页全部产品的SKU明细">📂 展开全部SKU明细</button>
                <button class="btn-export" id="btn-tab1-view-mode" onclick="toggleTab1ViewMode()" style="background: rgba(37,99,235,0.2); border: 1px solid #3b82f6; color: #60a5fa;" title="切换紧凑单行宽表或展开主图标签">⚡ 模式：紧凑纯净宽表</button>
                <button class="btn-export" id="btn-tab1-reset-cols" onclick="resetColumnWidths()" style="background: rgba(15,23,42,0.8); border: 1px solid var(--border); color: #94a3b8;" title="恢复各列默认初始宽度">↔️ 恢复默认列宽</button>
                <button class="btn-export" id="btn-tab1-export-csv" onclick="exportCurrentCSV()">📥 导出当前结果为 CSV</button>
            </div>"""

        if old_toolbar_block in content:
            content = content.replace(old_toolbar_block, new_toolbar_block, 1)

        # 在 runCustomFilter 中接入 product 分支
        old_dispatch = """            if (window.tab1ViewType === 'card') {
                renderProductCards(matchedProducts, 'custom-results-container', true);
            } else {
                renderCustomSkuTable(matchedProducts, 'custom-results-container');
            }"""

        new_dispatch = """            if (window.tab1ViewType === 'card') {
                renderProductCards(matchedProducts, 'custom-results-container', true);
            } else if (window.tab1ViewType === 'product') {
                renderProductAggregatedTable(matchedProducts, 'custom-results-container');
            } else {
                renderCustomSkuTable(matchedProducts, 'custom-results-container');
            }"""

        if old_dispatch in content:
            content = content.replace(old_dispatch, new_dispatch, 1)

        # 注入产品ID聚合渲染引擎与交互函数
        prod_agg_js = """
        // =========================================================================
        // 📦 TAB 1 产品 ID 维度聚合分析引擎 (1行=1商品ID · 价格区间 · 命中SKU数 · 行内展开明细)
        // =========================================================================
        window.tab1ProdSortCol = 'rank';
        window.tab1ProdSortAsc = true;
        window.tab1ProdRenderLimit = 60;
        window.tab1ExpandedProdIds = new Set();
        window.tab1ProdExpandAll = false;
        window.tab1AggProductsCache = [];

        function setTab1ViewType(viewType) {
            window.tab1ViewType = viewType || 'table';
            document.querySelectorAll('.tab1-agg-switcher .agg-pill-btn').forEach(b => b.classList.remove('active'));
            if (window.tab1ViewType === 'product') {
                document.getElementById('btn-agg-product')?.classList.add('active');
            } else if (window.tab1ViewType === 'card') {
                document.getElementById('btn-agg-card')?.classList.add('active');
            } else {
                document.getElementById('btn-agg-sku')?.classList.add('active');
            }

            const modeBtn = document.getElementById('btn-tab1-view-mode');
            const resetBtn = document.getElementById('btn-tab1-reset-cols');
            const expAllBtn = document.getElementById('btn-prod-expand-all');
            const exportBtn = document.getElementById('btn-tab1-export-csv');

            if (modeBtn) modeBtn.style.display = (window.tab1ViewType === 'table' ? 'inline-flex' : 'none');
            if (resetBtn) resetBtn.style.display = (window.tab1ViewType === 'table' ? 'inline-flex' : 'none');
            if (expAllBtn) expAllBtn.style.display = (window.tab1ViewType === 'product' ? 'inline-flex' : 'none');
            if (exportBtn) {
                exportBtn.innerText = (window.tab1ViewType === 'product' ? '📥 导出产品聚合 CSV' : '📥 导出当前结果为 CSV');
            }

            runCustomFilter();
        }

        function sortTab1ProductTable(col) {
            if (window.tab1ProdSortCol === col) {
                window.tab1ProdSortAsc = !window.tab1ProdSortAsc;
            } else {
                window.tab1ProdSortCol = col;
                window.tab1ProdSortAsc = (col === 'rank' || col === 'min_price' || col === 'itemId' || col === 'shop');
            }
            if (window._LAST_FILTERED) {
                renderProductAggregatedTable(window._LAST_FILTERED, 'custom-results-container');
            }
        }

        function loadMoreTab1Products(step) {
            if (step === 99999) {
                window.tab1ProdRenderLimit = 99999;
            } else {
                window.tab1ProdRenderLimit += step;
            }
            if (window._LAST_FILTERED) {
                renderProductAggregatedTable(window._LAST_FILTERED, 'custom-results-container');
            }
        }

        function toggleProductSkuDrawer(itemId, event) {
            if (event) event.stopPropagation();
            const key = String(itemId);
            const drawerRow = document.getElementById('agg-drawer-' + key);
            const prodRow = document.getElementById('agg-row-' + key);
            const btn = document.getElementById('agg-btn-' + key);
            if (!drawerRow) return;

            const isOpen = drawerRow.style.display !== 'none';
            if (isOpen) {
                drawerRow.style.display = 'none';
                window.tab1ExpandedProdIds.delete(key);
                if (prodRow) prodRow.classList.remove('expanded');
                if (btn) {
                    btn.classList.remove('open');
                    btn.innerHTML = btn.getAttribute('data-closed-label') || '🔎 SKU明细 ▾';
                }
            } else {
                drawerRow.style.display = 'table-row';
                window.tab1ExpandedProdIds.add(key);
                if (prodRow) prodRow.classList.add('expanded');
                if (btn) {
                    btn.classList.add('open');
                    btn.innerHTML = btn.getAttribute('data-open-label') || '🔼 收起SKU';
                }
            }
        }

        function toggleAllProductDrawers() {
            window.tab1ProdExpandAll = !window.tab1ProdExpandAll;
            const btn = document.getElementById('btn-prod-expand-all');
            if (btn) {
                btn.innerText = window.tab1ProdExpandAll ? '📁 收起全部SKU明细' : '📂 展开全部SKU明细';
            }
            const rows = document.querySelectorAll('#v2-prod-tbody tr.agg-drawer-row');
            rows.forEach(tr => {
                const key = tr.getAttribute('data-item-id');
                const prodRow = document.getElementById('agg-row-' + key);
                const expBtn = document.getElementById('agg-btn-' + key);
                if (window.tab1ProdExpandAll) {
                    tr.style.display = 'table-row';
                    window.tab1ExpandedProdIds.add(key);
                    if (prodRow) prodRow.classList.add('expanded');
                    if (expBtn) {
                        expBtn.classList.add('open');
                        expBtn.innerHTML = expBtn.getAttribute('data-open-label') || '🔼 收起SKU';
                    }
                } else {
                    tr.style.display = 'none';
                    window.tab1ExpandedProdIds.delete(key);
                    if (prodRow) prodRow.classList.remove('expanded');
                    if (expBtn) {
                        expBtn.classList.remove('open');
                        expBtn.innerHTML = expBtn.getAttribute('data-closed-label') || '🔎 SKU明细 ▾';
                    }
                }
            });
        }

        function toggleDrawerOtherSkus(itemId, btnEl) {
            const box = document.getElementById('agg-other-skus-' + itemId);
            if (!box) return;
            const show = box.style.display === 'none';
            box.style.display = show ? 'block' : 'none';
            if (btnEl) {
                const cnt = btnEl.getAttribute('data-count') || '';
                btnEl.innerText = show ? `▼ 收起该商品其余非命中 SKU (${cnt} 个)` : `▶ 查看该商品其余不符合当前筛选条件的 SKU (${cnt} 个)`;
            }
        }

        function renderProductAggregatedTable(matchedProducts, containerId) {
            const container = document.getElementById(containerId);
            if (!container) return;

            if (!matchedProducts || matchedProducts.length === 0) {
                container.innerHTML = `<div class="empty-hint">🔍 没有找到符合当前条件的商品。</div>`;
                window.tab1AggProductsCache = [];
                return;
            }

            // 按商品 ID (itemId) 聚合（确保 1 行 = 1 唯一产品 ID）
            const groupedMap = new Map();
            matchedProducts.forEach(item => {
                const p = item.product;
                const key = String(p.itemId || p.unique_id || p.rank);
                if (!groupedMap.has(key)) {
                    groupedMap.set(key, {
                        product: p,
                        matchedSkus: [...(item.matchedSkus || [])],
                        otherSkus: [...(item.otherSkus || [])]
                    });
                } else {
                    const existing = groupedMap.get(key);
                    existing.matchedSkus.push(...(item.matchedSkus || []));
                }
            });

            const aggRows = [];
            groupedMap.forEach((entry, key) => {
                const p = entry.product;
                const mSkus = entry.matchedSkus;
                const oSkus = entry.otherSkus;
                const prices = mSkus.map(s => s.price).filter(v => v !== null && v !== undefined && !isNaN(v) && v > 0).sort((a, b) => a - b);
                const minP = prices.length ? prices[0] : (p.min_price || 0);
                const maxP = prices.length ? prices[prices.length - 1] : (p.max_price || 0);
                const medP = prices.length ? prices[Math.floor(prices.length / 2)] : (p.median_price || 0);
                const meanP = prices.length ? +(prices.reduce((a, b) => a + b, 0) / prices.length).toFixed(2) : (p.mean_price || 0);

                const heights = Array.from(new Set(mSkus.map(s => s.height).filter(h => h !== null && h !== undefined))).sort((a, b) => a - b);
                const hDisp = heights.length === 0 ? (p.height_display || '-') : (heights.length === 1 ? `${heights[0]}cm` : `${heights[0]}~${heights[heights.length - 1]}cm`);

                let upCnt = 0, downCnt = 0, sameCnt = 0, newCnt = 0;
                const diffs = [];
                mSkus.forEach(s => {
                    if (s.price_trend === 'up') upCnt++;
                    else if (s.price_trend === 'down') downCnt++;
                    else if (s.price_trend === 'same') sameCnt++;
                    else if (s.price_trend === 'new_sku' || s.price_trend === 'new_product') newCnt++;
                    if (s.price_diff !== null && s.price_diff !== undefined && !isNaN(s.price_diff)) {
                        diffs.push(s.price_diff);
                    }
                });
                const avgDiff = diffs.length ? +(diffs.reduce((a, b) => a + b, 0) / diffs.length).toFixed(1) : null;

                aggRows.push({
                    itemId: key,
                    unique_id: p.unique_id || key,
                    rank: p.rank,
                    prev_rank: p.market_rank_prev,
                    rank_change_text: p.rank_change_text || '-',
                    is_company: !!p.is_company,
                    source: p.is_company ? 'company' : 'market',
                    shop: p.shop || '',
                    title: p.title || '',
                    main_img_url: p.main_img_url || p.local_img_path || '',
                    link: getTmallDetailUrl(key) || p.link || '',
                    matched_sku_count: mSkus.length,
                    total_sku_count: p.sku_count || (mSkus.length + oSkus.length),
                    min_price: minP,
                    max_price: maxP,
                    price_span: +(maxP - minP).toFixed(2),
                    median_price: medP,
                    mean_price: meanP,
                    height_display: hDisp,
                    up_count: upCnt,
                    down_count: downCnt,
                    same_count: sameCnt,
                    new_count: newCnt,
                    avg_diff: avgDiff,
                    matchedSkus: mSkus,
                    otherSkus: oSkus,
                    product: p
                });
            });

            // 排序
            aggRows.sort((a, b) => {
                let valA = a[window.tab1ProdSortCol];
                let valB = b[window.tab1ProdSortCol];
                if (valA === null || valA === undefined) valA = -999999;
                if (valB === null || valB === undefined) valB = -999999;
                if (typeof valA === 'string') {
                    return window.tab1ProdSortAsc ? valA.localeCompare(valB) : valB.localeCompare(valA);
                }
                return window.tab1ProdSortAsc ? valA - valB : valB - valA;
            });

            window.tab1AggProductsCache = aggRows;

            const totalProdCount = aggRows.length;
            const totalMatchedSkus = aggRows.reduce((acc, r) => acc + r.matched_sku_count, 0);
            const displayed = aggRows.slice(0, window.tab1ProdRenderLimit);

            let html = `
                <div style="display: flex; align-items: center; justify-content: space-between; flex-wrap: wrap; gap: 8px; margin-bottom: 8px; padding: 8px 14px; background: rgba(2, 132, 199, 0.12); border: 1px solid rgba(56, 189, 248, 0.3); border-radius: 8px; font-size: 12px; color: #cbd5e1;">
                    <div>
                        📦 <b style="color: #38bdf8;">当前已按产品 ID 聚合展示</b>：共 <b style="color: #fff;">${totalProdCount}</b> 款唯一产品（聚合包含 <b style="color: #60a5fa;">${totalMatchedSkus}</b> 个符合当前筛选条件的 1.8m SKU）
                    </div>
                    <div style="color: #94a3b8;">💡 提示：点击任意产品行或右侧 <b style="color: #7dd3fc;">[🔎 查看SKU明细]</b> 即可展开该产品符合条件的全部 SKU 与涨跌详情</div>
                </div>
                <div class="v2-table-wrapper">
                    <table class="v2-table" id="v2-prod-table">
                        <thead>
                            <tr>
                                <th style="width: 68px; cursor: pointer;" onclick="sortTab1ProductTable('rank')">排名 ↕</th>
                                <th style="width: 105px;">分类归属</th>
                                <th style="width: 145px; cursor: pointer;" onclick="sortTab1ProductTable('shop')">品牌 / 店铺 ↕</th>
                                <th style="width: 130px; cursor: pointer;" onclick="sortTab1ProductTable('itemId')">商品 ID ↕</th>
                                <th style="width: 240px;">商品主图与标题 (悬停放大)</th>
                                <th style="width: 115px; cursor: pointer;" onclick="sortTab1ProductTable('matched_sku_count')">包含 SKU 数 ↕</th>
                                <th style="width: 215px; cursor: pointer;" onclick="sortTab1ProductTable('min_price')">最低~最高价格段 (1.8m) ↕</th>
                                <th style="width: 110px; cursor: pointer;" onclick="sortTab1ProductTable('max_price')">最高价 ↕</th>
                                <th style="width: 85px;">厚度区间</th>
                                <th style="width: 185px; cursor: pointer;" onclick="sortTab1ProductTable('up_count')">较上期SKU涨跌分布 ↕</th>
                                <th style="width: 135px;">符合条件 SKU 详情</th>
                                <th style="width: 72px;">天猫</th>
                            </tr>
                        </thead>
                        <tbody id="v2-prod-tbody">
            `;

            displayed.forEach(r => {
                const isExpanded = window.tab1ProdExpandAll || window.tab1ExpandedProdIds.has(r.itemId);
                const priceRangeStr = (r.min_price && r.max_price)
                    ? (Math.abs(r.min_price - r.max_price) < 0.01 ? `¥${r.min_price}` : `¥${r.min_price} ~ ¥${r.max_price}`)
                    : '无报价';
                const skuCountLabel = (r.matched_sku_count < r.total_sku_count)
                    ? `${r.matched_sku_count} / ${r.total_sku_count} 个`
                    : `${r.matched_sku_count} 个 SKU`;

                const trendChips = [];
                if (r.up_count > 0) trendChips.push(`<span class="agg-trend-chip agg-chip-up">📈${r.up_count}涨</span>`);
                if (r.down_count > 0) trendChips.push(`<span class="agg-trend-chip agg-chip-down">📉${r.down_count}降</span>`);
                if (r.same_count > 0) trendChips.push(`<span class="agg-trend-chip agg-chip-same">➖${r.same_count}平</span>`);
                if (r.new_count > 0) trendChips.push(`<span class="agg-trend-chip agg-chip-new">🆕${r.new_count}新</span>`);
                const avgDiffHtml = (r.avg_diff !== null && r.avg_diff !== 0)
                    ? `<div class="agg-price-range-sub">均变动: <b style="color:${r.avg_diff > 0 ? '#f87171' : '#34d399'};">${r.avg_diff > 0 ? '+' : ''}¥${r.avg_diff}</b></div>`
                    : '';

                const closedLabel = `🔎 查看SKU (${r.matched_sku_count}) ▾`;
                const openLabel = `🔼 收起SKU (${r.matched_sku_count})`;

                // 渲染展开后的 SKU 明细子表
                const matchedSubRows = r.matchedSkus.map((s, sIdx) => {
                    const origVal = s.orig || s.origin_price || null;
                    const disc = (origVal && s.price && origVal > s.price) ? Math.round((1 - s.price / origVal) * 100) : 0;
                    return `
                        <tr>
                            <td style="width: 42px; color: #64748b; text-align: center;">${sIdx + 1}</td>
                            <td style="width: 72px;">${s.height ? `<span class="sku-height-badge-clickable" onclick="quickFillHeightFilter(${s.height}, event)" title="点击填入厚度筛选">${s.height}cm</span>` : '<span style="color:#64748b;">-</span>'}</td>
                            <td><span style="color: #f1f5f9; font-weight: 500;">${escapeHtml(s.name)}</span></td>
                            <td style="width: 145px;">
                                <button class="sku-price-anchor-btn" onclick="quickFillSkuToFilters(${s.price}, ${s.height !== null && s.height !== undefined ? s.height : 'null'}, '${escapeJs(s.name)}', '${escapeJs(r.shop)}', '${escapeJs(r.title)}', '${r.unique_id}')" title="点击将此 SKU 价格与厚度填入顶部筛选">
                                    ￥${s.price !== null && s.price !== undefined ? Number(s.price).toFixed(2) : '无报价'} <span class="sku-anchor-tag">🎯筛选</span>
                                </button>
                            </td>
                            <td style="width: 215px;">${renderSkuPriceDiffBadge(s)}</td>
                            <td style="width: 120px; color: #94a3b8; font-family: ui-monospace, monospace;">
                                ${origVal ? `<span style="text-decoration: line-through;">¥${origVal}</span>` : '-'}
                                ${disc > 0 ? `<span class="v2-badge-discount" style="margin-left: 4px;">-${disc}%</span>` : ''}
                            </td>
                        </tr>
                    `;
                }).join('');

                let otherSkusDrawerHtml = '';
                if (r.otherSkus && r.otherSkus.length > 0) {
                    const otherSubRows = r.otherSkus.map((s, sIdx) => `
                        <tr style="opacity: 0.72;">
                            <td style="width: 42px; color: #64748b; text-align: center;">${sIdx + 1}</td>
                            <td style="width: 72px;">${s.height ? `${s.height}cm` : '-'}</td>
                            <td>${escapeHtml(s.name)}</td>
                            <td style="width: 145px; font-family: ui-monospace, monospace;">￥${s.price !== null && s.price !== undefined ? Number(s.price).toFixed(2) : '无报价'}</td>
                            <td style="width: 215px;">${renderSkuPriceDiffBadge(s)}</td>
                            <td style="width: 120px; color: #94a3b8;">${(s.orig || s.origin_price) ? '¥' + (s.orig || s.origin_price) : '-'}</td>
                        </tr>
                    `).join('');
                    otherSkusDrawerHtml = `
                        <div style="margin-top: 8px;">
                            <button type="button" class="btn-export" data-count="${r.otherSkus.length}" onclick="toggleDrawerOtherSkus('${r.itemId}', this)" style="font-size: 11px; padding: 3px 10px; background: rgba(51,65,85,0.45); border: 1px solid #475569; color: #cbd5e1;">
                                ▶ 查看该商品其余不符合当前筛选条件的 SKU (${r.otherSkus.length} 个)
                            </button>
                            <div id="agg-other-skus-${r.itemId}" style="display: none; margin-top: 6px;">
                                <table class="agg-sub-table">
                                    <tbody>${otherSubRows}</tbody>
                                </table>
                            </div>
                        </div>
                    `;
                }

                html += `
                    <tr class="agg-prod-row ${isExpanded ? 'expanded' : ''}" id="agg-row-${r.itemId}" onclick="toggleProductSkuDrawer('${r.itemId}', event)">
                        <td style="text-align: center; font-family: ui-monospace, monospace;">
                            <div style="font-weight: 800; color: #e2e8f0; font-size: 13px;">#${r.rank}</div>
                            <div style="font-size: 10px; color: #64748b;">${r.prev_rank ? '上期#' + r.prev_rank : '新上榜'}</div>
                        </td>
                        <td style="text-align: center; white-space: nowrap;">
                            ${renderLifecycleTag(r.product.lifecycle_status, r.rank_change_text, r.rank, r.is_company)}
                        </td>
                        <td title="${escapeHtml(r.shop)}">
                            <b style="color: #fff;">${escapeHtml(r.shop)}</b>
                        </td>
                        <td onclick="event.stopPropagation()">
                            <div class="item-id-cell-box">
                                <a href="${r.link}" target="_blank" rel="noopener noreferrer" class="item-id-jump-link" title="直达天猫详情页 (ID: ${r.itemId})">
                                    <span class="id-jump-icon">🛒</span>
                                    <span>${r.itemId}</span>
                                    <span class="id-external-arrow">↗</span>
                                </a>
                                <button class="item-id-copy-btn" onclick="copyItemId('${r.itemId}', event)" title="复制商品ID: ${r.itemId}">📋</button>
                            </div>
                        </td>
                        <td title="${escapeHtml(r.title)}">
                            <div style="display: flex; align-items: center; gap: 8px; overflow: hidden;">
                                <img src="${r.main_img_url}"
                                     class="thumb-img-trigger"
                                     onmouseenter="handleCardThumbEnter(event, '${escapeJs(r.main_img_url)}', '', '${escapeJs(r.title)}', '${escapeJs(r.shop)}', 'No.${r.rank}')"
                                     onmousemove="handleThumbMove(event)"
                                     onmouseleave="handleThumbLeave()"
                                     onerror="this.src='https://img.alicdn.com/bao/uploaded/i2/item_pic.jpg'">
                                <span style="overflow: hidden; text-overflow: ellipsis; white-space: nowrap; color: #f1f5f9;">${escapeHtml(r.title)}</span>
                            </div>
                        </td>
                        <td style="text-align: center;">
                            <span class="agg-sku-count-pill" title="符合当前筛选条件 ${r.matched_sku_count} 个 / 全商品共 ${r.total_sku_count} 个 1.8m SKU">${skuCountLabel}</span>
                        </td>
                        <td>
                            <div class="agg-price-range-main">${priceRangeStr}</div>
                            <div class="agg-price-range-sub">中位 ¥${r.median_price} · 均 ¥${r.mean_price}</div>
                        </td>
                        <td style="font-family: ui-monospace, monospace; color: #fbbf24; font-weight: 700;">
                            ${r.max_price ? '¥' + r.max_price : '-'}
                        </td>
                        <td>
                            <span class="v2-badge-height">${r.height_display}</span>
                        </td>
                        <td>
                            <div>${trendChips.join('') || '<span style="color:#64748b;font-size:11px;">-</span>'}</div>
                            ${avgDiffHtml}
                        </td>
                        <td style="text-align: center;">
                            <button type="button"
                                    class="agg-expand-btn ${isExpanded ? 'open' : ''}"
                                    id="agg-btn-${r.itemId}"
                                    data-closed-label="${closedLabel}"
                                    data-open-label="${openLabel}"
                                    onclick="toggleProductSkuDrawer('${r.itemId}', event)">
                                ${isExpanded ? openLabel : closedLabel}
                            </button>
                        </td>
                        <td onclick="event.stopPropagation()" style="text-align: center;">
                            <a href="${r.link}" target="_blank" rel="noopener noreferrer" class="btn-export" style="font-size: 11px; padding: 2px 7px; text-decoration: none; display: inline-block;">天猫 ↗</a>
                        </td>
                    </tr>
                    <tr class="agg-drawer-row" id="agg-drawer-${r.itemId}" data-item-id="${r.itemId}" style="display: ${isExpanded ? 'table-row' : 'none'};">
                        <td colspan="12">
                            <div class="agg-drawer-box">
                                <div class="agg-drawer-head">
                                    <div>
                                        <b style="color: #38bdf8;">📋 商品ID ${r.itemId}</b> · ${escapeHtml(r.shop)} ·
                                        符合当前筛选条件的 1.8m SKU 共 <b style="color: #34d399;">${r.matched_sku_count}</b> 个
                                        （价格段 <b style="color: #34d399;">${priceRangeStr}</b>，中位价 ¥${r.median_price}）
                                    </div>
                                    <button type="button" class="btn-export" style="font-size: 11px; padding: 2px 8px;" onclick="toggleProductSkuDrawer('${r.itemId}', event)">收起 ▲</button>
                                </div>
                                <table class="agg-sub-table">
                                    <thead>
                                        <tr>
                                            <th style="width: 42px; text-align: center;">#</th>
                                            <th style="width: 72px;">厚度</th>
                                            <th>1800mm×2000mm 具体 SKU 款型名称</th>
                                            <th style="width: 145px;">活动到手价</th>
                                            <th style="width: 215px;">较上期涨跌对比</th>
                                            <th style="width: 120px;">优惠前原价</th>
                                        </tr>
                                    </thead>
                                    <tbody>
                                        ${matchedSubRows}
                                    </tbody>
                                </table>
                                ${otherSkusDrawerHtml}
                            </div>
                        </td>
                    </tr>
                `;
            });

            html += `
                        </tbody>
                    </table>
                </div>
            `;

            if (totalProdCount > window.tab1ProdRenderLimit) {
                html += `
                    <div class="load-more-bar" style="margin-top: 10px;">
                        <div class="load-more-info">
                            已渲染 <b>${displayed.length}</b> 款产品 (共 <b>${totalProdCount}</b> 款符合条件的产品)
                        </div>
                        <div class="load-more-actions">
                            <button class="btn-load-more" onclick="loadMoreTab1Products(60)">👇 继续加载 60 款产品</button>
                            <button class="btn-load-all" onclick="loadMoreTab1Products(99999)">⚡ 显示全部 (${totalProdCount}款)</button>
                        </div>
                    </div>
                `;
            }

            container.innerHTML = html;
        }
        """

        if "function renderProductAggregatedTable(" not in content:
            content = content.replace(
                "function toggleTab1CardMode() {",
                prod_agg_js + "\n        function toggleTab1CardMode() {",
                1
            )

        # 升级 exportCurrentCSV 支持产品ID聚合导出
        old_export_head = """        function exportCurrentCSV() {
            const list = window._LAST_FILTERED || [];
            if (list.length === 0) {
                alert('当前暂无筛选数据可供导出！');
                return;
            }

            let csv = '\\uFEFF';"""

        new_export_head = """        function exportCurrentCSV() {
            const list = window._LAST_FILTERED || [];
            if (list.length === 0) {
                alert('当前暂无筛选数据可供导出！');
                return;
            }

            let csv = '\\uFEFF';
            if (window.tab1ViewType === 'product' && Array.isArray(window.tab1AggProductsCache) && window.tab1AggProductsCache.length > 0) {
                csv += '排名,上期排名,分类归属,品牌店铺,商品ID,商品标题,命中SKU数,全款总SKU数,最低到手价(1.8m),最高到手价(1.8m),中位到手价,均价,厚度区间,涨价SKU数,降价SKU数,持平SKU数,新增SKU数,商品链接\\n';
                window.tab1AggProductsCache.forEach(r => {
                    const row = [
                        r.rank,
                        r.prev_rank || '新上榜',
                        r.is_company ? '我方自营' : '市场竞品',
                        `"${(r.shop || '').replace(/"/g, '""')}"`,
                        `="${r.itemId}"`,
                        `"${(r.title || '').replace(/"/g, '""')}"`,
                        r.matched_sku_count,
                        r.total_sku_count,
                        r.min_price,
                        r.max_price,
                        r.median_price,
                        r.mean_price,
                        `"${r.height_display}"`,
                        r.up_count,
                        r.down_count,
                        r.same_count,
                        r.new_count,
                        r.link
                    ];
                    csv += row.join(',') + '\\n';
                });
                const blob = new Blob([csv], { type: 'text/csv;charset=utf-8;' });
                const url = URL.createObjectURL(blob);
                const a = document.createElement('a');
                a.href = url;
                a.download = `床垫排行榜_产品ID聚合分析_${new Date().toISOString().slice(0, 10)}.csv`;
                a.click();
                URL.revokeObjectURL(url);
                return;
            }"""

        if "床垫排行榜_产品ID聚合分析_" not in content and old_export_head in content:
            content = content.replace(old_export_head, new_export_head, 1)

        # 12. 注入【商品一二三级类目】CSS、筛选逻辑、宽表/产品聚合表/卡片徽章及CSV类目列
        cat_css = """
        /* 🏷️ 官方类目分布快捷筛选与叶子类目徽章样式 */
        .cat-filter-bar {
            display: flex;
            align-items: center;
            justify-content: space-between;
            gap: 8px;
            flex-wrap: wrap;
            margin: 0 0 14px 0;
            padding: 9px 16px;
            background: linear-gradient(135deg, rgba(15, 23, 42, 0.9), rgba(49, 46, 129, 0.28));
            border: 1px solid rgba(167, 139, 250, 0.3);
            border-radius: 10px;
        }
        .cat-pills {
            display: flex;
            align-items: center;
            gap: 6px;
            flex-wrap: wrap;
        }
        .cat-pill-btn {
            padding: 4px 10px;
            border-radius: 999px;
            font-size: 11.5px;
            font-weight: 600;
            cursor: pointer;
            border: 1px solid rgba(139, 92, 246, 0.35);
            background: rgba(15, 23, 42, 0.72);
            color: #ddd6fe;
            transition: all 0.16s ease;
            white-space: nowrap;
        }
        .cat-pill-btn:hover {
            border-color: #a78bfa;
            color: #fff;
            background: rgba(124, 58, 237, 0.3);
        }
        .cat-pill-btn.active {
            background: linear-gradient(135deg, #7c3aed, #4f46e5);
            border-color: #c4b5fd;
            color: #fff;
            box-shadow: 0 0 10px rgba(139, 92, 246, 0.45);
        }
        .cat-leaf-badge {
            display: inline-flex;
            align-items: center;
            gap: 3px;
            padding: 2px 7px;
            border-radius: 4px;
            font-size: 11px;
            font-weight: 600;
            background: rgba(139, 92, 246, 0.16);
            color: #c4b5fd;
            border: 1px solid rgba(139, 92, 246, 0.4);
            white-space: nowrap;
            cursor: pointer;
        }
        .cat-leaf-badge:hover {
            background: rgba(139, 92, 246, 0.32);
            color: #fff;
        }
        """
        if "/* 🏷️ 官方类目分布快捷筛选与叶子类目徽章样式 */" not in content:
            content = content.replace("    </style>\n</head>", cat_css + "\n    </style>\n</head>", 1)

        cat_js_helper = """
        var currentCategoryFilter = 'all';

        function setCategoryFilter(catName, event) {
            if (event) event.stopPropagation();
            currentCategoryFilter = catName || 'all';
            document.querySelectorAll('#cat-filter-pills .cat-pill-btn').forEach(b => {
                b.classList.toggle('active', b.getAttribute('data-cat') === currentCategoryFilter);
            });
            runCustomFilter();
        }

        function renderCategoryBadge(leafName, catPath, leafId) {
            const name = leafName || '未分类';
            const tip = catPath ? `${catPath}${leafId ? ' (ID:' + leafId + ')' : ''} · 点击仅看此类目` : `${name} · 点击仅看此类目`;
            return `<span class="cat-leaf-badge" onclick="setCategoryFilter('${escapeJs(name)}', event)" title="${escapeHtml(tip)}">🏷️ ${escapeHtml(name)}</span>`;
        }
        """
        if "function setCategoryFilter(" not in content:
            content = content.replace(
                "var currentPriceChangeFilter = 'all';",
                "var currentPriceChangeFilter = 'all';\n" + cat_js_helper,
                1
            )

        # 在 runCustomFilter 中接入 currentCategoryFilter 过滤
        if "currentCategoryFilter" not in content or "p.leaf_category_name || '未分类'" not in content:
            content = content.replace(
                "if (isTab1FavOnly) {\n                sourceProds = sourceProds.filter(p => favRankSet.has(p.unique_id || p.rank));\n            }",
                """if (typeof currentCategoryFilter !== 'undefined' && currentCategoryFilter && currentCategoryFilter !== 'all') {
                sourceProds = sourceProds.filter(p => (p.leaf_category_name || '未分类') === currentCategoryFilter);
            }
            if (isTab1FavOnly) {
                sourceProds = sourceProds.filter(p => favRankSet.has(p.unique_id || p.rank));
            }""",
                1
            )

        # 在 SKU 宽表 (renderCustomSkuTable) 接入 leaf_category_name 列
        if "leaf_category_name: p.leaf_category_name" not in content:
            content = content.replace(
                "shop: p.shop,\n                        itemId:",
                """shop: p.shop,
                        leaf_category_name: p.leaf_category_name || '未分类',
                        leaf_category_id: p.leaf_category_id || '',
                        category_path: p.category_path || '',
                        itemId:""",
                1
            )
            content = content.replace(
                '<th data-col="shop" style="width: 140px;" onclick="sortTab1Table(\'shop\')">品牌 / 店铺 ↕</th>',
                """<th data-col="leaf_category_name" style="width: 118px;" onclick="sortTab1Table('leaf_category_name')">叶子类目 ↕</th>
                                <th data-col="shop" style="width: 140px;" onclick="sortTab1Table('shop')">品牌 / 店铺 ↕</th>""",
                1
            )
            content = content.replace(
                """                        <!-- 品牌 / 店铺 -->
                        <td title="${escapeHtml(s.shop)}">""",
                """                        <!-- 叶子类目 -->
                        <td style="white-space: nowrap;">
                            ${renderCategoryBadge(s.leaf_category_name, s.category_path, s.leaf_category_id)}
                        </td>

                        <!-- 品牌 / 店铺 -->
                        <td title="${escapeHtml(s.shop)}">""",
                1
            )

        # 在 产品ID聚合视图 (renderProductAggregatedTable) 接入 leaf_category_name 列
        if "leaf_category_name: p.leaf_category_name || '未分类'" not in content or "sortTab1ProductTable('leaf_category_name')" not in content:
            content = content.replace(
                "shop: p.shop || '',\n                    title: p.title || '',",
                """shop: p.shop || '',
                    leaf_category_name: p.leaf_category_name || '未分类',
                    leaf_category_id: p.leaf_category_id || '',
                    parent_category_name: p.parent_category_name || '',
                    root_category_name: p.root_category_name || '',
                    category_path: p.category_path || '',
                    title: p.title || '',""",
                1
            )
            content = content.replace(
                "<th style=\"width: 145px; cursor: pointer;\" onclick=\"sortTab1ProductTable('shop')\">品牌 / 店铺 ↕</th>",
                """<th style="width: 118px; cursor: pointer;" onclick="sortTab1ProductTable('leaf_category_name')">叶子类目 ↕</th>
                                <th style="width: 145px; cursor: pointer;" onclick="sortTab1ProductTable('shop')">品牌 / 店铺 ↕</th>""",
                1
            )
            content = content.replace(
                """                        <td title="${escapeHtml(r.shop)}">
                            <b style="color: #fff;">${escapeHtml(r.shop)}</b>
                        </td>""",
                """                        <td style="white-space: nowrap;">
                            ${renderCategoryBadge(r.leaf_category_name, r.category_path, r.leaf_category_id)}
                        </td>
                        <td title="${escapeHtml(r.shop)}">
                            <b style="color: #fff;">${escapeHtml(r.shop)}</b>
                        </td>""",
                1
            )
            content = content.replace('<td colspan="12">', '<td colspan="13">', 1)

        # 在商品卡片顶部 stats strip 展示类目徽章
        if "p.leaf_category_name ? `<div class=\"stat-item\"" not in content:
            content = content.replace(
                '<div class="stat-highlight">1.8m SKU: <b>${p.sku_count} 个</b></div>',
                '${p.leaf_category_name ? `<div class="stat-item" style="background: rgba(139,92,246,0.14); border-color: rgba(139,92,246,0.38); color: #ddd6fe;" title="${escapeHtml(p.category_path || p.leaf_category_name)}">类目: <b>${escapeHtml(p.leaf_category_name)}</b></div>` : \'\'}\n                            <div class="stat-highlight">1.8m SKU: <b>${p.sku_count} 个</b></div>',
                1
            )

        # 在前端导出产品聚合 CSV 中补充类目字段
        if "叶子类目,完整类目路径,品牌店铺" not in content:
            content = content.replace(
                "csv += '排名,上期排名,分类归属,品牌店铺,商品ID,商品标题,命中SKU数",
                "csv += '排名,上期排名,分类归属,一级类目,二级类目,叶子类目,完整类目路径,品牌店铺,商品ID,商品标题,命中SKU数",
                1
            )
            content = content.replace(
                "r.is_company ? '我方自营' : '市场竞品',\n                        `\"${(r.shop || '').replace(/\"/g, '\"\"')}\"`",
                """r.is_company ? '我方自营' : '市场竞品',
                        `"${(r.root_category_name || '').replace(/"/g, '""')}"`,
                        `"${(r.parent_category_name || '').replace(/"/g, '""')}"`,
                        `"${(r.leaf_category_name || '').replace(/"/g, '""')}"`,
                        `"${(r.category_path || '').replace(/"/g, '""')}"`,
                        `"${(r.shop || '').replace(/"/g, '""')}"`""",
                1
            )

        # 13. 升级 Tab 5【材质/卖点拥挤度全景矩阵】：支持自定义材质与卖点规则、排除词、以及与对比组筛选范围(全域/主图/标题/SKU/类目)实时同步
        crowd_custom_css = """
        /* 🧱🎯 自定义材质/卖点拥挤度规则编辑器样式 */
        .crowd-rule-bar {
            display: flex;
            flex-direction: column;
            gap: 10px;
            width: 100%;
        }
        .crowd-rule-top {
            display: flex;
            align-items: center;
            justify-content: space-between;
            flex-wrap: wrap;
            gap: 10px;
        }
        .crowd-scope-sync-box {
            display: inline-flex;
            align-items: center;
            gap: 6px;
            background: rgba(15, 23, 42, 0.85);
            border: 1px solid rgba(56, 189, 248, 0.4);
            border-radius: 7px;
            padding: 4px 10px;
            font-size: 12px;
            color: #cbd5e1;
        }
        .crowd-scope-select {
            background: #0f172a;
            color: #7dd3fc;
            border: 1px solid #334155;
            border-radius: 5px;
            padding: 3px 8px;
            font-size: 12px;
            font-weight: 600;
            cursor: pointer;
        }
        .crowd-rule-chips {
            display: flex;
            align-items: center;
            flex-wrap: wrap;
            gap: 6px;
        }
        .crowd-rule-chip {
            display: inline-flex;
            align-items: center;
            gap: 5px;
            padding: 3px 9px;
            border-radius: 6px;
            background: rgba(30, 41, 59, 0.85);
            border: 1px solid rgba(148, 163, 184, 0.3);
            font-size: 11.5px;
            color: #e2e8f0;
        }
        .crowd-rule-chip .chip-inc { color: #38bdf8; font-family: ui-monospace, monospace; font-size: 10.5px; }
        .crowd-rule-chip .chip-exc { color: #f87171; font-family: ui-monospace, monospace; font-size: 10.5px; }
        .crowd-rule-editor {
            background: rgba(15, 23, 42, 0.92);
            border: 1px solid rgba(56, 189, 248, 0.35);
            border-radius: 8px;
            padding: 12px;
            display: flex;
            flex-direction: column;
            gap: 8px;
        }
        .crowd-rule-edit-row {
            display: grid;
            grid-template-columns: 140px 1fr 180px 58px;
            gap: 8px;
            align-items: center;
        }
        .crowd-rule-edit-row input {
            background: #1e293b;
            border: 1px solid #334155;
            color: #f1f5f9;
            border-radius: 5px;
            padding: 5px 8px;
            font-size: 12px;
        }
        .crowd-rule-edit-row input:focus {
            outline: none;
            border-color: #38bdf8;
        }
        .crowd-rule-del-btn {
            background: rgba(239, 68, 68, 0.16);
            border: 1px solid rgba(239, 68, 68, 0.45);
            color: #f87171;
            border-radius: 5px;
            padding: 4px 8px;
            font-size: 11.5px;
            cursor: pointer;
        }
        .crowd-rule-del-btn:hover { background: #dc2626; color: #fff; }
        .crowd-scope-badge-th {
            display: inline-block;
            margin-left: 5px;
            padding: 1px 6px;
            border-radius: 4px;
            font-size: 10px;
            font-weight: 600;
            background: rgba(56, 189, 248, 0.16);
            color: #7dd3fc;
            border: 1px solid rgba(56, 189, 248, 0.35);
        }
        .crowd-rule-subhint {
            font-size: 10.5px;
            color: #94a3b8;
            font-weight: 400;
            margin-top: 2px;
        }
        """
        if "/* 🧱🎯 自定义材质/卖点拥挤度规则编辑器样式 */" not in content:
            content = content.replace("    </style>\n</head>", crowd_custom_css + "\n    </style>\n</head>", 1)

        # 13.1 在 Tab 5 对比组下拉框增加【📂 仅官方类目】选项，并让全域去重提示含类目
        if '<option value="category"' not in content:
            content = content.replace(
                """                                <option value="sku" ${g.scope === 'sku' ? 'selected' : ''}>🏷️ 仅SKU规格</option>
                            </select>""",
                """                                <option value="sku" ${g.scope === 'sku' ? 'selected' : ''}>🏷️ 仅SKU规格</option>
                                <option value="category" ${g.scope === 'category' ? 'selected' : ''}>📂 仅官方类目</option>
                            </select>""",
                1
            )

        # 13.2 升级 isProductMatchKeyword 与 isProductMatchExclude：支持 category 维度，且 all 全域去重覆盖 标题+店铺+主图+类目+SKU 任意一项
        if "scope === 'category'" not in content:
            content = content.replace(
                "            const titleShopText = (p.title || '') + ' ' + (p.shop || '');\n\n            if (scope === 'main_image') {",
                """            const titleShopText = (p.title || '') + ' ' + (p.shop || '');
            const catText = (p.leaf_category_name || '') + ' ' + (p.category_path || '');

            if (scope === 'category') {
                const lowerCat = catText.toLowerCase();
                const prodMatch = tokens.some(t => lowerCat.includes(t));
                return { matchProd: prodMatch, matchSkuFunc: () => prodMatch };
            } else if (scope === 'main_image') {""",
                1
            )
            content = content.replace(
                "                const lowerAllProd = (titleShopText + ' ' + ocrText).toLowerCase();",
                "                const lowerAllProd = (titleShopText + ' ' + catText + ' ' + ocrText).toLowerCase();",
                1
            )
            content = content.replace(
                "            const titleShopText = ((p.title || '') + ' ' + (p.shop || '')).toLowerCase();\n            const allProdText = (titleShopText + ' ' + ocrText);",
                """            const titleShopText = ((p.title || '') + ' ' + (p.shop || '')).toLowerCase();
            const catText = ((p.leaf_category_name || '') + ' ' + (p.category_path || '')).toLowerCase();
            const allProdText = (titleShopText + ' ' + catText + ' ' + ocrText);""",
                1
            )
            content = content.replace(
                "            if (scope === 'main_image') {\n                const prodExcluded = excludeTokens.some(t => ocrText.includes(t));",
                """            if (scope === 'category') {
                const prodExcluded = excludeTokens.some(t => catText.includes(t));
                return { prodExcluded: prodExcluded, isSkuExcluded: () => prodExcluded };
            } else if (scope === 'main_image') {
                const prodExcluded = excludeTokens.some(t => ocrText.includes(t));""",
                1
            )

        # 13.3 在拥挤度维度选项卡新增【🎯 卖点分类拥挤度】按钮
        if 'id="btn-crowd-dim-selling_point"' not in content:
            content = content.replace(
                """                    <button class="crowd-nav-btn" id="btn-crowd-dim-material" onclick="switchCrowdDim('material')" title="【材质分类拥挤度】：统计天然乳胶、S型黄麻、环保椰棕、记忆棉、独立弹簧等用料在各组中的渗透率与集中堆叠度">
                        <span>🌿</span> 材质分类拥挤度
                    </button>""",
                """                    <button class="crowd-nav-btn" id="btn-crowd-dim-material" onclick="switchCrowdDim('material')" title="【材质分类拥挤度】：支持自定义编辑材料规则（默认含乳胶/黄麻/椰棕/记忆棉/四叶草/独立簧/独立袋），匹配范围实时同步对比组筛选维度">
                        <span>🌿</span> 材质分类拥挤度
                    </button>
                    <button class="crowd-nav-btn" id="btn-crowd-dim-selling_point" onclick="switchCrowdDim('selling_point')" title="【卖点分类拥挤度】：支持自定义编辑卖点规则与排除词（默认含无胶/护脊/硬/软[排除软硬适中]/适中/双面/单面/可调），匹配范围实时同步对比组筛选维度">
                        <span>🎯</span> 卖点分类拥挤度
                    </button>""",
                1
            )
            content = content.replace(
                "<b>💰 价格段 / 📏 厚度段 / 🌿 材质分类 / 🏆 排名段 / 🧬 全维度组合</b> 5大维度",
                "<b>💰 价格段 / 📏 厚度段 / 🌿 材质分类 / 🎯 卖点分类 / 🏆 排名段 / 🧬 全维度组合</b> 6大维度"
            )

        # 13.4 注入可自定义材质/卖点规则存储、智能排除匹配引擎、控制栏与实时同步逻辑
        crowd_rule_engine_js = """
        // =========================================================================
        // 🧱🎯 可自定义材质 & 卖点拥挤度分析规则引擎（支持排除词 & 与对比组筛选范围实时同步）
        // =========================================================================
        const DEFAULT_CROWD_MATERIAL_RULES = [
            { id: 'm_latex', name: '乳胶', include: '乳胶', exclude: '' },
            { id: 'm_jute', name: '黄麻', include: '黄麻', exclude: '' },
            { id: 'm_coir', name: '椰棕', include: '椰棕', exclude: '' },
            { id: 'm_mem', name: '记忆棉', include: '记忆棉', exclude: '' },
            { id: 'm_clover', name: '四叶草', include: '四叶草', exclude: '' },
            { id: 'm_ind_spring', name: '独立簧', include: '独立簧/独立弹簧', exclude: '' },
            { id: 'm_ind_pocket', name: '独立袋 / 独特袋', include: '独立袋/独袋/独特袋', exclude: '' }
        ];

        const DEFAULT_CROWD_SELLING_POINT_RULES = [
            { id: 's_noglue', name: '无胶', include: '无胶/0胶/零胶', exclude: '' },
            { id: 's_spine', name: '护脊', include: '护脊', exclude: '' },
            { id: 's_firm', name: '硬', include: '硬', exclude: '' },
            { id: 's_soft', name: '软', include: '软', exclude: '软硬适中' },
            { id: 's_medium', name: '适中', include: '适中', exclude: '' },
            { id: 's_double', name: '双面', include: '双面', exclude: '' },
            { id: 's_single', name: '单面', include: '单面', exclude: '' },
            { id: 's_adjust', name: '可调', include: '可调', exclude: '' }
        ];

        const CROWD_RULES_STORAGE_KEY = 'crowd_custom_rules_v1';
        window.crowdRuleEditorOpen = false;

        function loadCrowdCustomRules() {
            try {
                const raw = localStorage.getItem(CROWD_RULES_STORAGE_KEY);
                if (raw) {
                    const parsed = JSON.parse(raw);
                    if (parsed && Array.isArray(parsed.material) && Array.isArray(parsed.selling_point)) {
                        return parsed;
                    }
                }
            } catch (e) {}
            return {
                material: DEFAULT_CROWD_MATERIAL_RULES.map(x => ({ ...x })),
                selling_point: DEFAULT_CROWD_SELLING_POINT_RULES.map(x => ({ ...x }))
            };
        }

        function saveCrowdCustomRules() {
            try {
                localStorage.setItem(CROWD_RULES_STORAGE_KEY, JSON.stringify(CROWD_STATE.customRules));
            } catch (e) {}
        }

        function splitRuleTokens(str) {
            return String(str || '').trim().toLowerCase().split(/[\\s,，|/／]+/).filter(Boolean);
        }

        // 智能文本规则匹配：
        // - 若排除词包含目标词本身（例如 include='软', exclude='软硬适中'），先剔除该复合干扰短语再判定是否仍含目标词
        // - 若排除词与目标词独立（例如 include='乳胶', exclude='椰棕'），则命中排除词直接否决
        function textMatchesCrowdRule(rawText, incTokens, excTokens) {
            if (!rawText || !incTokens.length) return false;
            let txt = String(rawText).toLowerCase();
            const phraseExcludes = [];
            const strictExcludes = [];
            excTokens.forEach(ex => {
                if (incTokens.some(inc => ex.includes(inc))) phraseExcludes.push(ex);
                else strictExcludes.push(ex);
            });
            if (strictExcludes.some(ex => txt.includes(ex))) return false;
            phraseExcludes.forEach(ex => { txt = txt.split(ex).join(''); });
            return incTokens.some(inc => txt.includes(inc));
        }

        function getCrowdScopeLabel(scope) {
            const map = {
                sync_group: '🔗 同步各对比组筛选范围',
                all: '🌐 全域任意(标题/SKU/类目/主图)',
                sku: '🏷️ 仅SKU规格',
                title: '📝 仅商品标题',
                category: '📂 仅官方类目',
                main_image: '🎯 仅主图内容'
            };
            return map[scope] || map.all;
        }

        function getEffectiveCrowdScopeForGroup(groupObj) {
            const mode = CROWD_STATE.ruleScopeMode || 'sync_group';
            if (mode === 'sync_group') {
                return (groupObj && groupObj.scope) ? groupObj.scope : 'all';
            }
            return mode;
        }

        function getEffectiveBenchmarkScope(results) {
            const mode = CROWD_STATE.ruleScopeMode || 'sync_group';
            if (mode !== 'sync_group') return mode;
            if (Array.isArray(results) && results.length > 0) {
                const scopes = Array.from(new Set(results.map(r => (r.group && r.group.scope) || 'all')));
                if (scopes.length === 1) return scopes[0];
            }
            return 'all';
        }

        // 按指定匹配范围判定单个商品（及其命中SKU）是否包含指定材质/卖点规则
        function matchProductByCrowdRule(p, matchedSkus, rule, scope) {
            const incTokens = splitRuleTokens(rule.include);
            const excTokens = splitRuleTokens(rule.exclude);
            if (!incTokens.length) return false;

            const effScope = scope || 'all';
            const skusToCheck = (Array.isArray(matchedSkus) && matchedSkus.length > 0) ? matchedSkus : (p.skus || []);
            const imgData = p.main_image || (typeof MAIN_IMAGE_DATA !== 'undefined' && MAIN_IMAGE_DATA[p.rank]) || {};
            const ocrText = (p.ocr_raw || imgData.ocr_raw || '') + ' ' +
                            ((p.selling_points || imgData.selling_points || []).join(' ')) + ' ' +
                            ((p.marketing_text || imgData.marketing_text || []).join(' '));
            const titleText = (p.title || '');
            const catText = (p.leaf_category_name || '') + ' ' + (p.category_path || '');

            if (effScope === 'sku') {
                return skusToCheck.some(s => textMatchesCrowdRule(s.name || '', incTokens, excTokens));
            } else if (effScope === 'title') {
                return textMatchesCrowdRule(titleText, incTokens, excTokens);
            } else if (effScope === 'category') {
                return textMatchesCrowdRule(catText, incTokens, excTokens);
            } else if (effScope === 'main_image') {
                return textMatchesCrowdRule(ocrText, incTokens, excTokens);
            } else {
                // 'all' 全域任意一项包含：标题 / 类目 / 主图 / 任意命中SKU
                if (textMatchesCrowdRule(titleText, incTokens, excTokens)) return true;
                if (textMatchesCrowdRule(catText, incTokens, excTokens)) return true;
                if (textMatchesCrowdRule(ocrText, incTokens, excTokens)) return true;
                return skusToCheck.some(s => textMatchesCrowdRule(s.name || '', incTokens, excTokens));
            }
        }

        function setCrowdRuleScopeMode(mode) {
            CROWD_STATE.ruleScopeMode = mode || 'sync_group';
            if (typeof lastCompareResults !== 'undefined' && lastCompareResults && lastCompareResults.length > 0) {
                renderCrowdMatrix(lastCompareResults);
            }
        }

        function toggleCrowdRuleEditor() {
            window.crowdRuleEditorOpen = !window.crowdRuleEditorOpen;
            renderCrowdControlBar();
        }

        function updateCrowdRuleField(dim, idx, field, val) {
            const list = CROWD_STATE.customRules[dim];
            if (!list || !list[idx]) return;
            list[idx][field] = val;
            saveCrowdCustomRules();
            if (typeof lastCompareResults !== 'undefined' && lastCompareResults && lastCompareResults.length > 0) {
                renderCrowdMatrix(lastCompareResults, true);
            }
        }

        function deleteCrowdRule(dim, idx) {
            const list = CROWD_STATE.customRules[dim];
            if (!list) return;
            list.splice(idx, 1);
            saveCrowdCustomRules();
            renderCrowdControlBar();
            if (typeof lastCompareResults !== 'undefined' && lastCompareResults && lastCompareResults.length > 0) {
                renderCrowdMatrix(lastCompareResults);
            }
        }

        function addCrowdRule(dim) {
            const nameEl = document.getElementById('new-crowd-rule-name');
            const incEl = document.getElementById('new-crowd-rule-inc');
            const excEl = document.getElementById('new-crowd-rule-exc');
            const name = (nameEl?.value || '').trim();
            const inc = (incEl?.value || '').trim() || name;
            const exc = (excEl?.value || '').trim();
            if (!name || !inc) {
                alert('请至少填写规则名称或包含关键词！');
                return;
            }
            CROWD_STATE.customRules[dim].push({
                id: 'custom_' + Date.now(),
                name: name,
                include: inc,
                exclude: exc
            });
            saveCrowdCustomRules();
            renderCrowdControlBar();
            if (typeof lastCompareResults !== 'undefined' && lastCompareResults && lastCompareResults.length > 0) {
                renderCrowdMatrix(lastCompareResults);
            }
        }

        function resetCrowdRules(dim) {
            CROWD_STATE.customRules[dim] = (dim === 'selling_point' ? DEFAULT_CROWD_SELLING_POINT_RULES : DEFAULT_CROWD_MATERIAL_RULES).map(x => ({ ...x }));
            saveCrowdCustomRules();
            renderCrowdControlBar();
            if (typeof lastCompareResults !== 'undefined' && lastCompareResults && lastCompareResults.length > 0) {
                renderCrowdMatrix(lastCompareResults);
            }
        }
        """

        if "DEFAULT_CROWD_MATERIAL_RULES" not in content:
            content = content.replace(
                "let CROWD_STATE = {",
                crowd_rule_engine_js + "\n        let CROWD_STATE = {",
                1
            )

        if "ruleScopeMode:" not in content:
            content = content.replace(
                "material: { crossDim: 'price', step: 800 },",
                """material: { crossDim: 'price', step: 800 },
            ruleScopeMode: 'sync_group', // 'sync_group' | 'all' | 'sku' | 'title' | 'category' | 'main_image'
            customRules: loadCrowdCustomRules(),""",
                1
            )

        # 13.5 升级 renderCrowdControlBar：material 与 selling_point 展示范围同步器 + 可折叠自定义规则编辑器
        old_mat_ctrl = """            } else if (dim === 'material') {
                inputsHtml = `
                    <div class="crowd-ctrl-inputs">
                        <span><b>材质细分模式:</b> 核心用料在各对比分类中的集中渗透率与重叠密度</span>
                        <span style="color: var(--text-dim); font-size: 12px;">(涵盖 天然乳胶 / S型黄麻 / 环保椰棕 / 记忆棉 / 独立弹簧 / 0胶水 / 空气纤维 / 高密海绵)</span>
                    </div>
                `;"""

        new_mat_ctrl = """            } else if (dim === 'material' || dim === 'selling_point') {
                const isMat = (dim === 'material');
                const dimLabel = isMat ? '🧱 材质包含分析' : '🎯 卖点包含分析';
                const rules = (CROWD_STATE.customRules && CROWD_STATE.customRules[dim]) || [];
                const curScopeMode = CROWD_STATE.ruleScopeMode || 'sync_group';

                const chipsHtml = rules.map(r => `
                    <span class="crowd-rule-chip" title="包含: ${escapeHtml(r.include)}${r.exclude ? ' ｜ 排除: ' + escapeHtml(r.exclude) : ''}">
                        <b>${escapeHtml(r.name)}</b>
                        <span class="chip-inc">含:${escapeHtml(r.include)}</span>
                        ${r.exclude ? `<span class="chip-exc">排:${escapeHtml(r.exclude)}</span>` : ''}
                    </span>
                `).join('');

                let editorHtml = '';
                if (window.crowdRuleEditorOpen) {
                    const editRowsHtml = rules.map((r, idx) => `
                        <div class="crowd-rule-edit-row">
                            <input type="text" value="${escapeHtml(r.name)}" placeholder="显示名称" oninput="updateCrowdRuleField('${dim}', ${idx}, 'name', this.value)">
                            <input type="text" value="${escapeHtml(r.include)}" placeholder="包含关键词（多同义词用 / 分隔，如: 独立簧/独立弹簧）" oninput="updateCrowdRuleField('${dim}', ${idx}, 'include', this.value)">
                            <input type="text" value="${escapeHtml(r.exclude || '')}" placeholder="排除词（选填，如: 软硬适中）" oninput="updateCrowdRuleField('${dim}', ${idx}, 'exclude', this.value)">
                            <button type="button" class="crowd-rule-del-btn" onclick="deleteCrowdRule('${dim}', ${idx})">删除</button>
                        </div>
                    `).join('');
                    editorHtml = `
                        <div class="crowd-rule-editor">
                            <div style="display: flex; align-items: center; justify-content: space-between; flex-wrap: wrap; gap: 6px; font-size: 11.5px; color: #94a3b8;">
                                <span>✏️ <b style="color:#38bdf8;">实时自定义规则</b>（修改立即生效并自动保存到本地；多同义词用 <code style="color:#fbbf24;">/</code> 分隔；排除词如 <code style="color:#f87171;">软硬适中</code> 会精准剔除干扰短语）</span>
                                <button type="button" class="btn-export" style="font-size: 11px; padding: 2px 8px;" onclick="resetCrowdRules('${dim}')">↺ 恢复默认规则</button>
                            </div>
                            <div class="crowd-rule-edit-row" style="font-size: 11px; color: #64748b; font-weight: 700;">
                                <span>标签名称</span>
                                <span>包含关键词（任意命中即算包含，多词用 / 分隔）</span>
                                <span>排除词（选填）</span>
                                <span>操作</span>
                            </div>
                            ${editRowsHtml}
                            <div class="crowd-rule-edit-row" style="border-top: 1px dashed #334155; padding-top: 8px; margin-top: 2px;">
                                <input type="text" id="new-crowd-rule-name" placeholder="+ 新增标签名">
                                <input type="text" id="new-crowd-rule-inc" placeholder="包含词（留空则同标签名，多词用 / 分隔）">
                                <input type="text" id="new-crowd-rule-exc" placeholder="排除词（选填）">
                                <button type="button" class="btn-export" style="padding: 5px 8px; font-size: 11.5px; background: #0284c7; color: #fff; border-color: #38bdf8;" onclick="addCrowdRule('${dim}')">添加</button>
                            </div>
                        </div>
                    `;
                }

                inputsHtml = `
                    <div class="crowd-rule-bar">
                        <div class="crowd-rule-top">
                            <div style="display: flex; align-items: center; gap: 10px; flex-wrap: wrap;">
                                <span style="font-weight: 700; color: #f1f5f9;">${dimLabel} (${rules.length}项):</span>
                                <div class="crowd-scope-sync-box" title="默认实时同步每个对比组卡片中选择的筛选范围（全域/主图/标题/SKU/类目），也可手动统一切换">
                                    <span>匹配范围:</span>
                                    <select class="crowd-scope-select" onchange="setCrowdRuleScopeMode(this.value)">
                                        <option value="sync_group" ${curScopeMode === 'sync_group' ? 'selected' : ''}>🔗 同步各对比组筛选范围 (默认)</option>
                                        <option value="all" ${curScopeMode === 'all' ? 'selected' : ''}>🌐 统一：全域任意一项 (标题/SKU/类目/主图)</option>
                                        <option value="sku" ${curScopeMode === 'sku' ? 'selected' : ''}>🏷️ 统一：仅SKU规格</option>
                                        <option value="title" ${curScopeMode === 'title' ? 'selected' : ''}>📝 统一：仅商品标题</option>
                                        <option value="category" ${curScopeMode === 'category' ? 'selected' : ''}>📂 统一：仅官方类目</option>
                                        <option value="main_image" ${curScopeMode === 'main_image' ? 'selected' : ''}>🎯 统一：仅主图内容</option>
                                    </select>
                                </div>
                            </div>
                            <div style="display: flex; align-items: center; gap: 6px;">
                                <button type="button" class="btn-export" onclick="toggleCrowdRuleEditor()" style="background: ${window.crowdRuleEditorOpen ? '#0284c7' : 'rgba(56,189,248,0.16)'}; border: 1px solid #38bdf8; color: #fff; font-size: 12px; padding: 4px 10px;">
                                    ${window.crowdRuleEditorOpen ? '▲ 收起自定义编辑' : '⚙️ 自定义修改 / 新增规则'}
                                </button>
                            </div>
                        </div>
                        <div class="crowd-rule-chips">${chipsHtml}</div>
                        ${editorHtml}
                    </div>
                `;"""

        if old_mat_ctrl in content:
            content = content.replace(old_mat_ctrl, new_mat_ctrl, 1)

        # 13.6 升级 generateCrowdBins：material 与 selling_point 使用 CROWD_STATE.customRules 与 scope-aware matchFn(p, matchedSkus, scope)
        old_mat_bins = """            } else if (dim === 'material') {
                const MATERIALS = [
                    { name: '天然乳胶', kw: ['乳胶'] },
                    { name: 'S型天然黄麻', kw: ['黄麻'] },
                    { name: '环保椰棕', kw: ['椰棕', '棕垫', '山棕'] },
                    { name: '非温感记忆棉', kw: ['记忆棉', '0压棉', '慢回弹'] },
                    { name: '独立袋装弹簧', kw: ['独立袋', '独立弹簧', '独袋'] },
                    { name: '0胶水 / 纯物理', kw: ['0胶', '零胶'] },
                    { name: '空气纤维 / 3D材料', kw: ['空气纤维', '3d', '4d', '超细纤维'] },
                    { name: '高回弹海绵/冷泡棉', kw: ['海绵', '冷泡棉', '高密棉'] }
                ];

                MATERIALS.forEach(m => {
                    bins.push({
                        id: `mat_${m.name}`,
                        label: m.name,
                        shortLabel: m.name,
                        matchFn: (p) => {
                            const fullText = (p.title + ' ' + (p.main_image ? (p.main_image.all_text + ' ' + (p.main_image.detected_tags || []).join(' ')) : '')).toLowerCase();
                            return m.kw.some(k => fullText.includes(k.toLowerCase()));
                        }
                    });
                });
            }"""

        new_mat_bins = """            } else if (dim === 'material' || dim === 'selling_point') {
                const rules = (CROWD_STATE.customRules && CROWD_STATE.customRules[dim]) || [];
                rules.forEach((rule, idx) => {
                    bins.push({
                        id: `${dim}_${rule.id || idx}`,
                        label: rule.name,
                        shortLabel: rule.name,
                        rule: rule,
                        subHint: `含: ${rule.include}${rule.exclude ? ' ｜ 排: ' + rule.exclude : ''}`,
                        matchFn: (p, matchedSkus, scope) => matchProductByCrowdRule(p, matchedSkus, rule, scope)
                    });
                });
            }"""

        if old_mat_bins in content:
            content = content.replace(old_mat_bins, new_mat_bins, 1)

        # 13.7 升级 renderCrowdMatrix：支持 skipCtrlBar 参数（输入编辑规则时不丢输入框焦点）、按各对比组同步 scope 计算、表头展示同步范围、首列展示包含/排除提示
        old_render_head = """        function renderCrowdMatrix(results) {
            const container = document.getElementById('crowd-table-container');
            const insightsContainer = document.getElementById('crowd-insights-container');
            if (!container) return;

            renderCrowdControlBar();

            const bins = generateCrowdBins();
            const totalBenchmarkProds = DB.products.length; // 300
            const isCombo = CROWD_STATE.dim === 'combo';

            // 预计算全盘基准在每个 bin 里的分布
            const benchmarkCounts = bins.map(bin => {
                if (typeof bin.benchmarkCount === 'number') return bin.benchmarkCount;
                return DB.products.filter(p => bin.matchFn(p)).length;
            });

            // 针对每个对比组计算各 bin 数据
            const groupBinData = results.map(r => {
                const matchedList = r.matchedProducts.map(mp => mp.product);
                return bins.map((bin, bIdx) => {
                    const inBinProds = matchedList.filter(p => bin.matchFn(p));"""

        new_render_head = """        function renderCrowdMatrix(results, skipCtrlBar = false) {
            const container = document.getElementById('crowd-table-container');
            const insightsContainer = document.getElementById('crowd-insights-container');
            if (!container) return;

            if (!skipCtrlBar) {
                renderCrowdControlBar();
            }

            const bins = generateCrowdBins();
            const totalBenchmarkProds = DB.products.length; // 300
            const isCombo = CROWD_STATE.dim === 'combo';
            const isRuleDim = (CROWD_STATE.dim === 'material' || CROWD_STATE.dim === 'selling_point');
            const benchScope = isRuleDim ? getEffectiveBenchmarkScope(results) : 'all';

            // 预计算全盘基准在每个 bin 里的分布
            const benchmarkCounts = bins.map(bin => {
                if (typeof bin.benchmarkCount === 'number') return bin.benchmarkCount;
                return DB.products.filter(p => isRuleDim ? bin.matchFn(p, p.skus, benchScope) : bin.matchFn(p)).length;
            });

            // 针对每个对比组计算各 bin 数据（材质/卖点维度自动与各对比组 scope 同步！）
            const groupBinData = results.map(r => {
                const gScope = isRuleDim ? getEffectiveCrowdScopeForGroup(r.group) : 'all';
                return bins.map((bin, bIdx) => {
                    const inBinEntries = r.matchedProducts.filter(mp => isRuleDim ? bin.matchFn(mp.product, mp.matchedSkus, gScope) : bin.matchFn(mp.product));
                    const inBinProds = inBinEntries.map(mp => mp.product);"""

        if old_render_head in content:
            content = content.replace(old_render_head, new_render_head, 1)

        # 表头显示各组同步的匹配范围标签，以及首列展示包含/排除规则提示
        content = content.replace(
            """                                        <div style="font-size: 11px; color: var(--text-dim); margin-top: 2px;">
                                            命中共 ${r.prodCount} 款 ｜ 全盘占比 ${r.prodPct}%
                                        </div>""",
            """                                        <div style="font-size: 11px; color: var(--text-dim); margin-top: 2px;">
                                            命中共 ${r.prodCount} 款 ｜ 全盘占比 ${r.prodPct}%
                                            ${isRuleDim ? `<span class="crowd-scope-badge-th" title="当前材质/卖点匹配范围">${getCrowdScopeLabel(getEffectiveCrowdScopeForGroup(r.group))}</span>` : ''}
                                        </div>""",
            1
        )
        content = content.replace(
            """                                <div style="font-size: 11px; color: var(--text-dim); margin-top: 2px;">全行业整体规模参考</div>""",
            """                                <div style="font-size: 11px; color: var(--text-dim); margin-top: 2px;">${isRuleDim ? getCrowdScopeLabel(benchScope) : '全行业整体规模参考'}</div>""",
            1
        )
        content = content.replace(
            """                        <td style="font-weight: 700; color: #cbd5e1; background: rgba(0,0,0,0.15);">
                            <div>${bin.label}</div>
                            <div style="font-size: 11px; color: var(--text-dim); font-weight: normal;">
                                行业规模: ${bCount}款 (${bPct}%)
                            </div>
                        </td>""",
            """                        <td style="font-weight: 700; color: #cbd5e1; background: rgba(0,0,0,0.15);">
                            <div>${escapeHtml(bin.label)}</div>
                            ${bin.subHint ? `<div class="crowd-rule-subhint">${escapeHtml(bin.subHint)}</div>` : ''}
                            <div style="font-size: 11px; color: var(--text-dim); font-weight: normal; margin-top: 2px;">
                                行业规模: ${bCount}款 (${bPct}%)
                            </div>
                        </td>""",
            1
        )

        # 13.8 升级 onCrowdCellClick：点击单元格下钻时同步使用 group scope，且在 sku 模式下精准过滤命中的 SKU
        old_cell_click = """            if (targetGroupResult && targetBin) {
                const filteredProds = targetGroupResult.matchedProducts.filter(mp => targetBin.matchFn(mp.product));"""

        new_cell_click = """            if (targetGroupResult && targetBin) {
                const isRuleDim = (CROWD_STATE.dim === 'material' || CROWD_STATE.dim === 'selling_point');
                const gScope = isRuleDim ? getEffectiveCrowdScopeForGroup(targetGroupResult.group) : 'all';
                let filteredProds = targetGroupResult.matchedProducts.filter(mp => isRuleDim ? targetBin.matchFn(mp.product, mp.matchedSkus, gScope) : targetBin.matchFn(mp.product));
                if (isRuleDim && gScope === 'sku' && targetBin.rule) {
                    const incT = splitRuleTokens(targetBin.rule.include);
                    const excT = splitRuleTokens(targetBin.rule.exclude);
                    filteredProds = filteredProds.map(mp => {
                        const hitSkus = (mp.matchedSkus || []).filter(s => textMatchesCrowdRule(s.name || '', incT, excT));
                        const restSkus = (mp.product.skus || []).filter(s => !hitSkus.includes(s));
                        return { product: mp.product, matchedSkus: hitSkus, otherSkus: restSkus };
                    }).filter(mp => mp.matchedSkus.length > 0);
                }"""

        if old_cell_click in content:
            content = content.replace(old_cell_click, new_cell_click, 1)

        # 13.9 修复 Tab 6 initMainImagesTab 中历史遗留的 item.effRank 未定义报错，确保主图全景透视看板 100% 正常渲染
        content = content.replace(
            """                        rank: item.effRank || p.rank,
                        rank_display: (p.is_company ? `自营 #${p.company_rank}` : (item.effRank ? `大盘 #${item.effRank}` : p.display_rank)),""",
            """                        rank: p.rank,
                        rank_display: p.display_rank || `No.${p.rank}`,"""
        )

        # 同步修正 Tab 6 静态标价数量文案（由旧 44款 更新为真实标价款数）
        priced_main_img_cnt = sum(
            1 for v in main_image_data_dict.values()
            if (v.get("price_analysis") or {}).get("main_image_price") is not None
        )
        content = content.replace("44款标价商品", f"{priced_main_img_cnt}款标价商品")
        content = content.replace("44款明示主图价格商品深度对标矩阵", f"{priced_main_img_cnt}款明示主图价格商品深度对标矩阵")
        content = content.replace("仅含有主图标价 (44款)", f"仅含有主图标价 ({priced_main_img_cnt}款)")

        # 14. 新增【Tab 7: 🖼️ 主图视觉画廊 (支持卖点/促销点多选筛选 + 高清灯箱看图与OCR/SKU详情)】
        gallery_css = """
        /* 🖼️ 主图视觉画廊 (卖点/促销点多维筛选 + 高清灯箱) 样式 */
        .gallery-panel {
            background: linear-gradient(145deg, rgba(15, 23, 42, 0.96), rgba(30, 41, 59, 0.85));
            border: 1px solid rgba(56, 189, 248, 0.28);
            border-radius: 12px;
            padding: 16px 18px;
            margin-bottom: 16px;
            display: flex;
            flex-direction: column;
            gap: 12px;
        }
        .gallery-filter-row {
            display: flex;
            align-items: flex-start;
            gap: 10px;
            flex-wrap: wrap;
        }
        .gallery-filter-label {
            font-size: 12px;
            font-weight: 700;
            color: #cbd5e1;
            min-width: 96px;
            padding-top: 5px;
            white-space: nowrap;
        }
        .gallery-tag-pills {
            display: flex;
            flex-wrap: wrap;
            gap: 6px;
            flex: 1;
        }
        .gal-pill {
            padding: 4px 10px;
            border-radius: 999px;
            font-size: 11.5px;
            font-weight: 600;
            cursor: pointer;
            border: 1px solid #334155;
            background: rgba(15, 23, 42, 0.78);
            color: #cbd5e1;
            transition: all 0.15s ease;
            user-select: none;
            white-space: nowrap;
        }
        .gal-pill:hover { border-color: #38bdf8; color: #fff; }
        .gal-pill.sp-pill { border-color: rgba(56, 189, 248, 0.35); color: #bae6fd; }
        .gal-pill.sp-pill.active {
            background: linear-gradient(135deg, #0284c7, #2563eb);
            border-color: #7dd3fc;
            color: #fff;
            box-shadow: 0 0 10px rgba(56, 189, 248, 0.45);
        }
        .gal-pill.mkt-pill { border-color: rgba(244, 114, 182, 0.38); color: #fbcfe8; }
        .gal-pill.mkt-pill.active {
            background: linear-gradient(135deg, #db2777, #ea580c);
            border-color: #f9a8d4;
            color: #fff;
            box-shadow: 0 0 10px rgba(244, 114, 182, 0.45);
        }
        .gal-pill.vis-pill { border-color: rgba(167, 139, 250, 0.38); color: #ddd6fe; }
        .gal-pill.vis-pill.active {
            background: linear-gradient(135deg, #7c3aed, #4f46e5);
            border-color: #c4b5fd;
            color: #fff;
        }
        .gallery-toolbar {
            display: flex;
            align-items: center;
            justify-content: space-between;
            flex-wrap: wrap;
            gap: 10px;
            padding-top: 10px;
            border-top: 1px solid rgba(51, 65, 85, 0.65);
        }
        .gallery-ctrl-group {
            display: flex;
            align-items: center;
            flex-wrap: wrap;
            gap: 8px;
        }
        .gallery-input, .gallery-select {
            background: #0f172a;
            border: 1px solid #334155;
            color: #f1f5f9;
            border-radius: 6px;
            padding: 5px 10px;
            font-size: 12px;
        }
        .gallery-input:focus, .gallery-select:focus { outline: none; border-color: #38bdf8; }
        .gallery-grid {
            display: grid;
            grid-template-columns: repeat(5, minmax(0, 1fr));
            gap: 14px;
        }
        .gallery-grid.cols-4 { grid-template-columns: repeat(4, minmax(0, 1fr)); }
        .gallery-grid.cols-5 { grid-template-columns: repeat(5, minmax(0, 1fr)); }
        .gallery-grid.cols-6 { grid-template-columns: repeat(6, minmax(0, 1fr)); }
        @media (max-width: 1400px) {
            .gallery-grid.cols-6 { grid-template-columns: repeat(5, minmax(0, 1fr)); }
            .gallery-grid.cols-5 { grid-template-columns: repeat(4, minmax(0, 1fr)); }
        }
        @media (max-width: 1024px) {
            .gallery-grid, .gallery-grid.cols-4, .gallery-grid.cols-5, .gallery-grid.cols-6 {
                grid-template-columns: repeat(3, minmax(0, 1fr));
            }
        }
        @media (max-width: 680px) {
            .gallery-grid, .gallery-grid.cols-4, .gallery-grid.cols-5, .gallery-grid.cols-6 {
                grid-template-columns: repeat(2, minmax(0, 1fr));
            }
        }
        .gal-card {
            background: rgba(15, 23, 42, 0.92);
            border: 1px solid rgba(51, 65, 85, 0.85);
            border-radius: 10px;
            overflow: hidden;
            display: flex;
            flex-direction: column;
            transition: transform 0.18s ease, border-color 0.18s ease, box-shadow 0.18s ease;
        }
        .gal-card:hover {
            transform: translateY(-3px);
            border-color: #38bdf8;
            box-shadow: 0 10px 24px rgba(2, 132, 199, 0.25);
        }
        .gal-img-wrap {
            position: relative;
            width: 100%;
            aspect-ratio: 1 / 1;
            background: #0b1220;
            overflow: hidden;
            cursor: zoom-in;
        }
        .gal-img-wrap img {
            width: 100%;
            height: 100%;
            object-fit: cover;
            display: block;
            transition: transform 0.25s ease;
        }
        .gal-card:hover .gal-img-wrap img {
            transform: scale(1.04);
        }
        .gal-overlay-tl {
            position: absolute;
            top: 7px;
            left: 7px;
            display: flex;
            gap: 4px;
            align-items: center;
        }
        .gal-rank-chip {
            padding: 2px 7px;
            border-radius: 5px;
            font-size: 11px;
            font-weight: 800;
            font-family: ui-monospace, monospace;
            background: rgba(15, 23, 42, 0.84);
            color: #fff;
            border: 1px solid rgba(148, 163, 184, 0.45);
            backdrop-filter: blur(4px);
        }
        .gal-rank-chip.top3 {
            background: linear-gradient(135deg, #d97706, #f59e0b);
            border-color: #fde68a;
            color: #fff;
        }
        .gal-comp-chip {
            padding: 2px 6px;
            border-radius: 5px;
            font-size: 10px;
            font-weight: 700;
            background: rgba(217, 119, 6, 0.92);
            color: #fff;
        }
        .gal-overlay-tr {
            position: absolute;
            top: 7px;
            right: 7px;
            padding: 2px 7px;
            border-radius: 5px;
            font-size: 10.5px;
            font-weight: 600;
            background: rgba(15, 23, 42, 0.82);
            color: #c4b5fd;
            border: 1px solid rgba(139, 92, 246, 0.5);
            backdrop-filter: blur(4px);
            max-width: 55%;
            overflow: hidden;
            text-overflow: ellipsis;
            white-space: nowrap;
        }
        .gal-overlay-bl {
            position: absolute;
            bottom: 7px;
            left: 7px;
            padding: 2px 7px;
            border-radius: 5px;
            font-size: 11px;
            font-weight: 800;
            font-family: ui-monospace, monospace;
            background: rgba(220, 38, 38, 0.92);
            color: #fff;
            box-shadow: 0 2px 6px rgba(0,0,0,0.4);
        }
        .gal-overlay-br {
            position: absolute;
            bottom: 7px;
            right: 7px;
            padding: 2px 7px;
            border-radius: 5px;
            font-size: 11px;
            font-weight: 700;
            font-family: ui-monospace, monospace;
            background: rgba(6, 95, 70, 0.9);
            color: #a7f3d0;
            border: 1px solid rgba(52, 211, 153, 0.45);
        }
        .gal-body {
            padding: 9px 10px 10px 10px;
            display: flex;
            flex-direction: column;
            gap: 6px;
            flex: 1;
        }
        .gal-shop-row {
            display: flex;
            align-items: center;
            justify-content: space-between;
            gap: 6px;
            font-size: 11.5px;
        }
        .gal-shop-name {
            color: #38bdf8;
            font-weight: 700;
            overflow: hidden;
            text-overflow: ellipsis;
            white-space: nowrap;
        }
        .gal-title {
            font-size: 12px;
            color: #e2e8f0;
            line-height: 1.35;
            display: -webkit-box;
            -webkit-line-clamp: 2;
            -webkit-box-orient: vertical;
            overflow: hidden;
            min-height: 32px;
        }
        .gal-tags-wrap {
            display: flex;
            flex-wrap: wrap;
            gap: 4px;
            margin-top: 2px;
        }
        .gal-mini-tag {
            font-size: 10px;
            padding: 1px 6px;
            border-radius: 4px;
            cursor: pointer;
            white-space: nowrap;
            max-width: 100%;
            overflow: hidden;
            text-overflow: ellipsis;
        }
        .gal-mini-sp {
            background: rgba(56, 189, 248, 0.14);
            color: #7dd3fc;
            border: 1px solid rgba(56, 189, 248, 0.35);
        }
        .gal-mini-sp-primary {
            background: linear-gradient(135deg, rgba(245, 158, 11, 0.22), rgba(2, 132, 199, 0.28));
            color: #fde68a;
            border: 1px solid rgba(251, 191, 36, 0.65);
            font-weight: 700;
        }
        .gal-mini-sp-secondary {
            background: rgba(51, 65, 85, 0.45);
            color: #94a3b8;
            border: 1px dashed rgba(148, 163, 184, 0.38);
        }
        .gal-mini-mkt {
            background: rgba(244, 114, 182, 0.14);
            color: #f9a8d4;
            border: 1px solid rgba(244, 114, 182, 0.35);
        }
        .gal-footer {
            display: flex;
            align-items: center;
            justify-content: space-between;
            gap: 6px;
            margin-top: auto;
            padding-top: 6px;
            border-top: 1px solid rgba(51, 65, 85, 0.55);
        }
        .gal-btn-detail {
            background: rgba(37, 99, 235, 0.22);
            border: 1px solid rgba(56, 189, 248, 0.45);
            color: #7dd3fc;
            border-radius: 5px;
            padding: 3px 8px;
            font-size: 11px;
            font-weight: 600;
            cursor: pointer;
        }
        .gal-btn-detail:hover { background: #0284c7; color: #fff; }
        /* 高清灯箱弹窗 */
        .gal-lightbox-mask {
            position: fixed;
            inset: 0;
            background: rgba(2, 6, 23, 0.86);
            backdrop-filter: blur(6px);
            z-index: 99999;
            display: none;
            align-items: center;
            justify-content: center;
            padding: 20px;
        }
        .gal-lightbox-mask.open { display: flex; }
        .gal-lightbox-dialog {
            background: #0f172a;
            border: 1px solid rgba(56, 189, 248, 0.45);
            border-radius: 14px;
            width: min(1160px, 96vw);
            max-height: 90vh;
            display: grid;
            grid-template-columns: minmax(340px, 520px) 1fr;
            overflow: hidden;
            box-shadow: 0 24px 60px rgba(0, 0, 0, 0.65);
        }
        @media (max-width: 900px) {
            .gal-lightbox-dialog {
                grid-template-columns: 1fr;
                overflow-y: auto;
            }
        }
        .gal-lb-left {
            background: #020617;
            display: flex;
            flex-direction: column;
            align-items: center;
            justify-content: center;
            position: relative;
            padding: 14px;
        }
        .gal-lb-left img {
            max-width: 100%;
            max-height: 76vh;
            object-fit: contain;
            border-radius: 8px;
        }
        .gal-lb-nav {
            position: absolute;
            top: 50%;
            transform: translateY(-50%);
            background: rgba(15, 23, 42, 0.82);
            border: 1px solid rgba(148, 163, 184, 0.45);
            color: #fff;
            width: 36px;
            height: 48px;
            border-radius: 8px;
            font-size: 18px;
            cursor: pointer;
        }
        .gal-lb-nav:hover { background: #0284c7; border-color: #38bdf8; }
        .gal-lb-prev { left: 10px; }
        .gal-lb-next { right: 10px; }
        .gal-lb-right {
            padding: 18px 20px;
            overflow-y: auto;
            max-height: 90vh;
            display: flex;
            flex-direction: column;
            gap: 12px;
        }
        .gal-lb-ocr-box {
            background: rgba(2, 6, 23, 0.72);
            border: 1px solid #1e293b;
            border-radius: 8px;
            padding: 10px 12px;
            font-size: 12px;
            color: #cbd5e1;
            line-height: 1.65;
            max-height: 170px;
            overflow-y: auto;
            white-space: pre-wrap;
        }
        """

        if "/* 🖼️ 主图视觉画廊 (卖点/促销点多维筛选 + 高清灯箱) 样式 */" not in content:
            content = content.replace("    </style>\n</head>", gallery_css + "\n    </style>\n</head>", 1)

        # 14.1 在顶部导航栏新增 Tab 7 按钮
        if "switchNav('tab-image-gallery')" not in content:
            content = content.replace(
                """        <button class="tab-btn" onclick="switchNav('tab-main-images')">
            <span>🖼️</span> 6. 主图视觉卖点与引流定价全景透视
        </button>
    </div>""",
                """        <button class="tab-btn" onclick="switchNav('tab-main-images')">
            <span>📊</span> 6. 主图视觉卖点与引流定价全景透视
        </button>
        <button class="tab-btn" onclick="switchNav('tab-image-gallery')" style="border-color: rgba(244, 114, 182, 0.45);">
            <span>🖼️</span> 7. 主图视觉画廊 (卖点/促销多维筛选)
        </button>
    </div>""",
                1
            )

        # 14.2 插入或更新 Tab 7 画廊 DOM 容器与高清灯箱弹窗（紧跟在 #tab-main-images 结束标签之后）
        gallery_html = """<!-- === GALLERY_HTML_START === -->
    <!-- TAB 7: 主图视觉画廊 (第一卖点 / 辅助卖点 / 促销点 / 视觉形式 / 标价 多维筛选 + 高清灯箱) -->
    <div id="tab-image-gallery" class="tab-content">
        <div class="gallery-panel">
            <div style="display: flex; align-items: center; justify-content: space-between; flex-wrap: wrap; gap: 10px;">
                <div>
                    <h2 style="margin: 0; font-size: 16px; color: #fff; display: flex; align-items: center; gap: 8px; flex-wrap: wrap;">
                        <span>🖼️</span>
                        <span>300 款床垫官方高清主图视觉画廊</span>
                        <span id="gal-hit-badge" style="font-size: 12px; background: rgba(56, 189, 248, 0.18); border: 1px solid #38bdf8; color: #7dd3fc; padding: 2px 10px; border-radius: 999px;">命中 300 / 300 张</span>
                    </h2>
                    <p style="margin: 4px 0 0 0; font-size: 12px; color: #94a3b8;">
                        基于 RapidOCR <b>单字字号比例 + 中上主视觉位置</b>自动区分 <b style="color:#fde68a;">★第一核心卖点（大字/中上主区）</b> 与 <b style="color:#94a3b8;">·辅助卖点（小字/角标/底部）</b>；默认按<b>第一核心卖点</b>筛选，悬停任意标签可核验主图原文与字号。
                    </p>
                </div>
                <div style="display: flex; align-items: center; gap: 8px; flex-wrap: wrap;">
                    <div class="tab1-agg-switcher" style="border-color: rgba(251, 191, 36, 0.55);" title="按主图字号大小与中上视觉位置区分第一卖点与辅助卖点">
                        <span class="agg-label" style="color:#fde68a;">卖点层级:</span>
                        <button type="button" class="agg-pill-btn active" id="gal-tier-primary" onclick="setGallerySpTier('primary')" title="默认：仅匹配主图大字主标题及中上黄金主视觉区出现的核心卖点">★ 第一卖点</button>
                        <button type="button" class="agg-pill-btn" id="gal-tier-secondary" onclick="setGallerySpTier('secondary')" title="仅匹配小字、侧边角标、底部细则区的辅助卖点">· 辅助卖点</button>
                        <button type="button" class="agg-pill-btn" id="gal-tier-all" onclick="setGallerySpTier('all')" title="同时包含第一卖点与辅助卖点">🌐 全部卖点</button>
                    </div>
                    <div class="tab1-agg-switcher" title="多选多个卖点或促销点时的匹配规则">
                        <span class="agg-label">多选:</span>
                        <button type="button" class="agg-pill-btn active" id="gal-mode-and" onclick="setGalleryMatchMode('AND')">交集</button>
                        <button type="button" class="agg-pill-btn" id="gal-mode-or" onclick="setGalleryMatchMode('OR')">并集</button>
                    </div>
                    <button type="button" class="btn-export" onclick="resetGalleryFilters()" style="background: rgba(239, 68, 68, 0.15); border: 1px solid rgba(239, 68, 68, 0.45); color: #fca5a5;">
                        ↺ 清空筛选
                    </button>
                </div>
            </div>

            <!-- 核心卖点筛选区 -->
            <div class="gallery-filter-row">
                <div class="gallery-filter-label" id="gal-sp-row-label" style="color: #fde68a;">★ 第一卖点 (多选):</div>
                <div class="gallery-tag-pills" id="gal-sp-pills"></div>
            </div>

            <!-- 营销促销点筛选区 -->
            <div class="gallery-filter-row">
                <div class="gallery-filter-label" style="color: #f9a8d4;">🎁 促销卖点 (多选):</div>
                <div class="gallery-tag-pills" id="gal-mkt-pills"></div>
            </div>

            <!-- 视觉形式筛选区 -->
            <div class="gallery-filter-row">
                <div class="gallery-filter-label" style="color: #c4b5fd;">🎨 视觉形式 (多选):</div>
                <div class="gallery-tag-pills" id="gal-vis-pills"></div>
            </div>

            <!-- 综合辅助筛选与排序工具栏 -->
            <div class="gallery-toolbar">
                <div class="gallery-ctrl-group">
                    <input type="text" id="gal-search-input" class="gallery-input" style="width: 230px;" placeholder="🔍 搜索主图OCR文字/标题/店铺/ID..." oninput="renderImageGallery(true)">
                    <select id="gal-price-tag-filter" class="gallery-select" onchange="renderImageGallery(true)">
                        <option value="all">💰 全部主图 (标价+纯图)</option>
                        <option value="priced">🏷️ 仅看有主图标价</option>
                        <option value="deep_attract">🔥 仅看深度低价引流 (引流&lt;85%)</option>
                        <option value="unpriced">🖼️ 仅看无标价纯视觉图</option>
                    </select>
                    <select id="gal-cat-filter" class="gallery-select" onchange="renderImageGallery(true)">
                        <option value="all">📂 全部官方叶子类目</option>
                    </select>
                    <select id="gal-source-filter" class="gallery-select" onchange="renderImageGallery(true)">
                        <option value="all">🌐 全部归属 (300款)</option>
                        <option value="market">🌐 仅市场外部竞品</option>
                        <option value="company">🏢 仅我方在榜自营</option>
                    </select>
                </div>
                <div class="gallery-ctrl-group">
                    <select id="gal-sort-select" class="gallery-select" onchange="renderImageGallery(true)">
                        <option value="rank_asc">🏆 按排名升序 (No.1→300)</option>
                        <option value="main_price_asc">💰 按主图标价从低到高</option>
                        <option value="main_price_desc">💎 按主图标价从高到低</option>
                        <option value="sku_min_asc">📉 按1.8m最低价从低到高</option>
                        <option value="attract_asc">🔥 按低价引流度最猛排序</option>
                    </select>
                    <div class="tab1-agg-switcher" title="调整画廊每行展示图片数量">
                        <span class="agg-label">每行:</span>
                        <button type="button" class="agg-pill-btn" id="gal-cols-4" onclick="setGalleryCols(4)">4列</button>
                        <button type="button" class="agg-pill-btn active" id="gal-cols-5" onclick="setGalleryCols(5)">5列</button>
                        <button type="button" class="agg-pill-btn" id="gal-cols-6" onclick="setGalleryCols(6)">6列</button>
                    </div>
                </div>
            </div>
        </div>

        <!-- 画廊网格容器 -->
        <div id="gal-grid-container" class="gallery-grid cols-5"></div>
        <div id="gal-load-more-wrap" style="margin-top: 14px;"></div>
    </div>

    <!-- 高清主图灯箱详情弹窗 -->
    <div id="gal-lightbox-mask" class="gal-lightbox-mask" onclick="if(event.target===this) closeGalleryLightbox()">
        <div class="gal-lightbox-dialog">
            <div class="gal-lb-left">
                <button type="button" class="gal-lb-nav gal-lb-prev" onclick="stepGalleryLightbox(-1)" title="上一张 (←)">‹</button>
                <img id="gal-lb-img" src="" alt="主图预览">
                <button type="button" class="gal-lb-nav gal-lb-next" onclick="stepGalleryLightbox(1)" title="下一张 (→)">›</button>
                <div id="gal-lb-counter" style="margin-top: 8px; font-size: 11.5px; color: #94a3b8; font-family: ui-monospace, monospace;">1 / 300</div>
            </div>
            <div class="gal-lb-right" id="gal-lb-info"></div>
        </div>
    </div>
    <!-- === GALLERY_HTML_END === -->"""

        if "<!-- === GALLERY_HTML_START === -->" in content:
            content = re.sub(
                r'<!-- === GALLERY_HTML_START === -->.*?<!-- === GALLERY_HTML_END === -->',
                lambda m: gallery_html,
                content, count=1, flags=re.DOTALL
            )
        elif 'id="tab-image-gallery"' in content:
            content = re.sub(
                r'<!-- TAB 7: 主图视觉画廊.*?<div class="gal-lb-right" id="gal-lb-info"></div>\s*</div>\s*</div>',
                lambda m: gallery_html,
                content, count=1, flags=re.DOTALL
            )
        else:
            content = content.replace(
                """            <div id="tab6-cards-container" class="product-cards-container" style="max-height: 650px; overflow-y: auto; padding: 10px 4px;">
                <!-- JS 动态渲染 -->
            </div>
        </div>
    </div>""",
                """            <div id="tab6-cards-container" class="product-cards-container" style="max-height: 650px; overflow-y: auto; padding: 10px 4px;">
                <!-- JS 动态渲染 -->
            </div>
        </div>
    </div>\n""" + gallery_html,
                1
            )

        # 确保新增 CSS 类（gal-mini-sp-primary / secondary）同步注入已存在的 HTML
        if ".gal-mini-sp-primary" not in content:
            content = content.replace(
                ".gal-mini-mkt {",
                """.gal-mini-sp-primary {
            background: linear-gradient(135deg, rgba(245, 158, 11, 0.22), rgba(2, 132, 199, 0.28));
            color: #fde68a;
            border: 1px solid rgba(251, 191, 36, 0.65);
            font-weight: 700;
        }
        .gal-mini-sp-secondary {
            background: rgba(51, 65, 85, 0.45);
            color: #94a3b8;
            border: 1px dashed rgba(148, 163, 184, 0.38);
        }
        .gal-mini-mkt {""",
                1
            )

        # 14.3 在 switchNav 中接入 tab-image-gallery 初始化
        if "tabId === 'tab-image-gallery'" not in content:
            content = content.replace(
                """            } else if (tabId === 'tab-main-images') {
                if (!window._TAB6_INITED) {
                    initMainImagesTab();
                    window._TAB6_INITED = true;
                }
            }""",
                """            } else if (tabId === 'tab-main-images') {
                if (!window._TAB6_INITED) {
                    initMainImagesTab();
                    window._TAB6_INITED = true;
                }
            } else if (tabId === 'tab-image-gallery') {
                if (!window._GALLERY_INITED) {
                    initImageGalleryTab();
                    window._GALLERY_INITED = true;
                } else {
                    renderImageGallery(false);
                }
            }""",
                1
            )

        # 14.4 注入或更新主图画廊核心 JS 引擎（默认按第一核心卖点筛选 + 动态字号证据提示）
        gallery_js = """/* === GALLERY_JS_START === */
        // =========================================================================
        // 🖼️ TAB 7: 300 款官方高清主图视觉画廊引擎（第一卖点 vs 辅助卖点分级筛选 + 灯箱）
        // =========================================================================
        const GALLERY_STATE = {
            spTierMode: 'primary', // 默认 'primary' (仅第一卖点) | 'secondary' (仅辅助卖点) | 'all' (全部卖点)
            selectedSp: new Set(),
            selectedMkt: new Set(),
            selectedVis: new Set(),
            matchMode: 'AND', // 'AND' | 'OR'
            cols: 5,
            limit: 60,
            filteredList: [],
            lightboxIdx: -1
        };

        function getGalleryImgInfo(p) {
            const mid = (typeof MAIN_IMAGE_DATA !== 'undefined' && MAIN_IMAGE_DATA[p.rank]) || {};
            const allSp = p.selling_points || mid.selling_points || [];
            const priSp = p.primary_selling_points || mid.primary_selling_points || [];
            const secSp = p.secondary_selling_points || mid.secondary_selling_points || [];
            return {
                ocr_raw: p.ocr_raw || mid.ocr_raw || '',
                ocr_lines: p.ocr_lines || mid.ocr_lines || [],
                primary_selling_points: priSp,
                secondary_selling_points: secSp,
                selling_points: allSp,
                primary_marketing_text: p.primary_marketing_text || mid.primary_marketing_text || [],
                secondary_marketing_text: p.secondary_marketing_text || mid.secondary_marketing_text || [],
                marketing_text: p.marketing_text || mid.marketing_text || [],
                tag_evidence: p.tag_evidence || mid.tag_evidence || {},
                visual_format: p.visual_format || mid.visual_format || [],
                price_analysis: p.price_analysis || mid.price_analysis || {}
            };
        }

        function getSpListForTier(info, tierMode) {
            const mode = tierMode || GALLERY_STATE.spTierMode || 'primary';
            if (mode === 'primary') return info.primary_selling_points || [];
            if (mode === 'secondary') return info.secondary_selling_points || [];
            return info.selling_points || [];
        }

        function formatTagEvidenceTip(tagName, evMap) {
            const ev = evMap && evMap[tagName];
            if (!ev) return `点击筛选: ${tagName}`;
            if (typeof ev === 'string') return `主图原文命中:「${ev}」· 点击筛选`;
            const tierTxt = ev.tier === 'primary' ? '★第一卖点(大字/主区)' : '·辅助卖点(小字/角标)';
            const geom = (ev.char_pct ? `字号${ev.char_pct}%` : '') + (ev.pos_y !== undefined ? `, 上${ev.pos_y}%` : '');
            return `${tierTxt}${geom ? ' [' + geom + ']' : ''} · 原文命中:「${ev.text || ''}」· 点击筛选`;
        }

        function renderGallerySpPills() {
            const spCounts = {};
            (DB.products || []).forEach(p => {
                const info = getGalleryImgInfo(p);
                getSpListForTier(info, GALLERY_STATE.spTierMode).forEach(t => {
                    spCounts[t] = (spCounts[t] || 0) + 1;
                });
            });
            const el = document.getElementById('gal-sp-pills');
            if (!el) return;
            const sorted = Object.entries(spCounts).sort((a, b) => b[1] - a[1]);
            el.innerHTML = sorted.map(([name, cnt]) => `
                <button type="button" class="gal-pill sp-pill ${GALLERY_STATE.selectedSp.has(name) ? 'active' : ''}" data-tag="${escapeHtml(name)}" onclick="toggleGallerySpTag('${escapeJs(name)}')">
                    ${GALLERY_STATE.spTierMode === 'primary' ? '★ ' : ''}${escapeHtml(name)} <span style="opacity: 0.78;">(${cnt})</span>
                </button>
            `).join('');

            const lbl = document.getElementById('gal-sp-row-label');
            if (lbl) {
                if (GALLERY_STATE.spTierMode === 'primary') {
                    lbl.style.color = '#fde68a';
                    lbl.innerText = '★ 第一卖点 (多选):';
                } else if (GALLERY_STATE.spTierMode === 'secondary') {
                    lbl.style.color = '#94a3b8';
                    lbl.innerText = '· 辅助卖点 (多选):';
                } else {
                    lbl.style.color = '#7dd3fc';
                    lbl.innerText = '🌐 全部卖点 (多选):';
                }
            }
        }

        function setGallerySpTier(tier) {
            GALLERY_STATE.spTierMode = tier || 'primary';
            document.getElementById('gal-tier-primary')?.classList.toggle('active', GALLERY_STATE.spTierMode === 'primary');
            document.getElementById('gal-tier-secondary')?.classList.toggle('active', GALLERY_STATE.spTierMode === 'secondary');
            document.getElementById('gal-tier-all')?.classList.toggle('active', GALLERY_STATE.spTierMode === 'all');
            renderGallerySpPills();
            renderImageGallery(true);
        }

        function initImageGalleryTab() {
            const mktCounts = {};
            const visCounts = {};
            const catCounts = {};

            (DB.products || []).forEach(p => {
                const info = getGalleryImgInfo(p);
                info.marketing_text.forEach(t => { mktCounts[t] = (mktCounts[t] || 0) + 1; });
                info.visual_format.forEach(t => { visCounts[t] = (visCounts[t] || 0) + 1; });
                const cn = p.leaf_category_name || '未分类';
                catCounts[cn] = (catCounts[cn] || 0) + 1;
            });

            renderGallerySpPills();

            const renderPills = (containerId, countsObj, typeClass, toggleFnName) => {
                const el = document.getElementById(containerId);
                if (!el) return;
                const sorted = Object.entries(countsObj).sort((a, b) => b[1] - a[1]);
                el.innerHTML = sorted.map(([name, cnt]) => `
                    <button type="button" class="gal-pill ${typeClass}" data-tag="${escapeHtml(name)}" onclick="${toggleFnName}('${escapeJs(name)}')">
                        ${escapeHtml(name)} <span style="opacity: 0.75;">(${cnt})</span>
                    </button>
                `).join('');
            };

            renderPills('gal-mkt-pills', mktCounts, 'mkt-pill', 'toggleGalleryMktTag');
            renderPills('gal-vis-pills', visCounts, 'vis-pill', 'toggleGalleryVisTag');

            const catSel = document.getElementById('gal-cat-filter');
            if (catSel) {
                const sortedCats = Object.entries(catCounts).sort((a, b) => b[1] - a[1]);
                catSel.innerHTML = `<option value="all">📂 全部官方叶子类目 (${DB.products.length}款)</option>` +
                    sortedCats.map(([c, cnt]) => `<option value="${escapeHtml(c)}">${escapeHtml(c)} (${cnt}款)</option>`).join('');
            }

            if (!window._GAL_KB_BOUND) {
                window._GAL_KB_BOUND = true;
                document.addEventListener('keydown', (e) => {
                    const mask = document.getElementById('gal-lightbox-mask');
                    if (!mask || !mask.classList.contains('open')) return;
                    if (e.key === 'Escape') closeGalleryLightbox();
                    else if (e.key === 'ArrowLeft') stepGalleryLightbox(-1);
                    else if (e.key === 'ArrowRight') stepGalleryLightbox(1);
                });
            }

            renderImageGallery(true);
        }

        function syncGalleryPillUI() {
            document.querySelectorAll('#gal-sp-pills .gal-pill').forEach(b => {
                b.classList.toggle('active', GALLERY_STATE.selectedSp.has(b.getAttribute('data-tag')));
            });
            document.querySelectorAll('#gal-mkt-pills .gal-pill').forEach(b => {
                b.classList.toggle('active', GALLERY_STATE.selectedMkt.has(b.getAttribute('data-tag')));
            });
            document.querySelectorAll('#gal-vis-pills .gal-pill').forEach(b => {
                b.classList.toggle('active', GALLERY_STATE.selectedVis.has(b.getAttribute('data-tag')));
            });
        }

        function toggleGallerySpTag(tag) {
            if (GALLERY_STATE.selectedSp.has(tag)) GALLERY_STATE.selectedSp.delete(tag);
            else GALLERY_STATE.selectedSp.add(tag);
            syncGalleryPillUI();
            renderImageGallery(true);
        }

        function toggleGalleryMktTag(tag) {
            if (GALLERY_STATE.selectedMkt.has(tag)) GALLERY_STATE.selectedMkt.delete(tag);
            else GALLERY_STATE.selectedMkt.add(tag);
            syncGalleryPillUI();
            renderImageGallery(true);
        }

        function toggleGalleryVisTag(tag) {
            if (GALLERY_STATE.selectedVis.has(tag)) GALLERY_STATE.selectedVis.delete(tag);
            else GALLERY_STATE.selectedVis.add(tag);
            syncGalleryPillUI();
            renderImageGallery(true);
        }

        function setGalleryMatchMode(mode) {
            GALLERY_STATE.matchMode = (mode === 'OR' ? 'OR' : 'AND');
            document.getElementById('gal-mode-and')?.classList.toggle('active', GALLERY_STATE.matchMode === 'AND');
            document.getElementById('gal-mode-or')?.classList.toggle('active', GALLERY_STATE.matchMode === 'OR');
            renderImageGallery(true);
        }

        function setGalleryCols(cols) {
            GALLERY_STATE.cols = cols;
            const grid = document.getElementById('gal-grid-container');
            if (grid) {
                grid.classList.remove('cols-4', 'cols-5', 'cols-6');
                grid.classList.add('cols-' + cols);
            }
            [4, 5, 6].forEach(c => {
                document.getElementById('gal-cols-' + c)?.classList.toggle('active', c === cols);
            });
        }

        function resetGalleryFilters() {
            GALLERY_STATE.spTierMode = 'primary';
            GALLERY_STATE.selectedSp.clear();
            GALLERY_STATE.selectedMkt.clear();
            GALLERY_STATE.selectedVis.clear();
            GALLERY_STATE.matchMode = 'AND';
            document.getElementById('gal-tier-primary')?.classList.add('active');
            document.getElementById('gal-tier-secondary')?.classList.remove('active');
            document.getElementById('gal-tier-all')?.classList.remove('active');
            document.getElementById('gal-mode-and')?.classList.add('active');
            document.getElementById('gal-mode-or')?.classList.remove('active');
            const sInput = document.getElementById('gal-search-input');
            if (sInput) sInput.value = '';
            const pSel = document.getElementById('gal-price-tag-filter');
            if (pSel) pSel.value = 'all';
            const cSel = document.getElementById('gal-cat-filter');
            if (cSel) cSel.value = 'all';
            const srcSel = document.getElementById('gal-source-filter');
            if (srcSel) srcSel.value = 'all';
            const sortSel = document.getElementById('gal-sort-select');
            if (sortSel) sortSel.value = 'rank_asc';
            renderGallerySpPills();
            syncGalleryPillUI();
            renderImageGallery(true);
        }

        function loadMoreGalleryItems(step) {
            if (step === 9999) GALLERY_STATE.limit = 9999;
            else GALLERY_STATE.limit += step;
            renderImageGallery(false);
        }

        function renderImageGallery(resetLimit = false) {
            if (resetLimit) GALLERY_STATE.limit = 60;

            const kw = (document.getElementById('gal-search-input')?.value || '').trim().toLowerCase();
            const kwTokens = kw ? kw.split(/[\\s,，|/／]+/).filter(Boolean) : [];
            const priceFilter = document.getElementById('gal-price-tag-filter')?.value || 'all';
            const catFilter = document.getElementById('gal-cat-filter')?.value || 'all';
            const srcFilter = document.getElementById('gal-source-filter')?.value || 'all';
            const sortMode = document.getElementById('gal-sort-select')?.value || 'rank_asc';

            const selSp = Array.from(GALLERY_STATE.selectedSp);
            const selMkt = Array.from(GALLERY_STATE.selectedMkt);
            const selVis = Array.from(GALLERY_STATE.selectedVis);
            const allSelectedTags = [
                ...selSp.map(t => ({ group: 'sp', tag: t })),
                ...selMkt.map(t => ({ group: 'mkt', tag: t })),
                ...selVis.map(t => ({ group: 'vis', tag: t }))
            ];

            let list = (DB.products || []).map(p => ({ p, info: getGalleryImgInfo(p) })).filter(({ p, info }) => {
                if (srcFilter === 'company' && !p.is_company) return false;
                if (srcFilter === 'market' && p.is_company) return false;
                if (catFilter !== 'all' && (p.leaf_category_name || '未分类') !== catFilter) return false;

                const pa = info.price_analysis || {};
                const hasMainP = (pa.main_image_price !== null && pa.main_image_price !== undefined);
                if (priceFilter === 'priced' && !hasMainP) return false;
                if (priceFilter === 'unpriced' && hasMainP) return false;
                if (priceFilter === 'deep_attract' && (!hasMainP || !(pa.attraction_ratio > 0 && pa.attraction_ratio < 85))) return false;

                if (allSelectedTags.length > 0) {
                    const activeSpList = getSpListForTier(info, GALLERY_STATE.spTierMode);
                    const checkTag = ({ group, tag }) => {
                        if (group === 'sp') return activeSpList.includes(tag);
                        if (group === 'mkt') return info.marketing_text.includes(tag);
                        return info.visual_format.includes(tag);
                    };
                    if (GALLERY_STATE.matchMode === 'AND') {
                        if (!allSelectedTags.every(checkTag)) return false;
                    } else {
                        if (!allSelectedTags.some(checkTag)) return false;
                    }
                }

                if (kwTokens.length > 0) {
                    const hay = `${p.title || ''} ${p.shop || ''} ${p.itemId || ''} ${p.leaf_category_name || ''} ${info.ocr_raw || ''} ${info.selling_points.join(' ')} ${info.marketing_text.join(' ')}`.toLowerCase();
                    if (!kwTokens.every(tok => hay.includes(tok))) return false;
                }
                return true;
            });

            list.sort((a, b) => {
                const paA = a.info.price_analysis || {}, paB = b.info.price_analysis || {};
                if (sortMode === 'main_price_asc') {
                    return (paA.main_image_price ?? 9999999) - (paB.main_image_price ?? 9999999);
                } else if (sortMode === 'main_price_desc') {
                    return (paB.main_image_price ?? -1) - (paA.main_image_price ?? -1);
                } else if (sortMode === 'sku_min_asc') {
                    return (a.p.min_price || 9999999) - (b.p.min_price || 9999999);
                } else if (sortMode === 'attract_asc') {
                    return (paA.attraction_ratio ?? 99999) - (paB.attraction_ratio ?? 99999);
                }
                return (a.p.rank || 999) - (b.p.rank || 999);
            });

            GALLERY_STATE.filteredList = list;
            const totalAll = (DB.products || []).length || 300;
            const badgeEl = document.getElementById('gal-hit-badge');
            if (badgeEl) {
                const pct = ((list.length / totalAll) * 100).toFixed(1);
                const tierTxt = GALLERY_STATE.spTierMode === 'primary' ? '★第一卖点模式' : (GALLERY_STATE.spTierMode === 'secondary' ? '·辅助卖点模式' : '全部卖点模式');
                badgeEl.innerText = `${tierTxt} · 命中 ${list.length} / ${totalAll} 张 (${pct}%)`;
            }

            const grid = document.getElementById('gal-grid-container');
            const moreWrap = document.getElementById('gal-load-more-wrap');
            if (!grid) return;

            if (list.length === 0) {
                grid.innerHTML = `<div style="grid-column: 1 / -1; text-align: center; padding: 60px 20px; color: #94a3b8; background: rgba(15,23,42,0.7); border: 1px dashed #334155; border-radius: 10px;">🖼️ 当前层级下没有找到符合条件的主图，可尝试切换为【🌐 全部卖点】或【并集】，或点击【清空筛选】。</div>`;
                if (moreWrap) moreWrap.innerHTML = '';
                return;
            }

            const displayed = list.slice(0, GALLERY_STATE.limit);
            grid.innerHTML = displayed.map(({ p, info }, idx) => {
                const pa = info.price_analysis || {};
                const evMap = info.tag_evidence || {};
                const hasMainP = (pa.main_image_price !== null && pa.main_image_price !== undefined);
                const mainPriceBadge = hasMainP
                    ? `<div class="gal-overlay-bl" title="${escapeHtml(pa.main_image_price_raw || '')}">主图 ¥${pa.main_image_price}${pa.attraction_ratio ? ' · ' + pa.attraction_ratio + '%' : ''}</div>`
                    : '';
                const skuMinBadge = p.min_price
                    ? `<div class="gal-overlay-br" title="1.8m SKU最低到手价">1.8m ¥${p.min_price}起</div>`
                    : '';

                // 第一核心卖点（金青高亮 ★）与 辅助卖点（柔和灰蓝 ·）清晰分层
                const priTagsHtml = (info.primary_selling_points || []).slice(0, 3).map(t =>
                    `<span class="gal-mini-tag gal-mini-sp-primary" onclick="toggleGallerySpTag('${escapeJs(t)}')" title="${escapeHtml(formatTagEvidenceTip(t, evMap))}">★${escapeHtml(t)}</span>`
                ).join('');
                const secTagsHtml = (info.secondary_selling_points || []).slice(0, 2).map(t =>
                    `<span class="gal-mini-tag gal-mini-sp-secondary" onclick="toggleGallerySpTag('${escapeJs(t)}')" title="${escapeHtml(formatTagEvidenceTip(t, evMap))}">·${escapeHtml(t)}</span>`
                ).join('');
                const mktTagsHtml = (info.marketing_text || []).slice(0, 3).map(t =>
                    `<span class="gal-mini-tag gal-mini-mkt" onclick="toggleGalleryMktTag('${escapeJs(t)}')" title="${escapeHtml(formatTagEvidenceTip(t, evMap))}">🎁${escapeHtml(t)}</span>`
                ).join('');

                return `
                    <div class="gal-card">
                        <div class="gal-img-wrap" onclick="openGalleryLightbox(${idx})" title="点击放大查看高清主图、第一/辅助卖点原文与1.8m SKU明细">
                            <img src="${p.main_img_url || ''}" loading="lazy" alt="${escapeHtml(p.title)}" onerror="this.src='https://img.alicdn.com/bao/uploaded/i2/item_pic.jpg'">
                            <div class="gal-overlay-tl">
                                <span class="gal-rank-chip ${p.rank <= 3 ? 'top3' : ''}">No.${p.rank}</span>
                                ${p.is_company ? '<span class="gal-comp-chip">🏢自营</span>' : ''}
                            </div>
                            ${p.leaf_category_name ? `<div class="gal-overlay-tr" title="${escapeHtml(p.category_path || p.leaf_category_name)}">🏷️ ${escapeHtml(p.leaf_category_name)}</div>` : ''}
                            ${mainPriceBadge}
                            ${skuMinBadge}
                        </div>
                        <div class="gal-body">
                            <div class="gal-shop-row">
                                <span class="gal-shop-name" title="${escapeHtml(p.shop)}">${escapeHtml(p.shop)}</span>
                                <span style="font-size: 10.5px; color: #64748b; font-family: ui-monospace, monospace;">${p.sku_count || 0}SKU</span>
                            </div>
                            <div class="gal-title" title="${escapeHtml(p.title)}">${escapeHtml(p.title)}</div>
                            <div class="gal-tags-wrap">
                                ${priTagsHtml}
                                ${secTagsHtml}
                                ${mktTagsHtml}
                            </div>
                            <div class="gal-footer">
                                <button type="button" class="gal-btn-detail" onclick="openGalleryLightbox(${idx})">🔍 大图与OCR</button>
                                <a href="${getTmallDetailUrl(p.itemId) || p.link}" target="_blank" rel="noopener noreferrer" class="btn-export" style="font-size: 11px; padding: 2px 7px; text-decoration: none;">天猫 ↗</a>
                            </div>
                        </div>
                    </div>
                `;
            }).join('');

            if (moreWrap) {
                if (list.length > displayed.length) {
                    moreWrap.innerHTML = `
                        <div class="load-more-bar">
                            <div class="load-more-info">已加载 <b>${displayed.length}</b> 张主图（共命中 <b>${list.length}</b> 张）</div>
                            <div class="load-more-actions">
                                <button type="button" class="btn-load-more" onclick="loadMoreGalleryItems(60)">👇 继续加载 60 张</button>
                                <button type="button" class="btn-load-all" onclick="loadMoreGalleryItems(9999)">⚡ 显示全部 (${list.length}张)</button>
                            </div>
                        </div>
                    `;
                } else {
                    moreWrap.innerHTML = '';
                }
            }
        }

        function openGalleryLightbox(idx) {
            const list = GALLERY_STATE.filteredList;
            if (!list || idx < 0 || idx >= list.length) return;
            GALLERY_STATE.lightboxIdx = idx;
            const { p, info } = list[idx];
            const pa = info.price_analysis || {};
            const evMap = info.tag_evidence || {};

            const mask = document.getElementById('gal-lightbox-mask');
            const img = document.getElementById('gal-lb-img');
            const counter = document.getElementById('gal-lb-counter');
            const infoBox = document.getElementById('gal-lb-info');
            if (!mask || !img || !infoBox) return;

            img.src = p.main_img_url || '';
            if (counter) counter.innerText = `${idx + 1} / ${list.length} (支持键盘 ← / → 切换，ESC 关闭)`;

            const hasMainP = (pa.main_image_price !== null && pa.main_image_price !== undefined);
            const skuPreviewRows = (p.skus || []).slice(0, 8).map(s => `
                <div style="display:flex; justify-content:space-between; align-items:center; gap:8px; padding:4px 0; border-bottom:1px solid rgba(51,65,85,0.45); font-size:11.5px;">
                    <span style="color:#e2e8f0; overflow:hidden; text-overflow:ellipsis; white-space:nowrap;">${escapeHtml(s.name)}</span>
                    <span style="white-space:nowrap; font-family:ui-monospace, monospace; color:#34d399; font-weight:700;">¥${s.price ?? '-'}</span>
                </div>
            `).join('');

            const priSp = info.primary_selling_points || [];
            const secSp = info.secondary_selling_points || [];

            infoBox.innerHTML = `
                <div style="display:flex; justify-content:space-between; align-items:flex-start; gap:10px;">
                    <div>
                        <div style="display:flex; align-items:center; gap:6px; flex-wrap:wrap; margin-bottom:6px;">
                            <span class="gal-rank-chip ${p.rank <= 3 ? 'top3' : ''}">No.${p.rank}</span>
                            ${p.is_company ? '<span class="gal-comp-chip">🏢 我方自营</span>' : '<span style="font-size:11px; color:#38bdf8; background:rgba(56,189,248,0.14); border:1px solid #0284c7; padding:1px 6px; border-radius:4px;">🌐 市场竞品</span>'}
                            ${p.category_path ? `<span style="font-size:11px; color:#c4b5fd; background:rgba(139,92,246,0.15); border:1px solid rgba(139,92,246,0.4); padding:1px 7px; border-radius:4px;">🏷️ ${escapeHtml(p.category_path)}</span>` : ''}
                        </div>
                        <div style="font-size:15px; font-weight:700; color:#fff; line-height:1.4;">${escapeHtml(p.title)}</div>
                        <div style="font-size:12px; color:#94a3b8; margin-top:4px;">
                            店铺: <b style="color:#38bdf8;">${escapeHtml(p.shop)}</b> ｜ ID: <code style="color:#fbbf24;">${p.itemId}</code>
                            <button type="button" class="item-id-copy-btn" onclick="copyItemId('${p.itemId}', event)" style="margin-left:4px;">📋</button>
                            <a href="${getTmallDetailUrl(p.itemId) || p.link}" target="_blank" rel="noopener noreferrer" style="margin-left:8px; color:#34d399; font-weight:700; text-decoration:none;">查看天猫原页 ↗</a>
                        </div>
                    </div>
                    <button type="button" onclick="closeGalleryLightbox()" style="background:rgba(239,68,68,0.18); border:1px solid rgba(239,68,68,0.45); color:#fca5a5; border-radius:6px; padding:4px 10px; cursor:pointer; font-weight:700;">✕</button>
                </div>

                <div style="display:grid; grid-template-columns: repeat(3, 1fr); gap:8px; background:rgba(30,41,59,0.7); border:1px solid #334155; border-radius:8px; padding:10px;">
                    <div>
                        <div style="font-size:11px; color:#94a3b8;">主图真实标价</div>
                        <div style="font-size:16px; font-weight:800; color:#f87171; font-family:ui-monospace, monospace;">${hasMainP ? '¥' + pa.main_image_price : '无标价'}</div>
                        <div style="font-size:10.5px; color:#94a3b8;">${escapeHtml(pa.main_image_price_raw || '纯视觉展示')}</div>
                    </div>
                    <div>
                        <div style="font-size:11px; color:#94a3b8;">1.8m SKU 价格段</div>
                        <div style="font-size:14px; font-weight:800; color:#34d399; font-family:ui-monospace, monospace;">¥${p.min_price || '-'} ~ ¥${p.max_price || '-'}</div>
                        <div style="font-size:10.5px; color:#94a3b8;">中位 ¥${p.median_price || '-'} · ${p.sku_count || 0}个SKU</div>
                    </div>
                    <div>
                        <div style="font-size:11px; color:#94a3b8;">主图引流定位</div>
                        <div style="font-size:12.5px; font-weight:700; color:#fbbf24;">${pa.attraction_ratio ? '引流度 ' + pa.attraction_ratio + '%' : '-'}</div>
                        <div style="font-size:10.5px; color:#cbd5e1;">${escapeHtml(pa.attraction_level || '无主图标价')}</div>
                    </div>
                </div>

                <div>
                    <div style="font-size:12px; font-weight:700; color:#fde68a; margin-bottom:5px;">★ 第一核心卖点 · 主图大字/中上主视觉区 (${priSp.length})</div>
                    <div class="gal-tags-wrap">
                        ${priSp.length ? priSp.map(t => `<span class="gal-mini-tag gal-mini-sp-primary" title="${escapeHtml(formatTagEvidenceTip(t, evMap))}">★ ${escapeHtml(t)}</span>`).join('') : '<span style="font-size:11.5px; color:#64748b;">主图大字主视觉区未标明具体材质/功能卖点</span>'}
                    </div>
                </div>

                <div>
                    <div style="font-size:12px; font-weight:700; color:#94a3b8; margin-bottom:5px;">· 辅助卖点 · 小字/侧边角标/底部说明 (${secSp.length})</div>
                    <div class="gal-tags-wrap">
                        ${secSp.length ? secSp.map(t => `<span class="gal-mini-tag gal-mini-sp-secondary" title="${escapeHtml(formatTagEvidenceTip(t, evMap))}">· ${escapeHtml(t)}</span>`).join('') : '<span style="font-size:11.5px; color:#64748b;">无额外辅助卖点</span>'}
                    </div>
                </div>

                <div>
                    <div style="font-size:12px; font-weight:700; color:#f9a8d4; margin-bottom:5px;">🎁 主图营销促销点 (${info.marketing_text.length})</div>
                    <div class="gal-tags-wrap">
                        ${info.marketing_text.length ? info.marketing_text.map(t => `<span class="gal-mini-tag gal-mini-mkt" title="${escapeHtml(formatTagEvidenceTip(t, evMap))}">🎁 ${escapeHtml(t)}</span>`).join('') : '<span style="font-size:11.5px; color:#64748b;">无明显促销文案</span>'}
                    </div>
                </div>

                <div>
                    <div style="font-size:12px; font-weight:700; color:#c4b5fd; margin-bottom:5px;">📝 主图 RapidOCR 完整识别文案</div>
                    <div class="gal-lb-ocr-box">${escapeHtml(info.ocr_lines && info.ocr_lines.length ? info.ocr_lines.join('  |  ') : (info.ocr_raw || '（纯视觉实拍图，无显著文字）'))}</div>
                </div>

                <div>
                    <div style="font-size:12px; font-weight:700; color:#34d399; margin-bottom:4px;">📋 该商品 1.8m SKU 速览 (前 ${Math.min(8, (p.skus || []).length)} / ${(p.skus || []).length} 个)</div>
                    <div style="max-height: 140px; overflow-y: auto;">${skuPreviewRows}</div>
                </div>
            `;

            mask.classList.add('open');
        }

        function closeGalleryLightbox() {
            document.getElementById('gal-lightbox-mask')?.classList.remove('open');
        }

        function stepGalleryLightbox(delta) {
            const list = GALLERY_STATE.filteredList;
            if (!list || list.length === 0) return;
            const nextIdx = (GALLERY_STATE.lightboxIdx + delta + list.length) % list.length;
            openGalleryLightbox(nextIdx);
        }
        /* === GALLERY_JS_END === */"""

        if "/* === GALLERY_JS_START === */" in content:
            content = re.sub(
                r'/\* === GALLERY_JS_START === \*/.*?/\* === GALLERY_JS_END === \*/',
                lambda m: gallery_js,
                content, count=1, flags=re.DOTALL
            )
        elif "function initImageGalleryTab()" in content:
            content = re.sub(
                r'// =========================================================================\s*// 🖼️ TAB 7: 300 款官方高清主图视觉画廊引擎.*?function stepGalleryLightbox\(delta\) \{.*?\}\s*\n\s*function initMainImagesTab\(\) \{',
                lambda m: gallery_js + "\n        function initMainImagesTab() {",
                content, count=1, flags=re.DOTALL
            )
        else:
            content = content.replace(
                "function initMainImagesTab() {",
                gallery_js + "\n        function initMainImagesTab() {",
                1
            )

        with open(target_file, "w", encoding="utf-8") as f:
            f.write(content)
        print(f"  ✅ 成功更新大屏 HTML: {os.path.basename(target_file)}")

    print("\n" + "=" * 72)
    print("🎉 [5/5] 2026-12-07 全量汇总、逐 SKU 涨跌价对比与大屏升级全部完成！")
    print("=" * 72)


if __name__ == "__main__":
    main()
