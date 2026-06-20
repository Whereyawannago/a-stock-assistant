#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
获取板块数据 - AkShare 版本
使用 AkShare 库获取 A 股行业板块数据
"""

import akshare as ak
import pandas as pd
import json
from pathlib import Path
from datetime import datetime


def fetch_industry_blocks():
    """使用 AkShare 获取行业板块数据 - 带重试机制"""
    from config import config

    retry_times = getattr(config, 'AKSHARE_RETRY_TIMES', 3)

    for attempt in range(retry_times):
        try:
            print(f"正在使用 AkShare 获取行业板块数据... (尝试 {attempt+1}/{retry_times})")

            # 获取行业板块行情
            df = ak.stock_board_industry_name_em()

            if df is None or len(df) == 0:
                print("❌ 获取板块数据失败：返回为空")
                return []

            blocks = []
            for _, row in df.iterrows():
                try:
                    block = {
                        "code": row.get("板块代码", ""),
                        "name": row.get("板块名称", ""),
                        "price": float(row.get("板块指数", 0)),
                        "change_pct": float(row.get("涨跌幅", 0)),
                        "change": float(row.get("涨跌额", 0)),
                        "volume": float(row.get("成交量", 0)) if "成交量" in row else 0,
                        "turnover": float(row.get("成交额", 0)) if "成交额" in row else 0,
                        "timestamp": datetime.now().isoformat()
                    }
                    blocks.append(block)
                except Exception:
                    continue

            print(f"✅ 获取到 {len(blocks)} 个板块数据")

            # 保存数据
            if blocks:
                save_blocks(blocks)

            return blocks

        except Exception as e:
            print(f"⚠️ 第 {attempt+1} 次尝试失败：{e}")
            if attempt < retry_times - 1:
                import time
                time.sleep(2)
            else:
                print(f"❌ 获取板块数据失败，已重试 {retry_times} 次")
                return []

    return []


def save_blocks(blocks):
    """保存板块数据"""
    data_dir = Path("data/blocks")
    data_dir.mkdir(parents=True, exist_ok=True)

    timestamp = datetime.now().strftime('%Y%m%d')
    filepath = data_dir / f"blocks_{timestamp}.json"

    with open(filepath, 'w', encoding='utf-8') as f:
        json.dump(blocks, f, ensure_ascii=False, indent=2)

    print(f"✅ 板块数据已保存：{filepath}")


if __name__ == "__main__":
    print("=" * 60)
    print("A 股板块数据获取工具 - AkShare 版本")
    print("=" * 60)
    print()

    blocks = fetch_industry_blocks()

    if blocks:
        print(f"\n📊 涨幅前 10 板块:")
        print("-" * 60)
        sorted_blocks = sorted(blocks, key=lambda x: x['change_pct'], reverse=True)[:10]
        for i, b in enumerate(sorted_blocks, 1):
            print(f"{i:2d}. {b['name']:15s} {b['price']:10.2f} {b['change_pct']:+7.2f}%")
        print("-" * 60)
    else:
        print("❌ 未能获取板块数据")
