# -*- coding: utf-8 -*-
"""
=============================================================================
天猫/淘宝市场 TOP 300 床垫一/二/三级（叶子）类目【v7.0 极速自清理采集器】
=============================================================================
完整移植自《淘宝/天猫详情页类目极速提取 v7.0 (极简自清理版)》：
  1. CDP add_init_js 在 document-start 阶段提前注入轻量网络拦截（JSONP / XHR / Fetch）
  2. O(1) 精确节点直取（d.item / componentsVO / pcBuyParams / apiStack），命中即自卸载劫持
  3. 按需兜底扫描：全局变量（g_config / __INITIAL_DATA__ 等）+ SSR内联脚本 + React Fiber
  4. 归一化类目字典（LEAF → PARENT → ROOT）精准反推与还原完整一/二/三级类目路径
=============================================================================
"""
import os
import sys

for sys_dir in [r"C:\Windows\System32", r"C:\Windows", r"C:\Windows\System32\Wbem"]:
    if os.path.exists(sys_dir) and sys_dir.lower() not in os.environ.get("PATH", "").lower():
        os.environ["PATH"] = sys_dir + os.pathsep + os.environ.get("PATH", "")

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')

import json
import csv
import time
import argparse
from DrissionPage import ChromiumPage, ChromiumOptions

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
PROFILE_DIR = os.path.join(BASE_DIR, "tmall_chrome_profile")
CATALOG_FILE = os.path.join(BASE_DIR, "market_top300_products_catalog.json")
OUT_JSON = os.path.join(BASE_DIR, "market_300_categories.json")
OUT_CSV = os.path.join(BASE_DIR, "market_300_categories.csv")

# ==================== 1. 归一化类目字典（同步 v7.0：叶子 → 二级 → 一级） ====================
ROOT_DICT = {
    '50008164': '住宅家具',
    '50008163': '床上用品',
    '27': '家装主材',
    '21': '居家日用',
    '50020808': '家居饰品',
    '50020857': '特色手工艺',
    '124458005': '全屋定制',
    '50020611': '商业/办公家具',
    '50022703': '大家电',
    '50012100': '生活电器',
    '50012082': '厨房电器',
    '50016349': '厨房/烹饪用具',
    '50016348': '家庭/个人清洁工具',
    '50020579': '电子/电工',
    '50020332': '基础建材',
    '50020485': '五金/工具',
    '50008165': '童装/婴儿装/亲子装',
    '16': '女装/女士精品',
    '30': '男装',
}

# 二级ID: (二级名, 所属一级ID)
PARENT_DICT = {
    '50021837': ('床垫类', '50008164'),
    '50015200': ('床类', '50008164'),
    '50020006': ('沙发类', '50008164'),
    '201195701': ('儿童家具', '50008164'),
    '201815102': ('适老家具', '50008164'),
    '50001705': ('柜类', '50008164'),
    '50008280': ('桌类', '50008164'),
    '50015455': ('坐具类', '50008164'),
    '50015771': ('成套家具', '50008164'),
    '201681208': ('休闲家具', '50008164'),
    '202218802': ('可变形家具', '50008164'),
    '50008779': ('套件/四件套', '50008163'),
    '50008780': ('被子', '50008163'),
    '50008781': ('枕头/枕芯', '50008163'),
}

# 叶子ID: (叶子名, 所属二级ID)
LEAF_DICT = {
    # 床垫类（14个全量）
    '50020625': ('水床垫', '50021837'),
    '50022571': ('圆床垫', '50021837'),
    '122840004': ('椰棕床垫', '50021837'),
    '122842004': ('复合床垫', '50021837'),
    '122842005': ('其他床垫', '50021837'),
    '122894004': ('黄麻/棕榈床垫', '50021837'),
    '122910003': ('弹簧床垫', '50021837'),
    '122920001': ('乳胶床垫', '50021837'),
    '122922001': ('3D床垫', '50021837'),
    '122924001': ('海绵床垫', '50021837'),
    '125048003': ('压缩卷包/折叠床垫', '50021837'),
    '200534003': ('记忆棉床垫', '50021837'),
    '201185601': ('电动/智能床垫', '50021837'),
    '201544901': ('凝胶床垫', '50021837'),
    # 其他大类床垫
    '50584001': ('儿童床垫', '201195701'),
    '201828002': ('适老床垫', '201815102'),
    # 常见床类 & 沙发类
    '50019997': ('实木床', '50015200'),
    '50019998': ('铁艺/钢木床', '50015200'),
    '50019999': ('布艺床', '50015200'),
    '50020000': ('皮艺床', '50015200'),
    '50020001': ('藤艺床', '50015200'),
    '50020002': ('板式床', '50015200'),
    '122572002': ('板木结合床', '50015200'),
    '201916702': ('电动/智能床', '50015200'),
    '50020632': ('布艺沙发', '50020006'),
    '50020633': ('皮艺沙发', '50020006'),
    '50020634': ('实木沙发', '50020006'),
    '50582001': ('皮布沙发', '50020006'),
    '201531802': ('功能沙发', '50020006'),
    '202152118': ('家用单人沙发', '50020006'),
}

# 在 document-start 阶段注入的 v7.0 极简自清理拦截与提取核
CATEGORY_INIT_JS_V7 = r"""
(function () {
    'use strict';
    if (window.__TB_CAT_V7_HOOKED__) return;
    window.__TB_CAT_V7_HOOKED__ = true;

    const WIN = window;
    const ITEM_ID = new URLSearchParams(location.search).get('id') || '';
    const TARGET_RE = /(mtop\.taobao\.pcdetail|mtop\.taobao\.detail|mtop\.taobao\.rate\.detaillist)/i;
    const IGNORE_RE = /(wdj|recommend|cart|favorite|coupon|ump|log\.mmstat|message|atmosphere|shop\.module|maoxland|getdesc)/i;
    const KEY_HINT_RE = /(?:Category|CatId|categoryId|cat_id|itemCateId)/;
    const RE_ROOT = /\\?"(?:rootCategoryId|rootCategory|rootCatId|root_cat_id)\\?"\s*:\s*\\?"?(\d{1,12})\\?"?/;
    const RE_LEAF = /\\?"(?:leafCategory|leafCatId|itemCateId|leaf_cat_id|categoryId)\\?"\s*:\s*\\?"?(\d{1,12})\\?"?/;
    const SERVICE_CAT_BLACKLIST = new Set(['201358439']);

    const state = { rootId: '', leafId: '', rootApi: '', leafApi: '', source: '', done: false };
    WIN.__TB_CAT_STATE__ = state;
    const watchedCbs = new Set();

    const cleanId = (v) => {
        const s = v == null ? '' : String(v).trim();
        return /^\d{1,12}$/.test(s) && s !== '0' && s !== '1' ? s : '';
    };

    const isOtherItem = (o) => {
        if (!ITEM_ID || !o || typeof o !== 'object') return false;
        const id = String(o.itemId ?? o.itemNumId ?? '').trim();
        return /^\d{5,16}$/.test(id) && id !== ITEM_ID;
    };

    function commit(root, leaf, rName, lName, src) {
        const r = cleanId(root);
        let l = cleanId(leaf);
        if (l && SERVICE_CAT_BLACKLIST.has(l)) l = '';
        let changed = false;
        if (r && !state.rootId) { state.rootId = r; changed = true; }
        if (l && !state.leafId) { state.leafId = l; changed = true; }
        if (rName && !state.rootApi) { state.rootApi = String(rName).trim(); changed = true; }
        if (lName && !state.leafApi) { state.leafApi = String(lName).trim(); changed = true; }
        if (changed && src && !state.source) { state.source = src; }
        if (state.rootId && state.leafId && !state.done) {
            state.done = true;
            cleanup();
        }
    }

    function pickNode(o, src) {
        if (!o || typeof o !== 'object' || isOtherItem(o)) return;
        if (o.serviceId || o.extraDisplayName) return;
        const r = o.rootCategoryId || o.rootCategory || o.rootCatId || o.root_cat_id;
        const l = o.leafCategory || o.leafCatId || o.itemCateId || o.leaf_cat_id || o.categoryId;
        if (r || l) commit(r, l, o.rootCategoryName || o.rootCatName, o.categoryName || o.leafCategoryName, src);
    }

    function extractText(str, src) {
        if (state.done || typeof str !== 'string' || !KEY_HINT_RE.test(str)) return;
        const rm = str.match(RE_ROOT);
        let lm = str.match(/\\?"(?:leafCategory|leafCatId|itemCateId|leaf_cat_id)\\?"\s*:\s*\\?"?(\d{1,12})\\?"?/);
        if (!lm) {
            const m2 = str.match(/\\?"categoryId\\?"\s*:\s*\\?"?(\d{1,12})\\?"?/);
            if (m2 && !SERVICE_CAT_BLACKLIST.has(m2[1])) lm = m2;
        }
        if (rm || lm) commit(rm?.[1], lm?.[1], null, null, src);
    }

    function extract(payload, src = 'MTOP') {
        if (state.done || !payload) return;
        if (typeof payload === 'string') {
            if (!KEY_HINT_RE.test(payload)) return;
            const s = payload.indexOf('{'), e = payload.lastIndexOf('}');
            if (s !== -1 && e > s) {
                try { extract(JSON.parse(payload.slice(s, e + 1)), src); } catch {}
            }
            if (!state.done) extractText(payload, src);
            return;
        }
        if (typeof payload !== 'object') return;
        if (typeof payload.api === 'string' && IGNORE_RE.test(payload.api)) return;

        const d = (payload.data && typeof payload.data === 'object') ? payload.data : payload;
        const cvo = d.componentsVO;

        pickNode(d.item, src);
        if (!state.done) pickNode(d, src);
        if (!state.done && cvo) {
            pickNode(cvo.itemVO, src);
            const red = cvo.xsRedPacketParamVO;
            if (!state.done && red && !isOtherItem(red.trackParams)) {
                pickNode(red.xsRedPocketParams || red.xsRedPacketParams, src);
            }
            if (!state.done) pickNode(cvo.tradeVO, src);
        }
        if (!state.done) pickNode(d.trade?.pcBuyParams || d.pcBuyParams, src);
        if (!state.done && Array.isArray(d.apiStack)) {
            for (const item of d.apiStack) {
                if (state.done || !item) break;
                if (typeof item.value === 'string') extract(item.value, src + ':apiStack');
                else if (item.data) pickNode(item.data.item, src + ':apiStack');
            }
        }
    }

    function watchCb(rawName) {
        if (state.done || !rawName) return;
        let name = rawName;
        try { name = decodeURIComponent(rawName); } catch {}
        if (!name || watchedCbs.has(name)) return;
        watchedCbs.add(name);

        const wrap = (fn) => function (...args) {
            if (!state.done && args.length) { try { extract(args[0], 'JSONP'); } catch {} }
            return fn.apply(this, args);
        };
        if (typeof WIN[name] === 'function') {
            try { WIN[name] = wrap(WIN[name]); } catch {}
            return;
        }
        try {
            let val;
            Object.defineProperty(WIN, name, {
                configurable: true, enumerable: true,
                get: () => val,
                set(fn) {
                    Object.defineProperty(WIN, name, {
                        configurable: true, enumerable: true, writable: true,
                        value: (typeof fn === 'function' && !state.done) ? wrap(fn) : fn
                    });
                }
            });
        } catch {}
    }

    function checkUrl(url) {
        if (state.done || typeof url !== 'string' || !url.includes('callback=')) return;
        if (!TARGET_RE.test(url) || IGNORE_RE.test(url)) return;
        const m = url.match(/[?&]callback=([^&]+)/);
        if (m) watchCb(m[1]);
    }

    const origSetAttr = Element.prototype.setAttribute;
    const origAppend = Node.prototype.appendChild;
    const origInsert = Node.prototype.insertBefore;
    const origOpen = XMLHttpRequest.prototype.open;
    const origSend = XMLHttpRequest.prototype.send;
    const origFetch = WIN.fetch;
    const srcDesc = Object.getOwnPropertyDescriptor(HTMLScriptElement.prototype, 'src');

    const hookedSetAttr = function (k, v) {
        if (!state.done && this.tagName === 'SCRIPT' && k?.toLowerCase() === 'src') checkUrl(v);
        return origSetAttr.apply(this, arguments);
    };
    const hookedAppend = function (n) {
        if (!state.done && n?.tagName === 'SCRIPT' && n.src) checkUrl(n.src);
        return origAppend.apply(this, arguments);
    };
    const hookedInsert = function (n) {
        if (!state.done && n?.tagName === 'SCRIPT' && n.src) checkUrl(n.src);
        return origInsert.apply(this, arguments);
    };
    const hookedSrcSet = srcDesc?.set && function (url) {
        if (!state.done) checkUrl(url);
        return srcDesc.set.call(this, url);
    };
    const hookedOpen = function (_, url) {
        const u = String(url || '');
        this._tbCat = !state.done && TARGET_RE.test(u) && !IGNORE_RE.test(u);
        return origOpen.apply(this, arguments);
    };
    const hookedSend = function () {
        if (this._tbCat) {
            this.addEventListener('load', function () {
                if (state.done) return;
                try {
                    if (this.responseType === '' || this.responseType === 'text') extract(this.responseText, 'XHR');
                    else if (this.responseType === 'json') extract(this.response, 'XHR');
                } catch {}
            });
        }
        return origSend.apply(this, arguments);
    };
    const hookedFetch = typeof origFetch === 'function' && function (input) {
        const p = origFetch.apply(this, arguments);
        if (!state.done) {
            const u = typeof input === 'string' ? input : input?.url;
            if (u && TARGET_RE.test(u) && !IGNORE_RE.test(u)) {
                p.then(r => r.clone().text()).then(t => extract(t, 'Fetch')).catch(() => {});
            }
        }
        return p;
    };

    Element.prototype.setAttribute = hookedSetAttr;
    Node.prototype.appendChild = hookedAppend;
    Node.prototype.insertBefore = hookedInsert;
    XMLHttpRequest.prototype.open = hookedOpen;
    XMLHttpRequest.prototype.send = hookedSend;
    if (hookedFetch) WIN.fetch = hookedFetch;
    if (hookedSrcSet) {
        Object.defineProperty(HTMLScriptElement.prototype, 'src', {
            configurable: true, get() { return srcDesc.get.call(this); }, set: hookedSrcSet
        });
    }

    function cleanup() {
        if (Element.prototype.setAttribute === hookedSetAttr) Element.prototype.setAttribute = origSetAttr;
        if (Node.prototype.appendChild === hookedAppend) Node.prototype.appendChild = origAppend;
        if (Node.prototype.insertBefore === hookedInsert) Node.prototype.insertBefore = origInsert;
        if (XMLHttpRequest.prototype.open === hookedOpen) XMLHttpRequest.prototype.open = origOpen;
        if (XMLHttpRequest.prototype.send === hookedSend) XMLHttpRequest.prototype.send = origSend;
        if (hookedFetch && WIN.fetch === hookedFetch) WIN.fetch = origFetch;
        if (hookedSrcSet && Object.getOwnPropertyDescriptor(HTMLScriptElement.prototype, 'src')?.set === hookedSrcSet) {
            Object.defineProperty(HTMLScriptElement.prototype, 'src', srcDesc);
        }
    }

    WIN.__TB_CAT_FALLBACK_SCAN__ = function () {
        if (!state.done) {
            const it = WIN.g_config?.idata?.item;
            if (it) commit(it.rcid || it.rootCategoryId, it.cid || it.categoryId, null, null, 'Global');
            for (const k of ['__INITIAL_DATA__', '__INIT_DATA__', '__ICE_APP_CONTEXT__', '_DATA_Detail']) {
                if (state.done) break;
                if (WIN[k] && typeof WIN[k] === 'object') extract(WIN[k], 'Global');
            }
        }
        if (!state.done) {
            for (const s of document.scripts) {
                if (state.done) break;
                if (!s.src && s.textContent.length > 30 && KEY_HINT_RE.test(s.textContent)) {
                    extractText(s.textContent, 'SSR');
                }
            }
        }
        if (!state.done) {
            const el = document.querySelector('[class*="ItemTitle--"] h1, #ice-container, #root');
            const fk = el && Object.keys(el).find(k => k.startsWith('__reactFiber$'));
            for (let f = fk && el[fk], hops = 0; f && hops < 40 && !state.done; f = f.return, hops++) {
                const p = f.memoizedProps;
                if (p && typeof p === 'object') {
                    if (p.item) pickNode(p.item, 'React');
                    if (!state.done && p.data && typeof p.data === 'object') extract(p.data, 'React');
                }
                for (let st = f.memoizedState, n = 0; st && n < 12 && !state.done; st = st.next, n++) {
                    const v = st.memoizedState?.current || st.memoizedState;
                    if (v && typeof v === 'object' && (v.item || v.componentsVO || v.apiStack || v.categoryId)) {
                        extract(v, 'React');
                    }
                }
            }
        }
        return Object.assign({}, state);
    };
})();
"""


def resolve_category_info(raw_state):
    """按 v7.0 归一化字典（LEAF → PARENT → ROOT）还原完整一二三级类目路径"""
    root_id = str(raw_state.get("rootId") or "").strip()
    leaf_id = str(raw_state.get("leafId") or "").strip()
    root_api = str(raw_state.get("rootApi") or "").strip()
    leaf_api = str(raw_state.get("leafApi") or "").strip()
    source = str(raw_state.get("source") or "").strip()

    leaf_info = LEAF_DICT.get(leaf_id)
    parent_id = leaf_info[1] if leaf_info else ""
    parent_info = PARENT_DICT.get(parent_id) if parent_id else None

    # 仅拿到叶子 ID 时，按归一化字典反推一级 ID
    if not root_id and parent_info:
        root_id = parent_info[1]

    root_name = ROOT_DICT.get(root_id) or root_api or (f"未知一级({root_id})" if root_id else "")
    parent_name = parent_info[0] if parent_info else ""
    leaf_name = (leaf_info[0] if leaf_info else "") or leaf_api or (f"未知叶子({leaf_id})" if leaf_id else "")

    parts = []
    if root_name:
        parts.append(root_name)
    if parent_name and parent_name != root_name:
        parts.append(parent_name)
    if leaf_name:
        parts.append(leaf_name)
    category_path = " > ".join(parts)

    return {
        "root_category_id": root_id,
        "root_category_name": root_name,
        "parent_category_id": parent_id,
        "parent_category_name": parent_name,
        "leaf_category_id": leaf_id,
        "leaf_category_name": leaf_name,
        "category_path": category_path,
        "category_source": source
    }


def save_checkpoint(results_map, catalog_products):
    ordered = []
    for p in catalog_products:
        iid = str(p["itemId"])
        if iid in results_map:
            ordered.append(results_map[iid])

    payload = {
        "meta": {
            "title": "天猫市场 TOP300 床垫一/二/三级（叶子）类目全量数据库 (v7.0引擎)",
            "total_target_count": len(catalog_products),
            "completed_count": len(ordered),
            "updated_at": time.strftime("%Y-%m-%d %H:%M:%S")
        },
        "products": ordered
    }
    with open(OUT_JSON, "w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, indent=2)

    if ordered:
        fields = [
            "rank", "itemId", "shop", "title",
            "root_category_id", "root_category_name",
            "parent_category_id", "parent_category_name",
            "leaf_category_id", "leaf_category_name",
            "category_path", "category_source", "crawled_at"
        ]
        with open(OUT_CSV, "w", encoding="utf-8-sig", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=fields, extrasaction="ignore")
            writer.writeheader()
            writer.writerows(ordered)


def fetch_single_category(page, item_url):
    """访问单个商品页并利用 v7.0 极简引擎 O(1) + 监听兜底提取类目"""
    import re
    for attempt in range(2):
        try:
            page.listen.clear()
            page.get(item_url)
            cur_url = (page.url or "").lower()
            cur_title = (page.title or "")
            if "login.taobao.com" in cur_url or "login.tmall.com" in cur_url or "havanaone/login" in cur_url:
                raise RuntimeError("LOGIN_REQUIRED: 跳转至天猫登录页，需重新登录")
            if "punish" in cur_url or "sec.taobao.com" in cur_url or "验证码" in cur_title or "验证" in cur_title:
                raise RuntimeError(f"CAPTCHA_BLOCKED: 触发天猫人机验证 ({cur_url[:80]})")

            state = None
            for i in range(24):
                cur_url = (page.url or "").lower()
                if "login.taobao.com" in cur_url or "havanaone/login" in cur_url:
                    raise RuntimeError("LOGIN_REQUIRED: 跳转至天猫登录页，需重新登录")
                if "punish" in cur_url or "sec.taobao.com" in cur_url:
                    raise RuntimeError(f"CAPTCHA_BLOCKED: 触发天猫人机验证 ({cur_url[:80]})")

                if i in (3, 8, 15, 23):
                    state = page.run_js("return window.__TB_CAT_FALLBACK_SCAN__ ? window.__TB_CAT_FALLBACK_SCAN__() : (window.__TB_CAT_STATE__ || {});")
                else:
                    state = page.run_js("return window.__TB_CAT_STATE__ || {};")

                if isinstance(state, dict) and state.get("rootId") and state.get("leafId"):
                    return state
                time.sleep(0.15)

            # CDP 网络监听兜底（仅信任当前商品接口：pcdetail 与 rate.detaillist.get 的 itemCateId）
            state = dict(state) if isinstance(state, dict) else {}
            if not state.get("leafId"):
                for pkt in page.listen.steps(timeout=0.8):
                    url_l = (pkt.url or "").lower()
                    if "maoxland" in url_l or "recommend" in url_l:
                        continue
                    body = str(pkt.response.body or "")
                    m_leaf = re.search(r'["\']?(?:leafCategory|leafCatId|itemCateId)["\']?\s*[:=]\s*["\']?(\d{2,12})', body)
                    if m_leaf and m_leaf.group(1) != "201358439":
                        state["leafId"] = m_leaf.group(1)
                        state["source"] = state.get("source") or "CDP:rate"
                    if not state.get("rootId"):
                        m_root = re.search(r'["\']?(?:rootCategoryId|rootCategory|rootCatId)["\']?\s*[:=]\s*["\']?(\d{2,12})', body)
                        if m_root:
                            state["rootId"] = m_root.group(1)
                    if state.get("leafId"):
                        break

            if state.get("leafId") or state.get("rootId"):
                return state
            if attempt == 0:
                time.sleep(0.5)
                continue
            return state
        except Exception as e:
            if "LOGIN_REQUIRED" in str(e) or "CAPTCHA_BLOCKED" in str(e):
                raise e
            if attempt == 0:
                time.sleep(0.5)
                continue
            raise e
    return {}


def main():
    parser = argparse.ArgumentParser(description="天猫市场 TOP300 床垫 v7.0 极速类目采集器")
    parser.add_argument("--limit", type=int, default=0, help="限制采集商品数量 (0=全量300款)")
    parser.add_argument("--start", type=int, default=1, help="起始排名")
    parser.add_argument("--reset", action="store_true", help="清空历史进度重新采集")
    parser.add_argument("--force", action="store_true", help="强制重新采集目标商品")
    args = parser.parse_args()

    with open(CATALOG_FILE, "r", encoding="utf-8") as f:
        catalog_products = json.load(f).get("products", [])

    target_products = [p for p in catalog_products if p.get("rank", 0) >= args.start]
    if args.limit > 0:
        target_products = target_products[:args.limit]

    results_map = {}
    if not args.reset and os.path.exists(OUT_JSON):
        try:
            with open(OUT_JSON, "r", encoding="utf-8") as f:
                saved = json.load(f)
            for item in saved.get("products", []):
                iid = str(item.get("itemId", ""))
                if iid and (item.get("leaf_category_id") or item.get("root_category_id")):
                    results_map[iid] = item
            if results_map:
                print(f"⚡ 检测到历史断点进度，已完成 {len(results_map)} 款有效类目。")
        except Exception:
            pass

    pending = []
    for p in target_products:
        iid = str(p["itemId"])
        if not args.force and iid in results_map:
            continue
        pending.append(p)

    if not pending:
        print("✅ 目标商品的类目均已采集完毕！")
        return

    print(f"🚀 待采集商品类目: {len(pending)} 款 (总目标 {len(target_products)} 款)")

    co = ChromiumOptions()
    co.set_local_port(9333)
    co.set_user_data_path(PROFILE_DIR)
    co.headless(False)
    co.set_argument("--no-first-run")
    co.set_argument("--no-default-browser-check")
    co.set_argument("--window-size=1280,800")
    co.mute(True)

    page = ChromiumPage(co)
    page.add_init_js(CATEGORY_INIT_JS_V7)
    page.listen.start(["mtop.taobao.pcdetail", "mtop.taobao.rate.detaillist.get"])

    t_start = time.time()
    newly_done = 0
    try:
        for idx, p in enumerate(pending, 1):
            rank = p.get("rank")
            iid = str(p["itemId"])
            shop = p.get("shop", "")
            title = p.get("title", "")
            url = p.get("item_url") or f"https://detail.tmall.com/item.htm?b_s_f=sycm&b_spm=a21ag.29085015&id={iid}"

            t0 = time.time()
            try:
                raw_state = fetch_single_category(page, url)
                cat_info = resolve_category_info(raw_state)
                rec = {
                    "rank": rank,
                    "itemId": iid,
                    "shop": shop,
                    "title": title,
                    **cat_info,
                    "crawled_at": time.strftime("%Y-%m-%d %H:%M:%S")
                }
                results_map[iid] = rec
                newly_done += 1
                save_checkpoint(results_map, catalog_products)
                print(f"[{idx}/{len(pending)}] #{rank} ({iid}) | {time.time() - t0:.1f}s | {cat_info['category_path'] or '未捕获'} | leaf={cat_info['leaf_category_id']} [{cat_info['category_source']}]")
            except Exception as e:
                err_msg = str(e)
                if "LOGIN_REQUIRED" in err_msg or "CAPTCHA_BLOCKED" in err_msg:
                    print(f"\n🛑 采集 #{rank} ({iid}) 时遇到中断条件: {err_msg}")
                    save_checkpoint(results_map, catalog_products)
                    sys.exit(2)
                print(f"⚠️ #{rank} ({iid}) 异常: {e}")
    finally:
        try:
            page.quit()
        except Exception:
            pass

    elapsed = time.time() - t_start
    print("\n" + "=" * 70)
    print(f"🎉 类目采集完成！累计已采集: {len(results_map)} / {len(catalog_products)} 款 (本轮 {newly_done} 款，耗时 {elapsed:.1f}s)")
    print(f"• JSON: {OUT_JSON}")
    print(f"• CSV:  {OUT_CSV}")
    print("=" * 70)


if __name__ == "__main__":
    main()
