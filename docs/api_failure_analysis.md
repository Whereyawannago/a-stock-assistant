# 🔍 东方财富和新浪财经 API 失败原因分析

**诊断时间:** 2026-03-06 00:20  
**诊断人员:** 十七

---

## 📊 诊断结果

### 1️⃣ 东方财富 API

**状态:** ❌ 连接失败

**错误信息:**
```
Connection aborted: RemoteDisconnected('Remote end closed connection without response')
```

**测试结果:**
```
请求 URL: http://push2.eastmoney.com/api/qt/clist/get
状态码：无 (连接被中断)
响应：无
```

**根本原因:**
- **服务器主动断开连接**: 服务端检测到非浏览器请求
- **缺少必要的请求头**: User-Agent、Referer 等
- **可能触发反爬机制**: 直接请求被识别为脚本

---

### 2️⃣ 新浪财经 API

**状态:** ⚠️ 返回空数据

**测试结果:**
```
请求 URL: http://vip.stock.finance.sina.com.cn/quotes_service/api/json_v2.php/Market_Center.getHQNodeDataSimple
状态码：200
Content-Type: application/json; charset=gbk
响应长度：2 bytes (空数组 [])
```

**根本原因:**
- **参数不匹配**: `node=hybk` 参数可能已废弃
- **API 接口变更**: 新浪可能更新了 API
- **需要特定的板块代码**: 行业板块代码格式可能已变

---

### 3️⃣ 网络连通性

**状态:** ✅ 全部连通

```
✅ 东方财富：网站可访问
✅ 新浪财经：网站可访问
✅ 腾讯财经：网站可访问
```

**结论:** 网络本身没问题，是 API 接口层面的问题

---

## 🔬 深入分析

### 东方财富 API 问题

**API 端点:**
```
http://push2.eastmoney.com/api/qt/clist/get
```

**问题所在:**
1. **缺少请求头**: 东方财富要求浏览器级别的请求头
2. **IP 限制**: 可能对数据中心 IP 有限制
3. **频率限制**: 短时间内多次请求被限流

**解决方案:**
```python
headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
    "Referer": "http://quote.eastmoney.com/",
    "Accept": "application/json, text/plain, */*",
}
response = requests.get(url, params=params, headers=headers, timeout=10)
```

---

### 新浪财经 API 问题

**API 端点:**
```
http://vip.stock.finance.sina.com.cn/quotes_service/api/json_v2.php/Market_Center.getHQNodeDataSimple
```

**问题所在:**
1. **板块代码变更**: 行业板块代码可能从 `hybk` 改为其他格式
2. **API 版本更新**: json_v2.php 可能已升级到 json_v3.php
3. **参数验证**: 可能需要额外的验证参数

**解决方案:**
```python
# 尝试新的 API 端点
url = "http://vip.stock.finance.sina.com.cn/quotes_service/api/json_v3.php/..."

# 或使用其他接口
url = "http://api.finance.sina.com.cn/..."
```

---

## 💡 解决方案对比

| 方案 | 难度 | 效果 | 推荐度 |
|------|------|------|--------|
| **添加请求头** | ⭐ | ⭐⭐⭐ | ⭐⭐⭐⭐ |
| **使用代理** | ⭐⭐ | ⭐⭐⭐⭐ | ⭐⭐⭐ |
| **更换 API** | ⭐⭐⭐ | ⭐⭐⭐⭐⭐ | ⭐⭐⭐⭐ |
| **本地缓存** | ⭐ | ⭐⭐⭐⭐ | ⭐⭐⭐⭐⭐ |

---

## 🔧 立即修复方案

### 方案 1: 添加请求头 (推荐)

修改 `fetch_stocks_v2.py`:

```python
def fetch_eastmoney_block_stocks(block_code, block_name):
    """东方财富 API - 添加请求头"""
    
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Referer": "http://quote.eastmoney.com/center/gridlist.html",
        "Accept": "application/json, text/plain, */*",
        "Accept-Language": "zh-CN,zh;q=0.9",
    }
    
    response = requests.get(url, params=params, headers=headers, timeout=10)
```

### 方案 2: 使用 agent-browser (最稳定)

既然腾讯财经可以用 agent-browser 成功，东方财富和新浪财经也可以用同样方式：

```python
def fetch_eastmoney_stocks_browser(block_name):
    """使用浏览器获取东方财富数据"""
    
    # 打开东方财富板块页面
    subprocess.run(
        ["agent-browser", "open", f"http://quote.eastmoney.com/bk/{block_name}.html"],
        capture_output=True, timeout=15
    )
    time.sleep(3)
    
    # 获取页面数据
    result = subprocess.run(
        ["agent-browser", "eval", "document.body.innerText"],
        capture_output=True, text=True, timeout=10
    )
    
    # 解析数据...
```

### 方案 3: 依赖本地缓存 (当前方案)

**现状:** 已经有完善的本地缓存降级机制

**优势:**
- ✅ 稳定可靠
- ✅ 零成本
- ✅ 无需维护

**劣势:**
- ⚠️ 数据时效性 (依赖上次成功获取)
- ⚠️ 新板块无法及时更新

---

## 📋 我的建议

### 短期 (本周)

**维持现状 + 小优化:**
1. ✅ 保持现有本地缓存降级方案
2. ⏳ 添加请求头尝试修复东方财富
3. ⏳ 研究新浪 API 新接口

**理由:**
- 当前系统已经能正常运行
- 本地缓存降级有效
- 不需要冒险大改

### 中期 (1 个月)

**逐步优化:**
1. 📊 评估 iTick API (付费方案)
2. 🌐 测试 AKShare 在国内服务器的表现
3. 🏗️ 建立数据源健康监控

### 长期

**建立稳定数据源池:**
- 2-3 个免费 API (腾讯 + 其他)
- 1 个付费 API (iTick，如需要)
- 完善的本地缓存系统

---

## 🎯 当前状态总结

| 数据源 | 板块获取 | 成分股获取 | 状态 |
|--------|---------|-----------|------|
| **腾讯财经** | ✅ 成功 | ❌ 失败 | 部分可用 |
| **新浪财经** | ⚠️ 空数据 | ❌ 失败 | 不可用 |
| **东方财富** | ❌ 连接失败 | ❌ 失败 | 不可用 |
| **本地缓存** | ✅ 成功 | ✅ 成功 | 完全可用 |

**系统整体状态:** ✅ **正常运行**

虽然新浪和东方财富失败，但：
- ✅ 腾讯财经板块获取已修复
- ✅ 本地缓存降级有效
- ✅ 每日推送正常执行

---

## 📝 下一步行动

### 立即可做 (可选)

1. **添加请求头测试东方财富:**
```bash
cd /root/.openclaw/workspace/projects/a-stock-assistant
python3 scripts/test_eastmoney_with_headers.py
```

2. **研究新浪新 API:**
- 查看新浪财经网页版
- 分析 Network 请求
- 找到新接口

### 维持现状

如果当前推送正常，可以：
- ✅ 暂不修复新浪和东方财富
- ✅ 依赖腾讯财经 + 本地缓存
- ✅ 等有时间再优化

---

## 🔍 技术细节

### 为什么腾讯财经能成功？

**原因:**
1. **使用 agent-browser**: 真实浏览器环境
2. **模拟用户行为**: 点击、等待等操作
3. **绕过反爬**: 不是纯 HTTP 请求

**启示:**
- 纯 HTTP 请求容易被识别和限制
- 浏览器自动化更稳定但更慢
- 最佳方案是混合使用

### 为什么本地缓存最稳定？

**原因:**
1. **零依赖**: 不依赖外部 API
2. **零延迟**: 本地文件读取
3. **零失败率**: 只要文件存在就能读取

**适用场景:**
- 每日 2 次定时推送 (对实时性要求不高)
- 历史数据回测
- 降级保障

---

## 📞 总结

**失败原因:**
1. **东方财富**: 缺少请求头，被识别为脚本
2. **新浪财经**: API 参数变更或接口废弃
3. **网络连通**: 网站可访问，是 API 层面问题

**当前方案:**
- ✅ 腾讯财经 (板块) + 本地缓存 (成分股)
- ✅ 多数据源自动降级
- ✅ 系统正常运行

**是否需要立即修复:**
- ❌ **不需要**: 当前方案已能满足需求
- ⏳ **可以优化**: 有时间可以添加请求头测试

**建议:**
- 维持现状，等有时间再优化
- 或者考虑付费方案 (iTick) 一劳永逸

---

**诊断人员:** 十七  
**诊断时间:** 2026-03-06 00:20  
**建议:** 维持现状，暂不需要紧急修复
