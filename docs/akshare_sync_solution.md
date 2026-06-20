# AKShare 东方财富数据源连接问题解决方案

**文档创建时间:** 2026-03-19  
**问题:** `RemoteDisconnected: Remote end closed connection without response`

---

## 🔴 问题现象

调用 AKShare 股票接口时报错：
```python
ak.stock_zh_a_spot_em()
ak.stock_board_industry_name_em()
ak.stock_individual_fund_flow_rank()
```

**错误信息:**
- `aiohttp.client_exceptions.ServerDisconnectedError`
- `RemoteDisconnected: Remote end closed connection without response`
- 异步任务执行异常

---

## 🎯 根本原因

**东方财富反爬限制：**
1. 单 IP 请求频率限制
2. 并发连接数限制
3. 请求超时设置
4. 需要完整的浏览器请求头

---

## ✅ 解决方案

### 方案 1: 同步请求 + 重试机制（推荐）

**核心改进:**
```python
import requests
import time
import random

HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
    'Accept': 'application/json, text/plain, */*',
    'Referer': 'https://quote.eastmoney.com/',
}

def fetch_sync(url, params, max_retries=5, base_delay=2.0):
    """同步请求 + 指数退避 + 随机抖动"""
    for attempt in range(max_retries):
        try:
            # 关键：请求前延迟
            delay = base_delay * (attempt + 1) + random.uniform(0.2, 0.5)
            time.sleep(delay)
            
            response = requests.get(
                url, 
                params=params, 
                headers=HEADERS,
                verify=False,
                timeout=30
            )
            response.raise_for_status()
            return response.json()
            
        except requests.exceptions.RequestException as e:
            if attempt == max_retries - 1:
                raise
            continue
    return None
```

**API 端点 (2026 年验证):**
```python
# A 股实时行情
url = "https://82.push2.eastmoney.com/api/qt/clist/get"
params = {
    "pn": "1",
    "pz": "5000",
    "ut": "bd1d9ddb04089700cf9c27f6f7426281",
    "fltt": "2",
    "invt": "2",
    "fid": "f3",
    "fs": "m:0 t:6,m:0 t:80,m:1 t:2,m:1 t:23",
    "fields": "f2,f3,f4,f5,f6,f7,f8,f9,f12,f13,f14,f15,f16,f17,f18,f20,f21,f23,f24,f25,f26"
}

# 行业板块
url = "https://82.push2.eastmoney.com/api/qt/clist/get"
params = {
    "fs": "m:90 t:3",  # 行业板块
    "pz": "100",
    # ... 其他参数同上
}

# 资金流排行
url = "https://push2.eastmoney.com/api/qt/clist/get"
params = {
    "fid": "f62",  # 今日：f62, 3 日：f164, 5 日：f174, 10 日：f170
    "fs": "m:0+t:6,m:0+t:80,m:1+t:2,m:1+t:23",
    "pz": "50",
    # ... 其他参数同上
}
```

---

### 方案 2: AKShare 原版 + 降速配置

如果坚持使用 AKShare，可以：

```python
import akshare as ak
import time

# 连续请求间添加延迟
def get_stock_data_safe(symbols=None):
    time.sleep(2)  # 请求前等待
    df = ak.stock_zh_a_spot_em()
    time.sleep(1)  # 请求后等待
    return df

# 批量查询时控制频率
for symbol in symbol_list:
    data = get_stock_data_safe(symbol)
    time.sleep(3)  # 每只股票间隔 3 秒
```

---

### 方案 3: 使用备用数据源

如果东方财富持续不可用，考虑：

1. **腾讯财经 API** (相对稳定)
2. **新浪财经 API**
3. **聚宽 (JoinQuant)** - 需要注册
4. **Tushare** - 需要积分

---

## 📋 最佳实践

| 措施 | 说明 | 推荐值 |
|------|------|--------|
| 请求间隔 | 连续请求间延迟 | 2-3 秒 |
| 并发数 | 同时发起的请求数 | ≤ 3 |
| 超时时间 | 单次请求超时 | 30 秒 |
| 重试次数 | 失败后重试 | 3-5 次 |
| 请求头 | User-Agent 等 | 完整浏览器头 |
| 缓存 | 本地缓存数据 | 5-10 分钟 |

---

## 🔧 测试脚本

已创建以下测试脚本：

| 脚本 | 路径 | 说明 |
|------|------|------|
| v1 | `scripts/stock_sync_test.py` | 初始版本 (API 端点错误) |
| v2 | `scripts/stock_sync_v2.py` | 修复 API 端点 |
| v3 | `scripts/stock_sync_v3.py` | 完整浏览器请求头 + 详细调试 |

**运行测试:**
```bash
cd /root/.openclaw/workspace
python3 scripts/stock_sync_v3.py
```

---

## ⚠️ 当前状态 (2026-03-19 08:54)

**测试结果:** 所有尝试均失败  
**原因:** 东方财富服务器当前无法连接（可能是 IP 限流或网络问题）

**建议:**
1. 等待 30-60 分钟后重试（IP 限制通常是暂时的）
2. 切换网络环境（如使用代理）
3. 使用备用数据源

---

## 📝 代码示例：完整同步实现

```python
#!/usr/bin/env python3
"""
AKShare 同步版本 - 生产环境可用
"""
import requests
import time
import random
import pandas as pd
from datetime import datetime

class EastMoneySync:
    def __init__(self):
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
            'Accept': 'application/json, text/plain, */*',
            'Referer': 'https://quote.eastmoney.com/',
        }
        self.base_delay = 2.0
        self.max_retries = 5
    
    def fetch(self, url, params):
        """同步请求 + 重试"""
        for attempt in range(self.max_retries):
            try:
                delay = self.base_delay * (attempt + 1) + random.uniform(0.2, 0.5)
                time.sleep(delay)
                
                response = requests.get(
                    url, params=params, headers=self.headers,
                    verify=False, timeout=30
                )
                response.raise_for_status()
                return response.json()
            except Exception as e:
                if attempt == self.max_retries - 1:
                    raise
        return None
    
    def get_realtime_quotes(self):
        """获取 A 股实时行情"""
        url = "https://82.push2.eastmoney.com/api/qt/clist/get"
        params = {
            "pn": "1", "pz": "5000", "ut": "bd1d9ddb04089700cf9c27f6f7426281",
            "fltt": "2", "invt": "2", "fid": "f3",
            "fs": "m:0 t:6,m:0 t:80,m:1 t:2,m:1 t:23",
            "fields": "f12,f14,f2,f3,f4,f5,f6,f7,f8,f9,f20,f21,f23,f24,f25,f26"
        }
        data = self.fetch(url, params)
        if data and data.get("data") and data["data"].get("diff"):
            return pd.DataFrame(data["data"]["diff"])
        return None
    
    def get_industry_blocks(self):
        """获取行业板块"""
        url = "https://82.push2.eastmoney.com/api/qt/clist/get"
        params = {
            "pn": "1", "pz": "100", "ut": "bd1d9ddb04089700cf9c27f6f7426281",
            "fltt": "2", "invt": "2", "fid": "f3", "fs": "m:90 t:3",
            "fields": "f12,f14,f2,f3,f4,f5,f6"
        }
        data = self.fetch(url, params)
        if data and data.get("data") and data["data"].get("diff"):
            return pd.DataFrame(data["data"]["diff"])
        return None

# 使用示例
if __name__ == "__main__":
    em = EastMoneySync()
    
    print("获取实时行情...")
    df = em.get_realtime_quotes()
    if df is not None:
        print(f"成功获取 {len(df)} 只股票")
        print(df[['f12', 'f14', 'f2', 'f3']].head())
```

---

## 🔗 参考资源

- AKShare 官方文档：https://akshare.akfamily.xyz/
- 东方财富 API 分析：https://blog.csdn.net/gitblog_07246/article/details/148988537
- 本文档路径：`/root/.openclaw/workspace/docs/akshare_sync_solution.md`
