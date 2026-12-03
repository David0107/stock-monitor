import glob
import json
import math
import os
import time
from datetime import datetime
import akshare as ak
import yfinance as yf

# ================= 1. 专属监控股票池 =================
# (代码, 名称, 分类, 分组, 赛道, 官网域名, 默认分析, 中长线策略, 快进快出策略)
A_SHARES = [
    (
        "513100",
        "纳指ETF(国泰)",
        "qdii",
        "跨境 ETF",
        "纳斯达克 100 跨境 ETF",
        "gtfund.com",
        "跟踪纳斯达克 100 指数的境内 QDII ETF，适合作为美股科技成长核心配置。",
        "中长线底仓配置：回踩半年线买点1（-7%）分批定投吸筹，若遇大级别调整至买点2（-15%）加大定投力度。",
        "短线波段策略：回踩20日线下方买点1（-4%）低吸，反弹至月线上方卖点（+7%）分批兑现波段差价。",
    ),
    (
        "513300",
        "纳指ETF(华夏)",
        "qdii",
        "跨境 ETF",
        "纳斯达克 100 跨境 ETF",
        "chinaamc.com",
        "同样跟踪纳斯达克 100 指数，适合与国泰纳指 ETF 搭配观察溢价与流动性。",
        "中长线底仓配置：回踩买点1或买点2时分批吸纳，偏离度走高至卖点附近时分批止盈锁定利润。",
        "短线波段策略：急跌回踩买点1（-4%）或买点2（-8%）快进，脉冲拉升至卖点（+7%）即走。",
    ),
    (
        "600410",
        "华胜天成",
        "semi",
        "半导体与算力硬件",
        "IT服务 / 算力基础设施",
        "teamsun.com.cn",
        "聚焦企业级云计算与数字化转型，参与华为生态及智算中心建设，具备国产替代与算力租赁属性。",
        "左侧分批策略：高弹性题材股绝不追高，耐心等回踩半年线买点1（-10%）建底仓，买点2（-22%）补齐仓位。",
        "快进快出策略：算力情绪脉冲极快，急跌回踩20日线买点1（-6%）轻仓搏反弹，冲高至卖点（+10%）果断落袋。",
    ),
    (
        "002579",
        "中京电子",
        "semi",
        "半导体与算力硬件",
        "印制电路板 (PCB)",
        "ceepcb.com",
        "主营刚性板、柔性板及刚柔结合板，产品切入消费电子、汽车电子及数据中心领域。",
        "左侧分批策略：PCB 周期波动明显，回踩半年线买点1区间缩量企稳后分批建仓，买点2作为深跌补仓线。",
        "快进快出策略：短线连跌偏离20日线至买点1（-6%）时低吸，反抽至卖点（+10%）不恋战及时止盈。",
    ),
    (
        "600206",
        "有研新材",
        "semi",
        "半导体与算力硬件",
        "半导体材料 / 稀土功能材料",
        "grinm.com",
        "央企背景新材料平台，核心壁垒在于集成电路用超高纯金属溅射靶材以及稀土功能材料。",
        "左侧分批策略：国产半导体核心耗材龙头，适合中长线趋势回踩买点1分批囤筹，拉升至卖点分批兑现。",
        "快进快出策略：沿20日线做波段，回踩买点1（-6%）低吸，放量急拉触及卖点（+10%）分批高抛。",
    ),
    (
        "600176",
        "中国巨石",
        "glass",
        "玻纤新材料",
        "玻纤新材料",
        "jushi.com",
        "全球玻璃纤维龙头，具备规模与成本护城河，受益于风电、汽车轻量化及高端电子布需求复苏。",
        "中长线周期囤筹：行业绝对龙头，回踩半年线买点1（-8%）即可分批配置中长线底仓，买点2（-18%）重仓收集。",
        "短线波段策略：波动相对温和，回踩20日线买点1（-5%）吸纳，反弹至卖点（+8%）做高抛低吸降低成本。",
    ),
    (
        "600584",
        "长电科技",
        "semi",
        "半导体与算力硬件",
        "半导体封测",
        "cj-elec.com",
        "国内领先封测龙头，在 Chiplet、2.5D/3D 先进封装技术上布局深厚，受益于 AI 芯片与算力需求。",
        "中长线核心囤筹：半导体封测中军，适合在半年线买点1与买点2之间金字塔式分批建仓，拿住周期红利。",
        "快进快出策略：半导体板块波段节奏清晰，急跌回踩买点1（-6%）介入，反弹至卖点（+10%）兑现波段利润。",
    ),
    (
        "600183",
        "生益科技",
        "semi",
        "半导体与算力硬件",
        "覆铜板 (CCL) / PCB",
        "syst.com.cn",
        "全球覆铜板龙头，高端高频高速覆铜板应用于 AI 服务器、高速交换机及汽车电子。",
        "中长线核心囤筹：业绩确定性与分红兼备，回踩半年线买点1分批吸纳底仓，跌至买点2大胆加仓。",
        "快进快出策略：走势稳健，回踩20日线买点1（-6%）低吸，脉冲冲高至卖点（+10%）减仓做差价。",
    ),
    (
        "600487",
        "亨通光电",
        "semi",
        "半导体与算力硬件",
        "光通信 / 海上风电",
        "hengtonggroup.com",
        "光通信与海洋通信龙头，光通信与海洋能源双轮驱动，在算力网络及特高压领域具备竞争力。",
        "左侧分批策略：估值安全边际较高，回踩半年线买点1分批建仓，中长线持有等待景气度兑现。",
        "快进快出策略：回踩20日线买点1（-6%）轻仓低吸，拉升触及卖点（+10%）分批止盈。",
    ),
    (
        "002436",
        "兴森科技",
        "semi",
        "半导体与算力硬件",
        "IC载板 / PCB样板",
        "chinafastprint.com",
        "国内 PCB 样板龙头并布局高端 IC 封装基板，是半导体芯片国产化链条中的核心环节。",
        "左侧分批策略：IC 载板国产替代弹性大、振幅高，严禁追高，严格等半年线买点1与买点2两档左侧低吸。",
        "快进快出策略：单日脉冲极强，只做急跌回踩买点1（-6%）的左侧低吸，冲高至卖点（+10%）果断落袋。",
    ),
    (
        "002156",
        "通富微电",
        "semi",
        "半导体与算力硬件",
        "半导体封测",
        "tfme.com",
        "国内领先封测企业，深度绑定国际算力芯片大客户，随 AI 终端与数据中心放量具备高弹性。",
        "中长线左侧囤筹：跟随海外算力链节奏，回踩半年线买点1建立底仓，急跌至买点2完成中长线加仓。",
        "快进快出策略：联动海外芯片走势，急跌触发买点1（-6%）快进，反弹至卖点（+10%）及时止盈。",
    ),
]

US_STOCKS = [
    (
        "NVDA",
        "英伟达",
        "mag7",
        "科技与云巨头",
        "AI 算力芯片与数据中心",
        "nvidia.com",
        "AI 算力基础设施核心龙头，中长期产业地位稳固，回调即是中长线布局窗口。",
        "中长线核心囤筹：回踩半年线买点1（-6%）即可启动分批吸筹，若遇系统性急跌至买点2（-16%）重仓加码。",
        "短线波段策略：回踩20日线买点1（-4%）低吸，反弹至月线上方卖点（+8%）做波段高抛。",
    ),
    (
        "AAPL",
        "苹果",
        "mag7",
        "科技与云巨头",
        "消费电子生态与端侧 AI",
        "apple.com",
        "拥有高粘性软硬件生态与强劲现金流，长牛稳健标的。",
        "中长线底仓配置：回踩半年线下方买点1（-6%）分批买入，买点2（-16%）作为黄金坑加仓位。",
        "短线波段策略：回踩20日线买点1（-4%）低吸，冲高至卖点（+8%）兑现短线波段。",
    ),
    (
        "MSFT",
        "微软",
        "mag7",
        "科技与云巨头",
        "企业级云服务与 AI 软件",
        "microsoft.com",
        "企业办公软件与 Azure 云平台双轮驱动，具备极强商业化护城河。",
        "中长线底仓配置：走势稳健，回踩半年线买点1（-6%）分批吸纳，买点2（-16%）加倍配置。",
        "短线波段策略：回踩20日线买点1（-4%）吸纳，反弹至卖点（+8%）锁利。",
    ),
    (
        "GOOGL",
        "谷歌",
        "mag7",
        "科技与云巨头",
        "搜索广告、云与 AI 模型",
        "google.com",
        "搜索、YouTube 与云业务现金流充沛，估值在巨头中具备明显安全边际。",
        "中长线左侧囤筹：靠近半年线买点1（-6%）分批建仓，第二档关注买点2（-16%）。",
        "短线波段策略：急跌回踩买点1（-4%）介入，反抽至卖点（+8%）止盈。",
    ),
    (
        "AMZN",
        "亚马逊",
        "mag7",
        "科技与云巨头",
        "AWS 云计算与电商物流",
        "amazon.com",
        "AWS 云增长与零售履约效率提升共同支撑自由现金流持续释放。",
        "中长线底仓配置：回踩半年线买点1（-6%）开始分批布局，买点2（-16%）补齐目标仓位。",
        "短线波段策略：回踩20日线买点1（-4%）吸纳，冲高至卖点（+8%）波段兑现。",
    ),
    (
        "META",
        "Meta",
        "mag7",
        "科技与云巨头",
        "社交广告与 AI 推荐引擎",
        "meta.com",
        "广告投放效率受 AI 赋能持续改善，盈利能力强劲。",
        "中长线左侧囤筹：回踩半年线买点1（-6%）分批吸纳，大级别回调至买点2（-16%）重点加仓。",
        "短线波段策略：回踩20日线买点1（-4%）低吸，冲高至卖点（+8%）分批高抛。",
    ),
    (
        "TSLA",
        "特斯拉",
        "mag7",
        "科技与云巨头",
        "电动车、储能与自动驾驶",
        "tesla.com",
        "高 Beta 成长标的，兼具整车交付、储能业务与自动驾驶/机器人长期期权。",
        "高波动左侧囤筹：耐心等回踩半年线买点1（-12%）建底仓，买点2（-24%）深跌补仓。",
        "快进快出策略：波段弹性极佳，急跌回踩20日线买点1（-7%）抄底，反弹至卖点（+12%）果断止盈。",
    ),
    (
        "ORCL",
        "甲骨文",
        "tech",
        "科技与云巨头",
        "企业级云与数据库",
        "oracle.com",
        "依托企业级数据库壁垒及 OCI 智算云基础设施持续扩张。",
        "中长线底仓配置：回踩半年线买点1（-6%）分批建仓，买点2（-16%）作为强支撑加仓区。",
        "短线波段策略：回踩20日线买点1（-4%）低吸，反弹至卖点（+8%）止盈。",
    ),
    (
        "INTC",
        "英特尔",
        "semi",
        "科技与云巨头",
        "半导体与晶圆代工",
        "intel.com",
        "处理器与晶圆代工深度转型标的，处于困境反转验证期。",
        "困境反转左侧策略：严控总仓位，仅在半年线买点1（-12%）与买点2（-24%）两档极度低估区轻仓试探。",
        "快进快出策略：仅在急跌触发20日线买点1（-7%）时超跌博弈，反弹至卖点（+12%）即走不恋战。",
    ),
    (
        "SNDK",
        "闪迪 (SanDisk)",
        "semi",
        "存储与半导体龙头",
        "NAND 闪存 / 企业级 SSD",
        "sandisk.com",
        "从西部数据分拆独立的全球 NAND Flash 存储巨头，受益于 AI 数据中心大容量企业级 SSD 需求扩容。",
        "存储周期左侧囤筹：存储芯片周期振幅大，半年线买点1（-12%）启动首笔建仓，买点2（-24%）重仓收集。",
        "快进快出策略：单日波幅大，急跌回踩20日线买点1（-7%）分批低吸，脉冲反弹至卖点（+12%）及时落袋。",
    ),
    (
        "MU",
        "美光科技",
        "semi",
        "存储与半导体龙头",
        "HBM 高带宽内存 / DRAM",
        "micron.com",
        "全球三大存储原厂之一，HBM3E/HBM4 核心供应商，直接受益于 AI 算力服务器扩容。",
        "存储周期左侧囤筹：回踩半年线买点1（-12%）分批建仓，若随存储周期深调至买点2（-24%）大胆囤筹。",
        "快进快出策略：跟随存储报价情绪波动，回踩20日线买点1（-7%）低吸，冲高至卖点（+12%）兑现波段。",
    ),
    (
        "SMH",
        "半导体指数ETF(SMH)",
        "etf",
        "核心与科技 ETF",
        "全球半导体龙头指数 ETF",
        "vaneck.com",
        "VanEck 旗下流动性最好的半导体 ETF，重仓台积电、英伟达、博通、美光等全产业链龙头，无杠杆损耗。",
        "中长线赛道核心底仓：无杠杆损耗风险，回踩半年线买点1（-7%）分批定投，买点2（-15%）加大囤筹。",
        "短线波段策略：回踩20日线买点1（-4%）抄底半导体板块，反弹至卖点（+7%）做波段高抛。",
    ),
    (
        "QQQM",
        "纳指100(QQQM)",
        "etf",
        "核心与科技 ETF",
        "纳斯达克 100 指数 ETF",
        "invesco.com",
        "低费率纳斯达克 100 指数 ETF，适合作为美股科技成长的核心配置工具。",
        "中长线永久底仓：回踩半年线买点1（-7%）按计划分批吸纳，买点2（-15%）加倍定投。",
        "短线波段策略：回踩20日线买点1（-4%）低吸，反弹至卖点（+7%）止盈。",
    ),
    (
        "VOO",
        "标普500(VOO)",
        "etf",
        "核心与科技 ETF",
        "标普 500 指数 ETF",
        "vanguard.com",
        "覆盖美股 500 家大型公司的核心宽基 ETF，组合压舱石。",
        "中长线永久底仓：回踩半年线买点1（-7%）或买点2（-15%）无脑分批囤筹。",
        "短线波段策略：大盘急跌触发20日线买点1（-4%）低吸，修复至卖点（+7%）落袋。",
    ),
    (
        "VGT",
        "资讯科技ETF",
        "etf",
        "核心与科技 ETF",
        "信息技术板块 ETF",
        "vanguard.com",
        "广泛覆盖美股信息技术板块龙头，适合作为科技整体配置工具。",
        "中长线底仓配置：回踩半年线买点1（-7%）分批建仓，买点2（-15%）进一步拉低均价。",
        "短线波段策略：回踩20日线买点1（-4%）介入，冲高至卖点（+7%）兑现差价。",
    ),
    (
        "SNXX",
        "2倍做多闪迪(SNXX)",
        "leveraged_etf",
        "杠杆 ETF",
        "2X 做多 SNDK 日内杠杆",
        "tradretfs.com",
        "Tradr 发行的单日 2 倍做多闪迪（SNDK）杠杆 ETF，存在每日再平衡损耗。",
        "杠杆增强工具（非长期囤筹）：仅当 SNDK 跌入深坑且 SNXX 触发半年线买点1（-25%）时轻仓博弈，达到卖点（+18%）止盈换回正股。",
        "快进快出主场：专做短线超跌反弹！急跌至20日线买点1（-10%）或买点2（-18%）快进，反弹至卖点（+15%）立刻止盈绝不过夜死拿。",
    ),
    (
        "SOXL",
        "3倍做多半导体(SOXL)",
        "leveraged_etf",
        "杠杆 ETF",
        "3X 做多费城半导体指数",
        "direxion.com",
        "三倍做多半导体指数的高弹性杠杆 ETF，极度适合短线波段交易。",
        "杠杆增强工具（非长期囤筹）：严禁高位定投，仅在行业大跌触发半年线买点1（-25%）时分批抄底，反弹至卖点（+18%）及时落袋。",
        "快进快出主场：半导体三倍杠杆波段神器！回踩20日线买点1（-10%）或买点2（-18%）分批买入，反弹至卖点（+15%）果断全出。",
    ),
    (
        "QLD",
        "2倍做多纳指",
        "leveraged_etf",
        "杠杆 ETF",
        "纳指 100 两倍杠杆 ETF",
        "proshares.com",
        "追踪纳斯达克 100 指数的 2 倍杠杆 ETF，适合在科技股急跌时增强反弹弹性。",
        "杠杆增强工具：仅在纳指大级别调整触发半年线买点1（-25%）后分批介入，反弹至卖点（+18%）兑现。",
        "快进快出主场：纳指急跌触发20日线买点1（-10%）抄底，修复至卖点（+15%）止盈落袋。",
    ),
    (
        "TQQQ",
        "三倍做多纳指ETF",
        "leveraged_etf",
        "杠杆 ETF",
        "纳指 100 三倍杠杆 ETF",
        "proshares.com",
        "追踪纳斯达克 100 指数的 3 倍杠杆 ETF，日内波动剧烈。",
        "杠杆增强工具：仅在纳指深度回调（触发半年线买点1/买点2）时轻仓参与，达到卖点（+18%）逐步换回 QQQM。",
        "快进快出主场：严格执行短线纪律，回踩20日线买点1（-10%）或买点2（-18%）分批低吸，反弹至卖点（+15%）分批清仓。",
    ),
    (
        "WMT",
        "沃尔玛",
        "consumer",
        "必选消费",
        "必选消费与零售",
        "walmart.com",
        "全球零售巨头，具备极强抗周期防御属性与稳健现金流。",
        "中长线防御囤筹：波动率低，回踩半年线买点1（-6%）即可分批吸纳，作为组合稳健压舱石。",
        "短线波段策略：防御股波幅小，回踩20日线买点1（-4%）吸纳，冲高至卖点（+8%）高抛。",
    ),
    (
        "KO",
        "可口可乐",
        "consumer",
        "必选消费",
        "必选消费与饮料",
        "coca-cola.com",
        "全球品牌护城河与股息分红标杆，防御型消费核心资产。",
        "中长线防御囤筹：靠近半年线买点1（-6%）分批收集筹码长期持有吃股息。",
        "短线波段策略：回踩20日线买点1（-4%）低吸，反弹至卖点（+8%）做波段差价。",
    ),
]

MARKET_INDICES = {
    "cn": [("000001", "上证指数"), ("000688", "科创50")],
    "us": [("^IXIC", "纳斯达克"), ("^GSPC", "标普500")],
}


def is_valid_num(val):
    """检查数字是否有效（非 None 且非 NaN / Inf）"""
    if val is None:
        return False
    try:
        f = float(val)
        return not (math.isnan(f) or math.isinf(f))
    except Exception:
        return False


def sanitize_for_json(obj):
    """递归清理字典/列表中的 NaN / Inf 为 None（输出为标准 JSON null）"""
    if isinstance(obj, float):
        return None if (math.isnan(obj) or math.isinf(obj)) else obj
    if isinstance(obj, dict):
        return {k: sanitize_for_json(v) for k, v in obj.items()}
    if isinstance(obj, list):
        return [sanitize_for_json(v) for v in obj]
    return obj


def build_logo_url(domain):
    if not domain:
        return ""
    return f"https://api.iowen.cn/favicon/{domain}.png"


def load_existing_data():
    """读取已有 data.json；若 cn 为空，自动从 history/ 中找最近一份非空大A数据"""
    data = {}
    if os.path.exists("data.json"):
        try:
            with open("data.json", "r", encoding="utf-8") as f:
                data = json.load(f)
        except Exception as e:
            print(f"[警告] 读取历史 data.json 失败: {e}")

    if not data.get("cn"):
        hist_files = sorted(glob.glob("history/20*.json"), reverse=True)
        for hf in hist_files:
            try:
                with open(hf, "r", encoding="utf-8") as f:
                    hdata = json.load(f)
                if hdata.get("cn"):
                    print(f"[恢复] 从 {hf} 恢复了 {len(hdata['cn'])} 条大A历史备份")
                    data["cn"] = hdata["cn"]
                    if not data.get("indices", {}).get("cn") and hdata.get("indices", {}).get("cn"):
                        data.setdefault("indices", {})["cn"] = hdata["indices"]["cn"]
                    break
            except Exception:
                continue
    return data


def extract_notes_and_backup(old_data):
    """提取手动修改的备注字段以及各标的的历史备份"""
    notes = {}
    backup = {"cn": {}, "us": {}}
    for market in ("cn", "us"):
        for item in old_data.get(market, []):
            code = item.get("code")
            if code:
                notes[code] = {
                    "group": item.get("group"),
                    "sector": item.get("sector"),
                    "logo": item.get("logo"),
                    "analysis": item.get("analysis"),
                }
                backup[market][code] = item
    return notes, backup


def normalize_div_yield(raw_div, is_etf=False):
    if not is_valid_num(raw_div):
        return 0.0, "--", False
    try:
        val = float(raw_div)
        if val <= 0:
            return 0.0, "--", False
        pct = round(val * 100, 2) if val < 0.15 else round(val, 2)
        max_reasonable = 12.0 if is_etf else 15.0
        if pct <= 0 or pct > max_reasonable:
            return 0.0, "--", False
        return pct, f"{pct}%", pct >= 3.5
    except Exception:
        return 0.0, "--", False


def calc_long_term_signals(price, ma120, market="CN", category="semi", digits=2):
    """策略一：中长线左侧分批囤筹（以 MA120 半年线为基准）"""
    deviation = round((price - ma120) / ma120 * 100, 2)
    if category == "mag7":
        b1_ratio, b2_ratio, s_ratio = 0.94, 0.84, 1.28
    elif category in ("qdii", "etf"):
        b1_ratio, b2_ratio, s_ratio = 0.93, 0.85, 1.20
    elif category == "glass":
        b1_ratio, b2_ratio, s_ratio = 0.92, 0.82, 1.22
    elif category == "leveraged_etf":
        b1_ratio, b2_ratio, s_ratio = 0.75, 0.62, 1.18
    elif market == "CN":
        b1_ratio, b2_ratio, s_ratio = 0.90, 0.78, 1.25
    else:
        b1_ratio, b2_ratio, s_ratio = 0.88, 0.76, 1.28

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

    return {
        "ma_label": "MA120",
        "ma_val": ma120,
        "deviation": deviation,
        "buy1": buy1,
        "buy2": buy2,
        "sell": sell,
        "status": status,
        "pos_pct": pos_pct,
    }


def calc_swing_signals(price, ma20, market="CN", category="semi", digits=2):
    """策略二：波段快进快出（以 MA20 月线为基准，快跌低吸、冲高即走）"""
    deviation = round((price - ma20) / ma20 * 100, 2)
    if category == "mag7":
        b1_ratio, b2_ratio, s_ratio = 0.96, 0.92, 1.08
    elif category in ("qdii", "etf"):
        b1_ratio, b2_ratio, s_ratio = 0.96, 0.92, 1.07
    elif category == "glass":
        b1_ratio, b2_ratio, s_ratio = 0.95, 0.90, 1.08
    elif category == "leveraged_etf":
        b1_ratio, b2_ratio, s_ratio = 0.90, 0.82, 1.15
    elif market == "CN":
        b1_ratio, b2_ratio, s_ratio = 0.94, 0.88, 1.10
    else:
        b1_ratio, b2_ratio, s_ratio = 0.93, 0.86, 1.12

    buy1 = round(ma20 * b1_ratio, digits)
    buy2 = round(ma20 * b2_ratio, digits)
    sell = round(ma20 * s_ratio, digits)

    span = sell - buy2
    pos_pct = round(max(0.0, min(100.0, (price - buy2) / span * 100)), 1) if span > 0 else 50.0

    if price <= buy2:
        status = "极值补仓"
    elif price <= buy1:
        status = "买入信号"
    elif price <= buy1 * 1.02:
        status = "即将到位"
    elif price >= sell:
        status = "卖出信号"
    else:
        status = "正常"

    return {
        "ma_label": "MA20",
        "ma_val": ma20,
        "deviation": deviation,
        "buy1": buy1,
        "buy2": buy2,
        "sell": sell,
        "status": status,
        "pos_pct": pos_pct,
    }


def _format_sina_symbol(code):
    return f"sh{code}" if code.startswith(("6", "5")) else f"sz{code}"


def fetch_cn_hist(code, is_etf=False, retries=2):
    """多源抓取 A股/ETF 日线：优先东方财富，失败自动切换新浪财经"""
    for i in range(retries):
        try:
            if is_etf:
                df = ak.fund_etf_hist_em(symbol=code, period="daily", adjust="qfq")
            else:
                df = ak.stock_zh_a_hist(symbol=code, period="daily", adjust="qfq")
            if df is not None and len(df) >= 20:
                df = df.dropna(subset=["收盘"])
                if len(df) >= 20:
                    return df
        except Exception as e:
            print(f"[东财重试 {i+1}/{retries}] {code}: {e}")
            time.sleep(1.5)

    sina_code = _format_sina_symbol(code)
    try:
        if is_etf:
            df = ak.fund_etf_hist_sina(symbol=sina_code)
        else:
            df = ak.stock_zh_a_daily(symbol=sina_code, adjust="qfq")
        if df is not None and len(df) >= 20:
            df = df.rename(columns={"close": "收盘"})
            df = df.dropna(subset=["收盘"])
            if len(df) >= 20:
                df["涨跌幅"] = df["收盘"].pct_change() * 100
                print(f"[新浪兜底成功] {code}")
                return df
    except Exception as e:
        print(f"[新浪接口失败] {code}: {e}")

    return None


def fetch_cn(notes, backup_cn):
    results = []
    for code, name, cat, default_group, default_sector, domain, default_analysis, long_strat, swing_strat in A_SHARES:
        is_etf = code.startswith(("51", "15", "56", "58"))
        digits = 3 if is_etf else 2
        df = fetch_cn_hist(code, is_etf=is_etf)
        if df is None or len(df) < 2:
            if code in backup_cn:
                print(f"[A股] {code} 拉取失败，沿用历史数据")
                results.append(backup_cn[code])
            continue

        df = df.tail(130)
        latest = df.iloc[-1]
        raw_price = latest["收盘"]
        if not is_valid_num(raw_price):
            if code in backup_cn:
                results.append(backup_cn[code])
            continue

        price = round(float(raw_price), digits)
        raw_chg = latest.get("涨跌幅", 0.0)
        change = round(float(raw_chg), 2) if is_valid_num(raw_chg) else 0.0
        ma120 = round(float(df["收盘"].tail(min(len(df), 120)).mean()), digits)
        ma20 = round(float(df["收盘"].tail(min(len(df), 20)).mean()), digits)

        div_val, div_str, high_div = 0.0, "--", False
        if not is_etf:
            try:
                ind = ak.stock_a_indicator_lg(symbol=code)
                if ind is not None and not ind.empty and "dv_ttm" in ind.columns:
                    div_val, div_str, high_div = normalize_div_yield(ind.iloc[-1]["dv_ttm"], is_etf=False)
            except Exception:
                pass

        lt = calc_long_term_signals(price, ma120, "CN", cat, digits=digits)
        sw = calc_swing_signals(price, ma20, "CN", cat, digits=digits)
        lt["strategy"] = long_strat
        sw["strategy"] = swing_strat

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
                "ma120": ma120,
                "ma20": ma20,
                "deviation": lt["deviation"],
                "buy1": lt["buy1"],
                "buy2": lt["buy2"],
                "sell": lt["sell"],
                "status": lt["status"],
                "pos_pct": lt["pos_pct"],
                "strategy": long_strat,
                "strategies": {
                    "long_term": lt,
                    "swing": sw,
                },
                "url": f"https://quote.eastmoney.com/{market_prefix}{code}.html",
                "analysis": saved.get("analysis") or default_analysis,
            }
        )
    return results


def fetch_us(notes, backup_us):
    results = []
    for code, name, cat, default_group, default_sector, domain, default_analysis, long_strat, swing_strat in US_STOCKS:
        is_etf = cat in ("etf", "leveraged_etf")
        try:
            ticker = yf.Ticker(code)
            hist = ticker.history(period="8mo")
            if hist is None or hist.empty:
                raise ValueError("历史行情为空")

            close_series = hist["Close"].dropna()
            if close_series.empty:
                raise ValueError("有效收盘价为空")

            raw_price = close_series.iloc[-1]
            if not is_valid_num(raw_price):
                raise ValueError(f"最新收盘价非法: {raw_price}")

            price = round(float(raw_price), 2)
            prev_close = float(close_series.iloc[-2]) if len(close_series) >= 2 else price
            change = round((price - prev_close) / prev_close * 100, 2) if (prev_close and is_valid_num(prev_close)) else 0.0
            ma120 = round(float(close_series.tail(min(len(close_series), 120)).mean()), 2)
            ma20 = round(float(close_series.tail(min(len(close_series), 20)).mean()), 2)

            div_val, div_str, high_div = 0.0, "--", False
            try:
                info = ticker.info or {}
                div_val, div_str, high_div = normalize_div_yield(info.get("dividendYield"), is_etf=is_etf)
            except Exception:
                pass

            lt = calc_long_term_signals(price, ma120, "US", cat, digits=2)
            sw = calc_swing_signals(price, ma20, "US", cat, digits=2)
            lt["strategy"] = long_strat
            sw["strategy"] = swing_strat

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
                    "ma120": ma120,
                    "ma20": ma20,
                    "deviation": lt["deviation"],
                    "buy1": lt["buy1"],
                    "buy2": lt["buy2"],
                    "sell": lt["sell"],
                    "status": lt["status"],
                    "pos_pct": lt["pos_pct"],
                    "strategy": long_strat,
                    "strategies": {
                        "long_term": lt,
                        "swing": sw,
                    },
                    "url": f"https://finance.yahoo.com/quote/{code}",
                    "analysis": saved.get("analysis") or default_analysis,
                }
            )
        except Exception as e:
            print(f"[美股] {code} 获取异常 ({e})")
            if code in backup_us:
                print(f"[美股] {code} 沿用历史数据兜底")
                results.append(backup_us[code])
    return results


def fetch_indices(old_indices):
    idx_data = {"cn": [], "us": []}
    for code, name in MARKET_INDICES["cn"]:
        df = None
        for fn in (
            lambda: ak.stock_zh_index_daily_em(symbol=f"sh{code}"),
            lambda: ak.stock_zh_index_daily(symbol=f"sh{code}"),
        ):
            try:
                tmp = fn()
                if tmp is not None and len(tmp) >= 20:
                    df = tmp.dropna(subset=["close"])
                    if len(df) >= 20:
                        break
            except Exception:
                continue

        if df is not None and len(df) >= 20:
            df = df.tail(125)
            price = round(float(df["close"].iloc[-1]), 2)
            prev = float(df["close"].iloc[-2])
            chg = round((price - prev) / prev * 100, 2) if prev else 0.0
            ma120 = round(float(df["close"].tail(min(len(df), 120)).mean()), 2)
            dev = round((price - ma120) / ma120 * 100, 2)
            idx_data["cn"].append({"name": name, "price": price, "change": chg, "deviation": dev})
        else:
            print(f"[A股指数] {code} {name} 双源均获取失败")

    if not idx_data["cn"] and old_indices.get("cn"):
        print("[A股指数] 保留历史指数数据")
        idx_data["cn"] = old_indices["cn"]

    for code, name in MARKET_INDICES["us"]:
        try:
            hist = yf.Ticker(code).history(period="8mo")
            if hist is None:
                continue
            close_series = hist["Close"].dropna()
            if len(close_series) < 20:
                continue
            price = round(float(close_series.iloc[-1]), 2)
            prev = float(close_series.iloc[-2])
            chg = round((price - prev) / prev * 100, 2) if prev else 0.0
            ma120 = round(float(close_series.tail(min(len(close_series), 120)).mean()), 2)
            dev = round((price - ma120) / ma120 * 100, 2)
            idx_data["us"].append({"name": name, "price": price, "change": chg, "deviation": dev})
        except Exception as e:
            print(f"[美股指数] {code} {name} 获取失败: {e}")

    if not idx_data["us"] and old_indices.get("us"):
        idx_data["us"] = old_indices["us"]

    return idx_data


if __name__ == "__main__":
    old_data = load_existing_data()
    notes, backup = extract_notes_and_backup(old_data)

    cn_list = fetch_cn(notes, backup["cn"])
    if not cn_list and old_data.get("cn"):
        print("[警告] A股列表拉取为空，保留上一次有效数据")
        cn_list = old_data["cn"]

    us_list = fetch_us(notes, backup["us"])
    if not us_list and old_data.get("us"):
        print("[警告] 美股列表拉取为空，保留上一次有效数据")
        us_list = old_data["us"]

    today = datetime.now().strftime("%Y-%m-%d")
    now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    output = sanitize_for_json(
        {
            "date": today,
            "updated_at": now_str,
            "update_time": now_str,
            "indices": fetch_indices(old_data.get("indices", {})),
            "cn": cn_list,
            "us": us_list,
        }
    )

    os.makedirs("history", exist_ok=True)
    with open("data.json", "w", encoding="utf-8") as f:
        json.dump(output, f, ensure_ascii=False, indent=2, allow_nan=False)

    with open(f"history/{today}.json", "w", encoding="utf-8") as f:
        json.dump(output, f, ensure_ascii=False, indent=2, allow_nan=False)

    MAX_HISTORY_DAYS = 30
    dates = sorted(
        [
            fn.replace(".json", "")
            for fn in os.listdir("history")
            if fn.endswith(".json") and fn != "dates.json"
        ],
        reverse=True,
    )
    for old_date in dates[MAX_HISTORY_DAYS:]:
        old_path = os.path.join("history", f"{old_date}.json")
        if os.path.exists(old_path):
            os.remove(old_path)
    dates = dates[:MAX_HISTORY_DAYS]
    with open("history/dates.json", "w", encoding="utf-8") as f:
        json.dump(dates, f, ensure_ascii=False, allow_nan=False)

    print(f"✅ 双策略监控数据更新完成: {today}（大A {len(output['cn'])} 只，美股 {len(output['us'])} 只）")
