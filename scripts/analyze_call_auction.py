#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
分析集合竞价数据 - 筛选资金流入板块和强势股
"""

import sys
import json
from pathlib import Path
from datetime import datetime

sys.path.insert(0, '..')
from config import config


def analyze_call_auction_blocks(blocks_data):
    """
    分析集合竞价板块，返回资金流入前 5 的板块
    
    参数:
        blocks_data: 板块数据列表
    
    返回:
        top_blocks: 资金流入前 5 的板块列表
    """
    if not blocks_data:
        return []
    
    # 按资金流入评分排序（已在 fetch 中排序）
    # 选择前 5 个板块
    top_blocks = blocks_data[:5]
    
    print(f"\n📊 集合竞价资金流入前 5 板块:")
    print("-" * 60)
    for i, block in enumerate(top_blocks, 1):
        print(f"{i}. {block['name']}: {block['change_pct']:+.2f}% | 成交：{block['turnover']/100000000:.2f}亿")
    print("-" * 60)
    
    return top_blocks


def select_call_auction_stocks(stocks, top_n=10):
    """
    从股票池中筛选资金买入意愿强烈的股票
    
    参数:
        stocks: 股票列表
        top_n: 返回数量 (5-10 只)
    
    返回:
        selected_stocks: 筛选后的股票列表
    """
    if not stocks:
        return []
    
    print(f"\n🔍 开始筛选资金买入意愿强烈的股票...")
    
    # 第一步：基础筛选
    filtered = []
    filter_stats = {
        'change_pct': 0,
        'volume': 0,
        'turnover': 0,
        'buy_willingness': 0
    }
    
    for stock in stocks:
        change_pct = stock.get('change_pct', 0)
        volume = stock.get('volume', 0)
        turnover = stock.get('turnover', 0)
        buy_willingness = stock.get('buy_willingness', 0)
        
        # 集合竞价涨幅要求：2%-9%（排除涨停和弱势）
        if change_pct < 2.0:
            filter_stats['change_pct'] += 1
            continue
        
        if change_pct > 9.5:
            filter_stats['change_pct'] += 1
            continue
        
        # 成交量要求：>5000 手
        if volume < 5000:
            filter_stats['volume'] += 1
            continue
        
        # 成交额要求：>500 万
        if turnover < 5000000:
            filter_stats['turnover'] += 1
            continue
        
        # 买入意愿评分要求
        if buy_willingness < 1000000:
            filter_stats['buy_willingness'] += 1
            continue
        
        filtered.append(stock)
    
    print(f"  基础筛选后剩余：{len(filtered)} 只")
    print(f"  筛选统计：涨幅{filter_stats['change_pct']} | 成交量{filter_stats['volume']} | "
          f"成交额{filter_stats['turnover']} | 意愿{filter_stats['buy_willingness']}")
    
    # 第二步：按买入意愿评分排序
    sorted_stocks = sorted(
        filtered,
        key=lambda x: x.get('buy_willingness', 0),
        reverse=True
    )
    
    # 第三步：去重（同一板块最多选 2 只）
    final_stocks = []
    block_count = {}
    
    for stock in sorted_stocks:
        block_name = stock.get('block_name', 'unknown')
        
        # 每个板块最多选 2 只
        if block_count.get(block_name, 0) >= 2:
            continue
        
        final_stocks.append(stock)
        block_count[block_name] = block_count.get(block_name, 0) + 1
        
        if len(final_stocks) >= top_n:
            break
    
    print(f"  去重后最终：{len(final_stocks)} 只")
    
    return final_stocks


def calculate_call_auction_score(stock):
    """
    计算集合竞价综合得分
    
    评分维度:
    - 涨幅得分 (30%)
    - 成交量得分 (25%)
    - 成交额得分 (25%)
    - 买入意愿得分 (20%)
    """
    change_pct = stock.get('change_pct', 0)
    volume = stock.get('volume', 0)
    turnover = stock.get('turnover', 0)
    buy_willingness = stock.get('buy_willingness', 0)
    
    # 涨幅得分 (0-100) - 3%-7% 最佳
    if 3 <= change_pct <= 7:
        change_score = 100
    elif 2 <= change_pct < 3:
        change_score = 60 + (change_pct - 2) * 40
    elif 7 < change_pct <= 9:
        change_score = 100 - (change_pct - 7) * 25
    else:
        change_score = 30
    
    # 成交量得分 (0-100)
    volume_score = min(100, (volume / 50000) * 100)
    
    # 成交额得分 (0-100)
    turnover_score = min(100, (turnover / 50000000) * 100)
    
    # 买入意愿得分 (0-100)
    buy_score = min(100, (buy_willingness / 100000000) * 100)
    
    # 综合得分
    total_score = (
        change_score * 0.30 +
        volume_score * 0.25 +
        turnover_score * 0.25 +
        buy_score * 0.20
    )
    
    return round(total_score, 2)


def load_latest_call_auction_data():
    """加载最新的集合竞价数据"""
    data_dir = Path("data/blocks")
    
    # 查找最新的集合竞价文件
    files = list(data_dir.glob("call_auction_*.json"))
    if not files:
        print("❌ 未找到集合竞价数据文件")
        return None
    
    latest_file = max(files, key=lambda x: x.stat().st_mtime)
    
    print(f"📁 加载数据：{latest_file}")
    
    with open(latest_file, 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    return data


def save_call_auction_analysis(top_blocks, selected_stocks):
    """保存集合竞价分析结果"""
    data_dir = Path("data")
    data_dir.mkdir(parents=True, exist_ok=True)
    
    timestamp = datetime.now().strftime('%Y%m%d_%H%M')
    filepath = data_dir / f"call_auction_analysis_{timestamp}.json"
    
    result = {
        "timestamp": datetime.now().isoformat(),
        "top_blocks": top_blocks,
        "selected_stocks": selected_stocks,
        "summary": {
            "block_count": len(top_blocks),
            "stock_count": len(selected_stocks)
        }
    }
    
    with open(filepath, 'w', encoding='utf-8') as f:
        json.dump(result, f, ensure_ascii=False, indent=2)
    
    print(f"✅ 分析结果已保存：{filepath}")
    return filepath


if __name__ == "__main__":
    print("=" * 60)
    print("A 股集合竞价分析工具")
    print("=" * 60)
    
    # 加载数据
    blocks_data = load_latest_call_auction_data()
    
    if blocks_data:
        # 分析板块
        top_blocks = analyze_call_auction_blocks(blocks_data)
        
        # 筛选股票（假设 stocks 已从 fetch_call_auction.py 获取）
        # 这里需要加载股票数据
        stocks_dir = Path("data/stocks")
        stocks_files = list(stocks_dir.glob("call_auction_*.json"))
        
        if stocks_files:
            latest_stocks_file = max(stocks_files, key=lambda x: x.stat().st_mtime)
            with open(latest_stocks_file, 'r', encoding='utf-8') as f:
                stocks = json.load(f)
            
            # 筛选股票
            selected_stocks = select_call_auction_stocks(stocks, top_n=10)
            
            # 保存分析结果
            save_call_auction_analysis(top_blocks, selected_stocks)
            
            # 显示结果
            if selected_stocks:
                print("\n🔥 资金买入意愿强烈股票 TOP 10:")
                print("-" * 70)
                for i, stock in enumerate(selected_stocks, 1):
                    score = calculate_call_auction_score(stock)
                    print(f"{i}. {stock['name']} ({stock['code']}): {stock['change_pct']:+.2f}% | "
                          f"{stock['block_name']} | 得分：{score}")
                print("-" * 70)
        else:
            print("❌ 未找到股票数据，请先运行 fetch_call_auction.py")
    else:
        print("❌ 未找到板块数据，请先运行 fetch_call_auction.py")
