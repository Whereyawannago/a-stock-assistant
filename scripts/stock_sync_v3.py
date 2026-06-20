#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AKShare 同步版本 v3 - 完整浏览器请求头 + 更长延迟
解决东方财富反爬限制
"""

import json
import time
import random
import requests
import pandas as pd
from datetime import datetime
from pathlib import Path

# 禁用 SSL 警告
import urllib3
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

# 完整的浏览器请求头
HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36 Edg/120.0.0.0',
    'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,image/apng,*/*;q=0.8',
    'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8,en-GB;q=0.7,en-US;q=0.6',
    'Accept-Encoding': 'gzip, deflate, br',
    'Connection': 'keep-alive',
    'Upgrade-Insecure-Requests': '1',
    'Sec-Ch-Ua': '"Not A(Brand";v="99", "Microsoft Edge";v="120", "Chromium";v="120"',
    'Sec-Ch-Ua-Mobile': '?0',
    'Sec-Ch-Ua-Platform': '"Windows"',
    'Sec-Fetch-Dest': 'document',
    'Sec-Fetch-Mode': 'navigate',
    'Sec-Fetch-Site': 'none',
    'Sec-Fetch-User': '?1',
    'Cache-Control': 'max-age=0',
}

# 东方财富 API 端点
EM_API_BASE = "https://82.push2.eastmoney.com/api/qt/clist/get"


def fetch_sync(url, params=None, max_retries=5, base_delay=1.0):
    """
    同步请求 + 重试机制 + 随机延迟
    关键改进：
    1. 增加重试次数到 5 次
    2. 基础延迟增加到 1 秒
    3. 添加随机抖动
    4. 每次请求前都等待
    """
    for attempt in range(max_retries):
        try:
            # 请求前延迟（关键！）
            delay = base_delay * (attempt + 1) + random.uniform(0.2, 0.5)
            time.sleep(delay)
            
            response = requests.get(
                url, 
                params=params, 
                headers=HEADERS,
                verify=False,
                timeout=30,
                allow_redirects=True
            )
            response.raise_for_status()
            
            # 检查响应内容
            if response.text and len(response.text) > 100:
                return response.json()
            else:
                raise Exception("响应内容为空或过短")
                
        except requests.exceptions.Timeout:
            print(f"请求超时 (尝试 {attempt+1}/{max_retries})")
            if attempt == max_retries - 1:
                raise
        except requests.exceptions.ConnectionError as e:
            print(f"连接错误 (尝试 {attempt+1}/{max_retries}): {e}")
            if attempt == max_retries - 1:
                raise
        except requests.exceptions.RequestException as e:
            print(f"请求失败 (尝试 {attempt+1}/{max_retries}): {e}")
            if attempt == max_retries - 1:
                raise
        except json.JSONDecodeError as e:
            print(f"JSON 解析失败 (尝试 {attempt+1}/{max_retries}): {e}")
            if attempt == max_retries - 1:
                raise
    
    return None


def stock_zh_a_spot_em_sync():
    """
    同步版本：获取 A 股实时行情
    关键参数：
    - ut: token，用于验证请求
    - fltt: 浮点数精度
    - invt: 投资类型
    - fs: 市场筛选
    """
    url = EM_API_BASE
    params = {
        "pn": "1",
        "pz": "5000",
        "po": "1",
        "np": "1",
        "ut": "bd1d9ddb04089700cf9c27f6f7426281",
        "fltt": "2",
        "invt": "2",
        "fid": "f3",
        "fs": "m:0 t:6,m:0 t:80,m:1 t:2,m:1 t:23",
        "fields": "f2,f3,f4,f5,f6,f7,f8,f9,f12,f13,f14,f15,f16,f17,f18,f20,f21,f23,f24,f25,f26,f37,f38,f39,f40,f41,f45,f46,f48,f49,f57,f60,f84,f85,f100,f116,f117,f118,f119,f120,f121,f122,f124,f125,f126,f127,f128"
    }
    
    print(f"[{datetime.now().strftime('%H:%M:%S')}] 获取 A 股实时行情...")
    data = fetch_sync(url, params, max_retries=5, base_delay=2.0)
    
    if data and data.get("data") and data["data"].get("diff"):
        df = pd.DataFrame(data["data"]["diff"])
        print(f"✓ 成功获取 {len(df)} 只股票数据")
        return df
    else:
        print("✗ 获取数据失败")
        return None


def stock_board_industry_name_em_sync():
    """同步版本：获取行业板块"""
    url = "https://82.push2.eastmoney.com/api/qt/clist/get"
    params = {
        "pn": "1",
        "pz": "100",
        "po": "1",
        "np": "1",
        "ut": "bd1d9ddb04089700cf9c27f6f7426281",
        "fltt": "2",
        "invt": "2",
        "fid": "f3",
        "fs": "m:90 t:3",
        "fields": "f1,f2,f3,f4,f5,f6,f7,f8,f9,f12,f13,f14,f15,f16,f17,f18,f20,f21,f23,f24,f25,f26,f35,f36,f37,f38,f39,f40,f41,f45,f46,f48,f49,f50,f51,f52,f57,f60,f61,f62,f63,f64,f65"
    }
    
    print(f"[{datetime.now().strftime('%H:%M:%S')}] 获取行业板块...")
    data = fetch_sync(url, params, max_retries=5, base_delay=2.0)
    
    if data and data.get("data") and data["data"].get("diff"):
        df = pd.DataFrame(data["data"]["diff"])
        print(f"✓ 成功获取 {len(df)} 个行业板块")
        return df
    else:
        print("✗ 获取行业板块失败")
        return None


def stock_individual_fund_flow_rank_sync(indicator="今日"):
    """同步版本：获取个股资金流排行"""
    indicator_map = {
        "今日": "f62",
        "3 日": "f164",
        "5 日": "f174",
        "10 日": "f170"
    }
    
    field = indicator_map.get(indicator, "f62")
    
    url = "https://push2.eastmoney.com/api/qt/clist/get"
    params = {
        "pn": "1",
        "pz": "50",
        "po": "1",
        "np": "1",
        "ut": "b2884a393a59ad64002292a3e90d46a5",
        "fltt": "2",
        "invt": "2",
        "fid": field,
        "fs": "m:0+t:6,m:0+t:80,m:1+t:2,m:1+t:23",
        "fields": "f1,f2,f3,f4,f5,f6,f7,f8,f9,f12,f13,f14,f15,f16,f17,f18,f20,f21,f23,f24,f25,f26,f37,f38,f39,f40,f41,f45,f46,f48,f49,f57,f60,f62,f63,f64,f65"
    }
    
    print(f"[{datetime.now().strftime('%H:%M:%S')}] 获取个股资金流排行 ({indicator})...")
    data = fetch_sync(url, params, max_retries=5, base_delay=2.0)
    
    if data and data.get("data") and data["data"].get("diff"):
        df = pd.DataFrame(data["data"]["diff"])
        print(f"✓ 成功获取 {len(df)} 只股票资金流数据")
        return df
    else:
        print("✗ 获取资金流排行失败")
        return None


def test_single_request():
    """单次请求测试"""
    print("="*60)
    print("🔍 单次请求测试（详细调试）")
    print("="*60 + "\n")
    
    url = EM_API_BASE
    params = {
        "pn": "1",
        "pz": "10",  # 只请求 10 条测试
        "po": "1",
        "np": "1",
        "ut": "bd1d9ddb04089700cf9c27f6f7426281",
        "fltt": "2",
        "invt": "2",
        "fid": "f3",
        "fs": "m:0 t:6,m:0 t:80,m:1 t:2,m:1 t:23",
        "fields": "f12,f14,f2,f3"  # 只请求代码、名称、价格、涨跌幅
    }
    
    print(f"URL: {url}")
    print(f"Params: {params}")
    print(f"Headers: {HEADERS['User-Agent']}")
    print()
    
    for attempt in range(3):
        delay = 3.0 * (attempt + 1)
        print(f"[尝试 {attempt+1}/3] 等待 {delay:.1f}秒...")
        time.sleep(delay)
        
        try:
            print(f"发送请求...")
            start = time.time()
            response = requests.get(
                url, 
                params=params, 
                headers=HEADERS,
                verify=False,
                timeout=30
            )
            elapsed = time.time() - start
            
            print(f"HTTP Status: {response.status_code}")
            print(f"响应时间：{elapsed:.2f}s")
            print(f"响应长度：{len(response.text)} bytes")
            
            if response.status_code == 200:
                data = response.json()
                if data.get("data") and data["data"].get("diff"):
                    records = data["data"]["diff"]
                    print(f"\n✓ 成功！获取到 {len(records)} 条数据")
                    print("\n示例数据:")
                    for r in records[:3]:
                        print(f"  {r.get('f12')}: {r.get('f14')} - {r.get('f2')} ({r.get('f3')}%)")
                    return True
                else:
                    print("✗ 响应格式异常：无 diff 数据")
            else:
                print(f"✗ HTTP 错误：{response.status_code}")
                print(f"响应内容：{response.text[:200]}")
                
        except Exception as e:
            print(f"✗ 异常：{e}")
        
        print()
    
    return False


def main():
    """主函数"""
    print("="*60)
    print("🚀 AKShare 同步版本测试 v3 (完整浏览器请求头)")
    print(f"📅 时间：{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("="*60 + "\n")
    
    # 先做单次请求测试
    success = test_single_request()
    
    if success:
        print("\n" + "="*60)
        print("✅ 单次请求成功！继续完整测试...")
        print("="*60 + "\n")
        
        # 继续完整测试
        results = {}
        
        # 测试 1
        print("【测试 1】A 股实时行情（前 100 只）")
        start = time.time()
        try:
            df = stock_zh_a_spot_em_sync()
            results['spot'] = {'success': df is not None, 'time': time.time()-start, 'count': len(df) if df is not None else 0}
        except Exception as e:
            results['spot'] = {'success': False, 'error': str(e)}
        
        print()
        
        # 测试 2
        print("【测试 2】行业板块")
        start = time.time()
        try:
            df = stock_board_industry_name_em_sync()
            results['industry'] = {'success': df is not None, 'time': time.time()-start, 'count': len(df) if df is not None else 0}
        except Exception as e:
            results['industry'] = {'success': False, 'error': str(e)}
        
        print()
        
        # 测试 3
        print("【测试 3】资金流排行")
        start = time.time()
        try:
            df = stock_individual_fund_flow_rank_sync(indicator="今日")
            results['fundflow'] = {'success': df is not None, 'time': time.time()-start, 'count': len(df) if df is not None else 0}
        except Exception as e:
            results['fundflow'] = {'success': False, 'error': str(e)}
        
        # 总结
        print("\n" + "="*60)
        print("📊 测试结果汇总")
        print("="*60)
        
        for test_name, result in results.items():
            status = "✓" if result.get('success') else "✗"
            if result.get('success'):
                print(f"{status} {test_name}: {result['time']:.2f}s, {result.get('count', 0)}条数据")
            else:
                print(f"{status} {test_name}: 失败 - {result.get('error', '未知错误')}")
        
        success_count = sum(1 for r in results.values() if r.get('success'))
        print(f"\n🎯 成功率：{success_count}/3 ({success_count/3*100:.1f}%)")
    else:
        print("\n" + "="*60)
        print("❌ 单次请求测试失败，跳过完整测试")
        print("="*60)


if __name__ == "__main__":
    main()
