#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
A 股选股系统 - 完整测试（包含个股筛选）
"""

import sys
import json
from pathlib import Path
from datetime import datetime

# 添加路径
sys.path.insert(0, str(Path(__file__).parent.parent))

# 导入模块
from scripts.fetch_blocks import fetch_industry_blocks
from scripts.fetch_stocks import fetch_stocks_in_blocks, load_stocks
from scripts.analyze import analyze_blocks, select_stocks
from scripts.report import generate_report, send_feishu_push, format_short_report


def main():
    """主函数"""
    print("=" * 60)
    print("A 股选股系统 - 完整测试")
    print("=" * 60)
    
    date = datetime.now().strftime("%Y-%m-%d")
    
    # 步骤 1: 获取板块数据
    print(f"\n📂 步骤 1: 获取板块数据...")
    blocks_file = Path("data/blocks/blocks_20260303.json")
    
    if blocks_file.exists():
        with open(blocks_file, 'r', encoding='utf-8') as f:
            blocks = json.load(f)
        print(f"✅ 加载到 {len(blocks)} 个板块")
    else:
        print("⚠️ 板块数据不存在，正在获取...")
        blocks = fetch_industry_blocks()
        if not blocks:
            print("❌ 获取板块数据失败")
            return False
    
    # 步骤 2: 获取个股数据
    print(f"\n📂 步骤 2: 获取板块成分股...")
    stocks_file = Path("data/stocks/stocks_20260303.json")
    
    if stocks_file.exists():
        with open(stocks_file, 'r', encoding='utf-8') as f:
            stocks = json.load(f)
        print(f"✅ 加载到 {len(stocks)} 只股票")
    else:
        print("⚠️ 股票数据不存在，正在获取...")
        stocks = fetch_stocks_in_blocks(blocks, top_n=5)
        if not stocks:
            print("❌ 获取股票数据失败")
            return False
    
    # 步骤 3: 分析板块
    print(f"\n📈 步骤 3: 分析板块...")
    aggressive_blocks, conservative_blocks = analyze_blocks(blocks)
    print(f"✅ 激进型板块：{len(aggressive_blocks)} 个")
    print(f"✅ 稳健型板块：{len(conservative_blocks)} 个")
    
    # 步骤 4: 筛选个股
    print(f"\n🎯 步骤 4: 筛选个股...")
    aggressive_stocks = select_stocks(stocks, strategy="aggressive", top_n=5)
    conservative_stocks = select_stocks(stocks, strategy="conservative", top_n=5)
    print(f"✅ 激进型推荐：{len(aggressive_stocks)} 只")
    print(f"✅ 稳健型推荐：{len(conservative_stocks)} 只")
    
    # 步骤 5: 生成报告
    print(f"\n📝 步骤 5: 生成报告...")
    report = generate_report(
        date=date,
        aggressive_blocks=aggressive_blocks,
        conservative_blocks=conservative_blocks,
        aggressive_stocks=aggressive_stocks,
        conservative_stocks=conservative_stocks
    )
    
    # 步骤 6: 创建推送任务
    print(f"\n📤 步骤 6: 创建推送任务...")
    if send_feishu_push(report):
        print("✅ 推送任务已创建")
    else:
        print("❌ 推送任务创建失败")
    
    # 显示简短报告
    print("\n" + "=" * 60)
    print("📊 选股结果速览")
    print("=" * 60)
    
    short_report = format_short_report(aggressive_stocks, conservative_stocks)
    print(short_report)
    
    print("\n" + "=" * 60)
    print("✅ 测试完成！")
    print("=" * 60)
    
    return True


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
