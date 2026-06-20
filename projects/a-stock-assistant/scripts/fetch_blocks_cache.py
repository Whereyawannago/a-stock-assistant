#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
加载缓存的板块数据（降级方案）
当 AkShare 无法访问时使用
"""

import json
from pathlib import Path
from datetime import datetime, timedelta


def load_cached_blocks(days_back=1):
    """加载最近的缓存板块数据"""
    data_dir = Path("data/blocks")
    
    if not data_dir.exists():
        print("❌ 缓存目录不存在")
        return []
    
    # 查找最近的缓存文件
    cache_files = sorted(data_dir.glob("blocks_*.json"), reverse=True)
    
    for filepath in cache_files[:days_back]:
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                blocks = json.load(f)
            
            if blocks and len(blocks) > 0:
                print(f"✅ 加载缓存数据：{filepath.name}, {len(blocks)} 个板块")
                return blocks
        except Exception as e:
            print(f"⚠️ 加载 {filepath.name} 失败：{e}")
            continue
    
    print("❌ 未找到可用的缓存数据")
    return []


if __name__ == "__main__":
    blocks = load_cached_blocks()
    if blocks:
        print(f"\n前 5 个板块:")
        for b in blocks[:5]:
            print(f"  {b['name']}: {b['change_pct']:+.2f}%")
