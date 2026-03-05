#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
A 股板块实时监控脚本 - 腾讯财经版
功能：获取板块涨幅排行，分析市场情绪，推送飞书消息
数据源：腾讯财经 API
"""

import json
import re
import sys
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


def get_block_list():
    """获取板块列表（腾讯财经）"""
    # 腾讯财经板块行情 API
    url = "http://qt.gtimg.cn/q=block_sh000001:block_sh000002:block_sz399001:block_sz399002:block_sz399003:block_sz399004:block_sz399005:block_sz399006:block_sz399007:block_sz399008:block_sz399009:block_sz399010:block_sz399011:block_sz399012:block_sz399013:block_sz399014:block_sz399015:block_sz399016:block_sz399017:block_sz399018:block_sz399019:block_sz399020"
    
    try:
        response = requests.get(url, timeout=10)
        response.encoding = 'gbk'
        return response.text
    except Exception as e:
        print(f"获取板块列表失败：{e}")
        return None


def parse_block_data(raw_data):
    """解析板块数据"""
    blocks = []
    
    # 解析每行数据
    for line in raw_data.split('\n'):
        if not line.strip():
            continue
        
        # 提取数据部分
        match = re.search(r'="(.+)"', line)
        if not match:
            continue
        
        data_str = match.group(1)
        parts = data_str.split('~')
        
        if len(parts) >= 20:
            try:
                block = {
                    'name': parts[1],
                    'code': parts[2],
                    'current': float(parts[3]) if parts[3] else 0,
                    'change': float(parts[4]) if parts[4] else 0,
                    'change_pct': float(parts[32]) if len(parts) > 32 and parts[32] else 0,
                    'volume': int(parts[7]) if parts[7] else 0,
                    'turnover': float(parts[8]) if parts[8] else 0,
                }
                blocks.append(block)
            except (ValueError, IndexError) as e:
                continue
    
    return blocks


def get_industry_blocks():
    """获取行业板块（使用腾讯 API）"""
    # 主要行业板块代码
    industry_codes = [
        "block_sh000001", "block_sh000002",  # 上证指数相关
        "block_sz399001", "block_sz399002", "block_sz399003",  # 深证相关
        "block_sz399004", "block_sz399005", "block_sz399006",
        "block_sz399007", "block_sz399008", "block_sz399009",
        "block_sz399010", "block_sz399011", "block_sz399012",
        "block_sz399013", "block_sz399014", "block_sz399015",
        "block_sz399016", "block_sz399017", "block_sz399018",
        "block_sz399019", "block_sz399020",
    ]
    
    blocks = []
    
    for code in industry_codes:
        try:
            url = f"http://qt.gtimg.cn/q={code}"
            response = requests.get(url, timeout=5)
            response.encoding = 'gbk'
            data_str = response.text
            
            match = re.search(r'="(.+)"', data_str)
            if match:
                parts = match.group(1).split('~')
                if len(parts) >= 33:
                    block = {
                        'name': parts[1],
                        'code': parts[2],
                        'current': float(parts[3]) if parts[3] else 0,
                        'change': float(parts[4]) if parts[4] else 0,
                        'change_pct': float(parts[32]) if parts[32] else 0,
                    }
                    blocks.append(block)
        except Exception:
            continue
    
    return sorted(blocks, key=lambda x: x['change_pct'], reverse=True)


def get_market_sentiment():
    """获取市场情绪（涨跌家数）"""
    # 获取上证指数和深证成指
    indices = {
        'sh': 'http://qt.gtimg.cn/q=sh000001',
        'sz': 'http://qt.gtimg.cn/q=sz399001',
    }
    
    sentiment = {
        'sh_index': 0,
        'sz_index': 0,
        'up_ratio': 0,
    }
    
    for key, url in indices.items():
        try:
            response = requests.get(url, timeout=5)
            response.encoding = 'gbk'
            data_str = response.text
            
            match = re.search(r'="(.+)"', data_str)
            if match:
                parts = match.group(1).split('~')
                if len(parts) >= 33:
                    change_pct = float(parts[32]) if parts[32] else 0
                    sentiment[f'{key}_index'] = change_pct
        except Exception:
            continue
    
    # 估算涨跌比（简化版本）
    avg_index = (sentiment['sh_index'] + sentiment['sz_index']) / 2
    if avg_index > 1:
        sentiment['up_ratio'] = min(90, 50 + avg_index * 10)
    elif avg_index < -1:
        sentiment['up_ratio'] = max(10, 50 + avg_index * 10)
    else:
        sentiment['up_ratio'] = 50
    
    return sentiment


def analyze_sentiment(sentiment_data):
    """分析市场情绪"""
    if not sentiment_data:
        return "数据不足"
    
    up_ratio = sentiment_data.get("up_ratio", 50)
    sh_index = sentiment_data.get("sh_index", 0)
    sz_index = sentiment_data.get("sz_index", 0)
    
    avg_index = (sh_index + sz_index) / 2
    
    if avg_index > 2:
        return "🔥 极度亢奋"
    elif avg_index > 1:
        return "😊 情绪高涨"
    elif avg_index > 0.5:
        return "😐 偏暖"
    elif avg_index > -0.5:
        return "😐 中性"
    elif avg_index > -1:
        return "😟 偏弱"
    elif avg_index > -2:
        return "😨 情绪低迷"
    else:
        return "❄️ 极度冰点"


def format_message(top_blocks, sentiment):
    """格式化消息"""
    now = datetime.now().strftime("%Y-%m-%d %H:%M")
    
    # 板块表格
    block_lines = []
    for i, block in enumerate(top_blocks[:10]):
        name = block.get('name', '未知')
        change_pct = block.get('change_pct', 0)
        change_str = f"{change_pct:+.2f}%"
        block_lines.append(f"{i+1}. {name}: {change_str}")
    
    # 情绪分析
    sentiment_text = analyze_sentiment(sentiment)
    sh_index = sentiment.get("sh_index", 0) if sentiment else 0
    sz_index = sentiment.get("sz_index", 0) if sentiment else 0
    
    message = f"""📊 A 股板块监控 - {now}

🏆 今日涨幅靠前板块:
{chr(10).join(block_lines[:5])}

📈 市场情绪分析:
• 情绪状态：{sentiment_text}
• 上证指数：{sh_index:+.2f}%
• 深证成指：{sz_index:+.2f}%

💡 操作建议:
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
    if isinstance(data, list):
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
    elif isinstance(data, dict):
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
    print(f"数据已保存：{filepath}")


def main():
    """主函数"""
    print(f"开始获取 A 股板块数据... {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    # 获取行业板块
    blocks = get_industry_blocks()
    
    if blocks:
        save_data(blocks, f"blocks_{datetime.now().strftime('%Y%m%d_%H%M')}.json")
        print(f"获取到 {len(blocks)} 个板块数据")
    else:
        print("未能获取板块数据，请检查网络连接")
        sys.exit(1)
    
    # 获取市场情绪
    sentiment = get_market_sentiment()
    if sentiment:
        save_data(sentiment, f"sentiment_{datetime.now().strftime('%Y%m%d_%H%M')}.json")
    
    # 生成消息
    message = format_message(blocks, sentiment)
    print("\n" + "=" * 50)
    print(message)
    print("=" * 50)
    
    print("\n监控完成")


if __name__ == "__main__":
    main()
