#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
获取板块成分股数据 - AkShare 版本
使用 AkShare 库获取 A 股板块成分股
"""

import akshare as ak
import pandas as pd
import json
from pathlib import Path
from datetime import datetime
import time


def fetch_stocks_in_block(block_name):
    """使用 AkShare 获取板块成分股"""
    try:
        print(f"  [AkShare] 获取 {block_name} 成分股...")
        
        # 获取板块成分股
        df = ak.stock_board_industry_cons_em(symbol=block_name)
        
        if df is None or len(df) == 0:
            print(f"    ⚠️ [AkShare] 获取失败：返回为空")
            return None
        
        stocks = []
        for _, row in df.iterrows():
            try:
                stock = {
                    "code": row.get("代码", ""),
                    "name": row.get("名称", ""),
                    "price": float(row.get("最新价", 0)),
                    "change_pct": float(row.get("涨跌幅", 0)),
                    "change": float(row.get("涨跌额", 0)),
                    "volume": float(row.get("成交量", 0)) * 100 if "成交量" in row else 0,  # 手转股
                    "turnover": float(row.get("成交额", 0)) if "成交额" in row else 0,
                    "market_cap": float(row.get("总市值", 0)) / 100000000 if "总市值" in row else 0,  # 元转亿
                    "pe_ratio": float(row.get("市盈率 - 动态", 0)) if "市盈率 - 动态" in row else None,
                    "pb_ratio": float(row.get("市净率", 0)) if "市净率" in row else None,
                    "timestamp": datetime.now().isoformat()
                }
                stocks.append(stock)
            except Exception as e:
                continue
        
        if len(stocks) >= 5:
            print(f"    ✅ [AkShare] 获取到 {len(stocks)} 只股票")
            return stocks
        else:
            print(f"    ⚠️ [AkShare] 数据不足 ({len(stocks)} 只)")
            return None
            
    except Exception as e:
        print(f"    ❌ [AkShare] 获取失败：{e}")
        return None


def fetch_stocks_in_blocks(blocks, top_n=10):
    """获取多个板块的成分股"""
    print(f"\n正在获取 {len(blocks[:top_n])} 个板块的成分股...")
    print("=" * 60)
    
    all_stocks = []
    
    for i, block in enumerate(blocks[:top_n]):
        print(f"\n[{i+1}/{top_n}] 板块：{block['name']} ({block['change_pct']:+.2f}%)")
        print("-" * 40)
        
        block_name = block.get('name', '')
        stocks = fetch_stocks_in_block(block_name)
        
        if stocks:
            for stock in stocks:
                stock['block_name'] = block_name
                stock['block_change_pct'] = block['change_pct']
            all_stocks.extend(stocks)
        
        # 避免请求过快
        time.sleep(0.5)
    
    print("\n" + "=" * 60)
    print(f"总共获取到 {len(all_stocks)} 只股票")
    
    # 保存数据
    if all_stocks:
        save_stocks(all_stocks)
    
    return all_stocks


def save_stocks(stocks):
    """保存股票数据"""
    data_dir = Path("data/stocks")
    data_dir.mkdir(parents=True, exist_ok=True)
    
    timestamp = datetime.now().strftime('%Y%m%d_%H%M')
    filepath = data_dir / f"stocks_{timestamp}.json"
    
    with open(filepath, 'w', encoding='utf-8') as f:
        json.dump(stocks, f, ensure_ascii=False, indent=2)
    
    print(f"✅ 股票数据已保存：{filepath}")


if __name__ == "__main__":
    print("=" * 60)
    print("A 股板块成分股获取工具 - AkShare 版本")
    print("=" * 60)
    
    # 测试：获取白酒板块成分股
    test_blocks = [
        {"name": "白酒", "change_pct": 1.5},
        {"name": "半导体", "change_pct": 2.3},
        {"name": "新能源", "change_pct": 1.8},
    ]
    
    stocks = fetch_stocks_in_blocks(test_blocks, top_n=3)
    
    if stocks:
        print(f"\n📊 获取到的股票示例:")
        for s in stocks[:5]:
            print(f"  {s['name']} ({s['code']}): {s['price']}元, {s['change_pct']:+.2f}%")
