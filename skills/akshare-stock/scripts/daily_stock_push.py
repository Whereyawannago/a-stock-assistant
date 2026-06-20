#!/usr/bin/env python3
"""
每日股票选股推送脚本 - 基于 AkShare 实时行情
每个交易日早上 9:15 运行，推送选股建议到飞书
"""
import json
import os
import sys
from datetime import datetime, timedelta
from pathlib import Path

try:
    import akshare as ak
except ImportError:
    print("请先安装：pip install akshare")
    sys.exit(1)

# 配置
WORKSPACE = Path("/root/.openclaw/workspace")
TASKS_DIR = WORKSPACE / "tasks"
DATA_DIR = WORKSPACE / "data" / "stock"
PENDING_FILE = TASKS_DIR / "stock_daily_pending.json"

# 选股条件（可调整）
SELECTION_CRITERIA = {
    "change_pct_min": 2.0,      # 涨跌幅 >= 2%
    "change_pct_max": 7.0,      # 涨跌幅 <= 7%（避免追高涨停）
    "volume_ratio_min": 1.5,    # 量比 >= 1.5
    "turnover_rate_min": 1.0,   # 换手率 >= 1%
    "price_min": 5.0,           # 股价 >= 5 元
    "price_max": 100.0,         # 股价 <= 100 元
    "market_cap_min": 50,       # 流通市值 >= 50 亿
    "top_n": 10                 # 推送前 N 只股票
}


def is_trading_day():
    """判断是否为交易日（简单判断：非周末）"""
    today = datetime.now()
    return today.weekday() < 5  # 周一到周五


def get_realtime_quotes():
    """获取 A 股实时行情"""
    try:
        df = ak.stock_zh_a_spot_em()
        return df
    except Exception as e:
        print(f"获取行情失败：{e}")
        return None


def select_stocks(df):
    """根据条件筛选股票"""
    if df is None or df.empty:
        return []
    
    # 数据清洗和筛选
    selected = df[
        # 涨跌幅条件
        (df['涨跌幅'].astype(float) >= SELECTION_CRITERIA["change_pct_min"]) &
        (df['涨跌幅'].astype(float) <= SELECTION_CRITERIA["change_pct_max"]) &
        # 量比条件
        (df['量比'].astype(float) >= SELECTION_CRITERIA["volume_ratio_min"]) &
        # 换手率条件
        (df['换手率'].astype(float) >= SELECTION_CRITERIA["turnover_rate_min"]) &
        # 股价条件
        (df['最新价'].astype(float) >= SELECTION_CRITERIA["price_min"]) &
        (df['最新价'].astype(float) <= SELECTION_CRITERIA["price_max"]) &
        # 流通市值条件
        (df['流通市值'].astype(float) >= SELECTION_CRITERIA["market_cap_min"] * 100000000)
    ].copy()
    
    # 按涨跌幅排序
    selected = selected.sort_values('涨跌幅', ascending=False)
    
    # 取前 N 只
    top_stocks = selected.head(SELECTION_CRITERIA["top_n"])
    
    return top_stocks.to_dict(orient='records')


def format_message(stocks):
    """格式化推送消息"""
    today = datetime.now().strftime('%Y-%m-%d')
    
    message = f"📈 每日选股推送 - {today}\n\n"
    message += f"🎯 选股策略：涨幅 2%-7% | 量比>1.5 | 换手>1% | 股价 5-100 元\n\n"
    
    if not stocks:
        message += "⚠️ 今日暂无符合条件的股票\n\n"
        message += "💡 提示：\n"
        message += "• 可能是市场整体表现平淡\n"
        message += "• 或非交易日数据未更新\n"
        message += "• 建议结合大盘走势综合判断\n"
    else:
        message += f"✨ 精选 {len(stocks)} 只股票：\n\n"
        
        for i, stock in enumerate(stocks, 1):
            change_symbol = "🟢" if float(stock['涨跌幅']) > 0 else "🔴"
            message += f"{i}. **{stock['名称']}** ({stock['代码']})\n"
            message += f"   {change_symbol} 涨幅：{stock['涨跌幅']}% | 现价：¥{stock['最新价']}\n"
            message += f"   📊 量比：{stock['量比']} | 换手：{stock['换手率']}%\n"
            message += f"   💰 流通市值：{float(stock['流通市值'])/100000000:.1f}亿\n"
            message += "\n"
        
        message += "⚠️ 风险提示：\n"
        message += "• 数据仅供参考，不构成投资建议\n"
        message += "• 股市有风险，入市需谨慎\n"
        message += "• 请结合个人风险承受能力决策\n"
    
    message += "\n🔗 数据来源：东方财富网 via AkShare"
    
    return message


def create_pending_task(message):
    """创建待发送任务"""
    task = {
        "type": "stock_daily_push",
        "created": datetime.now().isoformat(),
        "message": message,
        "status": "pending",
        "target": "user:ou_efdd3e7debbcc2b63b75f24ca4902998"
    }
    
    # 确保目录存在
    TASKS_DIR.mkdir(parents=True, exist_ok=True)
    
    # 写入待处理文件
    with open(PENDING_FILE, 'w', encoding='utf-8') as f:
        json.dump(task, f, ensure_ascii=False, indent=2)
    
    print(f"任务已创建：{PENDING_FILE}")
    return task


def save_daily_data(stocks):
    """保存当日选股数据"""
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    
    today = datetime.now().strftime('%Y%m%d')
    data_file = DATA_DIR / f"stock_daily_{today}.json"
    
    with open(data_file, 'w', encoding='utf-8') as f:
        json.dump({
            "date": today,
            "criteria": SELECTION_CRITERIA,
            "stocks": stocks,
            "generated_at": datetime.now().isoformat()
        }, f, ensure_ascii=False, indent=2)
    
    print(f"数据已保存：{data_file}")


def main():
    """主函数"""
    print(f"=== 每日选股推送 - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} ===\n")
    
    # 检查是否为交易日
    if not is_trading_day():
        print("今日非交易日，跳过选股")
        # 即使是非交易日，也创建任务文件让 heartbeat 处理（可以发送提示）
        message = "📈 每日选股推送\n\n⚠️ 今日为非交易日，暂无选股数据\n\n💡 建议利用周末时间：\n• 复盘本周持仓\n• 研究下周热点板块\n• 制定下周交易计划\n\n祝投资顺利！📊"
        create_pending_task(message)
        return
    
    # 获取实时行情
    print("正在获取 A 股实时行情...")
    df = get_realtime_quotes()
    
    if df is None:
        print("获取行情失败，创建空任务")
        message = "📈 每日选股推送\n\n⚠️ 今日数据获取失败，请稍后重试\n\n可能原因：\n• 网络问题\n• 数据源临时维护\n• 非交易时间\n\n建议稍后查看行情软件获取最新数据。"
        create_pending_task(message)
        return
    
    print(f"获取到 {len(df)} 只股票数据")
    
    # 筛选股票
    print("正在筛选符合条件的股票...")
    stocks = select_stocks(df)
    print(f"筛选出 {len(stocks)} 只股票")
    
    # 保存数据
    save_daily_data(stocks)
    
    # 格式化消息
    message = format_message(stocks)
    print(f"\n推送消息预览:\n{message}\n")
    
    # 创建待发送任务
    create_pending_task(message)
    
    print("\n=== 选股完成 ===")


if __name__ == '__main__':
    main()
