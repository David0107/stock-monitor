import json
import os
import time
from datetime import datetime
import akshare as ak
import yfinance as yf

# ================= 1. 专属监控股票池 =================
# A股与QDII配置：(代码, 名称, 分类, 分组, 赛道, 官网域名, 默认分析, 默认策略)
A_SHARES = [
    (
        "513100",
        "纳指ETF(国泰)",
        "qdii",
        "跨境 ETF",
        "纳斯达克 100 跨境 ETF",
        "gtfund.com",
        "跟踪纳斯达克 100 指数的境内 QDII ETF，适合作为美股科技成长底仓在回调区间分批配置。",
        "关注买点1与买点2附近分批承接，仓位控制在既定 QDII 预算内。",
    ),
    (
        "513300",
        "纳指ETF(华夏)",
        "qdii",
        "跨境 ETF",
        "纳斯达克 100 跨境 ETF",
        "chinaamc.com",
        "同样跟踪纳斯达克 100 指数，适合与国泰纳指 ETF 搭配观察溢价与流动性。",
        "回踩买点1或买点2时分批吸纳，偏离度走高至卖点附近时注意分批止盈。",
    ),
    (
        "600410",
        "华胜天成",
        "semi",
        "半导体与算力硬件",
        "IT服务 / 算力基础设施",
        "teamsun.com.cn",
        "聚焦企业级云计算与数字化转型，参与华为生态及智算中心建设，具备国产替代与算力租赁属性。",
        "算力与信创题材波动较大，建议分批低吸、不追高，结合量能与板块情绪控制单票仓位。",
    ),
    (
        "002579",
        "中京电子",
        "semi",
        "半导体与算力硬件",
        "印制电路板 (PCB)",
        "ceepcb.com",
        "主营刚性板、柔性板及刚柔结合板，产品切入消费电子、汽车电子及数据中心领域。",
        "PCB 板块景气度与电子周期相关，回调阶段分批观察企稳信号后再建仓。",
    ),
    (
        "600206",
        "有研新材",
        "semi",
        "半导体与算力硬件",
        "半导体材料 / 稀土功能材料",
        "grinm.com",
        "央企背景新材料平台，核心壁垒在于集成电路用超高纯金属溅射靶材以及稀土功能材料。",
        "具备半导体材料与稀土双主线属性，适合趁回调分批布局，避免单日大幅拉升时追高。",
    ),
    (
        "600176",
        "中国巨石",
        "glass",
        "玻纤新材料",
        "玻纤新材料",
        "jushi.com",
        "全球玻璃纤维龙头，具备规模与成本护城河，受益于风电、汽车轻量化及海外基建需求复苏。",
        "顺周期与制造业龙头属性明显，适合在行业景气底部或价格回落时分批积累。",
    ),
    (
        "600584",
        "长电科技",
        "semi",
        "半导体与算力硬件",
        "半导体封测",
        "cj-elec.com",
        "国内领先封测龙头，在 Chiplet、2.5D/3D 先进封装技术上布局深厚，受益于 AI 芯片与算力需求。",
        "先进封装核心标的，适合结合半导体周期与 AI 算力链节奏分批建仓。",
    ),
    (
        "600183",
        "生益科技",
        "semi",
        "半导体与算力硬件",
        "覆铜板 (CCL) / PCB",
        "syst.com.cn",
        "全球覆铜板龙头，高端高频高速覆铜板应用于 AI 服务器、高速交换机及汽车电子。",
        "兼顾高端覆铜板成长与周期属性，适合分批买入并跟踪服务器与 PCB 订单兑现。",
    ),
    (
        "600487",
        "亨通光电",
        "semi",
        "半导体与算力硬件",
        "光通信 / 海上风电",
        "hengtonggroup.com",
        "光通信与海洋通信龙头，光通信与海洋能源双轮驱动，在算力网络及特高压领域具备竞争力。",
        "算力光通信与海风双线催化，适合回撤时分批参与，避免情绪脉冲阶段一次性重仓。",
    ),
    (
        "002436",
        "兴森科技",
        "semi",
        "半导体与算力硬件",
        "IC载板 / PCB样板",
        "chinafastprint.com",
        "国内 PCB 样板龙头并布局高端 IC 封装基板，是半导体芯片国产化链条中的核心环节。",
        "IC 载板国产替代弹性较大但波动也高，建议逢回调分批建仓，单日大涨时不急于追进。",
    ),
    (
        "002156",
        "通富微电",
        "semi",
        "半导体与算力硬件",
        "半导体封测",
        "tfme.com",
        "国内领先封测企业，与国际芯片产业链关联紧密，随 AI 终端与数据中心算力放量具备弹性。",
        "与算力芯片放量节奏相关，适合在震荡回调中分批低吸并控制仓位比例。",
    ),
]

# 美股配置：(代码, 名称, 分类, 分组, 赛道, 官网域名, 默认分析, 默认策略)
US_STOCKS = [
    (
        "NVDA",
        "英伟达",
        "mag7",
        "科技与云巨头",
        "AI 算力芯片与数据中心",
        "nvidia.com",
        "AI 算力基础设施核心龙头，中长期产业地位稳固但短期波动剧烈。",
        "已进入买点区间可按分批节奏建仓或加仓，留出机动仓位应对波动。",
    ),
    (
        "AAPL",
        "苹果",
        "mag7",
        "科技与云巨头",
        "消费电子生态与端侧 AI",
        "apple.com",
        "拥有高粘性软硬件生态与强劲现金流，需关注端侧 AI 换机与估值/偏离度变化。",
        "偏离度偏正时不建议追高加仓，优先等待回调靠近均线或买点1附近再分批吸纳。",
    ),
    (
        "MSFT",
        "微软",
        "mag7",
        "科技与云巨头",
        "企业级云服务与 AI 软件",
        "microsoft.com",
        "企业办公软件与 Azure 云平台双轮驱动，具备稳健的 AI 商业化变现能力。",
        "中性位置可小幅分批配置，更深折扣买点参考买点1与买点2。",
    ),
    (
        "GOOGL",
        "谷歌",
        "mag7",
        "科技与云巨头",
        "搜索广告、云与 AI 模型",
        "google.com",
        "搜索、YouTube 与云业务现金流充沛，当前相对 MA120 处于负偏离状态时具备回撤缓冲。",
        "临近买点1区间可分批小步加仓，第二档关注买点2。",
    ),
    (
        "AMZN",
        "亚马逊",
        "mag7",
        "科技与云巨头",
        "AWS 云计算与电商物流",
        "amazon.com",
        "AWS 云增长与零售履约效率提升共同支撑利润释放。",
        "仓位较高时保持底仓观察，等回撤靠近 MA120 或买点1再考虑分批加仓。",
    ),
    (
        "META",
        "Meta",
        "mag7",
        "科技与云巨头",
        "社交广告与 AI 推荐引擎",
        "meta.com",
        "广告投放效率受 AI 赋能持续改善，需关注资本开支强度对自由现金流的影响。",
        "以持有跟踪为主，回调至 MA120 附近或买点1下方再分批增加仓位。",
    ),
    (
        "TSLA",
        "特斯拉",
        "mag7",
        "科技与云巨头",
        "电动车、储能与自动驾驶",
        "tesla.com",
        "高 Beta 成长标的，兼具整车交付、储能业务与自动驾驶/机器人预期。",
        "避免在正偏离较高位置追买，接近卖点可考虑分批减仓，回撤至买点1附近再看低吸。",
    ),
    (
        "ORCL",
        "甲骨文",
        "mag7",
        "科技与云巨头",
        "企业级云与数据库",
        "oracle.com",
        "依托企业级数据库壁垒及 OCI 云基础设施扩张。",
        "处于买点1附近或下方时可按计划分批建仓，第二档关注买点2支撑。",
    ),
    (
        "INTC",
        "英特尔",
        "stock",
        "科技与云巨头",
        "半导体与晶圆代工",
        "intel.com",
        "处理器与晶圆代工转型标的，处于业务重整与制造/产品节奏验证期，波动相对较大。",
        "转型期不确定性较高，建议轻仓分批试探，不因单日下跌一次性重仓。",
    ),
    (
        "SNDK",
        "闪迪 (SanDisk)",
        "semi",
        "存储与半导体龙头",
        "NAND 闪存 / 企业级 SSD",
        "sandisk.com",
        "从西部数据分拆独立的全球 NAND Flash 存储巨头，受益于 AI 数据中心大容量企业级 SSD 需求扩容。",
        "存储芯片周期属性强、波动大，回踩买点1区间轻仓试探，买点2作为强支撑分批加仓区。",
    ),
    (
        "MU",
        "美光科技",
        "semi",
        "存储与半导体龙头",
        "HBM 高带宽内存 / DRAM",
        "micron.com",
        "全球三大存储原厂之一，HBM3E/HBM4 核心供应商，直接受益于 AI 算力服务器扩容与存储周期景气。",
        "紧盯 HBM 产能排期与存储现货价格节奏，回踩均线或买点1附近分批布局。",
    ),
    (
        "SMH",
        "半导体指数ETF(SMH)",
        "etf",
        "核心与科技 ETF",
        "全球半导体龙头指数 ETF",
        "vaneck.com",
        "VanEck 旗下流动性最好的半导体 ETF，重仓台积电、英伟达、博通、美光等全产业链龙头，无杠杆损耗。",
        "适合作为美股半导体赛道核心底仓长期配置，回踩 MA120 或买点1分批加仓。",
    ),
    (
        "QQQM",
        "纳指100(QQQM)",
        "etf",
        "核心与科技 ETF",
        "纳斯达克 100 指数 ETF",
        "invesco.com",
        "低费率纳斯达克 100 指数 ETF，适合作为美股科技成长的核心配置工具。",
        "逐步靠近买点1时可按定投或分批节奏吸纳，第二档关注买点2。",
    ),
    (
        "VOO",
        "标普500(VOO)",
        "etf",
        "核心与科技 ETF",
        "标普 500 指数 ETF",
        "vanguard.com",
        "覆盖美股 500 家大型公司的核心宽基 ETF，适合作为组合稳健底仓。",
        "维持核心仓位，回撤接近买点1或买点2时分批加仓。",
    ),
    (
        "VGT",
        "资讯科技ETF",
        "etf",
        "核心与科技 ETF",
        "信息技术板块 ETF",
        "vanguard.com",
        "广泛覆盖美股信息技术板块龙头，适合作为科技整体配置工具。",
        "适合作为科技板块分批配置标的，在市场回调时按计划步进买入。",
    ),
    (
        "SNXX",
        "2倍做多闪迪(SNXX)",
        "leveraged_etf",
        "杠杆 ETF",
        "2X 做多 SNDK 日内杠杆",
        "tradretfs.com",
        "Tradr 发行的单日 2 倍做多闪迪（SNDK）杠杆 ETF，通过衍生品放大标的日内波动。",
        "存在显著每日再平衡波动率损耗，严禁长期死拿，仅在 SNDK 出现明确右侧反弹信号时短线博弈。",
    ),
    (
        "SOXL",
        "3倍做多半导体(SOXL)",
        "leveraged_etf",
        "杠杆 ETF",
        "3X 做多费城半导体指数",
        "direxion.com",
        "三倍做多 ICE 半导体指数的高弹性杠杆 ETF，覆盖英伟达、博通、AMD、美光等核心芯片股。",
        "适合在半导体指数急跌偏离均线过深时分批博弈反弹，达到目标位及时止盈，避免震荡市损耗。",
    ),
    (
        "QLD",
        "2倍做多纳指",
        "leveraged_etf",
        "杠杆 ETF",
        "纳指 100 两倍杠杆 ETF",
        "proshares.com",
        "追踪纳斯达克 100 指数的 2 倍日内杠杆 ETF，需注意波动衰减。",
        "仅作为波段或仓位增强使用，控制单票占比并在反弹达到目标位后分批兑现。",
    ),
    (
        "TQQQ",
        "三倍做多纳指ETF",
        "leveraged_etf",
        "杠杆 ETF",
        "纳指 100 三倍杠杆 ETF",
        "proshares.com",
        "追踪纳斯达克 100 指数的 3 倍日内杠杆 ETF，弹性极高。",
        "高杠杆工具不适合长期重仓扛回撤，建议小仓位波段参与并严格执行止盈止损。",
    ),
    (
        "WMT",
        "沃尔玛",
        "stock",
        "必选消费",
        "必选消费与零售",
        "walmart.com",
        "全球零售巨头，凭借供应链规模与全渠道数字化巩固份额，具备抗周期防御属性。",
        "适合作为组合防御仓位，在市场波动放大或科技仓位浮盈时分批配置。",
    ),
    (
        "KO",
        "可口可乐",
        "stock",
        "必选消费",
        "必选消费与饮料",
        "coca-cola.com",
        "全球品牌护城河与分销网络深厚，防御型消费标的，适合平衡高波动成长仓位。",
        "侧重稳健防御与股息属性，适合分批低吸以平滑组合整体波动。",
    ),
]

MARKET_INDICES = {
    "cn": [("000001", "上证指数"), ("000688", "科创50")],
    "us": [("^IXIC", "纳斯达克"), ("^GSPC", "标普500")],
}


def build_logo_url(domain):
    if not domain:
        return ""
    return f"https://www.google.com/s2/favicons?domain={domain}&sz=128"


def load_existing_notes():
    """读取已有 data.json 中的分析/策略/分组/赛道/Logo，防止更新行情时覆盖已有内容"""
    notes = {}
    if not os.path.exists("data.json"):
        return notes
    try:
        with open("data.json", "r", encoding="utf-8") as f:
            old = json.load(f)
        for market in ("cn", "us"):
            for item in old.get(market, []):
                code = item.get("code")
                if code:
                    notes[code] = {
                        "group": item.get("group"),
                        "sector": item.get("sector"),
                        "logo": item.get("logo"),
                        "analysis": item.get("analysis"),
                        "strategy": item.get("strategy"),
                    }
    except Exception:
        pass
    return notes


def normalize_div_yield(raw_div):
    """规范化股息率，过滤异常放大数值"""
    if raw_div is None:
        return 0.0, "--", False
    try:
        val = float(raw_div)
        if val <= 0:
            return 0.0, "--", False
        pct = round(val * 100, 2) if val < 1 else round(val, 2)
        if pct > 25:
            return 0.0, "--", False
        return pct, f"{pct}%", pct >= 3.5
    except Exception:
        return 0.0, "--", False


def calc_signals(price, ma120, market="CN", category="semi", digits=2):
    deviation = round((price - ma120) / ma120 * 100, 2)
    if category in ("qdii", "etf"):
        b1_ratio, b2_ratio, s_ratio = 0.90, 0.82, 1.15
    elif category == "leveraged_etf":
        b1_ratio, b2_ratio, s_ratio = 0.78, 0.65, 1.35
    elif market == "CN":
        b1_ratio, b2_ratio, s_ratio = 0.85, 0.75, 1.20
    else:
        b1_ratio, b2_ratio, s_ratio = 0.82, 0.72, 1.25

    buy1 = round(ma120 * b1_ratio, digits)
    buy2 = round(ma120 * b2_ratio, digits)
    sell = round(ma120 * s_ratio, digits)
    span = sell - buy2
    pos_pct = round(max(0.0, min(100.0, (price - buy2) / span * 100)), 1) if span > 0 else 50.0

    if price <= buy2:
        status = "极值补仓"
    elif price <= buy1:
        status = "买入信号"
    elif price <= buy1 * 1.03:
        status = "即将到位"
    elif price >= sell:
        status = "卖出信号"
    else:
        status = "正常"
    return deviation, buy1, buy2, sell, status, pos_pct


def fetch_cn_hist(code, is_etf=False, retries=3):
    for i in range(retries):
        try:
            if is_etf:
                df = ak.fund_etf_hist_em(symbol=code, period="daily", adjust="qfq")
            else:
                df = ak.stock_zh_a_hist(symbol=code, period="daily", adjust="qfq")
            if df is not None and len(df) >= 120:
                return df
        except Exception as e:
            print(f"[A股重试 {i+1}/{retries}] {code}: {e}")
            time.sleep(2)
    return None


def fetch_cn(notes):
    results = []
    for code, name, cat, default_group, default_sector, domain, default_analysis, default_strategy in A_SHARES:
        is_etf = code.startswith(("51", "15", "56", "58"))
        digits = 3 if is_etf else 2
        df = fetch_cn_hist(code, is_etf=is_etf)
        if df is None or len(df) < 2:
            continue
        df = df.tail(130)
        latest = df.iloc[-1]
        price = round(float(latest["收盘"]), digits)
        change = round(float(latest["涨跌幅"]), 2)
        ma120 = round(float(df["收盘"].tail(120).mean()), digits)

        div_val, div_str, high_div = 0.0, "--", False
        if not is_etf:
            try:
                ind = ak.stock_a_indicator_lg(symbol=code)
                if ind is not None and not ind.empty and "dv_ttm" in ind.columns:
                    div_val, div_str, high_div = normalize_div_yield(ind.iloc[-1]["dv_ttm"])
            except Exception:
                pass

        dev, b1, b2, sell, status, pos_pct = calc_signals(price, ma120, "CN", cat, digits=digits)
        saved = notes.get(code, {})
        market_prefix = "sh" if code.startswith(("6", "5")) else "sz"
        results.append(
            {
                "code": code,
                "name": name,
                "category": cat,
                "group": saved.get("group") or default_group,
                "sector": saved.get("sector") or default_sector,
                "logo": saved.get("logo") or build_logo_url(domain),
                "price": price,
                "change": change,
                "dividend": div_str,
                "high_div": high_div,
                "deviation": dev,
                "buy1": b1,
                "buy2": b2,
                "ma120": ma120,
                "sell": sell,
                "status": status,
                "pos_pct": pos_pct,
                "url": f"https://quote.eastmoney.com/{market_prefix}{code}.html",
                "analysis": saved.get("analysis") or default_analysis,
                "strategy": saved.get("strategy") or default_strategy,
            }
        )
    return results


def fetch_us(notes):
    results = []
    for code, name, cat, default_group, default_sector, domain, default_analysis, default_strategy in US_STOCKS:
        try:
            ticker = yf.Ticker(code)
            hist = ticker.history(period="8mo")
            if hist is None or hist.empty:
                continue
            price = round(float(hist["Close"].iloc[-1]), 2)
            prev_close = float(hist["Close"].iloc[-2]) if len(hist) >= 2 else price
            change = round((price - prev_close) / prev_close * 100, 2) if prev_close else 0.0
            # 对于新上市不足 120 个交易日的标的（如 SNXX），自动用已有交易日均值兜底
            window = min(len(hist), 120)
            ma120 = round(float(hist["Close"].tail(window).mean()), 2)

            div_val, div_str, high_div = 0.0, "--", False
            try:
                info = ticker.info or {}
                div_val, div_str, high_div = normalize_div_yield(info.get("dividendYield"))
            except Exception:
                pass

            dev, b1, b2, sell, status, pos_pct = calc_signals(price, ma120, "US", cat, digits=2)
            saved = notes.get(code, {})
            results.append(
                {
                    "code": code,
                    "name": name,
                    "category": cat,
                    "group": saved.get("group") or default_group,
                    "sector": saved.get("sector") or default_sector,
                    "logo": saved.get("logo") or build_logo_url(domain),
                    "price": price,
                    "change": change,
                    "dividend": div_str,
                    "high_div": high_div,
                    "deviation": dev,
                    "buy1": b1,
                    "buy2": b2,
                    "ma120": ma120,
                    "sell": sell,
                    "status": status,
                    "pos_pct": pos_pct,
                    "url": f"https://finance.yahoo.com/quote/{code}",
                    "analysis": saved.get("analysis") or default_analysis,
                    "strategy": saved.get("strategy") or default_strategy,
                }
            )
        except Exception as e:
            print(f"[美股] {code} 获取失败: {e}")
    return results


def fetch_indices():
    idx_data = {"cn": [], "us": []}
    for code, name in MARKET_INDICES["cn"]:
        try:
            df = ak.stock_zh_index_daily_em(symbol=f"sh{code}")
            if df is None or len(df) < 120:
                continue
            df = df.tail(125)
            price = round(float(df["close"].iloc[-1]), 2)
            prev = float(df["close"].iloc[-2])
            chg = round((price - prev) / prev * 100, 2) if prev else 0.0
            ma120 = round(float(df["close"].tail(120).mean()), 2)
            dev = round((price - ma120) / ma120 * 100, 2)
            idx_data["cn"].append({"name": name, "price": price, "change": chg, "deviation": dev})
        except Exception as e:
            print(f"[A股指数] {code} {name} 获取失败: {e}")

    for code, name in MARKET_INDICES["us"]:
        try:
            hist = yf.Ticker(code).history(period="8mo")
            if hist is None or len(hist) < 120:
                continue
            price = round(float(hist["Close"].iloc[-1]), 2)
            prev = float(hist["Close"].iloc[-2])
            chg = round((price - prev) / prev * 100, 2) if prev else 0.0
            ma120 = round(float(hist["Close"].tail(120).mean()), 2)
            dev = round((price - ma120) / ma120 * 100, 2)
            idx_data["us"].append({"name": name, "price": price, "change": chg, "deviation": dev})
        except Exception as e:
            print(f"[美股指数] {code} {name} 获取失败: {e}")
    return idx_data


if __name__ == "__main__":
    notes = load_existing_notes()
    today = datetime.now().strftime("%Y-%m-%d")
    output = {
        "date": today,
        "updated_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "indices": fetch_indices(),
        "cn": fetch_cn(notes),
        "us": fetch_us(notes),
    }

    os.makedirs("history", exist_ok=True)
    with open("data.json", "w", encoding="utf-8") as f:
        json.dump(output, f, ensure_ascii=False, indent=2)
    with open(f"history/{today}.json", "w", encoding="utf-8") as f:
        json.dump(output, f, ensure_ascii=False, indent=2)

    dates = sorted(
        [fn.replace(".json", "") for fn in os.listdir("history") if fn.endswith(".json") and fn != "dates.json"],
        reverse=True,
    )
    with open("history/dates.json", "w", encoding="utf-8") as f:
        json.dump(dates, f, ensure_ascii=False)

    print(f"✅ 股票监控数据更新完成: {today}（大A {len(output['cn'])} 只，美股 {len(output['us'])} 只）")
