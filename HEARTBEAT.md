# HEARTBEAT.md - Periodic Maintenance Tasks

## 🔄 Memory Maintenance (每 2-3 天执行一次)

检查以下事项：

1. **回顾 memory/ 目录**
   - 读取最近 3 天的 `memory/YYYY-MM-DD.md` 文件
   - 识别值得保留的洞察、决策、教训

2. **更新 MEMORY.md**
   - 将有价值的内容提炼到对应分类
   - 添加标签：#project #preference #lesson #goal #knowledge

3. **清理过时信息**
   - 标记或删除已完成/过期的项目
   - 保持文件精简，避免 token 浪费

4. **记录维护日志**
   - 在 MEMORY.md 的维护日志表中添加记录

## 📋 其他定期检查

- [ ] 检查是否有紧急邮件/消息
- [ ] 查看未来 24-48h 的日历事件
- [ ] 确认天气情况（如用户可能外出）

## 📰 HackerNews 每日推送任务

**检查路径:** `/root/.openclaw/workspace/tasks/hn_daily_pending.json`

如果文件存在且状态为 `pending`:
1. 读取文件中的消息内容和 `target` 字段
2. 使用 `message` 工具发送到飞书：`target: <文件中的 target 值>`
3. 更新状态为 `sent`，添加 `sent_at` 时间戳

**注意:** 
- crontab 每天早上 9:00 创建任务
- heartbeat 检查后发送
- **任务文件已包含 target 字段**，直接使用该值发送

---

## 📚 Java 学习提醒任务

**时间:** 每天晚上 21:30  
**脚本:** `scripts/java_study_reminder.py`

**检查路径:** `/root/.openclaw/workspace/tasks/java_study_pending.json`

如果文件存在且状态为 `pending`:
1. 读取文件中的消息内容和 `target` 字段
2. 使用 `message` 工具发送到飞书：`target: <文件中的 target 值>`
3. 更新状态为 `sent`，添加 `sent_at` 时间戳

**学习记录:** `data/java_study/java_study_YYYY-MM-DD.json`

---

## 📊 A 股选股报告任务

**检查路径:** `/root/.openclaw/workspace/projects/a-stock-assistant/tasks/stock_report_pending.json`

如果文件存在且状态为 `pending`:
1. 读取文件中的消息内容和 `target` 字段
2. 使用 `message` 工具发送到飞书：`target: <文件中的 target 值>`
3. 更新状态为 `sent`，添加 `sent_at` 时间戳
4. 记录回测数据到 `data/backtest/backtest_YYYYMMDD.json`

**注意:**
- crontab 每天 15:30 和 16:00 运行选股程序
- heartbeat 检查后发送
- 保存回测数据用于后续分析

---

**状态追踪:** `memory/heartbeat-state.json`

**检查频率:** 每天 2-4 次，memory 维护每 2-3 天一次
