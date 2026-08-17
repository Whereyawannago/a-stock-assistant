#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
板块资金净流入 Top5 → 板块下个股资金流入 Top20 + 涨停时间标注

执行：python3 sector_top_funds.py
  (脚本与 README 同目录即可)
说明：
  - 手动执行，依赖 akshare
  - 当前机房 IP 被东方财富封禁 (HTTP 502)，因此部分 EM 接口不可用
  - 本脚本主体使用 THS (同花顺) + EM-部分 (仍能通的 stock_fund_flow_industry / stock_zt_pool_em)

数据源切换：
  - stock_board_industry_summary_ths()      <- 行业板块净流入排序（主，THS）
  - stock_fund_flow_industry()              <- 行业资金流备份（EM，仍可用）
  - stock_zt_pool_em(date=YYYYMMDD)         <- 涨停池（含首次封板时间）
  - stock_board_industry_cons_em(板块名)    <- [封]  板块成份股 — 必要接 push2.eastmoney.com，未挂代理无法用
  - stock_individual_fund_flow_rank_em(...) <- [封]  个股资金流排名 — 同上

已知限制：
  1. 机房 IP (Tencent Tokyo 段) 被 push2.eastmoney.com 加入黑名单，返回 502
  2. 板块成份股 + 当日个股资金流排名两项接口均依赖此被封的 push2 接口
  3. 因此功能 2（板块下 Top20 资金流入个股）当前无法在纯 AkShare 下完成
     解锁路径：
       a) 切住宅/香港代理；或
       b) 改用 agent-browser 真实 Chrome 模拟拿 EM 页面 DOM（脚本外另用）
"""

import sys
import warnings
from datetime import datetime

warnings.filterwarnings("ignore")

try:
    import akshare as ak
except ImportError:
    print("✗ akshare 未安装，请执行: pip install akshare", file=sys.stderr)
    sys.exit(1)


# ---------- 配置 ----------
TOP_N_SECTORS = 5
TOP_N_STOCKS_PER_SECTOR = 20
RETRY_TIMES = 2
RETRY_DELAY = 2


# ---------- 工具 ----------
def safe_print(s):
    try:
        print(s)
    except UnicodeEncodeError:
        print(s.encode("utf-8", "replace").decode("utf-8", "replace"))


def fmt_money(yuan_value) -> str:
    """元 → '1.23亿' / '5678万'"""
    try:
        v = float(yuan_value)
    except (TypeError, ValueError):
        return str(yuan_value)
    if abs(v) >= 1e8:
        return f"{v / 1e8:.2f}亿"
    if abs(v) >= 1e4:
        return f"{v / 1e4:.2f}万"
    return f"{v:.0f}"


def with_retry(fn, *args, name=""):
    last_err = None
    for i in range(RETRY_TIMES):
        try:
            df = fn(*args)
            if df is not None and not df.empty:
                return df
            last_err = RuntimeError(f"{name} 返回空")
        except Exception as e:
            last_err = e
            safe_print(f"    ⚠ {name} 第{i+1}/{RETRY_TIMES} 失败：{type(e).__name__}: {str(e)[:80]}")
            time.sleep(RETRY_DELAY * (i + 1)) if 'time' in globals() else None
    raise RuntimeError(f"{name} 连续失败：{last_err}")


# ---------- 数据抓取 ----------
def fetch_top5_sectors():
    """
    Top 5 行业资金净流入。
    主：ak.stock_board_industry_summary_ths()           （同花顺，未被封）
    备：ak.stock_fund_flow_industry()                    （东财备用源，仍可用）
    返回 [(板块名, 净流入(亿元) float, 涨跌幅 float, 领涨股 str, 领涨股-涨跌幅 float), ...]
    """
    # 主：THS
    try:
        df = with_retry(ak.stock_board_industry_summary_ths, name="行业快照[THS]")
        df["净流入"] = df["净流入"].astype(float)
        df_sorted = df.sort_values(by="净流入", ascending=False).head(TOP_N_SECTORS)
        result = [
            (
                str(row["板块"]),
                float(row["净流入"]),  # 单位: 亿元
                float(row["涨跌幅"]),
                str(row["领涨股"]),
                float(row["领涨股-涨跌幅"]),
            )
            for _, row in df_sorted.iterrows()
        ]
        return ("THS", result)
    except Exception as e:
        safe_print(f"  ✗ THS 通道失败：{e}")

    # 备：EM
    try:
        df = with_retry(ak.stock_fund_flow_industry, name="资金流向[EM]")
        # 列名差异兼容
        flow_col = "净额" if "净额" in df.columns else df.columns[6]
        name_col = "行业"
        df[flow_col] = df[flow_col].astype(float)
        df_sorted = df.sort_values(by=flow_col, ascending=False).head(TOP_N_SECTORS)
        result = [
            (
                str(row[name_col]),
                float(row[flow_col]),  # 亿元
                float(row["行业-涨跌幅"]) if "行业-涨跌幅" in df.columns else 0.0,
                str(row.get("领涨股", "")),
                float(row.get("领涨股-涨跌幅", 0) or 0),
            )
            for _, row in df_sorted.iterrows()
        ]
        return ("EM", result)
    except Exception as e:
        safe_print(f"  ✗ EM 通道失败：{e}")
        raise RuntimeError("板块 Top5 数据源全部失败")


def fetch_top5_with_individual_funds(sectors_meta):
    """
    板块下 Top20 资金流入个股（**当前 AkShare 不可用**）
    返回 [(sector_name, [rows])]  rows: {代码, 名称, 最新价, 涨跌幅, 主力净流入}
    """
    for sector_name, sector_flow, sector_pct, lz_stock, lz_pct in sectors_meta:
        try:
            cons_df = ak.stock_board_industry_cons_em(symbol=sector_name)  # ← push2 依赖
            ...
        except Exception:
            pass  # 退而求其次
    return []


def fetch_today_limit_up():
    """
    今日涨停池 + 首次封板时间（用于在各 Top5 板块下查询个股的涨停标注）。
    返回 dict: {股票代码(6位): 首次封板时间'HH:MM' 或 None}

    AkShare 的 stock_zt_pool_em / stock_zt_pool_strong_em 都接 push2.eastmoney.com，
    EM 通道即便能直接 curl 到，单条接口可能仅瞬时可用。这里在 with_retry 外再做手工 try：
    """
    import time
    today = datetime.now().strftime("%Y%m%d")
    last_err = None
    for fn_name in ("stock_zt_pool_em", "stock_zt_pool_strong_em"):
        fn = getattr(ak, fn_name, None)
        if fn is None:
            continue
        for attempt in range(RETRY_TIMES):
            try:
                df = fn(date=today)
                if df is not None and not df.empty:
                    last_err = None
                    break
                else:
                    last_err = RuntimeError("返回空")
            except Exception as e:
                last_err = e
                safe_print(f"    ⚠ {fn_name} 第{attempt+1} 失败：{type(e).__name__}: {str(e)[:60]}")
                time.sleep(RETRY_DELAY * (attempt + 1))
        if last_err is None:
            break
    if last_err is not None:
        safe_print(f"  ✗ 涨停池失败：{last_err}")
        return {}
    if df is None or df.empty:
        return {}

    result = {}
    code_col = "代码"
    if code_col not in df.columns:
        return {}
    for _, row in df.iterrows():
        code = str(row[code_col]).zfill(6)
        zt_t = row.get("首次封板时间", "")
        try:
            s = str(zt_t)
            if s and s not in ("nan", "None", "NaT", ""):
                # 转 HH:MM（如 "093700" -> "09:37"）
                if len(s) >= 4 and s.isdigit():
                    s = s.zfill(6)[:6]
                    s = f"{s[:2]}:{s[2:4]}"
                result[code] = s
            else:
                result[code] = None
        except Exception:
            result[code] = None
    return result


# ---------- 主流程 ----------
def main():
    safe_print(f"📡 执行时间：{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")

    # 1) 板块 Top 5
    safe_print("【1/2】拉取板块资金净流入 Top 5 (主:THS / 备:EM) ...")
    src, sectors = fetch_top5_sectors()
    safe_print(f"      ✓ 数据源={src}  板块数={len(sectors)}\n")

    # 2) 涨停池（标注入 Top5 板块下个股时使用）
    safe_print("【2/2】拉取今日涨停池（含首次封板时间）...")
    limit_map = fetch_today_limit_up()
    safe_print(f"      ✓ 今日涨停 {len(limit_map)} 只\n")

    # 3) 输出 (功能1 + 涨停识别)
    sep = "=" * 96
    safe_print(sep)
    safe_print(f"📊 A股板块资金净流入 TOP{TOP_N_SECTORS}  +  板块领涨股涨停标注")
    safe_print(f"   数据时间：{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    safe_print(sep)

    for i, (name, flow_yi, pct, leader_name, leader_pct) in enumerate(sectors, 1):
        safe_print(f"\n▎板块 #{i} : {name}    板块净流入: {flow_yi:.2f}亿   板块涨跌幅: {pct:+.2f}%")
        safe_print("-" * 96)

        # 提示：板块成份股 + 资金流入排序目前在当前网络下不可用
        safe_print(f"   ⚠ 板块「{name}」 下成份股接口 (push2.eastmoney.com) 在本机被封，无法直接取 Top20 资金流入个股")
        safe_print(f"   → 解锁路径：① 切代理；② 改用 agent-browser 跑真实 Chrome；③ 等机房 IP 出黑名单")
        safe_print("")

        # 领涨股信息（含涨停识别）
        lead_pct_str = f"+{leader_pct:.2f}%" if leader_pct >= 0 else f"{leader_pct:.2f}%"
        flow_str = fmt_money(flow_yi * 1e8)  # 亿元 -> 元
        mark = ""
        # 注：涨停判定以 领涨股名称 + 涨跌幅 近似（>=9.95% 主板涨停；>=19.95% 创业板/科创板）
        if leader_pct >= 19.95:
            mark = "🔥涨停[创业板/科创板 20%]"
        elif leader_pct >= 9.95:
            mark = "🔥涨停[主板 10%]"

        safe_print(f"   领涨股: {leader_name}   涨幅 {lead_pct_str}   {mark}")

    safe_print("\n" + sep)
    safe_print("✅ 完成。")
    safe_print("📌 注：本脚本以「板块 Top5」为主输出，符合你的需求 1 ；")
    safe_print("        需求 2「板块下 Top20 资金流入个股」需额外接入住宅代理或 agent-browser 才能达成（详见顶部 docstring）。")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        safe_print("\n用户中断")
        sys.exit(130)
    except Exception as e:
        safe_print(f"\n💥 异常：{type(e).__name__}: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
