#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
获取板块数据 - 多数据源版本
支持：腾讯财经、新浪财经、东方财富、本地缓存降级
"""

import subprocess
import json
import re
import requests
from pathlib import Path
from datetime import datetime, timedelta


# ============== 数据源 1: 腾讯财经 (agent-browser) ==============
def fetch_tencent_blocks():
    """使用 agent-browser 获取腾讯财经行业板块数据"""
    try:
        print("  [腾讯财经] 正在打开页面...")
        result = subprocess.run(
            ["agent-browser", "open", "https://stockapp.finance.qq.com/mstats/?id=stats_index"],
            capture_output=True, timeout=15
        )
        
        # 等待页面加载
        import time
        time.sleep(3)
        
        print("  [腾讯财经] 正在点击行业链接...")
        subprocess.run(["agent-browser", "click", "@e13"], capture_output=True, timeout=10)
        time.sleep(2)
        
        print("  [腾讯财经] 正在获取数据...")
        result = subprocess.run(
            ["agent-browser", "eval", "document.body.innerText"],
            capture_output=True, text=True, timeout=10
        )
        
        text = result.stdout.strip().strip('"')
        blocks = parse_tencent_text(text)
        
        if len(blocks) >= 10:
            print(f"  ✅ [腾讯财经] 获取到 {len(blocks)} 个板块")
            return blocks
        else:
            print(f"  ⚠️ [腾讯财经] 数据不足 ({len(blocks)} 个)")
            return None
            
    except Exception as e:
        print(f"  ❌ [腾讯财经] 获取失败：{e}")
        return None


def parse_tencent_text(text):
    """解析腾讯财经页面文本"""
    blocks = []
    lines = text.split('\\n')
    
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
                    
                    if '%' in change_str and len(name) >= 2:
                        change_pct = float(change_str.replace('%', '').replace('+', ''))
                        price = float(price_str.replace(',', ''))
                        
                        # 验证数据合理性
                        if 0 < price < 1000000 and -20 < change_pct < 20:
                            blocks.append({
                                "code": code,
                                "name": name,
                                "price": price,
                                "change_pct": change_pct,
                                "source": "tencent"
                            })
                except (ValueError, IndexError):
                    pass
        i += 1
    
    blocks.sort(key=lambda x: x["change_pct"], reverse=True)
    return blocks


# ============== 数据源 2: 新浪财经 API ==============
def fetch_sina_blocks():
    """使用新浪财经 API 获取板块数据"""
    try:
        print("  [新浪财经] 正在请求 API...")
        
        # 新浪财经行业板块 API
        url = "http://vip.stock.finance.sina.com.cn/quotes_service/api/json_v2.php/Market_Center.getHQNodeDataSimple"
        params = {
            "node": "hybk",  # 行业板块
            "page": 1,
            "num": 100,
            "sort": "changepercent",
            "asc": 0
        }
        
        response = requests.get(url, params=params, timeout=10)
        data = response.json()
        
        blocks = []
        for item in data:
            try:
                blocks.append({
                    "code": item.get("code", ""),
                    "name": item.get("name", ""),
                    "price": float(item.get("price", 0)),
                    "change_pct": float(item.get("changepercent", 0).replace('%', '')),
                    "source": "sina"
                })
            except (ValueError, KeyError):
                continue
        
        if len(blocks) >= 10:
            print(f"  ✅ [新浪财经] 获取到 {len(blocks)} 个板块")
            return blocks
        else:
            print(f"  ⚠️ [新浪财经] 数据不足 ({len(blocks)} 个)")
            return None
            
    except Exception as e:
        print(f"  ❌ [新浪财经] 获取失败：{e}")
        return None


# ============== 数据源 3: 东方财富 API ==============
def fetch_eastmoney_blocks():
    """使用东方财富 API 获取板块数据"""
    try:
        print("  [东方财富] 正在请求 API...")
        
        # 东方财富行业板块 API
        url = "http://push2.eastmoney.com/api/qt/clist/get"
        params = {
            "pn": 1,
            "pz": 100,
            "po": "1",
            "np": "1",
            "ut": "bd1d9ddb04089700cf9c27f6f7426281",
            "fltt": "2",
            "invt": "2",
            "fid": "f3",
            "fs": "m:90 t:3",  # 行业板块
            "fields": "f12,f14,f3,f2"  # 代码，名称，涨跌幅，现价
        }
        
        response = requests.get(url, params=params, timeout=10)
        data = response.json()
        
        blocks = []
        if data.get("data") and data["data"].get("diff"):
            for item in data["data"]["diff"]:
                try:
                    blocks.append({
                        "code": item.get("f12", ""),
                        "name": item.get("f14", ""),
                        "price": float(item.get("f2", 0)),
                        "change_pct": float(item.get("f3", 0)),
                        "source": "eastmoney"
                    })
                except (ValueError, KeyError):
                    continue
        
        if len(blocks) >= 10:
            print(f"  ✅ [东方财富] 获取到 {len(blocks)} 个板块")
            return blocks
        else:
            print(f"  ⚠️ [东方财富] 数据不足 ({len(blocks)} 个)")
            return None
            
    except Exception as e:
        print(f"  ❌ [东方财富] 获取失败：{e}")
        return None


# ============== 数据源 4: 本地缓存降级 ==============
def fetch_cached_blocks(days_back=1):
    """从本地缓存读取最近的板块数据"""
    try:
        print(f"  [本地缓存] 正在查找最近 {days_back} 天的数据...")
        
        data_dir = Path("data/blocks")
        if not data_dir.exists():
            print("  ❌ [本地缓存] 目录不存在")
            return None
        
        # 查找最近的缓存文件
        today = datetime.now()
        for i in range(days_back):
            date = today - timedelta(days=i)
            filepath = data_dir / f"blocks_{date.strftime('%Y%m%d')}.json"
            
            if filepath.exists():
                with open(filepath, 'r', encoding='utf-8') as f:
                    blocks = json.load(f)
                
                if len(blocks) >= 10:
                    # 标记为缓存数据
                    for block in blocks:
                        block["source"] = "cache"
                        block["cached_date"] = date.strftime("%Y-%m-%d")
                    
                    print(f"  ✅ [本地缓存] 加载到 {len(blocks)} 个板块 ({date.strftime('%Y-%m-%d')})")
                    return blocks
        
        print("  ❌ [本地缓存] 未找到有效数据")
        return None
        
    except Exception as e:
        print(f"  ❌ [本地缓存] 读取失败：{e}")
        return None


# ============== 主函数 ==============
def fetch_industry_blocks():
    """
    获取行业板块数据 - 多数据源自动降级
    优先级：腾讯财经 > 新浪财经 > 东方财富 > 本地缓存
    """
    print("=" * 60)
    print("A 股板块数据获取 - 多数据源模式")
    print("=" * 60)
    
    # 数据源列表（按优先级排序）
    sources = [
        ("腾讯财经", fetch_tencent_blocks),
        ("新浪财经", fetch_sina_blocks),
        ("东方财富", fetch_eastmoney_blocks),
        ("本地缓存", lambda: fetch_cached_blocks(days_back=3)),
    ]
    
    for source_name, fetch_func in sources:
        print(f"\n尝试数据源：{source_name}")
        print("-" * 40)
        
        blocks = fetch_func()
        
        if blocks and len(blocks) >= 10:
            print(f"\n✅ 成功获取数据，使用源：{source_name}")
            save_blocks(blocks)
            return blocks
        else:
            print(f"⚠️ {source_name} 数据不可用，尝试下一个...")
    
    # 所有数据源都失败
    print("\n❌ 所有数据源都失败，返回空列表")
    return []


def parse_blocks(text):
    """通用解析函数（兼容旧版本）"""
    return parse_tencent_text(text)


def save_blocks(blocks):
    """保存板块数据"""
    data_dir = Path("data/blocks")
    data_dir.mkdir(parents=True, exist_ok=True)
    
    timestamp = datetime.now().strftime('%Y%m%d')
    filepath = data_dir / f"blocks_{timestamp}.json"
    
    # 添加时间戳
    for block in blocks:
        if "timestamp" not in block:
            block["timestamp"] = datetime.now().isoformat()
    
    with open(filepath, 'w', encoding='utf-8') as f:
        json.dump(blocks, f, ensure_ascii=False, indent=2)
    
    # 同时保存数据源信息
    source_info = {
        "timestamp": datetime.now().isoformat(),
        "source": blocks[0].get("source", "unknown") if blocks else "unknown",
        "count": len(blocks)
    }
    info_path = data_dir / f"blocks_{timestamp}.info.json"
    with open(info_path, 'w', encoding='utf-8') as f:
        json.dump(source_info, f, ensure_ascii=False, indent=2)
    
    print(f"✅ 数据已保存：{filepath}")


if __name__ == "__main__":
    blocks = fetch_industry_blocks()
    
    print(f"\n📊 最终获取到 {len(blocks)} 个板块")
    
    if blocks:
        print("\n🏆 涨幅前 10 板块:")
        print("-" * 60)
        for i, b in enumerate(blocks[:10], 1):
            source_tag = f"[{b.get('source', '?')}]"
            print(f"{i:2d}. {b['name']:15s} {b['change_pct']:+7.2f}%  {source_tag}")
        print("-" * 60)
    else:
        print("❌ 未能获取板块数据")
