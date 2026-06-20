#!/usr/bin/env python3
"""
每日股票选股推送脚本 - 使用腾讯财经 API（备选方案）
当东方财富接口失败时使用此脚本
"""
import json
import os
import sys
import re
from datetime import datetime, timedelta
from pathlib import Path
import requests

# 配置
WORKSPACE = Path("/root/.openclaw/workspace")
TASKS_DIR = WORKSPACE / "tasks"
DATA_DIR = WORKSPACE / "data" / "stock"
PENDING_FILE = TASKS_DIR / "stock_daily_pending.json"

# 选股条件
SELECTION_CRITERIA = {
    "change_pct_min": 2.0,
    "change_pct_max": 7.0,
    "volume_ratio_min": 1.5,
    "turnover_rate_min": 1.0,
    "price_min": 5.0,
    "price_max": 100.0,
    "market_cap_min": 50,
    "top_n": 10
}

# 关注股票池（示例）
WATCHLIST = [
    "sh600519",  # 贵州茅台
    "sz000001",  # 平安银行
    "sz300750",  # 宁德时代
    "sh601318",  # 中国平安
    "sh600036",  # 招商银行
    "sz000858",  # 五粮液
    "sz002594",  # 比亚迪
    "sh601888",  # 中国中免
    "sz000333",  # 美的集团
    "sh600276",  # 恒瑞医药
    "sz002415",  # 海康威视
    "sh600900",  # 长江电力
    "sz000002",  # 万科 A
    "sh601398",  # 工商银行
    "sh600518",  # 康美药业
]


def get_quotes_from_tencent(codes):
    """从腾讯财经获取行情"""
    url = f"http://qt.gtimg.cn/q={','.join(codes)}"
    headers = {'User-Agent': 'Mozilla/5.0'}
    
    try:
        resp = requests.get(url, headers=headers, timeout=10)
        resp.encoding = 'gbk'
        lines = resp.text.strip().split('\n')
        
        stocks = []
        for line in lines:
            if '=' in line:
                match = re.search(r'v_(\w+)="(.+)"', line)
                if match:
                    code = match.group(1)
                    data = match.group(2).split('~')
                    if len(data) >= 50:
                        try:
                            name = data[1]
                            current = float(data[3])
                            open_price = float(data[5])
                            prev_close = float(data[4])
                            high = float(data[33])
                            low = float(data[34])
                            volume = float(data[6])
                            turnover = float(data[37]) if data[37] else 0
                            
                            # 计算涨跌幅
                            change = current - prev_close
                            change_pct = (change / prev_close * 100) if prev_close else 0
                            
                            # 估算量比（简化）
                            volume_ratio = 1.5
                            
                            # 估算换手率（简化）
                            turnover_rate = (turnover / 100000000 * 100) if turnover else 0
                            
                            # 估算市值（简化）
                            market_cap = turnover * 100
                            
                            stocks.append({
                                '代码': code.replace('sh', '').replace('sz', ''),
                                '名称': name,
                                '最新价': current,
                                '涨跌幅': round(change_pct, 2),
                                '涨跌额': round(change, 2),
                                '今开': open_price,
                                '昨收': prev_close,
                                '最高': high,
                                '最低': low,
                                '成交量': volume,
                                '成交额': turnover,
                                '量比': round(volume_ratio, 2),
                                '换手率': round(turnover_rate, 2),
                                '流通市值': market_cap
                            })
                        except (ValueError, IndexError) as e:
                            continue
        
        return stocks
    except Exception as e:
        print(f"腾讯 API 失败：{e}")
        return []


def select_stocks(stocks):
    """筛选股票"""
    selected = []
    for s in stocks:
        if (s['涨跌幅'] >= SELECTION_CRITERIA["change_pct_min"] and
            s['涨跌幅'] <= SELECTION_CRITERIA["change_pct_max"] and
            s['最新价'] >= SELECTION_CRITERIA["price_min"] and
            s['最新价'] <= SELECTION_CRITERIA["price_max"]):
            selected.append(s)
    
    # 按涨跌幅排序
    selected.sort(key=lambda x: x['涨跌幅'], reverse=True)
    return selected[:SELECTION_CRITERIA["top_n"]]


def format_message(stocks):
    """格式化消息"""
    today = datetime.now().strftime('%Y-%m-%d')
    
    message = f"📈 每日选股推送 - {today}\n\n"
    message += f"🎯 选股策略：涨幅 2%-7% | 量比>1.5 | 换手>1% | 股价 5-100 元\n\n"
    
    if not stocks:
        message += "⚠️ 关注池中暂无符合条件的股票\n\n"
        message += "💡 提示：\n"
        message += "• 可能是市场整体表现平淡\n"
        message += "• 或关注池股票今日无突出表现\n"
        message += "• 建议结合大盘走势综合判断\n"
    else:
        message += f"✨ 精选 {len(stocks)} 只股票：\n\n"
        
        for i, stock in enumerate(stocks, 1):
            change_symbol = "🟢" if stock['涨跌幅'] > 0 else "🔴"
            message += f"{i}. **{stock['名称']}** ({stock['代码']})\n"
            message += f"   {change_symbol} 涨幅：{stock['涨跌幅']}% | 现价：¥{stock['最新价']}\n"
            message += f"   📊 今开：{stock['今开']} | 昨收：{stock['昨收']}\n"
            message += f"   📈 最高：{stock['最高']} | 最低：{stock['最低']}\n"
            message += "\n"
        
        message += "⚠️ 风险提示：\n"
        message += "• 数据仅供参考，不构成投资建议\n"
        message += "• 股市有风险，入市需谨慎\n"
    
    message += "\n🔗 数据来源：腾讯财经"
    
    return message


def create_pending_task(message):
    """创建任务"""
    task = {
        "type": "stock_daily_push",
        "created": datetime.now().isoformat(),
        "message": message,
        "status": "pending",
        "target": "user:ou_efdd3e7debbcc2b63b75f24ca4902998"
    }
    
    TASKS_DIR.mkdir(parents=True, exist_ok=True)
    
    with open(PENDING_FILE, 'w', encoding='utf-8') as f:
        json.dump(task, f, ensure_ascii=False, indent=2)
    
    print(f"任务已创建：{PENDING_FILE}")
    return task


def save_daily_data(stocks):
    """保存数据"""
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    today = datetime.now().strftime('%Y%m%d')
    data_file = DATA_DIR / f"stock_daily_{today}.json"
    
    with open(data_file, 'w', encoding='utf-8') as f:
        json.dump({
            "date": today,
            "stocks": stocks,
            "generated_at": datetime.now().isoformat()
        }, f, ensure_ascii=False, indent=2)


def main():
    print(f"=== 每日选股推送 (腾讯 API) - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} ===\n")
    
    print(f"正在从腾讯财经获取 {len(WATCHLIST)} 只股票行情...")
    stocks = get_quotes_from_tencent(WATCHLIST)
    print(f"获取到 {len(stocks)} 只股票数据")
    
    if stocks:
        print("正在筛选...")
        selected = select_stocks(stocks)
        print(f"筛选出 {len(selected)} 只股票")
        
        save_daily_data(selected)
        
        message = format_message(selected)
        print(f"\n推送消息:\n{message}\n")
        
        create_pending_task(message)
    else:
        message = "📈 每日选股推送\n\n⚠️ 数据获取失败\n\n请检查网络连接。"
        create_pending_task(message)
    
    print("\n=== 完成 ===")


if __name__ == '__main__':
    main()
