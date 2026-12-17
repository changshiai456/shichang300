# -*- coding: utf-8 -*-
"""
=============================================================================
2026-12-07 市场 TOP 300 床垫最新主图【全量下载 + RapidOCR 真实画面解析引擎】
=============================================================================
核心功能：
1. 并发下载全部 300 款商品的 2026-12-07 最新官方高清主图（按 itemId 存储，杜绝按排名错图）
2. 调用本地 RapidOCR 逐图提取真实画面文字与坐标框（含文字行、全文、置信度）
3. 智能结构化解析：
   - 核心卖点标签（selling_points）：严格基于主图真实画面文字提取
   - 营销促销点（marketing_text）：国补/百亿补贴、免费试睡、买赠、免息、送装、爆款榜单等
   - 主图真实价格标注（price_analysis）：结合 OCR 坐标邻近度与排除规则（剔除赠品价值/满减门槛/年份/天数/尺寸），
     对比 1.8m 真实 SKU 最低/中位/最高价，自动计算低价引流度（%）与价差
   - 视觉呈现形式（visual_format）：结合文字密度、认证背书与 OpenCV 画面特征自动分类
4. 导出：
   - main_images_full_analysis_20261207.json（按 itemId 索引的完整主图解析库）
   - main_images_full_analysis_20261207.csv（Excel 可直接打开的 300 款主图解析明细表）
=============================================================================
"""
import os
import sys
if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')

import re
import json
import csv
import time
import urllib.request
import concurrent.futures
import numpy as np
import cv2
from rapidocr_onnxruntime import RapidOCR

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CATALOG_FILE = os.path.join(BASE_DIR, "market_top300_products_catalog.json")
SKU_FILE = os.path.join(BASE_DIR, "market_mattress_300_18m_skus.json")
IMG_DIR = os.path.join(BASE_DIR, "market_images_20261207")
OUT_JSON = os.path.join(BASE_DIR, "main_images_full_analysis_20261207.json")
OUT_CSV = os.path.join(BASE_DIR, "main_images_full_analysis_20261207.csv")

os.makedirs(IMG_DIR, exist_ok=True)


def download_one_image(task):
    rank, item_id, url = task
    out_path = os.path.join(IMG_DIR, f"{item_id}.jpg")
    if os.path.exists(out_path) and os.path.getsize(out_path) > 2000:
        return item_id, out_path, True, "cached"

    if not url:
        return item_id, "", False, "empty_url"

    for attempt in range(3):
        try:
            req = urllib.request.Request(
                url,
                headers={
                    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
                    "Referer": "https://detail.tmall.com/"
                }
            )
            with urllib.request.urlopen(req, timeout=15) as resp:
                raw = resp.read()
            if len(raw) < 1000:
                raise ValueError("image too small")
            arr = np.frombuffer(raw, dtype=np.uint8)
            img = cv2.imdecode(arr, cv2.IMREAD_COLOR)
            if img is None:
                raise ValueError("cv2 decode failed")
            cv2.imencode(".jpg", img, [int(cv2.IMWRITE_JPEG_QUALITY), 92])[1].tofile(out_path)
            return item_id, out_path, True, "downloaded"
        except Exception as e:
            if attempt == 2:
                return item_id, "", False, str(e)
            time.sleep(0.5 + attempt * 0.5)
    return item_id, "", False, "unknown"


# ==================== 主图卖点 / 营销点 / 视觉形式 严格所见即所得规则库 ====================
# 原则：绝不夸大/捆绑概念，画面真出现什么字才打什么标签（附原文命中证据）
SELLING_POINT_RULES = [
    ("护脊 / 护腰", ["护脊", "护腰", "舒脊", "撑腰", "托腰"]),
    ("人体工学", ["人体工学", "工学支撑", "工学设计"]),
    ("分区支撑", ["分区", "七区", "7区", "九区", "9区", "三区", "3区", "五区", "5区"]),
    ("0胶水 / 无胶", ["0胶", "零胶", "无胶", "纯物理"]),
    ("天然乳胶", ["乳胶"]),
    ("天然黄麻", ["黄麻"]),
    ("椰棕 / 山棕", ["椰棕", "山棕", "棕榈", "3e棕", "竹炭棕"]),
    ("独立袋 / 独袋弹簧", ["独立袋", "独袋", "独立弹簧", "独立簧"]),
    ("弹簧", ["弹簧"]),
    ("记忆棉 / 0压棉", ["记忆棉", "0压", "零压", "慢回弹", "非温感"]),
    ("偏硬 / 硬睡感", ["偏硬", "加硬", "硬垫", "硬床垫", "硬感", "硬支撑", "硬核"]),
    ("软硬适中", ["软硬适中", "适中"]),
    ("偏软 / 软睡感", ["偏软", "柔软", "云感", "软床垫", "软包裹"]),
    ("双面 / 两用 / 可调", ["双面", "两用", "两面睡", "a面", "b面", "可调睡感", "睡感可调", "软硬可调", "模块化"]),
    ("空气纤维 / 3D材料", ["空气纤维", "3d", "4d"]),
    ("可拆洗", ["可拆", "拆洗", "可水洗"]),
    ("母婴 / A类面料", ["a类", "母婴", "婴幼儿"]),
    ("抗菌 / 防螨", ["抗菌", "防螨", "抑菌", "除螨"]),
    ("电动 / 智能", ["电动", "智能床垫", "智能调节", "ai床垫", "ai智能", "气囊", "按摩", "止鼾", "遥控", "升降"]),
    ("压缩 / 卷包 / 折叠", ["卷包", "压缩", "折叠"]),
    ("酒店睡感", ["酒店", "五星", "希尔顿", "喜来登", "威斯汀", "洲际", "万豪", "星级"]),
]

MARKETING_RULES = [
    ("国补 / 政府补贴", ["国补", "政府补贴", "国家补贴"]),
    ("百亿补贴 / 平台补贴", ["百亿补贴", "平台补贴", "补贴到手", "补贴价", "补贴后", "消费券", "88vip"]),
    ("立减 / 直降 / 满减", ["立减", "直降", "满减", "抵扣", "淘金币", "立省"]),
    ("买赠 / 下单赠礼", ["下单赠", "买赠", "加赠", "立赠", "送枕", "赠枕", "满赠", "好礼", "礼盒", "绒毯", "护颈枕", "蓬蓬枕", "床垫保护垫"]),
    ("免费试睡", ["试睡"]),
    ("分期免息", ["免息", "分期", "花呗"]),
    ("送装 / 取旧 / 换新", ["送装", "送货上门", "免费入户", "上门安装", "包安装", "取旧", "以旧换新"]),
    ("TOP1 / 销量爆款背书", ["top1", "top 1", "第一", "第1", "榜首", "榜单", "销量", "热销", "爆款", "万张", "w+"]),
    ("质保 / 价保", ["质保", "保修", "保价", "价保", "买贵必赔"]),
    ("测评 / 代言人 / 权威认证", ["老爸测评", "老爸抽检", "代言人", "沙利文", "莎利文", "认证", "专利", "检测", "院士", "脊医", "ica"]),
]


PURE_NUM_BOX_RE = re.compile(r'^[¥￥\-\+\s\d\.%]+(?:元|起|折|天|年|万|w\+?|cm|mm)?$', re.IGNORECASE)


def annotate_ocr_boxes_hierarchy(ocr_items, img_w, img_h):
    """
    结合 RapidOCR 坐标框计算每个文本块的真实单字字号比例(char_rh)与位置(rcx, rcy)，
    自动修正竖排文字高度虚高，区分：
      - primary（第一视觉层级：主图大字主标题 或 中上黄金视觉区主副标题）
      - secondary（辅助视觉层级：小字/侧边角标/底部细则）
    """
    if not ocr_items or not img_w or not img_h:
        return []

    raw_boxes = []
    for box, txt, sc in ocr_items:
        t = (txt or "").strip()
        if not t:
            continue
        xs = [pt[0] for pt in box]
        ys = [pt[1] for pt in box]
        bw = max(1.0, max(xs) - min(xs))
        bh = max(1.0, max(ys) - min(ys))
        rcx = (sum(xs) / 4.0) / img_w
        rcy = (sum(ys) / 4.0) / img_h

        # 自动识别竖排文字（如竖排“品牌代言人”），还原真实单字字号
        if bh > bw * 1.35 and len(t) >= 2:
            char_rh = min(bw, bh / len(t)) / img_h
        else:
            char_rh = bh / img_h

        raw_boxes.append({
            "t": t,
            "rh": round(char_rh, 4),
            "rcx": round(rcx, 3),
            "rcy": round(rcy, 3),
            "is_num": bool(PURE_NUM_BOX_RE.match(t))
        })

    # 以“非纯数字、非底部细则”的中文/混合文本最大单字高度作为基准，避免大字价格数字压低标题权重
    text_rhs = [b["rh"] for b in raw_boxes if not b["is_num"] and len(b["t"]) >= 2 and b["rcy"] <= 0.85]
    if not text_rhs:
        text_rhs = [b["rh"] for b in raw_boxes if not b["is_num"]] or [0.05]
    max_char_rh = max(text_rhs)

    annotated = []
    for b in raw_boxes:
        rh = b["rh"]
        rcx = b["rcx"]
        rcy = b["rcy"]
        hr = rh / max_char_rh if max_char_rh > 0 else 0.0

        # 排除最右侧/最左侧窄边小图标区（如 0.92 处的送新取旧/沙利文小红标）与底部价格说明条
        in_side_margin = (rcx > 0.87 or rcx < 0.08) and rh < 0.045
        in_bottom_strip = (rcy > 0.80)
        in_hero_zone = (0.09 <= rcy <= 0.62) and (0.08 <= rcx <= 0.87)

        is_primary = (
            (not in_side_margin and not in_bottom_strip and hr >= 0.55 and rh >= 0.032)
            or
            (in_hero_zone and not in_side_margin and hr >= 0.45 and rh >= 0.026)
        )
        annotated.append({
            "t": b["t"],
            "rh": rh,
            "hr": round(hr, 2),
            "rcx": rcx,
            "rcy": rcy,
            "tier": "primary" if is_primary else "secondary"
        })
    return annotated


def extract_tiered_tags(annotated_boxes, rules):
    """
    严格所见即所得匹配，同时按字号与视觉位置自动拆分为：
      - primary_tags（第一卖点：命中于大字/中上黄金视觉区）
      - secondary_tags（辅助卖点：仅命中于小字/角标/底部区）
      - all_tags（去重全集）
      - evidence（每条标签的最醒目命中原文、层级、相对字号%与位置%）
    """
    primary_boxes = [b for b in annotated_boxes if b["tier"] == "primary"]
    secondary_boxes = [b for b in annotated_boxes if b["tier"] != "primary"]

    primary_tags = []
    secondary_tags = []
    all_tags = []
    evidence = {}

    def find_best_hit(box_list, label, kws):
        hits = []
        for b in box_list:
            txt_chk = b["t"].lower().replace("软硬适中", "") if label == "偏软 / 软睡感" else b["t"].lower()
            if any(k.lower() in txt_chk for k in kws):
                hits.append(b)
        if not hits:
            return None
        hits.sort(key=lambda x: (-x["rh"], x["rcy"]))
        return hits[0]

    for label, kws in rules:
        p_hit = find_best_hit(primary_boxes, label, kws)
        if p_hit:
            primary_tags.append(label)
            all_tags.append(label)
            evidence[label] = {
                "text": p_hit["t"],
                "tier": "primary",
                "char_pct": round(p_hit["rh"] * 100, 1),
                "pos_y": round(p_hit["rcy"] * 100)
            }
        else:
            s_hit = find_best_hit(secondary_boxes, label, kws)
            if s_hit:
                secondary_tags.append(label)
                all_tags.append(label)
                evidence[label] = {
                    "text": s_hit["t"],
                    "tier": "secondary",
                    "char_pct": round(s_hit["rh"] * 100, 1),
                    "pos_y": round(s_hit["rcy"] * 100)
                }

    return primary_tags, secondary_tags, all_tags, evidence


def extract_tags_with_evidence(ocr_lines, ocr_text, rules):
    """兼容旧调用接口"""
    lines = ocr_lines or ([ocr_text] if ocr_text else [])
    low_full = (ocr_text or "").lower()
    matched = []
    evidence = {}
    for label, kws in rules:
        check_full = low_full.replace("软硬适中", "") if label == "偏软 / 软睡感" else low_full
        hit_kw = next((k for k in kws if k.lower() in check_full), None)
        if hit_kw:
            matched.append(label)
            ev_line = ""
            for ln in lines:
                ln_chk = ln.lower().replace("软硬适中", "") if label == "偏软 / 软睡感" else ln.lower()
                if hit_kw.lower() in ln_chk:
                    ev_line = ln.strip()
                    break
            evidence[label] = ev_line or hit_kw
    return matched, evidence


def extract_tags(ocr_text, rules):
    tags, _ = extract_tags_with_evidence(None, ocr_text, rules)
    return tags


def extract_main_image_price(ocr_items, sku_min, sku_max):
    """
    结合 RapidOCR 文本与坐标框，精准识别主图上标注的真实商品到手价/补贴价：
    1. 优先识别带明确价格锚点词（到手价/补贴价/券后价/折后价/活动价/预估价/￥/¥）的同行数字；
    2. 若锚点词与大字号数字分属相邻 OCR 框，按空间距离 + 字号高度联合匹配；
    3. 严格过滤赠品价值（价值199元）、满减/立减金额（满1000/立减500/抵扣100）、年份(2024-2026)、
       床垫尺寸(1800/2000/1500/1200)、试睡天数(100/180/365)、质保年数、百分比(15%/20%)等干扰数字。
    """
    if not ocr_items:
        return None, ""

    # 预处理每个 OCR 框的几何特征
    boxes_info = []
    for box, text, score in ocr_items:
        t = (text or "").strip()
        if not t:
            continue
        xs = [pt[0] for pt in box]
        ys = [pt[1] for pt in box]
        cx = sum(xs) / 4.0
        cy = sum(ys) / 4.0
        h = max(ys) - min(ys)
        w = max(xs) - min(xs)
        boxes_info.append({
            "text": t, "cx": cx, "cy": cy, "x1": min(xs), "x2": max(xs),
            "y1": min(ys), "y2": max(ys), "h": h, "w": w, "score": score
        })

    # 干扰语境正则（整行命中则绝不当作商品主标价）
    NOISE_LINE_RE = re.compile(
        r'(价值|赠|送|满\d|实付满|立减|至高减|最高减|再减|立省|抵扣|抵\d|券满|封顶|免单|销量|热销|累计|'
        r'试睡|保价|质保|免息|期|天|晚|年|cm|mm|厘米|公分|万|w\+|%|折|小时|分钟|次|张|件|个|元券|红包|定金|订金|尾款)',
        re.IGNORECASE
    )
    PRICE_ANCHOR_RE = re.compile(
        r'(到手价|补贴后|国补后|国补价|补贴价|券后价|券后|预估价|预估|活动价|狂欢价|大促价|惊爆价|秒杀价|参考价|折后价|会员价|价[：:]|¥|￥)',
        re.IGNORECASE
    )

    # 合理价格区间参考
    min_bound = 50.0
    max_bound = 60000.0
    if sku_min and sku_min > 0:
        min_bound = max(40.0, sku_min * 0.22)
    if sku_max and sku_max > 0:
        max_bound = max(max_bound, sku_max * 2.5)
        upper_soft = sku_max * 1.85
    else:
        upper_soft = 50000.0

    def is_plausible_price(val, line_text):
        if val < min_bound or val > max_bound:
            return False
        # 剔除常见年份/尺寸伪价格（除非带有明确 ¥/￥ 或 到手价 字样）
        has_strong_sym = bool(re.search(r'[¥￥]|到手价|补贴价|券后', line_text))
        if not has_strong_sym:
            if val in (2023, 2024, 2025, 2026, 2027, 1800, 2000, 1500, 1200, 1350, 100, 180, 365, 9999):
                return False
        if sku_max and sku_max > 0 and val > upper_soft and not has_strong_sym:
            return False
        return True

    candidates = []

    # 策略 1：同行直接提取（如 "到手价￥2210" / "¥1699起" / "补贴价: 1580"）
    for b in boxes_info:
        t = b["text"]
        if NOISE_LINE_RE.search(t) and not re.search(r'(到手价|补贴价|券后价|国补后|预估)', t):
            continue
        # 剔除括号内的赠品价值如（价值199元）后再匹配
        t_clean = re.sub(r'[（(][^）)]*(?:价值|立减|满\d|赠)[^）)]*[）)]', '', t)
        m_list = list(re.finditer(r'(?:(?:到手价|补贴后|国补后|国补价|补贴价|券后价|券后|预估价|预估|活动价|狂欢价|大促价|参考价|折后价|会员价)[^\d]{0,8}|[¥￥]\s*)(\d{2,5}(?:\.\d{1,2})?)', t_clean))
        for m in m_list:
            val = float(m.group(1))
            if is_plausible_price(val, t_clean):
                # 权重：明确标有 到手价/补贴价/券后 权重最高
                weight = 100
                if re.search(r'(到手价|补贴后|国补后|补贴价|券后)', t_clean):
                    weight = 140
                candidates.append((weight + min(b["h"] * 0.5, 40), val, t))

    # 策略 2：跨框邻近提取（锚点词在一框，大字纯数字在紧邻框，如 "补贴到手价" + "2635"）
    anchor_boxes = [b for b in boxes_info if PRICE_ANCHOR_RE.search(b["text"]) and not re.search(r'(价值|赠|立减|立省|满\d|红包|券满)', b["text"])]
    num_boxes = []
    for b in boxes_info:
        t = b["text"].strip()
        if NOISE_LINE_RE.search(t):
            continue
        # 纯数字或带 ¥/起 的数字框
        m_pure = re.fullmatch(r'[¥￥]?\s*(\d{2,5}(?:\.\d{1,2})?)\s*(?:元|起|元起)?', t)
        if m_pure:
            val = float(m_pure.group(1))
            if is_plausible_price(val, t):
                num_boxes.append((b, val))

    for ab in anchor_boxes:
        is_strong_anchor = bool(re.search(r'(到手价|补贴后|国补后|补贴价|券后|预估|活动价|折后)', ab["text"]))
        for nb, val in num_boxes:
            dx = abs(nb["cx"] - ab["cx"])
            dy = abs(nb["cy"] - ab["cy"])
            # 在锚点框右侧或下方/上方合理邻近范围内
            max_dist = max(ab["h"], nb["h"]) * 5.0 + 120
            if dx < max_dist and dy < max(ab["h"], nb["h"]) * 3.5 + 80:
                dist = (dx ** 2 + dy ** 2) ** 0.5
                score = (135 if is_strong_anchor else 95) + min(nb["h"] * 0.6, 45) - dist * 0.12
                candidates.append((score, val, f"{ab['text']} {nb['text']}"))

    if not candidates:
        return None, ""

    candidates.sort(key=lambda x: -x[0])
    best_score, best_price, best_raw = candidates[0]
    best_price = int(best_price) if float(best_price).is_integer() else round(best_price, 2)
    return best_price, best_raw[:45]


def analyze_visual_format(img_path, ocr_lines, selling_points, marketing_text):
    """结合 OCR 文本特征与 OpenCV 画面特征，判定主图视觉呈现形式"""
    formats = []
    full_text = " ".join(ocr_lines)
    low = full_text.lower()
    char_cnt = len(re.sub(r'\s+', '', full_text))

    # 1. 促销大字报判定
    if len(marketing_text) >= 2 or char_cnt >= 38 or any(k in low for k in ["补贴", "立减", "到手价", "狂欢", "双12", "百亿补贴", "买赠"]):
        formats.append("促销大字报冲击型")

    # 2. 3D 分层 / 剖面结构透视判定
    if any(k in low for k in ["剖面", "分层", "结构", "可拆", "透视", "芯材", "重支撑", "层舒适", "可视化"]):
        formats.append("3D分层结构透视")

    # 3. 质检认证与权威背书判定
    if any(k in low for k in ["认证", "检测", "老爸", "专利", "代言人", "实验室", "a类", "母婴", "0甲醛", "top1", "榜首", "第一"]):
        formats.append("质检认证与权威背书")

    # 4. OpenCV 检测白底/极简棚拍 vs 卧室场景沉浸
    if img_path and os.path.exists(img_path):
        try:
            img = cv2.imdecode(np.fromfile(img_path, dtype=np.uint8), cv2.IMREAD_COLOR)
            if img is not None:
                h, w = img.shape[:2]
                # 采样四角边缘像素判断是否纯白/浅灰底棚拍
                border_pixels = np.concatenate([
                    img[0:max(1, h // 15), :, :].reshape(-1, 3),
                    img[h - max(1, h // 15):h, :, :].reshape(-1, 3)
                ], axis=0)
                white_ratio = float(np.mean(np.all(border_pixels > 235, axis=1)))
                if char_cnt < 15:
                    if white_ratio > 0.35:
                        formats.append("标准商品主体棚拍")
                    else:
                        formats.append("极简家居场景沉浸")
                elif not formats:
                    formats.append("标准商品主体棚拍" if white_ratio > 0.25 else "极简家居场景沉浸")
        except Exception:
            pass

    if not formats:
        formats.append("标准商品主体棚拍")
    return formats[:3]


def build_price_analysis(main_price, main_price_raw, skus):
    valid_prices = sorted([float(s["price"]) for s in (skus or []) if s.get("price") and float(s["price"]) > 0])
    sku_min = valid_prices[0] if valid_prices else None
    sku_max = valid_prices[-1] if valid_prices else None
    sku_med = valid_prices[len(valid_prices) // 2] if valid_prices else None

    if main_price is None or sku_min is None:
        return {
            "main_image_price": main_price,
            "main_image_price_raw": main_price_raw,
            "sku_min_price": sku_min,
            "sku_median_price": sku_med,
            "sku_max_price": sku_max,
            "closest_target": "无标价" if main_price is None else "无SKU对照",
            "price_diff": None,
            "attraction_ratio": None,
            "attraction_level": "无主图标价" if main_price is None else "仅主图标价"
        }

    # 寻找最接近的 SKU 对标价（最低 / 中位 / 最高）
    targets = [("1.8m最低价", sku_min)]
    if sku_med is not None:
        targets.append(("1.8m中位价", sku_med))
    if sku_max is not None:
        targets.append(("1.8m最高价", sku_max))
    closest_name, closest_val = min(targets, key=lambda kv: abs(main_price - kv[1]))

    diff_vs_min = round(main_price - sku_min, 2)
    ratio = round((main_price / sku_min) * 100, 1)

    if ratio < 85.0:
        level = "🔥 深度补贴/小尺寸引流 (主图价低于1.8m最低价15%+)"
    elif ratio <= 105.0:
        level = "🎯 精准对标引流 (紧贴1.8m SKU最低门槛价)"
    elif sku_med and abs(main_price - sku_med) <= abs(main_price - sku_max):
        level = "✨ 中位走量锚定 (主图主推1.8m中配爆款)"
    else:
        level = "💎 高配品质锚定 (主图主推高配旗舰款)"

    return {
        "main_image_price": main_price,
        "main_image_price_raw": main_price_raw,
        "sku_min_price": sku_min,
        "sku_median_price": sku_med,
        "sku_max_price": sku_max,
        "closest_target": closest_name,
        "price_diff": diff_vs_min,
        "attraction_ratio": ratio,
        "attraction_level": level
    }


def main():
    t0 = time.time()
    print("=" * 72)
    print("🚀 [1/3] 并发下载 2026-12-07 最新 TOP 300 官方高清主图...")
    print("=" * 72)

    with open(CATALOG_FILE, "r", encoding="utf-8") as f:
        catalog = json.load(f).get("products", [])
    with open(SKU_FILE, "r", encoding="utf-8") as f:
        sku_by_item = {str(p["itemId"]): p for p in json.load(f).get("products", [])}

    tasks = [(p["rank"], str(p["itemId"]), p.get("main_img_url", "")) for p in catalog]
    img_paths = {}
    ok_cnt = 0
    with concurrent.futures.ThreadPoolExecutor(max_workers=16) as pool:
        futs = [pool.submit(download_one_image, t) for t in tasks]
        for idx, fut in enumerate(concurrent.futures.as_completed(futs), 1):
            iid, path, ok, status = fut.result()
            if ok:
                img_paths[iid] = path
                ok_cnt += 1
            else:
                print(f"  ⚠️ 图片下载失败 itemId={iid}: {status}")
            if idx % 100 == 0 or idx == len(tasks):
                print(f"  下载进度: [{idx}/{len(tasks)}] 成功: {ok_cnt}")

    print(f"✅ 主图下载完成 ({ok_cnt}/{len(tasks)} 张)，耗时 {time.time() - t0:.1f}s")

    print("\n" + "=" * 72)
    print("🚀 [2/3] 初始化 RapidOCR 引擎并逐张解析 300 张最新主图内容...")
    print("=" * 72)
    ocr_engine = RapidOCR()

    results_by_item = {}
    csv_rows = []
    priced_cnt = 0
    has_text_cnt = 0
    t_ocr = time.time()

    for idx, p in enumerate(catalog, 1):
        rank = p["rank"]
        iid = str(p["itemId"])
        shop = p.get("shop", "")
        title = p.get("title", "")
        img_path = img_paths.get(iid, "")
        sku_prod = sku_by_item.get(iid, {})
        skus = sku_prod.get("skus", [])
        valid_prices = [float(s["price"]) for s in skus if s.get("price") and float(s["price"]) > 0]
        sku_min = min(valid_prices) if valid_prices else None
        sku_max = max(valid_prices) if valid_prices else None

        ocr_items = []
        ocr_lines = []
        img_w, img_h = 0, 0
        if img_path and os.path.exists(img_path):
            try:
                img = cv2.imdecode(np.fromfile(img_path, dtype=np.uint8), cv2.IMREAD_COLOR)
                if img is not None:
                    img_h, img_w = img.shape[:2]
                    res, _ = ocr_engine(img)
                    if res:
                        for box, txt, score in res:
                            if txt and txt.strip() and float(score) >= 0.55:
                                ocr_items.append((box, txt.strip(), float(score)))
                                ocr_lines.append(txt.strip())
            except Exception as e:
                print(f"  ⚠️ OCR 异常 #{rank} ({iid}): {e}")

        ocr_raw = " ".join(ocr_lines)
        if ocr_raw.strip():
            has_text_cnt += 1

        annotated_boxes = annotate_ocr_boxes_hierarchy(ocr_items, img_w, img_h)
        pri_sp, sec_sp, selling_points, sp_ev = extract_tiered_tags(annotated_boxes, SELLING_POINT_RULES)
        pri_mkt, sec_mkt, marketing_text, mkt_ev = extract_tiered_tags(annotated_boxes, MARKETING_RULES)
        tag_evidence = {**sp_ev, **mkt_ev}

        main_price, main_price_raw = extract_main_image_price(ocr_items, sku_min, sku_max)
        if main_price is not None:
            priced_cnt += 1
        price_analysis = build_price_analysis(main_price, main_price_raw, skus)
        visual_format = analyze_visual_format(img_path, ocr_lines, selling_points, marketing_text)

        rec = {
            "rank": rank,
            "itemId": iid,
            "shop": shop,
            "title": title,
            "main_img_url": p.get("main_img_url", ""),
            "has_image": bool(img_path),
            "img_size": [img_w, img_h],
            "ocr_real": True,
            "ocr_raw": ocr_raw,
            "ocr_lines": ocr_lines,
            "ocr_boxes": annotated_boxes,
            "primary_selling_points": pri_sp,
            "secondary_selling_points": sec_sp,
            "selling_points": selling_points,
            "primary_marketing_text": pri_mkt,
            "secondary_marketing_text": sec_mkt,
            "marketing_text": marketing_text,
            "tag_evidence": tag_evidence,
            "visual_format": visual_format,
            "price_analysis": price_analysis,
            "analyzed_at": time.strftime("%Y-%m-%d %H:%M:%S")
        }
        results_by_item[iid] = rec

        csv_rows.append({
            "排名": f"No.{rank}",
            "商品ID": iid,
            "店铺名称": shop,
            "商品标题": title,
            "主图真实标价(元)": main_price if main_price is not None else "",
            "主图标价原文": main_price_raw,
            "1.8m SKU最低价(元)": price_analysis.get("sku_min_price") or "",
            "1.8m SKU中位价(元)": price_analysis.get("sku_median_price") or "",
            "主图vs1.8m最低价差(元)": price_analysis.get("price_diff") if price_analysis.get("price_diff") is not None else "",
            "低价引流度(%)": f"{price_analysis['attraction_ratio']}%" if price_analysis.get("attraction_ratio") is not None else "",
            "引流定位": price_analysis.get("attraction_level", ""),
            "第一核心卖点(主图大字/中上主区)": " / ".join(pri_sp),
            "辅助卖点(小字/角标/底部)": " / ".join(sec_sp),
            "主图全部卖点": " / ".join(selling_points),
            "第一促销点(大字主视觉)": " / ".join(pri_mkt),
            "辅助促销点(小字/角标/底部)": " / ".join(sec_mkt),
            "主图全部营销促销点": " / ".join(marketing_text),
            "视觉呈现形式": " / ".join(visual_format),
            "主图OCR完整文字": ocr_raw,
            "主图高清链接": p.get("main_img_url", "")
        })

        if idx % 30 == 0 or idx == len(catalog):
            print(f"  OCR 进度: [{idx}/{len(catalog)}] | 含文字图: {has_text_cnt} | 识别到主图标价: {priced_cnt} | 已耗时: {time.time() - t_ocr:.1f}s")

    print("\n" + "=" * 72)
    print("🚀 [3/3] 导出 2026-12-07 全量 300 款主图真实 OCR 解析结果...")
    print("=" * 72)
    with open(OUT_JSON, "w", encoding="utf-8") as f:
        json.dump({
            "meta": {
                "title": "2026-12-07 天猫市场 TOP300 床垫最新主图 RapidOCR 全量真实解析库",
                "total_products": len(results_by_item),
                "images_downloaded": ok_cnt,
                "images_with_ocr_text": has_text_cnt,
                "images_with_price_tag": priced_cnt,
                "updated_at": time.strftime("%Y-%m-%d %H:%M:%S")
            },
            "items": results_by_item
        }, f, ensure_ascii=False, indent=2)

    if csv_rows:
        with open(OUT_CSV, "w", encoding="utf-8-sig", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=list(csv_rows[0].keys()))
            writer.writeheader()
            writer.writerows(csv_rows)

    print(f"🎉 全部 300 张最新主图 RapidOCR 真实解析完成！总耗时: {time.time() - t0:.1f}s")
    print(f"• 下载成功:         {ok_cnt} / {len(catalog)} 张")
    print(f"• 画面含文字主图:   {has_text_cnt} / {len(catalog)} 张")
    print(f"• 识别到主图标价:   {priced_cnt} / {len(catalog)} 张")
    print(f"• JSON 数据库:      {OUT_JSON}")
    print(f"• Excel CSV 报告:   {OUT_CSV}")


if __name__ == "__main__":
    main()
