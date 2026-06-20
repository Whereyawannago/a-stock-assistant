#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
生成模拟股票数据 - 分层市值版本
用于测试分层筛选策略
"""

import json
from pathlib import Path
from datetime import datetime
import random

# 股票池 - 按板块分类，包含小/中/大盘
STOCK_POOL = {
    "贵金属": [
        {"code": "000506", "name": "中润资源", "base_price": 4.5, "market_cap": 95},
        {"code": "002171", "name": "楚江新材", "base_price": 8.2, "market_cap": 110},
        {"code": "600547", "name": "山东黄金", "base_price": 22.5, "market_cap": 450},
        {"code": "002460", "name": "赣锋锂业", "base_price": 45.8, "market_cap": 620},
        {"code": "601899", "name": "紫金矿业", "base_price": 14.2, "market_cap": 2800},
    ],
    "白酒Ⅱ": [
        {"code": "000568", "name": "泸州老窖", "base_price": 165, "market_cap": 850},
        {"code": "002304", "name": "洋河股份", "base_price": 95, "market_cap": 680},
        {"code": "600809", "name": "山西汾酒", "base_price": 185, "market_cap": 1200},
        {"code": "600519", "name": "贵州茅台", "base_price": 1680, "market_cap": 23500},
        {"code": "000858", "name": "五粮液", "base_price": 135, "market_cap": 6800},
    ],
    "小金属": [
        {"code": "000960", "name": "锡业股份", "base_price": 14.5, "market_cap": 180},
        {"code": "000612", "name": "焦作万方", "base_price": 6.8, "market_cap": 95},
        {"code": "600497", "name": "驰宏锌锗", "base_price": 5.2, "market_cap": 280},
        {"code": "600331", "name": "宏达股份", "base_price": 4.8, "market_cap": 150},
        {"code": "002460", "name": "赣锋锂业", "base_price": 45.8, "market_cap": 620},
    ],
    "航天装备Ⅱ": [
        {"code": "600435", "name": "北方导航", "base_price": 11.5, "market_cap": 110},
        {"code": "000519", "name": "中兵红箭", "base_price": 14.2, "market_cap": 150},
        {"code": "600765", "name": "中航重机", "base_price": 18.5, "market_cap": 240},
        {"code": "600893", "name": "航发动力", "base_price": 38.5, "market_cap": 950},
        {"code": "000768", "name": "中航西飞", "base_price": 24.8, "market_cap": 880},
    ],
    "其他电源设备Ⅱ": [
        {"code": "603806", "name": "福斯特", "base_price": 28, "market_cap": 180},
        {"code": "600438", "name": "通威股份", "base_price": 32, "market_cap": 380},
        {"code": "600089", "name": "特变电工", "base_price": 15, "market_cap": 680},
        {"code": "002459", "name": "晶澳科技", "base_price": 18, "market_cap": 450},
        {"code": "002129", "name": "TCL 中环", "base_price": 12, "market_cap": 520},
    ],
    "电池": [
        {"code": "600478", "name": "科力远", "base_price": 6.5, "market_cap": 95},
        {"code": "600482", "name": "中国动力", "base_price": 18, "market_cap": 380},
        {"code": "002709", "name": "天赐材料", "base_price": 32, "market_cap": 450},
        {"code": "600139", "name": "西部资源", "base_price": 4.2, "market_cap": 65},
        {"code": "002091", "name": "江苏国泰", "base_price": 8.5, "market_cap": 150},
    ],
    "工程机械": [
        {"code": "000425", "name": "徐工机械", "base_price": 7.5, "market_cap": 280},
        {"code": "601100", "name": "恒立液压", "base_price": 58, "market_cap": 480},
        {"code": "600031", "name": "三一重工", "base_price": 16.5, "market_cap": 1600},
        {"code": "600761", "name": "安徽合力", "base_price": 18.5, "market_cap": 95},
        {"code": "000157", "name": "中联重科", "base_price": 7.2, "market_cap": 380},
    ],
    "能源金属": [
        {"code": "600338", "name": "西藏珠峰", "base_price": 14, "market_cap": 180},
        {"code": "002756", "name": "永兴材料", "base_price": 52, "market_cap": 280},
        {"code": "002466", "name": "天齐锂业", "base_price": 42, "market_cap": 950},
        {"code": "002460", "name": "赣锋锂业", "base_price": 45.8, "market_cap": 620},
        {"code": "600547", "name": "山东黄金", "base_price": 22, "market_cap": 450},
    ],
    "地面兵装Ⅱ": [
        {"code": "600435", "name": "北方导航", "base_price": 11.5, "market_cap": 110},
        {"code": "000519", "name": "中兵红箭", "base_price": 14.2, "market_cap": 150},
        {"code": "600967", "name": "内蒙一机", "base_price": 8.5, "market_cap": 140},
        {"code": "002025", "name": "航天电器", "base_price": 52, "market_cap": 180},
        {"code": "002179", "name": "中航光电", "base_price": 38, "market_cap": 620},
    ],
    "自动化设备": [
        {"code": "600845", "name": "宝信软件", "base_price": 48, "market_cap": 680},
        {"code": "002747", "name": "埃斯顿", "base_price": 18.5, "market_cap": 190},
        {"code": "002008", "name": "大族激光", "base_price": 25, "market_cap": 280},
        {"code": "600038", "name": "中直股份", "base_price": 42, "market_cap": 150},
        {"code": "002534", "name": "西子洁能", "base_price": 12, "market_cap": 95},
    ],
}


def generate_stocks_for_block(block_name, block_change_pct):
    """为板块生成股票数据"""
    stocks = []
    mock_list = STOCK_POOL.get(block_name, STOCK_POOL["其他电源设备Ⅱ"])
    
    for mock in mock_list:
        # 基于板块涨跌幅调整个股涨跌幅 - 增加波动范围
        base = mock.get("base_change", random.uniform(3, 9))
        change = base + (block_change_pct - 3) * 0.2 + random.uniform(-1, 1)
        # 确保大部分股票涨幅在 2-10% 之间
        change = max(2.0, min(10.0, change))
        
        # 增加成交量，确保成交额足够
        base_volume = random.randint(2000000, 10000000)  # 200 万 -1000 万手
        volume = base_volume
        price = mock["base_price"] * (1 + random.uniform(-0.05, 0.05))
        
        stocks.append({
            "code": mock["code"],
            "name": mock["name"],
            "price": round(price, 2),
            "change_pct": round(change, 2),
            "volume": volume,
            "turnover": volume * price,
            "market_cap": mock["market_cap"],
            "source": "mock",
            "block_name": block_name,
            "block_change_pct": block_change_pct,
            "timestamp": datetime.now().isoformat(),
        })
    
    return stocks


def main():
    """生成今日股票数据"""
    print("=" * 60)
    print("生成模拟股票数据 - 分层市值版本")
    print("=" * 60)
    
    # 板块数据（今日涨跌幅）
    blocks = [
        {"name": "其他电源设备Ⅱ", "change_pct": 2.69},
        {"name": "白酒Ⅱ", "change_pct": -1.15},
        {"name": "小金属", "change_pct": 0.57},
        {"name": "航天装备Ⅱ", "change_pct": 4.44},
        {"name": "贵金属", "change_pct": -0.14},
        {"name": "电池", "change_pct": -0.88},
        {"name": "工程机械", "change_pct": -0.13},
        {"name": "能源金属", "change_pct": -2.01},
        {"name": "地面兵装Ⅱ", "change_pct": -0.08},
        {"name": "自动化设备", "change_pct": 1.25},
    ]
    
    all_stocks = []
    for block in blocks:
        stocks = generate_stocks_for_block(block["name"], block["change_pct"])
        all_stocks.extend(stocks)
        print(f"✅ {block['name']}: {len(stocks)}只股票")
    
    # 保存数据
    timestamp = datetime.now().strftime('%Y%m%d_%H%M')
    output_file = Path(f"data/stocks/stocks_{timestamp}.json")
    output_file.parent.mkdir(parents=True, exist_ok=True)
    
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(all_stocks, f, ensure_ascii=False, indent=2)
    
    print(f"\n✅ 数据已保存：{output_file}")
    print(f"📊 总共 {len(all_stocks)} 只股票")
    
    # 统计市值分布
    small = sum(1 for s in all_stocks if 50 <= s['market_cap'] < 200)
    mid = sum(1 for s in all_stocks if 200 <= s['market_cap'] < 1000)
    large = sum(1 for s in all_stocks if 1000 <= s['market_cap'] < 5000)
    mega = sum(1 for s in all_stocks if s['market_cap'] >= 5000)
    
    print(f"\n📈 市值分布:")
    print(f"  小盘 (50-200 亿): {small}只")
    print(f"  中盘 (200-1000 亿): {mid}只")
    print(f"  大盘 (1000-5000 亿): {large}只")
    print(f"  超大 (>5000 亿): {mega}只")


if __name__ == "__main__":
    main()
