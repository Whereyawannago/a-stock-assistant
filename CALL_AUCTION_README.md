# 🌅 集合竞价选股功能快速指南

## 📋 功能说明

在**每个交易日 9:25 分**（集合竞价结束后）自动分析：

1. **选出资金流入前 5 的板块**
2. **在这些板块中选出 5-10 只资金买入意愿强烈的股票**
3. **飞书实时推送分析报告**

---

## 🚀 快速开始

### 方式 1: 手动运行（测试用）

```bash
cd /root/.openclaw/workspace/projects/a-stock-assistant
python3 main_call_auction.py
```

### 方式 2: 设置定时任务（推荐）

```bash
cd /root/.openclaw/workspace/projects/a-stock-assistant/scripts
./setup_cron.sh
```

设置后，系统会在**每个交易日 9:25**自动运行并推送结果。

---

## 📊 输出示例

```
📊 A 股集合竞价分析报告
⏰ 时间：2026-03-04 09:25
━━━━━━━━━━━━━━━━━━━━━━

💰 集合竞价资金流入前 5 板块
━━━━━━━━━━━━━━━━━━━━━━
1. 🏆 半导体
   涨幅：+3.25%
   成交：12.5 亿

2. 🏆 新能源汽车
   涨幅：+2.80%
   成交：10.2 亿

3. 🏆 人工智能
   涨幅：+2.50%
   成交：8.8 亿

4. 🏆 医药生物
   涨幅：+2.10%
   成交：7.5 亿

5. 🏆 消费电子
   涨幅：+1.95%
   成交：6.2 亿

🔥 资金买入意愿强烈股票
━━━━━━━━━━━━━━━━━━━━━━
1. 🚀 中芯国际 (688981)
   所属板块：半导体
   涨幅：+4.50%
   成交：8500 万

2. 🚀 比亚迪 (002594)
   所属板块：新能源汽车
   涨幅：+3.20%
   成交：1.2 亿

... (共 5-10 只)

💡 操作建议
━━━━━━━━━━━━━━━━━━━━━━
✅ 关注资金流入前 3 板块的龙头股
✅ 集合竞价涨幅 3%-7% 为最佳区间
✅ 成交量放大 2 倍以上更可靠
⚠️ 注意：9:30 开盘后需观察实际走势
⚠️ 本分析仅供参考，不构成投资建议
```

---

## ⚙️ 配置说明

### 1. 配置飞书推送（可选）

编辑 `config/config.py`:

```python
# 添加飞书 Webhook
FEISHU_WEBHOOK = "https://open.feishu.cn/open-apis/bot/v2/hook/xxx"
```

### 2. 调整筛选条件（可选）

在 `config/config.py` 中添加：

```python
# 集合竞价筛选条件
MIN_CHANGE_PCT_CALL_AUCTION = 2.0    # 最小涨幅 2%
MAX_CHANGE_PCT_CALL_AUCTION = 9.5    # 最大涨幅 9.5%
MIN_VOLUME_CALL_AUCTION = 5000       # 最小成交量 5000 手
MIN_TURNOVER_CALL_AUCTION = 5000000  # 最小成交额 500 万
```

---

## 📁 文件说明

| 文件 | 说明 |
|------|------|
| `main_call_auction.py` | 主程序入口 |
| `scripts/fetch_call_auction.py` | 获取集合竞价数据 |
| `scripts/analyze_call_auction.py` | 分析筛选股票 |
| `scripts/report_call_auction.py` | 生成报告并推送 |
| `docs/call_auction_strategy.md` | 详细策略说明 |

---

## 🔧 常见问题

### Q: 数据获取失败？
A: 检查网络连接，确保 agent-browser 已安装
```bash
agent-browser --version
```

### Q: 飞书推送失败？
A: 检查 config.py 中的 FEISHU_WEBHOOK 是否正确配置

### Q: 如何查看日志？
A: 日志文件位置：
```bash
tail -f logs/call_auction.log
```

### Q: 如何取消定时任务？
A: 编辑 crontab:
```bash
crontab -e
# 删除包含 main_call_auction.py 的行
```

---

## 📈 策略逻辑

### 板块筛选
- 按**资金流入评分**排序（成交额 × 涨跌幅）
- 选择前 5 个板块

### 个股筛选
- **涨幅**: 2%-9.5%（排除涨停和弱势）
- **成交量**: >5000 手
- **成交额**: >500 万元
- **买入意愿**: 综合评分高
- **去重**: 同一板块最多选 2 只

---

## ⚠️ 风险提示

1. 集合竞价数据仅供参考，开盘后需验证
2. 本工具不构成投资建议
3. 股市有风险，投资需谨慎

---

## 📞 技术支持

遇到问题？查看日志或联系作者。

**作者:** 十七  
**创建时间:** 2026-03-04
