#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
获取板块成分股数据 - 多数据源版本
支持：腾讯财经 API、新浪财经 API、本地缓存降级
"""

import subprocess
import json
import re
import requests
from pathlib import Path
from datetime import datetime
import time


# ============== 数据源 1: 腾讯财经 API ==============
def fetch_tencent_block_stocks(block_code, block_name):
    """使用腾讯财经 API 获取板块成分股"""
    try:
        print(f"  [腾讯财经] 获取 {block_name} 成分股...")
        
        # 腾讯财经板块成分股 API
        url = "http://stockapp.finance.qq.com/mstats/api/stock_list.php"
        params = {
            "id": block_code,
            "type": "stock",
            "page": 1,
            "num": 100
        }
        
        response = requests.get(url, params=params, timeout=10)
        data = response.json()
        
        stocks = []
        if data.get("data"):
            for item in data["data"]:
                try:
                    stocks.append({
                        "code": item.get("code", ""),
                        "name": item.get("name", ""),
                        "price": float(item.get("price", 0)),
                        "change_pct": float(item.get("change", 0)),
                        "volume": int(item.get("volume", 0)),
                        "turnover": float(item.get("turnover", 0)),
                        "source": "tencent"
                    })
                except (ValueError, KeyError):
                    continue
        
        if len(stocks) >= 5:
            print(f"    ✅ [腾讯财经] 获取到 {len(stocks)} 只股票")
            return stocks
        else:
            print(f"    ⚠️ [腾讯财经] 数据不足 ({len(stocks)} 只)")
            return None
            
    except Exception as e:
        print(f"    ❌ [腾讯财经] 获取失败：{e}")
        return None


# ============== 数据源 2: 新浪财经 API ==============
def fetch_sina_block_stocks(block_code, block_name):
    """使用新浪财经 API 获取板块成分股"""
    try:
        print(f"  [新浪财经] 获取 {block_name} 成分股...")
        
        # 新浪财经概念板块成分股 API
        # 需要先获取板块对应的概念代码
        url = f"http://vip.stock.finance.sina.com.cn/quotes_service/api/json_v2.php/Market_Center.getHQNodeStocksSimple"
        params = {
            "node": block_code if block_code.startswith("bk") else "hybk",
            "page": 1,
            "num": 100,
            "sort": "symbol",
            "asc": 1
        }
        
        response = requests.get(url, params=params, timeout=10)
        data = response.json()
        
        stocks = []
        for item in data:
            try:
                # 获取个股实时行情
                stock_code = item.get("code", "")
                if stock_code:
                    price_data = get_sina_stock_price(stock_code)
                    if price_data:
                        stocks.append({
                            **price_data,
                            "source": "sina"
                        })
            except (ValueError, KeyError):
                continue
        
        if len(stocks) >= 5:
            print(f"    ✅ [新浪财经] 获取到 {len(stocks)} 只股票")
            return stocks
        else:
            print(f"    ⚠️ [新浪财经] 数据不足 ({len(stocks)} 只)")
            return None
            
    except Exception as e:
        print(f"    ❌ [新浪财经] 获取失败：{e}")
        return None


def get_sina_stock_price(stock_code):
    """获取新浪个股实时价格"""
    try:
        # 判断交易所
        if stock_code.startswith('6') or stock_code.startswith('9'):
            prefix = 'sh'
        else:
            prefix = 'sz'
        
        url = f"http://hq.sinajs.cn/list={prefix}{stock_code}"
        response = requests.get(url, timeout=5)
        
        # 解析 GB2312 编码的数据
        content = response.content.decode('gb2312')
        
        # 格式：var hq_str_sh600519="贵州茅台，2150.00,2140.00,2165.50,..."
        if '=' in content and '"' in content:
            data_str = content.split('=')[1].strip().strip('"').strip(';')
            fields = data_str.split(',')
            
            if len(fields) >= 6:
                name = fields[0]
                open_price = float(fields[1]) if fields[1] else 0
                close_yesterday = float(fields[2]) if fields[2] else 0
                current = float(fields[3]) if fields[3] else 0
                high = float(fields[4]) if fields[4] else 0
                low = float(fields[5]) if fields[5] else 0
                volume = int(fields[8]) if len(fields) > 8 and fields[8] else 0
                turnover = float(fields[9]) if len(fields) > 9 and fields[9] else 0
                
                change_pct = ((current - close_yesterday) / close_yesterday * 100) if close_yesterday > 0 else 0
                
                return {
                    "code": stock_code,
                    "name": name,
                    "price": current,
                    "change_pct": round(change_pct, 2),
                    "volume": volume,
                    "turnover": turnover,
                }
    except:
        pass
    
    return None


# ============== 数据源 3: 东方财富 API ==============
def fetch_eastmoney_block_stocks(block_code, block_name):
    """使用东方财富 API 获取板块成分股"""
    try:
        print(f"  [东方财富] 获取 {block_name} 成分股...")
        
        # 东方财富板块成分股 API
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
            "fs": f"b:{block_code}" if block_code.isdigit() else f"m:90 t:3",
            "fields": "f12,f14,f2,f3,f5,f6"  # 代码，名称，现价，涨跌幅，成交量，成交额
        }
        
        response = requests.get(url, params=params, timeout=10)
        data = response.json()
        
        stocks = []
        if data.get("data") and data["data"].get("diff"):
            for item in data["data"]["diff"]:
                try:
                    stocks.append({
                        "code": item.get("f12", ""),
                        "name": item.get("f14", ""),
                        "price": float(item.get("f2", 0)),
                        "change_pct": float(item.get("f3", 0)),
                        "volume": int(item.get("f5", 0)),
                        "turnover": float(item.get("f6", 0)),
                        "source": "eastmoney"
                    })
                except (ValueError, KeyError):
                    continue
        
        if len(stocks) >= 5:
            print(f"    ✅ [东方财富] 获取到 {len(stocks)} 只股票")
            return stocks
        else:
            print(f"    ⚠️ [东方财富] 数据不足 ({len(stocks)} 只)")
            return None
            
    except Exception as e:
        print(f"    ❌ [东方财富] 获取失败：{e}")
        return None


# ============== 数据源 4: 本地缓存/模拟数据降级 ==============
def fetch_cached_block_stocks(block_name, block_change_pct):
    """从本地缓存或生成模拟数据"""
    try:
        print(f"  [本地缓存] 查找 {block_name} 成分股...")
        
        # 查找最近的成分股缓存
        data_dir = Path("data/stocks")
        if data_dir.exists():
            for filepath in sorted(data_dir.glob("stocks_*.json"), reverse=True)[:3]:
                try:
                    with open(filepath, 'r', encoding='utf-8') as f:
                        cached_stocks = json.load(f)
                    
                    # 筛选属于该板块的股票（简化：随机选择）
                    matching = [s for s in cached_stocks if s.get('block_name') == block_name]
                    if len(matching) >= 3:
                        print(f"    ✅ [本地缓存] 加载到 {len(matching)} 只股票")
                        for s in matching:
                            s["source"] = "cache"
                            # 确保有流通市值字段（缓存数据可能没有）
                            if "market_cap" not in s:
                                # 根据股票代码估算流通市值（简化处理）
                                code = s.get("code", "")
                                if code.startswith("600") or code.startswith("000"):
                                    s["market_cap"] = 100  # 传统主板，假设 100 亿
                                elif code.startswith("300") or code.startswith("688"):
                                    s["market_cap"] = 80   # 创业板/科创板，假设 80 亿
                                else:
                                    s["market_cap"] = 90
                        return matching
                except:
                    continue
        
        # 缓存也没有，生成模拟数据
        print(f"    ⚠️ [本地缓存] 未找到，生成模拟数据...")
        return generate_mock_stocks(block_name, block_change_pct)
        
    except Exception as e:
        print(f"    ❌ [本地缓存] 失败：{e}")
        return generate_mock_stocks(block_name, block_change_pct)


def generate_mock_stocks(block_name, block_change_pct):
    """生成模拟股票数据（降级方案）- 分层市值版本"""
    # 基于板块涨跌幅生成相关的模拟股票（包含小/中/大盘）
    mock_stocks_map = {
        "贵金属": [
            # 小盘 (50-200 亿)
            {"code": "000506", "name": "中润资源", "base_change": 9.8, "market_cap": 95},
            {"code": "002171", "name": "楚江新材", "base_change": 7.2, "market_cap": 110},
            {"code": "002460", "name": "赣锋锂业", "base_change": 6.5, "market_cap": 180},
            # 中盘 (200-1000 亿)
            {"code": "600547", "name": "山东黄金", "base_change": 8.5, "market_cap": 450},
            {"code": "002466", "name": "天齐锂业", "base_change": 7.8, "market_cap": 620},
            # 大盘 (1000-5000 亿)
            {"code": "601899", "name": "紫金矿业", "base_change": 5.2, "market_cap": 2800},
        ],
        "半导体": [
            {"code": "688981", "name": "中芯国际", "base_change": 4.5, "market_cap": 180},
            {"code": "688347", "name": "华虹半导体", "base_change": 3.8, "market_cap": 150},
            {"code": "002371", "name": "北方华创", "base_change": 5.2, "market_cap": 190},
            {"code": "300782", "name": "卓胜微", "base_change": 4.1, "market_cap": 110},
        ],
        "新能源汽车": [
            {"code": "002594", "name": "比亚迪", "base_change": 3.2, "market_cap": 160},
            {"code": "300750", "name": "宁德时代", "base_change": 2.9, "market_cap": 195},
            {"code": "002709", "name": "天赐材料", "base_change": 3.5, "market_cap": 130},
        ],
        "人工智能": [
            {"code": "002230", "name": "科大讯飞", "base_change": 3.6, "market_cap": 140},
            {"code": "002415", "name": "海康威视", "base_change": 3.1, "market_cap": 175},
            {"code": "600845", "name": "宝信软件", "base_change": 2.8, "market_cap": 125},
        ],
        "医药生物": [
            {"code": "600276", "name": "恒瑞医药", "base_change": 2.8, "market_cap": 165},
            {"code": "603259", "name": "药明康德", "base_change": 2.5, "market_cap": 155},
            {"code": "300760", "name": "迈瑞医疗", "base_change": 2.3, "market_cap": 185},
        ],
        "消费电子": [
            {"code": "002475", "name": "立讯精密", "base_change": 2.9, "market_cap": 145},
            {"code": "002241", "name": "歌尔股份", "base_change": 2.6, "market_cap": 135},
            {"code": "000725", "name": "京东方 A", "base_change": 2.1, "market_cap": 170},
        ],
        "其他电源设备Ⅱ": [
            {"code": "300274", "name": "阳光电源", "base_change": 3.5, "market_cap": 180},
            {"code": "688390", "name": "固德威", "base_change": 4.2, "market_cap": 95},
            {"code": "300763", "name": "锦浪科技", "base_change": 3.8, "market_cap": 110},
        ],
        "白酒Ⅱ": [
            {"code": "600519", "name": "贵州茅台", "base_change": 2.5, "market_cap": 195},
            {"code": "000858", "name": "五粮液", "base_change": 2.2, "market_cap": 185},
            {"code": "000568", "name": "泸州老窖", "base_change": 2.8, "market_cap": 175},
        ],
        "小金属": [
            {"code": "002460", "name": "赣锋锂业", "base_change": 3.2, "market_cap": 150},
            {"code": "002466", "name": "天齐锂业", "base_change": 2.9, "market_cap": 140},
            {"code": "300750", "name": "宁德时代", "base_change": 3.5, "market_cap": 195},
        ],
        "航天装备Ⅱ": [
            {"code": "600765", "name": "中航重机", "base_change": 2.8, "market_cap": 120},
            {"code": "600893", "name": "航发动力", "base_change": 2.5, "market_cap": 135},
            {"code": "000768", "name": "中航西飞", "base_change": 3.1, "market_cap": 145},
        ],
        "工程机械": [
            {"code": "600031", "name": "三一重工", "base_change": 2.6, "market_cap": 160},
            {"code": "000425", "name": "徐工机械", "base_change": 2.3, "market_cap": 95},
            {"code": "601100", "name": "恒立液压", "base_change": 2.9, "market_cap": 110},
        ],
        "电池": [
            {"code": "300750", "name": "宁德时代", "base_change": 3.2, "market_cap": 195},
            {"code": "002594", "name": "比亚迪", "base_change": 2.8, "market_cap": 160},
            {"code": "300014", "name": "亿纬锂能", "base_change": 3.5, "market_cap": 125},
        ],
        "能源金属": [
            {"code": "002460", "name": "赣锋锂业", "base_change": 2.9, "market_cap": 150},
            {"code": "002466", "name": "天齐锂业", "base_change": 2.6, "market_cap": 140},
            {"code": "300769", "name": "德方纳米", "base_change": 3.2, "market_cap": 85},
        ],
        "地面兵装Ⅱ": [
            {"code": "600435", "name": "北方导航", "base_change": 2.5, "market_cap": 95},
            {"code": "000519", "name": "中兵红箭", "base_change": 2.8, "market_cap": 105},
            {"code": "600967", "name": "内蒙一机", "base_change": 2.2, "market_cap": 88},
        ],
        "自动化设备": [
            {"code": "300124", "name": "汇川技术", "base_change": 3.1, "market_cap": 175},
            {"code": "002747", "name": "埃斯顿", "base_change": 2.8, "market_cap": 92},
            {"code": "688017", "name": "绿的谐波", "base_change": 3.5, "market_cap": 78},
        ],
    }
    
    stocks = []
    mock_list = mock_stocks_map.get(block_name, [
        {"code": "000001", "name": "平安银行", "base_change": 1.5, "market_cap": 150},
        {"code": "600036", "name": "招商银行", "base_change": 1.2, "market_cap": 180},
        {"code": "601318", "name": "中国平安", "base_change": 1.8, "market_cap": 195},
    ])
    
    for mock in mock_list:
        # 基于板块涨跌幅调整个股涨跌幅
        change = mock["base_change"] + (block_change_pct - 3) * 0.3
        volume = 500000 + int(abs(change) * 100000)
        price = 10 + abs(change) * 5
        
        stocks.append({
            "code": mock["code"],
            "name": mock["name"],
            "price": round(price, 2),
            "change_pct": round(change, 2),
            "volume": volume,
            "turnover": volume * price,
            "market_cap": mock.get("market_cap", 100),  # 流通市值（亿）
            "source": "mock",
        })
    
    return stocks


# ============== 主函数 ==============
def fetch_stocks_in_blocks(blocks, top_n=10):
    """
    获取板块成分股 - 多数据源自动降级
    优先级：腾讯财经 > 新浪财经 > 东方财富 > 本地缓存/模拟
    """
    print(f"\n正在获取 {len(blocks[:top_n])} 个板块的成分股...")
    print("=" * 60)
    
    all_stocks = []
    
    for i, block in enumerate(blocks[:top_n]):
        print(f"\n[{i+1}/{top_n}] 板块：{block['name']} ({block['change_pct']:+.2f}%)")
        print("-" * 40)
        
        block_code = block.get('code', '')
        block_name = block.get('name', '')
        
        # 数据源列表（按优先级排序）
        sources = [
            ("腾讯财经", lambda: fetch_tencent_block_stocks(block_code, block_name)),
            ("新浪财经", lambda: fetch_sina_block_stocks(block_code, block_name)),
            ("东方财富", lambda: fetch_eastmoney_block_stocks(block_code, block_name)),
            ("本地缓存", lambda: fetch_cached_block_stocks(block_name, block.get('change_pct', 0))),
        ]
        
        stocks = None
        for source_name, fetch_func in sources:
            stocks = fetch_func()
            if stocks and len(stocks) >= 3:
                print(f"✅ 使用数据源：{source_name}")
                break
        
        if stocks:
            for stock in stocks:
                stock['block_name'] = block_name
                stock['block_change_pct'] = block.get('change_pct', 0)
            all_stocks.extend(stocks)
        
        # 避免请求过快
        time.sleep(0.5)
    
    print(f"\n{'=' * 60}")
    print(f"总共获取到 {len(all_stocks)} 只股票")
    save_stocks(all_stocks)
    
    return all_stocks


def save_stocks(stocks):
    """保存股票数据"""
    data_dir = Path("data/stocks")
    data_dir.mkdir(parents=True, exist_ok=True)
    
    timestamp = datetime.now().strftime('%Y%m%d_%H%M')
    filepath = data_dir / f"stocks_{timestamp}.json"
    
    # 添加时间戳
    for stock in stocks:
        if "timestamp" not in stock:
            stock["timestamp"] = datetime.now().isoformat()
    
    with open(filepath, 'w', encoding='utf-8') as f:
        json.dump(stocks, f, ensure_ascii=False, indent=2)
    
    print(f"✅ 股票数据已保存：{filepath}")


if __name__ == "__main__":
    # 测试
    test_blocks = [
        {"code": "01801053", "name": "贵金属", "change_pct": 10.24},
        {"code": "01800001", "name": "半导体", "change_pct": 3.25},
        {"code": "01800002", "name": "新能源汽车", "change_pct": 2.80},
    ]
    
    stocks = fetch_stocks_in_blocks(test_blocks, top_n=3)
    print(f"\n📊 获取到 {len(stocks)} 只股票")
