#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
分析板块和筛选股票 - 完整版本
"""

import sys
sys.path.insert(0, '..')
from config import config

# 导入短线策略
try:
    from strategies.shortline_strategy import ShortLineStrategy
    SHORTLINE_ENABLED = True
except Exception as e:
    print(f"⚠️ 短线策略加载失败：{e}")
    SHORTLINE_ENABLED = False


def analyze_blocks(blocks_data):
    """分析板块，返回激进型和稳健型板块列表"""
    
    # 激进型：涨幅前 N
    aggressive = blocks_data[:config.AGGRESSIVE_BLOCK_TOP]
    
    # 稳健型：涨幅适中（5-10 名），排除大起大落
    conservative = blocks_data[5:5+config.CONSERVATIVE_BLOCK_TOP]
    
    return aggressive, conservative


def select_stocks(stocks, strategy="aggressive", top_n=5):
    """
    从股票池中筛选股票
    
    参数:
        stocks: 股票列表
        strategy: 策略类型 (aggressive/conservative)
        top_n: 返回数量
    
    返回:
        筛选后的股票列表
    """
    
    print(f"\n开始 {strategy} 型策略筛选...")
    
    # 第一步：应用基础筛选条件
    filtered = []
    filter_stats = {
        'pe': 0,
        'market_cap': 0,
        'volume_ratio': 0,
        'ma_trend': 0,
        'change_pct': 0,
        'volume': 0,
        'turnover': 0
    }
    
    for stock in stocks:
        change_pct = stock.get('change_pct', 0)
        volume = stock.get('volume', 0)
        turnover = stock.get('turnover', 0)
        
        # 检查涨幅
        if change_pct < config.MIN_CHANGE_PCT:
            filter_stats['change_pct'] += 1
            continue
        if change_pct > config.MAX_CHANGE_PCT:
            filter_stats['change_pct'] += 1
            continue
        
        # 检查成交量
        if volume < config.MIN_VOLUME:
            filter_stats['volume'] += 1
            continue
        
        # 检查成交额
        if turnover < config.MIN_TURNOVER:
            filter_stats['turnover'] += 1
            continue
        
        # 检查市盈率（新增）
        pe = stock.get('pe_ratio')
        if pe is not None:
            if pe < config.MIN_PE or pe > config.MAX_PE:
                filter_stats['pe'] += 1
                continue
        
        # 检查市值（新增）
        market_cap = stock.get('market_cap')
        if market_cap is not None:
            if market_cap < config.MIN_MARKET_CAP or market_cap > config.MAX_MARKET_CAP:
                filter_stats['market_cap'] += 1
                continue
        
        # 检查成交量放大（新增）
        volume_ratio = stock.get('volume_ratio')
        if volume_ratio is not None:
            if volume_ratio < config.MIN_VOLUME_RATIO:
                filter_stats['volume_ratio'] += 1
                continue
        
        # 检查均线趋势（新增）
        if config.REQUIRE_MA_UPTREND:
            ma_trend = stock.get('ma_trend')
            if ma_trend is not None and ma_trend < 0:
                filter_stats['ma_trend'] += 1
                continue
        
        filtered.append(stock)
    
    print(f"  基础筛选后剩余：{len(filtered)} 只")
    if len(filter_stats) > 0:
        print(f"  筛选统计：涨幅{filter_stats.get('change_pct',0)} | 成交量{filter_stats.get('volume',0)} | "
              f"成交额{filter_stats.get('turnover',0)} | PE{filter_stats.get('pe',0)} | "
              f"市值{filter_stats.get('market_cap',0)} | 量比{filter_stats.get('volume_ratio',0)} | "
              f"均线{filter_stats.get('ma_trend',0)}")
    
    # 第二步：根据策略排序
    if strategy == "aggressive":
        # 激进型：优先选择涨幅大的
        sorted_stocks = sorted(
            filtered,
            key=lambda x: (
                x.get('change_pct', 0),  # 涨幅
                x.get('turnover', 0),    # 成交额
            ),
            reverse=True
        )
        print(f"  激进型排序完成")
        
    else:
        # 稳健型：选择涨幅适中 + 成交额大 + 波动小
        def conservative_score(stock):
            change = stock.get('change_pct', 0)
            # 理想涨幅 2-5%
            if 2 <= change <= 5:
                change_score = 100
            elif 1 <= change < 2 or 5 < change <= 7:
                change_score = 50
            else:
                change_score = 0
            
            turnover = stock.get('turnover', 0)
            volume = stock.get('volume', 0)
            
            return change_score + (turnover / 10000000) + (volume / 10000)
        
        sorted_stocks = sorted(
            filtered,
            key=conservative_score,
            reverse=True
        )
        print(f"  稳健型评分完成")
    
    # 第三步：去重（同一板块只选 1-2 只）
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


def calculate_stock_score(stock, strategy="aggressive"):
    """
    计算个股综合得分（多因子评分系统）
    
    评分维度:
    - 涨幅得分 (25%)
    - 成交量得分 (20%)
    - 成交额得分 (20%)
    - 板块强度得分 (15%)
    - 估值得分 (10%)
    - 趋势得分 (10%)
    """
    
    change_pct = stock.get('change_pct', 0)
    volume = stock.get('volume', 0)
    turnover = stock.get('turnover', 0)
    block_change = stock.get('block_change_pct', 0)
    pe_ratio = stock.get('pe_ratio')
    volume_ratio = stock.get('volume_ratio', 1)
    ma_trend = stock.get('ma_trend', 0)
    
    # 涨幅得分 (0-100)
    if strategy == "aggressive":
        # 激进型：涨幅越大越好
        change_score = min(100, change_pct * 10)
    else:
        # 稳健型：2-5% 最佳
        if 2 <= change_pct <= 5:
            change_score = 100
        elif 1 <= change_pct < 2:
            change_score = 60 + (change_pct - 1) * 40
        elif 5 < change_pct <= 7:
            change_score = 60 - (change_pct - 5) * 30
        else:
            change_score = 30
    
    # 成交量得分 (0-100)
    volume_score = min(100, (volume / 1000000) * 100)
    
    # 成交额得分 (0-100)
    turnover_score = min(100, (turnover / 100000000) * 100)
    
    # 板块强度得分 (0-100)
    block_score = min(100, block_change * 10)
    
    # 估值得分 (0-100) - 新增
    if pe_ratio is not None and pe_ratio > 0:
        # PE 在 10-30 之间最佳
        if 10 <= pe_ratio <= 30:
            pe_score = 100
        elif pe_ratio < 10:
            pe_score = 80
        elif 30 < pe_ratio <= 50:
            pe_score = 60
        elif 50 < pe_ratio <= 80:
            pe_score = 40
        else:
            pe_score = 20
    else:
        pe_score = 50  # 无数据给平均分
    
    # 趋势得分 (0-100) - 新增
    # 成交量放大 + 均线多头
    trend_score = 50  # 基础分
    if volume_ratio is not None and volume_ratio > 1.5:
        trend_score += 25
    if ma_trend is not None and ma_trend > 0:
        trend_score += 25
    trend_score = min(100, trend_score)
    
    # 综合得分
    total_score = (
        change_score * 0.25 +
        volume_score * 0.20 +
        turnover_score * 0.20 +
        block_score * 0.15 +
        pe_score * 0.10 +
        trend_score * 0.10
    )
    
    return round(total_score, 2)


def select_shortline_stocks(stocks, yesterday_stocks=None, top_n=10):
    """
    使用短线策略筛选股票
    
    策略要点:
    1. 首板不看，二板留意
    2. 主做 2-3、3-4 连板，关注高位风向标
    3. 一字板不做，重点做爆量后的弱转强
    4. 精通市场凹字板，弱转强的把握
    5. 只做模式内交易
    
    参数:
        stocks: 今日股票列表
        yesterday_stocks: 昨日股票列表
        top_n: 返回数量
    
    返回:
        selected_stocks: 筛选后的股票列表
    """
    if not SHORTLINE_ENABLED:
        print("⚠️ 短线策略未启用，返回空列表")
        return []
    
    print(f"\n🔥 开始短线策略筛选...")
    
    # 创建策略实例
    strategy = ShortLineStrategy()
    
    # 加载昨日数据
    if yesterday_stocks is None:
        from strategies.shortline_strategy import load_yesterday_data
        yesterday_stocks = load_yesterday_data()
        if yesterday_stocks:
            print(f"  ✅ 加载昨日数据：{len(yesterday_stocks)} 只股票")
        else:
            print(f"  ⚠️ 未找到昨日数据，部分判断可能不准确")
    
    # 筛选股票
    selected = strategy.select_stocks(stocks, yesterday_stocks)
    
    print(f"  短线策略筛选后：{len(selected)} 只")
    
    # 显示筛选统计
    if selected:
        board_counts = {}
        weak_strong_count = 0
        aizi_count = 0
        
        for stock in selected:
            bc = stock.get('board_count', 1)
            board_counts[bc] = board_counts.get(bc, 0) + 1
            
            if stock.get('is_weak_to_strong', False):
                weak_strong_count += 1
            if stock.get('is_aizi_pattern', False):
                aizi_count += 1
        
        print(f"  连板分布：{board_counts}")
        print(f"  弱转强：{weak_strong_count} 只")
        print(f"  凹字板：{aizi_count} 只")
    
    # 返回前 N 只
    return selected[:top_n]


if __name__ == "__main__":
    # 测试
    import json
    from pathlib import Path
    
    print("=" * 60)
    print("股票筛选策略测试")
    print("=" * 60)
    
    # 加载测试数据
    stocks_file = Path("data/stocks/stocks_20260303.json")
    if stocks_file.exists():
        with open(stocks_file, 'r', encoding='utf-8') as f:
            stocks = json.load(f)
        
        print(f"\n加载到 {len(stocks)} 只股票")
        
        # 测试激进型
        aggressive = select_stocks(stocks, strategy="aggressive", top_n=5)
        print(f"\n🚀 激进型推荐:")
        for i, s in enumerate(aggressive, 1):
            score = calculate_stock_score(s, "aggressive")
            print(f"{i}. {s['name']} ({s['code']}): {s['change_pct']:+.2f}% - 得分：{score}")
        
        # 测试稳健型
        conservative = select_stocks(stocks, strategy="conservative", top_n=5)
        print(f"\n🛡️ 稳健型推荐:")
        for i, s in enumerate(conservative, 1):
            score = calculate_stock_score(s, "conservative")
            print(f"{i}. {s['name']} ({s['code']}): {s['change_pct']:+.2f}% - 得分：{score}")
        
        # 测试短线策略
        if SHORTLINE_ENABLED:
            print(f"\n🔥 短线策略推荐:")
            shortline = select_shortline_stocks(stocks, top_n=10)
            for i, s in enumerate(shortline, 1):
                score = ShortLineStrategy().calculate_score(s)
                board = s.get('board_count', 1)
                weak = "弱转强" if s.get('is_weak_to_strong') else ""
                aizi = "凹字板" if s.get('is_aizi_pattern') else ""
                tags = " | ".join(filter(None, [weak, aizi]))
                print(f"{i}. {s['name']} ({s['code']}): {s['change_pct']:+.2f}% | {board}连板 | 得分：{score} {tags}")
    else:
        print("❌ 请先运行 fetch_stocks.py 获取股票数据")
