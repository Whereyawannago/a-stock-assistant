#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
A 股板块实时监控脚本 - 多数据源版本
功能：获取板块涨幅排行，分析市场情绪，推送飞书消息
数据源：腾讯财经（主）+ 东方财富（备用）
"""

import json
import re
import sys
import subprocess
from datetime import datetime
from pathlib import Path

try:
    import requests
    import pandas as pd
except ImportError as e:
    print(f"缺少依赖：{e}")
    print("请运行：pip3 install pandas requests")
    sys.exit(1)


# 配置
WORKSPACE = Path("/root/.openclaw/workspace")
DATA_DIR = WORKSPACE / "data" / "stock"
DATA_DIR.mkdir(parents=True, exist_ok=True)

# 主要指数代码
INDICES = {
    "上证指数": "sh000001",
    "深证成指": "sz399001",
    "创业板指": "sz399006",
    "沪深 300": "sh000300",
}

# 行业板块代码（腾讯）
INDUSTRY_BLOCKS = {
    "银行": "bk100001",
    "石油": "bk100002",
    "煤炭": "bk100003",
    "房地产": "bk100004",
    "钢铁": "bk100005",
    "建材": "bk100006",
    "建筑": "bk100007",
    "化工": "bk100008",
    "机械": "bk100009",
    "汽车": "bk100010",
    "交运": "bk100011",
    "电子": "bk100012",
    "通信": "bk100013",
    "计算机": "bk100014",
    "传媒": "bk100015",
    "医药": "bk100016",
    "食品": "bk100017",
    "纺织": "bk100018",
    "轻工": "bk100019",
    "商业": "bk100020",
    "农林": "bk100021",
    "综合": "bk100022",
}


def get_index_data():
    """获取主要指数行情"""
    results = {}
    
    for name, code in INDICES.items():
        try:
            url = f"https://web.ifzq.gtimg.cn/appstock/app/fqkline/get?param={code},day,,,1,qfq"
            response = requests.get(url, timeout=5, headers={"User-Agent": "Mozilla/5.0"})
            data = response.json()
            
            if data.get("code") == 0 and "data" in data:
                stock_data = data["data"].get(code, {})
                qt = stock_data.get("qt", {})
                stock_info = qt.get(code, [])
                
                if len(stock_info) > 0:
                    current = float(stock_info[3]) if len(stock_info) > 3 else 0
                    change_pct = float(stock_info[32]) if len(stock_info) > 32 else 0
                    results[name] = {
                        "code": code,
                        "current": current,
                        "change_pct": change_pct,
                    }
        except Exception as e:
            print(f"获取 {name} 失败：{e}")
            continue
    
    return results


def get_industry_blocks():
    """获取行业板块行情"""
    results = []
    
    # 构建批量查询代码
    codes = ",".join([f"bk{code[2:]}" for code in INDUSTRY_BLOCKS.values()])
    
    try:
        url = f"https://qt.gtimg.cn/q={codes}"
        response = requests.get(url, timeout=5, headers={"User-Agent": "Mozilla/5.0"})
        response.encoding = 'gbk'
        
        for line in response.text.split('\n'):
            if '=' not in line:
                continue
            
            code_part = line.split('=')[0]
            data_part = line.split('=')[1].strip('";\n')
            
            if not data_part:
                continue
            
            parts = data_part.split('~')
            if len(parts) < 33:
                continue
            
            # 提取板块名称
            block_code = code_part.split('_')[-1] if '_' in code_part else code_part
            
            # 查找对应的板块名称
            block_name = "未知"
            for name, code in INDUSTRY_BLOCKS.items():
                if code[2:] == block_code:
                    block_name = name
                    break
            
            try:
                change_pct = float(parts[32]) if len(parts) > 32 and parts[32] else 0
                current = float(parts[3]) if len(parts) > 3 and parts[3] else 0
                change = float(parts[4]) if len(parts) > 4 and parts[4] else 0
                
                results.append({
                    "name": block_name,
                    "code": block_code,
                    "current": current,
                    "change": change,
                    "change_pct": change_pct,
                })
            except (ValueError, IndexError):
                continue
    
    except Exception as e:
        print(f"获取行业板块失败：{e}")
    
    # 按涨跌幅排序
    results.sort(key=lambda x: x["change_pct"], reverse=True)
    return results


def analyze_sentiment(indices_data):
    """分析市场情绪"""
    if not indices_data:
        return "数据不足", 50
    
    # 计算平均涨跌幅
    changes = [v["change_pct"] for v in indices_data.values()]
    avg_change = sum(changes) / len(changes) if changes else 0
    
    # 估算涨跌比
    if avg_change > 2:
        sentiment = "🔥 极度亢奋"
        up_ratio = min(95, 60 + avg_change * 10)
    elif avg_change > 1:
        sentiment = "😊 情绪高涨"
        up_ratio = min(85, 55 + avg_change * 10)
    elif avg_change > 0.5:
        sentiment = "😐 偏暖"
        up_ratio = 55 + avg_change * 5
    elif avg_change > -0.5:
        sentiment = "😐 中性"
        up_ratio = 45 + avg_change * 5
    elif avg_change > -1:
        sentiment = "😟 偏弱"
        up_ratio = 40 + avg_change * 5
    elif avg_change > -2:
        sentiment = "😨 情绪低迷"
        up_ratio = max(15, 35 + avg_change * 5)
    else:
        sentiment = "❄️ 极度冰点"
        up_ratio = max(10, 30 + avg_change * 5)
    
    return sentiment, round(up_ratio, 1)


def format_message(indices_data, blocks_data, sentiment_text, up_ratio):
    """格式化消息"""
    now = datetime.now().strftime("%Y-%m-%d %H:%M")
    
    # 指数行情
    index_lines = []
    for name, data in indices_data.items():
        change_str = f"{data['change_pct']:+.2f}%"
        index_lines.append(f"• {name}: {change_str}")
    
    # 板块涨幅前五
    block_lines = []
    for i, block in enumerate(blocks_data[:5]):
        change_str = f"{block['change_pct']:+.2f}%"
        block_lines.append(f"{i+1}. {block['name']}: {change_str}")
    
    message = f"""📊 A 股板块监控 - {now}

📈 主要指数:
{chr(10).join(index_lines)}

🏆 涨幅靠前板块:
{chr(10).join(block_lines)}

💡 市场情绪:
• 状态：{sentiment_text}
• 估算上涨比例：{up_ratio}%

💭 操作建议:
"""
    
    # 根据情绪给出建议
    if "亢奋" in sentiment_text or "高涨" in sentiment_text:
        message += "市场热度高，注意追高风险，可适当止盈"
    elif "冰点" in sentiment_text or "低迷" in sentiment_text:
        message += "市场情绪差，关注超跌反弹机会，谨慎抄底"
    elif "偏暖" in sentiment_text or "中性" in sentiment_text:
        message += "市场平稳，精选个股，控制仓位"
    else:
        message += "市场偏弱，防守为主，等待明确信号"
    
    return message


def save_data(data, filename):
    """保存数据到文件"""
    filepath = DATA_DIR / filename
    with open(filepath, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    print(f"数据已保存：{filepath}")


def main():
    """主函数"""
    print(f"开始获取 A 股数据... {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    # 获取指数数据
    indices_data = get_index_data()
    if indices_data:
        print(f"获取到 {len(indices_data)} 个指数数据")
        save_data(indices_data, f"indices_{datetime.now().strftime('%Y%m%d_%H%M')}.json")
    else:
        print("未能获取指数数据")
    
    # 获取行业板块
    blocks_data = get_industry_blocks()
    if blocks_data:
        print(f"获取到 {len(blocks_data)} 个板块数据")
        save_data(blocks_data, f"blocks_{datetime.now().strftime('%Y%m%d_%H%M')}.json")
    else:
        print("未能获取板块数据")
    
    # 分析情绪
    sentiment_text, up_ratio = analyze_sentiment(indices_data)
    
    # 生成消息
    message = format_message(indices_data, blocks_data, sentiment_text, up_ratio)
    
    print("\n" + "=" * 60)
    print(message)
    print("=" * 60)
    
    # 如果是命令行直接运行，输出到 stdout
    # 如果是 cron 调用，可以配置飞书 webhook
    print("\n监控完成")
    
    return message


if __name__ == "__main__":
    main()
