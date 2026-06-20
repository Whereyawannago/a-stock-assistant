#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AKShare 同步版本 v2 - 修复 API 端点
解决东方财富数据源连接断开问题
"""

import json
import time
import requests
import pandas as pd
from datetime import datetime
from pathlib import Path

# 禁用 SSL 警告
import urllib3
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

# 配置
HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
    'Accept': 'application/json, text/plain, */*',
    'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8',
    'Referer': 'https://quote.eastmoney.com/',
}

# 东方财富 API 端点 (正确的)
EM_API_BASE = "https://82.push2.eastmoney.com/api/qt/clist/get"


def fetch_sync(url, params=None, max_retries=3, delay=0.5):
    """
    同步请求 + 重试机制
    """
    for attempt in range(max_retries):
        try:
            time.sleep(delay * attempt)  # 指数退避
            response = requests.get(
                url, 
                params=params, 
                headers=HEADERS,
                verify=False,
                timeout=15
            )
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            print(f"请求失败 (尝试 {attempt+1}/{max_retries}): {e}")
            if attempt == max_retries - 1:
                raise
            time.sleep(delay * (attempt + 1))
    
    return None


def stock_zh_a_spot_em_sync():
    """
    同步版本：获取 A 股实时行情
    
    原函数：ak.stock_zh_a_spot_em()
    修复：使用正确的 API 端点 82.push2.eastmoney.com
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
        "fs": "m:0 t:6,m:0 t:80,m:1 t:2,m:1 t:23",  # 沪深 A 股
        "fields": "f2,f3,f4,f5,f6,f7,f8,f9,f12,f13,f14,f15,f16,f17,f18,f20,f21,f23,f24,f25,f26,f37,f38,f39,f40,f41,f45,f46,f48,f49,f57,f60,f84,f85,f100,f116,f117,f118,f119,f120,f121,f122,f124,f125,f126,f127,f128,f139,f140,f141,f142,f143,f144,f145,f146,f147,f148,f149,f150,f151,f152,f153,f154,f155,f156,f157,f158,f159,f160,f161,f162,f163,f164,f165,f166,f167,f168,f169,f170,f171,f172,f173,f174,f175,f176,f177,f178,f179,f180,f181,f182,f183,f184,f185,f186,f187,f188,f189,f190,f191,f192,f193,f194,f195,f196,f197,f198,f199,f200,f201,f202,f203,f204,f205,f206,f207,f208,f209,f210,f211,f212,f213,f214,f215,f216,f217,f218,f219,f220,f221,f222,f223,f224,f225,f226,f227,f228,f229,f230,f231,f232,f233,f234,f235,f236,f237,f238,f239,f240,f241,f242,f243,f244,f245,f246,f247,f248,f249,f250,f251,f252,f253,f254,f255,f256,f257,f258,f259,f260,f261,f262,f263,f264,f265,f266,f267,f268,f269,f270,f271,f272,f273,f274,f275,f276,f277,f278,f279,f280,f281,f282,f283,f284,f285,f286,f287,f288,f289,f290,f291,f292,f293,f294,f295,f296,f297,f298,f299,f300,f301,f302,f303,f304,f305,f306,f307,f308,f309,f310,f311,f312,f313,f314,f315,f316,f317,f318,f319,f320,f321,f322,f323,f324,f325,f326,f327,f328,f329,f330,f331,f332,f333,f334,f335,f336,f337,f338,f339,f340,f341,f342,f343,f344,f345,f346,f347,f348,f349,f350,f351,f352,f353,f354,f355,f356,f357,f358,f359,f360,f361,f362,f363,f364,f365,f366,f367,f368,f369,f370,f371,f372,f373,f374,f375,f376,f377,f378,f379,f380,f381,f382,f383,f384,f385,f386,f387,f388,f389,f390,f391,f392,f393,f394,f395,f396,f397,f398,f399,f400,f401,f402,f403,f404,f405,f406,f407,f408,f409,f410,f411,f412,f413,f414,f415,f416,f417,f418,f419,f420,f421,f422,f423,f424,f425,f426,f427,f428,f429,f430,f431,f432,f433,f434,f435,f436,f437,f438,f439,f440,f441,f442,f443,f444,f445,f446,f447,f448,f449,f450,f451,f452,f453,f454,f455,f456,f457,f458,f459,f460,f461,f462,f463,f464,f465,f466,f467,f468,f469,f470,f471,f472,f473,f474,f475,f476,f477,f478,f479,f480,f481,f482,f483,f484,f485,f486,f487,f488,f489,f490,f491,f492,f493,f494,f495,f496,f497,f498,f499,f500"
    }
    
    print(f"[{datetime.now().strftime('%H:%M:%S')}] 获取 A 股实时行情...")
    data = fetch_sync(url, params)
    
    if data and data.get("data") and data["data"].get("diff"):
        df = pd.DataFrame(data["data"]["diff"])
        print(f"✓ 成功获取 {len(df)} 只股票数据")
        return df
    else:
        print("✗ 获取数据失败")
        return None


def stock_board_industry_name_em_sync():
    """
    同步版本：获取行业板块
    """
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
        "fs": "m:90 t:3",  # 行业板块
        "fields": "f1,f2,f3,f4,f5,f6,f7,f8,f9,f12,f13,f14,f15,f16,f17,f18,f20,f21,f23,f24,f25,f26,f35,f36,f37,f38,f39,f40,f41,f45,f46,f48,f49,f50,f51,f52,f57,f60,f61,f62,f63,f64,f65"
    }
    
    print(f"[{datetime.now().strftime('%H:%M:%S')}] 获取行业板块...")
    data = fetch_sync(url, params)
    
    if data and data.get("data") and data["data"].get("diff"):
        df = pd.DataFrame(data["data"]["diff"])
        print(f"✓ 成功获取 {len(df)} 个行业板块")
        return df
    else:
        print("✗ 获取行业板块失败")
        return None


def stock_board_concept_name_em_sync():
    """
    同步版本：获取概念板块
    """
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
        "fs": "m:90 t:2",  # 概念板块
        "fields": "f1,f2,f3,f4,f5,f6,f7,f8,f9,f12,f13,f14,f15,f16,f17,f18,f20,f21,f23,f24,f25,f26,f35,f36,f37,f38,f39,f40,f41,f45,f46,f48,f49,f50,f51,f52,f57,f60,f61,f62,f63,f64,f65"
    }
    
    print(f"[{datetime.now().strftime('%H:%M:%S')}] 获取概念板块...")
    data = fetch_sync(url, params)
    
    if data and data.get("data") and data["data"].get("diff"):
        df = pd.DataFrame(data["data"]["diff"])
        print(f"✓ 成功获取 {len(df)} 个概念板块")
        return df
    else:
        print("✗ 获取概念板块失败")
        return None


def stock_individual_fund_flow_rank_sync(indicator="今日"):
    """
    同步版本：获取个股资金流排行
    """
    # 根据 indicator 选择参数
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
    data = fetch_sync(url, params)
    
    if data and data.get("data") and data["data"].get("diff"):
        df = pd.DataFrame(data["data"]["diff"])
        print(f"✓ 成功获取 {len(df)} 只股票资金流数据")
        return df
    else:
        print("✗ 获取资金流排行失败")
        return None


def compare_with_akshare():
    """
    对比同步版本和原版 AKShare 的表现
    """
    print("\n" + "="*60)
    print("🔬 对比测试：同步版本 vs AKShare 原版")
    print("="*60 + "\n")
    
    results = {}
    
    # 测试 1: A 股实时行情
    print("【测试 1】A 股实时行情")
    print("-" * 40)
    
    # 同步版本
    start = time.time()
    try:
        df_sync = stock_zh_a_spot_em_sync()
        sync_time = time.time() - start
        sync_count = len(df_sync) if df_sync is not None else 0
        results['spot_sync'] = {'success': df_sync is not None, 'time': sync_time, 'count': sync_count}
        print(f"同步版本：{sync_time:.2f}s, {sync_count}只股票")
    except Exception as e:
        results['spot_sync'] = {'success': False, 'error': str(e)}
        print(f"同步版本失败：{e}")
    
    # AKShare 原版
    print()
    start = time.time()
    try:
        import akshare as ak
        df_ak = ak.stock_zh_a_spot_em()
        ak_time = time.time() - start
        ak_count = len(df_ak) if df_ak is not None else 0
        results['spot_ak'] = {'success': df_ak is not None, 'time': ak_time, 'count': ak_count}
        print(f"AKShare 原版：{ak_time:.2f}s, {ak_count}只股票")
    except Exception as e:
        results['spot_ak'] = {'success': False, 'error': str(e)}
        print(f"AKShare 原版失败：{e}")
    
    print()
    
    # 测试 2: 行业板块
    print("【测试 2】行业板块")
    print("-" * 40)
    
    start = time.time()
    try:
        df_sync = stock_board_industry_name_em_sync()
        sync_time = time.time() - start
        sync_count = len(df_sync) if df_sync is not None else 0
        results['industry_sync'] = {'success': df_sync is not None, 'time': sync_time, 'count': sync_count}
        print(f"同步版本：{sync_time:.2f}s, {sync_count}个板块")
    except Exception as e:
        results['industry_sync'] = {'success': False, 'error': str(e)}
        print(f"同步版本失败：{e}")
    
    print()
    start = time.time()
    try:
        import akshare as ak
        df_ak = ak.stock_board_industry_name_em()
        ak_time = time.time() - start
        ak_count = len(df_ak) if df_ak is not None else 0
        results['industry_ak'] = {'success': df_ak is not None, 'time': ak_time, 'count': ak_count}
        print(f"AKShare 原版：{ak_time:.2f}s, {ak_count}个板块")
    except Exception as e:
        results['industry_ak'] = {'success': False, 'error': str(e)}
        print(f"AKShare 原版失败：{e}")
    
    print()
    
    # 测试 3: 资金流排行
    print("【测试 3】个股资金流排行")
    print("-" * 40)
    
    start = time.time()
    try:
        df_sync = stock_individual_fund_flow_rank_sync(indicator="今日")
        sync_time = time.time() - start
        sync_count = len(df_sync) if df_sync is not None else 0
        results['fundflow_sync'] = {'success': df_sync is not None, 'time': sync_time, 'count': sync_count}
        print(f"同步版本：{sync_time:.2f}s, {sync_count}只股票")
    except Exception as e:
        results['fundflow_sync'] = {'success': False, 'error': str(e)}
        print(f"同步版本失败：{e}")
    
    print()
    start = time.time()
    try:
        import akshare as ak
        df_ak = ak.stock_individual_fund_flow_rank(indicator="今日")
        ak_time = time.time() - start
        ak_count = len(df_ak) if df_ak is not None else 0
        results['fundflow_ak'] = {'success': df_ak is not None, 'time': ak_time, 'count': ak_count}
        print(f"AKShare 原版：{ak_time:.2f}s, {ak_count}只股票")
    except Exception as e:
        results['fundflow_ak'] = {'success': False, 'error': str(e)}
        print(f"AKShare 原版失败：{e}")
    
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
    
    return results


def main():
    """主函数"""
    print("="*60)
    print("🚀 AKShare 同步版本测试 v2 (修复 API 端点)")
    print(f"📅 时间：{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("="*60 + "\n")
    
    # 运行对比测试
    results = compare_with_akshare()
    
    # 保存测试结果
    test_dir = Path("/root/.openclaw/workspace/data/stock/tests")
    test_dir.mkdir(parents=True, exist_ok=True)
    
    test_file = test_dir / f"sync_test_v2_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    
    # 转换结果为可序列化格式
    serializable_results = {}
    for key, value in results.items():
        serializable_results[key] = {
            'success': value.get('success', False),
            'time': value.get('time', 0),
            'count': value.get('count', 0),
            'error': value.get('error', None)
        }
    
    with open(test_file, 'w', encoding='utf-8') as f:
        json.dump(serializable_results, f, ensure_ascii=False, indent=2)
    
    print(f"\n💾 测试结果已保存：{test_file}")
    
    # 统计成功率
    success_count = sum(1 for r in results.values() if r.get('success'))
    total_count = len(results)
    print(f"\n🎯 成功率：{success_count}/{total_count} ({success_count/total_count*100:.1f}%)")


if __name__ == "__main__":
    main()
