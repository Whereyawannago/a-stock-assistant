# 多数据源配置说明

## 📋 问题背景

2026-03-05 发现腾讯财经页面结构变更，导致原有数据获取脚本失败。为解决此问题，实现了多数据源自动降级机制。

## 🔄 数据源优先级

### 板块数据 (`fetch_blocks_v2.py`)

| 优先级 | 数据源 | 类型 | 说明 |
|--------|--------|------|------|
| 1 | 腾讯财经 | agent-browser | 原有数据源，页面结构变更可能失败 |
| 2 | 新浪财经 | HTTP API | 备用数据源，无需浏览器 |
| 3 | 东方财富 | HTTP API | 备用数据源，数据丰富 |
| 4 | 本地缓存 | 文件系统 | 降级方案，使用最近 3 天数据 |

### 成分股数据 (`fetch_stocks_v2.py`)

| 优先级 | 数据源 | 类型 | 说明 |
|--------|--------|------|------|
| 1 | 腾讯财经 API | HTTP API | 板块成分股数据 |
| 2 | 新浪财经 API | HTTP API | 个股实时行情 |
| 3 | 东方财富 API | HTTP API | 板块成分股数据 |
| 4 | 本地缓存/模拟 | 文件系统 | 降级方案 |

## 🎯 自动降级逻辑

```
尝试数据源 1 (腾讯财经)
  ↓ 失败
尝试数据源 2 (新浪财经)
  ↓ 失败
尝试数据源 3 (东方财富)
  ↓ 失败
使用数据源 4 (本地缓存)
  ↓ 无缓存
生成模拟数据 (仅成分股)
```

## 📊 数据源状态监控

每次运行会记录数据源信息到：
- `data/blocks/blocks_YYYYMMDD.info.json` - 板块数据来源
- `data/stocks/stocks_YYYYMMDD_HHMM.json` - 成分股数据来源

每个数据项包含 `source` 字段：
- `tencent` - 腾讯财经
- `sina` - 新浪财经
- `eastmoney` - 东方财富
- `cache` - 本地缓存
- `mock` - 模拟数据

## 🔧 配置说明

### 添加新数据源

在 `fetch_blocks_v2.py` 或 `fetch_stocks_v2.py` 中：

1. 创建新的 fetch 函数：
```python
def fetch_newsource_blocks():
    """使用新数据源获取板块数据"""
    try:
        print("  [新数据源] 正在请求...")
        # 实现数据获取逻辑
        return blocks
    except Exception as e:
        print(f"  ❌ [新数据源] 获取失败：{e}")
        return None
```

2. 在 `fetch_industry_blocks()` 的 sources 列表中添加：
```python
sources = [
    ("腾讯财经", fetch_tencent_blocks),
    ("新浪财经", fetch_sina_blocks),
    ("东方财富", fetch_eastmoney_blocks),
    ("本地缓存", lambda: fetch_cached_blocks(days_back=3)),
    ("新数据源", fetch_newsource_blocks),  # 新增
]
```

### 调整降级策略

修改 `days_back` 参数控制缓存回溯天数：
```python
# 默认回溯 3 天
("本地缓存", lambda: fetch_cached_blocks(days_back=3)),

# 修改为回溯 7 天
("本地缓存", lambda: fetch_cached_blocks(days_back=7)),
```

## 📈 监控建议

### 每日检查

1. 查看日志文件 `logs/stock_assistant.log`
2. 检查数据源使用频率
3. 如果某个数据源持续失败，考虑调整优先级

### 定期检查

1. 每周测试各数据源可用性
2. 每月清理过期缓存文件
3. 根据数据质量调整数据源优先级

## 🐛 故障排查

### 常见问题

**Q: 所有数据源都失败**
- 检查网络连接
- 检查 API 是否限流
- 查看日志文件详细错误信息

**Q: 数据质量差**
- 检查 `source` 字段，确认使用的数据源
- 对比不同数据源的数据差异
- 调整数据源优先级

**Q: 缓存数据过期**
- 手动删除过期缓存：`rm data/blocks/blocks_*.json`
- 强制使用在线数据源
- 检查定时任务是否正常执行

## 📝 更新日志

- **2026-03-05**: 实现多数据源自动降级机制
  - 新增 `fetch_blocks_v2.py`
  - 新增 `fetch_stocks_v2.py`
  - 更新 `main.py` 使用新版本
  - 添加数据源状态记录

---

**维护者:** 十七
**最后更新:** 2026-03-05
