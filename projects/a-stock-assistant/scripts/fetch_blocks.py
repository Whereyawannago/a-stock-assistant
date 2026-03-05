#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
获取板块数据 - 使用 agent-browser 获取腾讯财经数据
"""

import subprocess
import json
import re
from pathlib import Path
from datetime import datetime


def fetch_industry_blocks():
    """获取行业板块数据"""
    try:
        # 1. 打开页面
        print("正在打开腾讯财经页面...")
        subprocess.run(
            ["agent-browser", "open", "https://stockapp.finance.qq.com/mstats/?id=stats_index"],
            capture_output=True, timeout=15
        )
        
        # 2. 点击行业链接
        print("正在点击行业链接...")
        subprocess.run(
            ["agent-browser", "click", "@e13"],
            capture_output=True, timeout=10
        )
        
        # 3. 等待加载
        import time
        time.sleep(2)
        
        # 4. 获取页面文本
        print("正在获取数据...")
        result = subprocess.run(
            ["agent-browser", "eval", "document.body.innerText"],
            capture_output=True, text=True, timeout=10
        )
        
        text = result.stdout.strip().strip('"')
        
        # 5. 解析数据
        blocks = parse_blocks(text)
        
        # 6. 保存数据
        save_blocks(blocks)
        
        return blocks
        
    except Exception as e:
        print(f"获取板块数据失败：{e}")
        return []


def parse_blocks(text):
    """解析板块数据"""
    blocks = []
    lines = text.split('\\n')
    
    i = 0
    while i < len(lines):
        line = lines[i].strip()
        
        # 查找板块代码行（018 开头的 8 位数字）
        if re.match(r'^018\d{5}$', line):
            code = line
            
            # 确保有足够的行
            if i + 6 < len(lines):
                try:
                    name = lines[i + 1].strip()
                    price_str = lines[i + 2].strip()
                    change_str = lines[i + 3].strip()
                    
                    # 验证是否是有效的涨跌幅（包含%）
                    if '%' in change_str:
                        # 解析涨跌幅
                        change_pct = float(change_str.replace('%', '').replace('+', ''))
                        
                        # 解析价格
                        price = float(price_str.replace(',', ''))
                        
                        blocks.append({
                            "code": code,
                            "name": name,
                            "price": price,
                            "change_pct": change_pct,
                            "timestamp": datetime.now().isoformat()
                        })
                except (ValueError, IndexError) as e:
                    pass
        i += 1
    
    # 按涨跌幅排序
    blocks.sort(key=lambda x: x["change_pct"], reverse=True)
    return blocks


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
    print("A 股板块数据获取工具")
    print("=" * 60)
    
    blocks = fetch_industry_blocks()
    
    print(f"\n📊 获取到 {len(blocks)} 个板块")
    
    if blocks:
        print("\n🏆 涨幅前 10 板块:")
        print("-" * 50)
        for i, b in enumerate(blocks[:10], 1):
            print(f"{i}. {b['name']}: {b['change_pct']:+.2f}%")
        print("-" * 50)
    else:
        print("❌ 未能获取板块数据")
