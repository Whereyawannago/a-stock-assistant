#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
获取板块数据 - 腾讯财经修复版本 v3
适配 2026-03-05 页面结构变更
"""

import subprocess
import json
import re
from pathlib import Path
from datetime import datetime
import time


def fetch_industry_blocks():
    """获取行业板块数据 - 修复版本"""
    try:
        # 1. 打开页面
        print("正在打开腾讯财经页面...")
        subprocess.run(
            ["agent-browser", "open", "https://stockapp.finance.qq.com/mstats/?id=stats_index"],
            capture_output=True, timeout=15
        )
        time.sleep(2)
        
        # 2. 获取页面快照查找正确的行业链接
        print("正在查找行业链接...")
        result = subprocess.run(
            ["agent-browser", "snapshot"],
            capture_output=True, text=True, timeout=10
        )
        
        # 解析快照查找行业链接的 ref
        industry_ref = None
        if result.stdout:
            # 查找包含"行业"的链接
            if 'link "行业"' in result.stdout:
                # 尝试 e12, e13, e14 等常见位置
                for ref in ["e12", "e13", "e14", "e15"]:
                    test_result = subprocess.run(
                        ["agent-browser", "click", f"@{ref}"],
                        capture_output=True, timeout=5
                    )
                    if test_result.returncode == 0:
                        print(f"  ✅ 找到行业链接：@{ref}")
                        industry_ref = ref
                        break
        
        # 如果没找到，尝试通过文本搜索
        if not industry_ref:
            print("  ⚠️ 未找到行业链接，尝试其他方式...")
            # 直接访问行业页面
            subprocess.run(
                ["agent-browser", "open", "https://stockapp.finance.qq.com/mstats/?id=hy_second"],
                capture_output=True, timeout=15
            )
            time.sleep(2)
        
        # 3. 等待加载
        print("等待页面加载...")
        time.sleep(3)
        
        # 4. 获取页面文本
        print("正在获取数据...")
        result = subprocess.run(
            ["agent-browser", "eval", "document.body.innerText"],
            capture_output=True, text=True, timeout=10
        )
        
        text = result.stdout.strip().strip('"')
        
        # 5. 使用新解析逻辑
        blocks = parse_blocks_v2(text)
        
        # 6. 保存数据
        if blocks:
            save_blocks(blocks)
        
        return blocks
        
    except Exception as e:
        print(f"获取板块数据失败：{e}")
        import traceback
        traceback.print_exc()
        return []


def parse_blocks_v2(text):
    """
    新版解析逻辑 - 适配多种格式
    
    支持的格式:
    1. 代码 + 名称 + 价格 + 涨跌幅 (旧版)
    2. 名称 + 价格 + 涨跌幅 (新版)
    3. 纯文本行格式
    """
    blocks = []
    lines = text.split('\\n')
    
    # 方法 1: 查找代码行 (018 开头)
    print(f"  方法 1: 查找代码行...")
    i = 0
    while i < len(lines):
        line = lines[i].strip()
        
        # 查找板块代码行（018 开头的 7-8 位数字）
        if re.match(r'^018\d{5,6}$', line):
            code = line
            
            if i + 6 < len(lines):
                try:
                    name = lines[i + 1].strip()
                    price_str = lines[i + 2].strip()
                    change_str = lines[i + 3].strip()
                    
                    if '%' in change_str and len(name) >= 2 and len(name) <= 20:
                        change_pct = float(change_str.replace('%', '').replace('+', ''))
                        price = float(price_str.replace(',', ''))
                        
                        if 0 < price < 1000000 and -20 < change_pct < 20:
                            blocks.append({
                                "code": code,
                                "name": name,
                                "price": price,
                                "change_pct": change_pct,
                                "timestamp": datetime.now().isoformat()
                            })
                except (ValueError, IndexError):
                    pass
        i += 1
    
    if blocks:
        print(f"    ✅ 解析到 {len(blocks)} 个板块 (代码格式)")
        return blocks
    
    # 方法 2: 查找包含%的行 (涨跌幅格式)
    print(f"  方法 2: 查找涨跌幅行...")
    for line in lines:
        line = line.strip()
        if '%' in line:
            # 尝试解析：名称 价格 涨跌幅%
            parts = line.split()
            if len(parts) >= 3:
                try:
                    # 查找包含%的部分
                    change_idx = -1
                    for idx, part in enumerate(parts):
                        if '%' in part:
                            change_idx = idx
                            break
                    
                    if change_idx > 0:
                        name = parts[0] if change_idx > 0 else parts[change_idx-2]
                        price_str = parts[change_idx-1] if change_idx > 0 else parts[0]
                        change_str = parts[change_idx]
                        
                        # 验证名称
                        if len(name) >= 2 and len(name) <= 20 and not name.isdigit():
                            change_pct = float(change_str.replace('%', '').replace('+', ''))
                            price = float(price_str.replace(',', ''))
                            
                            if 0 < price < 1000000 and -20 < change_pct < 20:
                                blocks.append({
                                    "code": f"018{len(blocks):05d}",
                                    "name": name,
                                    "price": price,
                                    "change_pct": change_pct,
                                    "timestamp": datetime.now().isoformat()
                                })
                except (ValueError, IndexError):
                    continue
    
    if blocks:
        print(f"    ✅ 解析到 {len(blocks)} 个板块 (涨跌幅格式)")
        return blocks
    
    # 方法 3: 使用正则表达式匹配
    print(f"  方法 3: 正则表达式匹配...")
    # 匹配模式：名称 + 数字 + 涨跌幅%
    pattern = r'([\u4e00-\u9fa5]{2,15})\s*([0-9,]+\.?[0-9]*)\s*([+-]?[0-9]+\.?[0-9]*)%'
    matches = re.findall(pattern, text)
    
    for match in matches:
        try:
            name, price_str, change_str = match
            price = float(price_str.replace(',', ''))
            change_pct = float(change_str)
            
            if 0 < price < 1000000 and -20 < change_pct < 20:
                blocks.append({
                    "code": f"018{len(blocks):05d}",
                    "name": name,
                    "price": price,
                    "change_pct": change_pct,
                    "timestamp": datetime.now().isoformat()
                })
        except (ValueError, IndexError):
            continue
    
    if blocks:
        print(f"    ✅ 解析到 {len(blocks)} 个板块 (正则匹配)")
        return blocks
    
    print(f"    ❌ 所有方法都失败了")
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
    print("A 股板块数据获取工具 - 修复版 v3")
    print("=" * 60)
    
    blocks = fetch_industry_blocks()
    
    print(f"\n📊 最终获取到 {len(blocks)} 个板块")
    
    if blocks:
        print("\n🏆 涨幅前 10 板块:")
        print("-" * 60)
        for i, b in enumerate(blocks[:10], 1):
            print(f"{i:2d}. {b['name']:15s} {b['price']:10.2f} {b['change_pct']:+7.2f}%")
        print("-" * 60)
    else:
        print("❌ 未能获取板块数据")
