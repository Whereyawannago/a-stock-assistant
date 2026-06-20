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

## 📈 每日股票选股推送任务

**时间:** 每个交易日早上 9:15  
**脚本:** `skills/akshare-stock/scripts/daily_stock_push.py`  
**数据源:** AkShare 实时行情（东方财富网）/ 腾讯财经备选

**检查路径:** `/root/.openclaw/workspace/tasks/stock_daily_pending.json`

如果文件存在且状态为 `pending`:
1. 读取文件中的消息内容和 `target` 字段
2. 使用 `message` 工具发送到飞书：`target: <文件中的 target 值>`
3. 更新状态为 `sent`，添加 `sent_at` 时间戳

**选股策略:**
- 涨跌幅：2% - 7%（避免追高涨停）
- 量比：≥ 1.5（放量）
- 换手率：≥ 1%（活跃）
- 股价：5 - 100 元
- 流通市值：≥ 50 亿

**数据记录:** `data/stock/stock_daily_YYYYMMDD.json`

**注意:**
- crontab 每个交易日 9:15 创建任务
- 非交易日也会创建提示消息
- 东方财富失败时自动切换腾讯财经
- heartbeat 检查后发送

---

## 📊 龙虎榜日报推送任务

**时间:** 每个交易日下午 17:00  
**脚本:** `skills/akshare-stock/scripts/lhb_daily_push.py`  
**数据源:** AkShare 龙虎榜数据（东方财富网）

**检查路径:** `/root/.openclaw/workspace/tasks/lhb_daily_pending.json`

如果文件存在且状态为 `pending`:
1. 读取文件中的消息内容和 `target` 字段
2. 使用 `message` 工具发送到飞书：`target: <文件中的 target 值>`
3. 更新状态为 `sent`，添加 `sent_at` 时间戳

**数据记录:** `data/stock/lhb_YYYYMMDD.json`

**注意:**
- crontab 每个交易日 17:00 创建任务
- 获取最新上榜日期数据
- 按上榜原因分类展示
- heartbeat 检查后发送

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

## 📊 TrendRadar 热点推送任务

**推送时间:** 每天早上 09:00 和晚上 20:00  
**推送内容:** 全部热点（按关键词分类）  
**数据保留:** 最近 7 天（自动清理）

**检查流程:**

1. **检查当前时间** 是否接近推送时间（09:00 或 20:00，前后 30 分钟内）
2. **检查今日是否已推送** 对应时段
3. **运行 TrendRadar** 获取最新数据：
   ```bash
   cd /root/.openclaw/workspace/TrendRadar && python3 -m trendradar
   ```
4. **读取数据库** 提取匹配的新闻
5. **格式化消息** 通过 `message` 工具发送到飞书

**数据位置:**
- 数据库：`/root/.openclaw/workspace/TrendRadar/output/news/YYYY-MM-DD.db`
- 推送记录：`/root/.openclaw/workspace/TrendRadar/push_log.json`

**推送格式:**
```
📊 TrendRadar 热点推送
🕐 更新时间：YYYY-MM-DD HH:MM

🔥 [分类名] (N 条)
  1. [平台#排名] 新闻标题
  2. [平台#排名] 新闻标题
  ...

━━━━━━━━━━━━━━━━━━
💡 回复关键词查看详细信息
```

**数据清理:**
- 每次晚间推送后（20:00）运行清理脚本
- 删除 7 天前的数据库文件
- 清理旧推送记录
- 命令：`python3 scripts/cleanup.py`

---

**状态追踪:** `memory/heartbeat-state.json`

**检查频率:** 每天 2-4 次，memory 维护每 2-3 天一次
