#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试 AKShare 数据源
"""

import akshare as ak
import pandas as pd

print("=" * 60)
print("AKShare 数据源测试")
print("=" * 60)
print(f"AKShare 版本：{ak.__version__}\n")

# 测试 1: 获取 A 股实时行情
print("1️⃣  测试：A 股实时行情")
print("-" * 40)
try:
    df = ak.stock_zh_a_spot_em()
    print(f"✅ 获取到 {len(df)} 只股票")
    print(f"列名：{df.columns.tolist()[:10]}")
    print("\n前 5 只股票:")
    print(df[['代码', '名称', '最新价', '涨跌幅', '成交量']].head())
except Exception as e:
    print(f"❌ 失败：{e}")

# 测试 2: 获取板块资金流向
print("\n\n2️⃣  测试：板块资金流向")
print("-" * 40)
try:
    df = ak.stock_sector_fund_flow_rank(indicator="5 日")
    print(f"✅ 获取到 {len(df)} 个板块")
    print(f"列名：{df.columns.tolist()}")
    print("\n前 10 大板块:")
    print(df[['板块', '涨跌幅', '流入资金', '流出资金', '净额']].head(10))
except Exception as e:
    print(f"❌ 失败：{e}")

# 测试 3: 获取行业板块
print("\n\n3️⃣  测试：行业板块")
print("-" * 40)
try:
    df = ak.stock_board_industry_name_em()
    print(f"✅ 获取到 {len(df)} 个行业板块")
    print(f"列名：{df.columns.tolist()}")
    print("\n前 10 个板块:")
    print(df.head(10))
except Exception as e:
    print(f"❌ 失败：{e}")

# 测试 4: 获取板块成分股
print("\n\n4️⃣  测试：板块成分股 (半导体)")
print("-" * 40)
try:
    df = ak.stock_board_industry_cons_em(symbol="半导体")
    print(f"✅ 获取到 {len(df)} 只成分股")
    print(f"列名：{df.columns.tolist()[:10]}")
    print("\n前 5 只成分股:")
    print(df[['代码', '名称', '最新价', '涨跌幅']].head())
except Exception as e:
    print(f"❌ 失败：{e}")

# 测试 5: 获取个股历史行情
print("\n\n5️⃣  测试：个股历史行情 (比亚迪)")
print("-" * 40)
try:
    df = ak.stock_zh_a_hist(symbol="002594", period="daily", start_date="20260201")
    print(f"✅ 获取到 {len(df)} 条记录")
    print(f"列名：{df.columns.tolist()}")
    print("\n最近 5 个交易日:")
    print(df[['日期', '收盘', '涨跌幅', '成交量', '成交额']].tail())
except Exception as e:
    print(f"❌ 失败：{e}")

print("\n" + "=" * 60)
print("测试完成")
print("=" * 60)
