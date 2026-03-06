#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
诊断东方财富和新浪财经 API 失败原因
"""

import requests
import json

print("=" * 60)
print("数据源 API 诊断测试")
print("=" * 60)

# ============== 测试 1: 东方财富 API ==============
print("\n1️⃣  测试东方财富 API")
print("-" * 40)

url_east = "http://push2.eastmoney.com/api/qt/clist/get"
params_east = {
    "pn": 1,
    "pz": 10,
    "po": "1",
    "np": "1",
    "ut": "bd1d9ddb04089700cf9c27f6f7426281",
    "fltt": "2",
    "invt": "2",
    "fid": "f3",
    "fs": "m:90 t:3",
    "fields": "f12,f14,f2,f3"
}

try:
    print(f"请求 URL: {url_east}")
    print(f"参数：{params_east}")
    
    response = requests.get(url_east, params=params_east, timeout=10)
    print(f"状态码：{response.status_code}")
    print(f"响应长度：{len(response.content)} bytes")
    
    if response.status_code == 200:
        data = response.json()
        print(f"✅ JSON 解析成功")
        print(f"数据结构：{list(data.keys())}")
        if data.get("data") and data["data"].get("diff"):
            print(f"✅ 获取到 {len(data['data']['diff'])} 条数据")
            print(f"示例数据：{data['data']['diff'][0]}")
        else:
            print(f"❌ 数据为空")
    else:
        print(f"❌ HTTP 错误：{response.status_code}")
        
except requests.exceptions.ConnectionError as e:
    print(f"❌ 连接错误：{e}")
except requests.exceptions.Timeout as e:
    print(f"❌ 超时：{e}")
except json.JSONDecodeError as e:
    print(f"❌ JSON 解析失败：{e}")
    print(f"原始响应：{response.text[:200]}")
except Exception as e:
    print(f"❌ 未知错误：{e}")

# ============== 测试 2: 新浪财经 API ==============
print("\n2️⃣  测试新浪财经 API")
print("-" * 40)

url_sina = "http://vip.stock.finance.sina.com.cn/quotes_service/api/json_v2.php/Market_Center.getHQNodeDataSimple"
params_sina = {
    "node": "hybk",
    "page": 1,
    "num": 10,
    "sort": "changepercent",
    "asc": 0
}

try:
    print(f"请求 URL: {url_sina}")
    print(f"参数：{params_sina}")
    
    response = requests.get(url_sina, params=params_sina, timeout=10)
    print(f"状态码：{response.status_code}")
    print(f"响应长度：{len(response.content)} bytes")
    
    if response.status_code == 200:
        # 检查响应类型
        content_type = response.headers.get('Content-Type', '')
        print(f"Content-Type: {content_type}")
        
        if 'application/json' in content_type:
            data = response.json()
            print(f"✅ JSON 解析成功")
            print(f"数据类型：{type(data)}")
            if isinstance(data, list) and len(data) > 0:
                print(f"✅ 获取到 {len(data)} 条数据")
                print(f"示例数据：{data[0]}")
            else:
                print(f"❌ 数据为空或格式异常")
        else:
            print(f"⚠️ 非 JSON 响应")
            print(f"前 500 字符：{response.text[:500]}")
    else:
        print(f"❌ HTTP 错误：{response.status_code}")
        
except requests.exceptions.ConnectionError as e:
    print(f"❌ 连接错误：{e}")
except requests.exceptions.Timeout as e:
    print(f"❌ 超时：{e}")
except json.JSONDecodeError as e:
    print(f"❌ JSON 解析失败：{e}")
    print(f"原始响应：{response.text[:200]}")
except Exception as e:
    print(f"❌ 未知错误：{e}")

# ============== 测试 3: 网络连通性 ==============
print("\n3️⃣  测试网络连通性")
print("-" * 40)

test_urls = [
    ("东方财富", "http://www.eastmoney.com"),
    ("新浪财经", "http://www.sina.com.cn"),
    ("腾讯财经", "http://stockapp.finance.qq.com"),
]

for name, url in test_urls:
    try:
        response = requests.get(url, timeout=5)
        if response.status_code == 200:
            print(f"✅ {name}: 连通")
        else:
            print(f"⚠️ {name}: HTTP {response.status_code}")
    except Exception as e:
        print(f"❌ {name}: {e}")

# ============== 总结 ==============
print("\n" + "=" * 60)
print("诊断完成")
print("=" * 60)
print("\n可能的原因:")
print("1. 网络连接问题 (服务器在海外)")
print("2. API 接口变更或限流")
print("3. 需要特定的 User-Agent 或 Referer")
print("4. 需要代理或国内网络环境")
print("\n建议:")
print("1. 检查服务器网络环境")
print("2. 添加请求头模拟浏览器")
print("3. 考虑使用国内服务器")
print("4. 使用本地缓存作为降级方案")
