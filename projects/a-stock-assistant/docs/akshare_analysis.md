# 📊 AKShare 数据源可行性分析

**测试时间:** 2026-03-05 23:35  
**AKShare 版本:** 1.18.30  
**测试状态:** ⚠️ 部分可用

---

## 🔍 测试结果

### ✅ 可用功能

| 功能 | 状态 | 说明 |
|------|------|------|
| 个股历史行情 | ✅ 成功 | `stock_zh_a_hist` 可获取日 K 数据 |
| 历史数据质量 | ✅ 良好 | 数据完整，包含开盘/收盘/最高/最低/成交量等 |

**测试示例:**
```python
df = ak.stock_zh_a_hist(symbol="002594", period="daily", start_date="20260201")
# ✅ 获取到 18 条记录 (比亚迪 2 月至今数据)
```

### ❌ 失败功能

| 功能 | 状态 | 错误信息 |
|------|------|----------|
| A 股实时行情 | ❌ 失败 | Connection aborted |
| 板块资金流向 | ❌ 失败 | 参数错误 + 网络问题 |
| 行业板块列表 | ❌ 失败 | Connection aborted |
| 板块成分股 | ❌ 失败 | Connection aborted |

**失败原因分析:**
1. **网络连接问题**: 东方财富/新浪等数据源接口可能限流
2. **API 参数变更**: `stock_sector_fund_flow_rank(indicator="5 日")` 参数不匹配
3. **页面结构变更**: 类似腾讯财经问题

---

## 📚 AKShare 简介

**AKShare** 是一个开源的 Python 财经数据接口库：

- **GitHub:** https://github.com/akfamily/akshare
- **文档:** https://akshare.akfamily.xyz
- **许可证:** MIT (免费开源)
- **数据源:** 东方财富、新浪、同花顺等 (爬虫聚合)

### 主要特点

**优点:**
- 🆓 **完全免费**: 无需 API key
- 📦 **功能丰富**: 股票、基金、期货、债券、外汇等
- 🐍 **Python 原生**: 直接返回 pandas DataFrame
- 📖 **文档完善**: 中文文档，示例丰富
- 🔄 **持续维护**: 活跃项目，版本更新频繁

**缺点:**
- ⚠️ **依赖第三方**: 数据源网站变更会导致接口失效
- ⚠️ **无官方支持**: 社区维护，稳定性依赖作者
- ⚠️ **网络敏感**: 需要稳定的国内网络环境
- ⚠️ **限流风险**: 高频请求可能被目标网站封禁

---

## 🎯 与现有方案对比

| 维度 | 现有免费 API | 本地缓存 | iTick | **AKShare** |
|------|-------------|----------|-------|-------------|
| **成本** | 免费 | 免费 | 付费 | ✅ 免费 |
| **稳定性** | ⚠️ 中等 | ✅ 高 | ✅ 高 | ⚠️ 中等 |
| **数据质量** | 中 | 中 | 高 | ✅ 中高 |
| **接入难度** | 简单 | 简单 | 中等 | ✅ 简单 |
| **实时性** | 延迟 | N/A | 实时 | ⚠️ 延迟 |
| **历史数据** | ❌ 无 | ✅ 有 | ✅ 有 | ✅ 有 |
| **维护成本** | 低 | 低 | 低 | ⚠️ 中 |
| **技术支持** | ❌ 无 | N/A | ✅ 有 | ⚠️ 社区 |

---

## 💡 集成方案

### 方案 A: 作为历史数据源 (推荐)

**用途:** 用于回测、历史分析

```python
# fetch_blocks_v2.py 新增
def fetch_akshare_history(symbol, start_date, end_date):
    """获取个股历史行情"""
    df = ak.stock_zh_a_hist(
        symbol=symbol,
        period="daily",
        start_date=start_date,
        end_date=end_date
    )
    return df
```

**优点:**
- ✅ 历史数据稳定可靠
- ✅ 不受实时 API 限制
- ✅ 适合回测策略验证

### 方案 B: 作为备用实时数据源

**用途:** 当其他数据源失败时使用

```python
# fetch_blocks_v2.py 新增
def fetch_akshare_blocks():
    """获取板块数据 (备用)"""
    try:
        # 行业板块
        df = ak.stock_board_industry_name_em()
        return df
    except:
        return None
```

**优先级:**
```
1. 腾讯财经 (免费)
2. 新浪财经 (免费)
3. 东方财富 (免费)
4. 本地缓存 (降级)
5. AKShare (备用) ⭐
6. iTick (付费备用)
```

### 方案 C: 混合模式 (最佳)

```python
# 实时数据：优先使用免费 API
# 历史数据：使用 AKShare
# 降级方案：本地缓存
# 最终保障：iTick (如购买)

def get_stock_data(symbol, is_realtime=True):
    if is_realtime:
        # 尝试免费实时 API
        data = fetch_from_free_apis(symbol)
        if data:
            return data
    
    # 实时失败，使用历史数据
    return fetch_akshare_history(symbol)
```

---

## 🔧 实施步骤

### 1. 创建 AKShare 适配器

```python
# scripts/fetch_akshare_adapter.py
import akshare as ak
import pandas as pd
from datetime import datetime

class AKShareAdapter:
    """AKShare 数据源适配器"""
    
    def __init__(self):
        self.source = "akshare"
    
    def fetch_stock_history(self, symbol, start_date, end_date=None):
        """获取个股历史行情"""
        try:
            df = ak.stock_zh_a_hist(
                symbol=symbol,
                period="daily",
                start_date=start_date,
                end_date=end_date or datetime.now().strftime("%Y%m%d")
            )
            
            # 标准化列名
            df = df.rename(columns={
                '日期': 'date',
                '收盘': 'close',
                '开盘': 'open',
                '最高': 'high',
                '最低': 'low',
                '成交量': 'volume',
                '成交额': 'turnover',
                '涨跌幅': 'change_pct'
            })
            
            return df
        except Exception as e:
            print(f"AKShare 获取历史数据失败：{e}")
            return None
    
    def fetch_sector_rank(self, indicator="当日"):
        """获取板块资金流向排名"""
        try:
            df = ak.stock_sector_fund_flow_rank(indicator=indicator)
            return df
        except Exception as e:
            print(f"AKShare 获取板块排名失败：{e}")
            return None
    
    def fetch_industry_blocks(self):
        """获取行业板块列表"""
        try:
            df = ak.stock_board_industry_name_em()
            return df
        except Exception as e:
            print(f"AKShare 获取行业板块失败：{e}")
            return None
    
    def fetch_block_stocks(self, block_name):
        """获取板块成分股"""
        try:
            df = ak.stock_board_industry_cons_em(symbol=block_name)
            return df
        except Exception as e:
            print(f"AKShare 获取成分股失败：{e}")
            return None
```

### 2. 集成到多数据源系统

```python
# fetch_blocks_v2.py 更新
sources = [
    ("腾讯财经", fetch_tencent_blocks),
    ("新浪财经", fetch_sina_blocks),
    ("东方财富", fetch_eastmoney_blocks),
    ("本地缓存", lambda: fetch_cached_blocks(days_back=3)),
    ("AKShare", fetch_akshare_blocks),  # 新增
]
```

### 3. 添加重试机制

```python
def fetch_with_retry(fetch_func, max_retries=3):
    """带重试的数据获取"""
    for i in range(max_retries):
        try:
            result = fetch_func()
            if result is not None:
                return result
        except Exception as e:
            print(f"第 {i+1} 次尝试失败：{e}")
            time.sleep(1)
    return None
```

---

## ⚠️ 注意事项

### 1. 网络环境要求

- 🇨🇳 **需要国内 IP**: 数据源主要是国内网站
- 🌐 **代理配置**: 海外服务器可能需要代理
- ⏱️ **超时设置**: 建议设置 10-15 秒超时

### 2. 限流风险

```python
# 建议添加请求间隔
import time
time.sleep(0.5)  # 每次请求间隔 500ms

# 或使用装饰器
def rate_limit(calls=10, period=60):
    """限制 60 秒内最多 10 次调用"""
    pass
```

### 3. 版本兼容性

```bash
# 固定 AKShare 版本
pip install akshare==1.18.30

# 或定期更新
pip install --upgrade akshare
```

### 4. 错误处理

```python
try:
    df = ak.stock_zh_a_hist(symbol="002594")
except ak.exceptions.DataParsingError:
    print("数据解析失败")
except ak.exceptions.NetworkError:
    print("网络错误")
except Exception as e:
    print(f"未知错误：{e}")
```

---

## 📊 成本估算

| 项目 | 成本 |
|------|------|
| **AKShare** | ¥0 (免费) |
| **服务器** | ¥0 (现有) |
| **维护时间** | ~2 小时/月 |
| **总计** | **¥0 + 时间** |

---

## 🎯 我的建议

### 短期 (本周)

1. ✅ **集成 AKShare 作为历史数据源**
   - 用于回测和历史分析
   - 稳定性较好

2. ⚠️ **实时数据暂不使用**
   - 网络连接问题待解决
   - 优先使用现有免费 API

3. 📝 **创建 AKShare 测试脚本**
   - 每日定时测试接口可用性
   - 监控数据源状态

### 中期 (1 个月)

1. 📊 **评估实时数据可用性**
   - 如果网络问题解决 → 作为第 5 数据源
   - 如果仍有问题 → 仅用于历史数据

2. 🔄 **优化重试机制**
   - 添加指数退避
   - 智能切换数据源

### 长期

1. 🏗️ **建立数据源健康监控系统**
   - 实时监控各数据源可用性
   - 自动切换最优数据源

2. 📈 **考虑购买 iTick (如需要)**
   - 作为最终保障
   - 仅在其他所有方案都失败时使用

---

## 📝 总结

| 评估维度 | 评分 | 说明 |
|----------|------|------|
| **可行性** | ⭐⭐⭐⭐ | 历史数据可用，实时数据待优化 |
| **成本效益** | ⭐⭐⭐⭐⭐ | 完全免费 |
| **稳定性** | ⭐⭐⭐ | 依赖第三方，网络敏感 |
| **推荐度** | ⭐⭐⭐⭐ | 值得集成，作为历史数据源 |

**最终建议:**
- ✅ **集成 AKShare** 作为历史数据源和备用实时数据源
- ⚠️ **实时数据** 需要解决网络连接问题
- 💰 **成本为零**，值得尝试

---

**下一步行动:**
1. 创建 AKShare 适配器脚本
2. 集成到多数据源系统
3. 测试并监控稳定性
4. 根据结果调整优先级

需要我帮你创建 AKShare 适配器吗？
