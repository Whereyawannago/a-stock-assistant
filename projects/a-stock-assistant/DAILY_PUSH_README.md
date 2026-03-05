# A 股选股每日推送任务说明

## 📋 定时任务配置

### 15:30 推送（收盘后）
```bash
30 15 * * 1-5 cd /root/.openclaw/workspace/projects/a-stock-assistant && python3 main.py
```

### 16:00 推送（备用）
```bash
0 16 * * 1-5 cd /root/.openclaw/workspace/projects/a-stock-assistant && bash scripts/daily_push_1600.sh
```

## 🔄 工作流程

```
cron (15:30/16:00) → main.py → 获取板块数据 → 分析 → 生成报告
                  → 创建任务文件 (tasks/stock_report_pending.json)
                  → heartbeat 检查 → 发送飞书 → 更新状态 → 保存回测数据
```

## 📂 关键文件

| 文件 | 说明 |
|------|------|
| `main.py` | 主程序入口 |
| `scripts/daily_push_1600.sh` | 16:00 推送脚本 |
| `tasks/stock_report_pending.json` | 待发送任务文件 |
| `data/backtest/backtest_YYYYMMDD.json` | 回测数据记录 |
| `logs/daily_push_1600.log` | 推送日志 |

## 🎯 任务文件结构

```json
{
  "type": "stock_report_push",
  "created": "2026-03-04T16:00:00.000000",
  "date": "2026-03-04",
  "message": "📊 A 股选股报告...",
  "status": "pending",
  "target": "user:ou_efdd3e7debbcc2b63b75f24ca4902998",
  "note": "16:00 定时推送任务"
}
```

## ✅ heartbeat 处理流程

1. 检查 `tasks/stock_report_pending.json` 是否存在
2. 如果状态为 `pending`：
   - 读取 `message` 和 `target` 字段
   - 使用 `message` 工具发送到飞书
   - 更新状态为 `sent`，添加 `sent_at`
   - 保存回测数据到 `data/backtest/`

## 📊 回测数据记录

回测数据保存在 `data/backtest/backtest_YYYYMMDD.json`，包含：
- 激进型/稳健型推荐股票
- 强势板块列表
- 推送信息（时间、消息 ID、状态）
- 数据说明

## ⚠️ 注意事项

1. **数据获取失败处理**: 如果腾讯财经页面元素变化，可能导致数据获取失败
   - 解决方案：更新 `scripts/fetch_blocks.py` 中的页面解析逻辑
   - 临时方案：使用历史数据示例

2. **飞书推送配置**: 确保 `TOOLS.md` 中配置了正确的飞书用户 ID
   - 路径：`/root/.openclaw/workspace/TOOLS.md`
   - 字段：`Feishu User OpenId`

3. **heartbeat 频率**: 建议每 5-10 分钟检查一次任务文件
   - 可通过 `check_and_send_message.py` 自动检查

## 📝 日志查看

```bash
# 查看今日推送日志
tail -f /root/.openclaw/workspace/projects/a-stock-assistant/logs/daily_push_1600.log

# 查看选股程序日志
tail -f /root/.openclaw/workspace/projects/a-stock-assistant/logs/stock_assistant.log
```

## 🔧 手动触发推送

```bash
cd /root/.openclaw/workspace/projects/a-stock-assistant
python3 main.py
# 然后等待 heartbeat 检查并发送
```

---

**最后更新:** 2026-03-04
**版本:** v0.3.0
