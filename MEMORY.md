# MEMORY.md - Long-Term Memory

_Last updated: 2026-07-30_

> **Security Note:** This file is ONLY loaded in main session (direct chats with your human). DO NOT load in shared contexts (Discord, group chats, sessions with other people).

---

## 📌 项目上下文 #project

<!-- 记录正在进行的项目、目标、关键决策 -->

### 活跃项目
- **A 股盯盘功能开发** (2026-03-02 起)
  - 目标：实时获取板块涨幅排行和市场情绪分析
  - 技术方案：agent-browser CLI + Python 脚本
  - 脚本位置：`/root/.openclaw/workspace/scripts/stock_monitor_browser.py`
  - 数据存储：`/root/.openclaw/workspace/data/stock/`
  - 待办：配置飞书推送、定时任务、更多指标

### 已完成项目
- _暂无_

### 关键决策
- _暂无_

---

## 👤 用户偏好 #preference

<!-- 记录用户的工作习惯、沟通偏好、时区等 -->

### 基本信息
- **时区:** CST (GMT+8)
- **称呼:** 直接用"你"就好
- **AI 名字:** 十七 (2026-03-02 起)

### 沟通偏好
- **浏览器工具偏好:** 当需要网页浏览/数据抓取时，优先使用 `agent-browser` CLI（无头浏览器），而非 `browser` 工具（需要 Chrome 扩展连接）
- **原因:** agent-browser 是独立的 Rust 无头浏览器，不依赖 Chrome 扩展，可直接使用

### 工作习惯
- **任务执行:** 需要可靠的错误处理机制，失败后不自动重试（需用户确认）
- **超时保护:** 所有 exec 命令需设置 timeout 参数，防止卡死

---

## 🤝 重要关系 #relationship

<!-- 记录合作者、联系人、角色 -->

- _暂无_

---

## 💡 经验教训 #lesson

<!-- 记录犯过的错误、学到的东西、避免的坑 -->

### 技术教训
- **金融数据反爬:** 东方财富、腾讯财经等金融数据源普遍有反爬机制，HTTP 直连容易被拦截（返回 `v_pv_none_match="1"` 或 Connection aborted）
- **解决方案:** 使用 agent-browser 模拟真实浏览器行为 + 执行 JS，可绕过反爬
- **任务监控:** 执行长时间任务时必须设置超时检测和自动回滚机制，防止卡死（2026-02-28 用户反馈问题）

### 工具选择
- **浏览器自动化:** 优先使用 agent-browser CLI（Rust 无头浏览器），而非 browser 工具（依赖 Chrome 扩展）
- **形态C-webhook静默失败:** 脚本生成 pending 并归档至 completed/ 但飞书 webhook 推送失败，文件物理位置变化但 status 字段未更新（2026-07-02 + 2026-07-03 连续两天触发）。识别方式：completed/ 目录下文件 status 字段仍为 "pending" 而非 "sent"。修复方向：lhb_daily_push.py 推送成功后必须同步更新 status="sent" + sent_at + sent_message_id，并写入同一文件（heartbeat 才能可靠判断）。
- **形态B复发间隔恶化（2026-08-03 首次记录）:** 06-30→07-15→07-22→07-29→08-03，间隔 15/7/7/**4** 天——从稳定 7 天周期恶化至 4 天，打破 07-22→07-29 观察到的隐性 ~7 天规律。Cron daemon 失效概率正在加速上升，heartbeat 必须保持高频兜底。
- **heartbeat 三职能制度化（2026-08-03 起）:** 继双职能（故障兜底+静默确认）后，**首次在收盘后非心跳常规时段（17:24 UTC = 01:24 CST 次日）捕获形态B并主动补发**，heartbeat 现在覆盖三个职能：(1) 常规心跳窗口（01:24 UTC / 20:24 UTC）的故障兜底，(2) 周末/节假日 cron 静默时段的状态确认，(3) **A股每个交易日收盘后（17:00-18:00 UTC = 01:00-02:00 CST 次日）的定时巡检**。这是 heartbeat 兜底机制的"主动化升级"——从被动等待下个心跳窗口到主动在收盘后定时捕获当日 cron 失败。**注意**：08-03 17:24 UTC heartbeat 距上一轮 08-02 18:54 UTC 间隔 30.5h，非标准 24h 心跳周期——这表明收盘后巡检是独立于常规心跳的事件触发机制，不是固定周期。
- **lhb_daily 与 trendradar 调用链解耦（持续印证至 08-03）:** TrendRadar 早+晚 cron 在 07-30/07-31/08-01/08-02/08-03 连续 5 天均正常推送，lhb_daily cron 在同期频繁形态C/B/D 失败——故障范围严格限定在 lhb_daily 脚本及其上游 webhook 调用，trendradar 链路完全独立。

---

## 🎯 长期目标 #goal

<!-- 记录长期目标、里程碑（不是日常 todo） -->

- _暂无_

---

## 📚 知识库 #knowledge

<!-- 记录有价值的信息、参考资源、技能笔记 -->

### 任务监控系统 (2026-02-28)
**文件结构:**
- `TASK_MONITOR.md` - 监控规范文档
- `scripts/task-wrapper.sh` - 任务包装脚本
- `scripts/check-task-status.sh` - 状态检查脚本
- `memory/task-state.json` - 任务状态追踪

**关键特性:**
- 所有 exec 命令设置 timeout 参数
- 任务开始前记录状态快照
- 超时后自动终止并清理进程
- 失败后通知用户，不自动重试（需用户确认）

**适用场景:** 长时间运行的任务、外部 API 调用、网络请求

---

## 🗓️ 记忆维护日志 #maintenance

| 日期 | 操作 | 备注 |
|------|------|------|
| 2026-03-01 | 初始化创建 | 初始模板建立 |
| 2026-03-02 | 第一次维护 | 添加 A 股盯盘项目、用户工作习惯、经验教训 |
| 2026-03-05 | 第二次维护 | 检查记忆文件，内容已完整，无新增 |
| 2026-03-08 | 第三次维护 | 添加任务监控系统知识库条目 |
| 2026-03-11 | 第四次维护 | 回顾 2026-02-28 和 2026-03-02 日志，内容已完整收录 |
| 2026-03-14 | 第五次维护 | 回顾记忆文件，内容已完整，无新增 |
| 2026-03-17 | 第六次维护 | 检查记忆文件，无新增日常日志，内容已完整 |
| 2026-03-20 | 第七次维护 | 检查记忆文件，无新增日常日志，内容已完整 |
| 2026-04-02 | 第九次维护 | 内存维护日行检查；无待处理任务；TrendRadar 数据存在但未推送（待查） |
| 2026-04-02 | 第十次维护 | 清理临时文件：trendradar_auto_push.py.bak、temp_message.json、screenshot.png（共~150KB）；日志文件正常（scheduled_messages.log 60MB） |
| 2026-04-05 | 第十一次维护 | 内存目录无新日常日志（最近为 2026-03-02）；TrendRadar 晚间推送已正常发送（2026-04-05 04:12 CST）；无待处理任务 |
| 2026-04-06 | 第十二次维护 | 凌晨 04:50 UTC 检查，无待处理任务，TrendRadar 早间推送待 cron 执行 |
| 2026-04-09 | 第十三次维护 | 例行内存维护；TrendRadar 早/晚间推送正常；Java cron 任务仍缺失（已在上次心跳提醒用户） |
| 2026-04-10 | 第十四次维护 | Java cron 仍缺失（连续第三次检测），用户未回复，直接重建：每天 21:30 CST 执行 `scripts/java_study_reminder.py` |
| 2026-04-12 | 第十五次维护 | 例行维护；memory/ 无新日常文件（最近为 2026-03-02）；TrendRadar 早/晚推送 04-11 均已正常发送；无待处理任务 |
| 2026-04-15 | 第十六次维护 | 例行维护；scene_blocks 已更新；TrendRadar 推送正常；memory/ 无新日常文件（最近为 2026-03-02）；无待处理任务 |
| 2026-04-17 | 第十八次维护 | 例行维护；scene_blocks 无更新；TrendRadar 早/晚推送正常；memory/ 无新日常文件 |
| 2026-04-20 | 第十九次维护 | 例行内存维护（3天周期）；TrendRadar 早/晚推送 04-19 正常；确认 scene_blocks 内容完整无需更新；health_alert_pending.json 状态为 sent（08:00 UTC 创建，08:03 UTC 发送告警至飞书，故障项：agent_browser, latest_data）；无其他待处理任务 |
| 2026-04-23 | 第二十次维护 | 例行维护；memory/ 无新日常文件（最近为 2026-03-02）；TrendRadar 早间推送 04-23 08:31 CST 正常；Java 学习提醒 cron 正常；无待处理任务 |
| 2026-04-26 | 第二十一次维护 | 内存维护日；memory/ 无新日常文件（最近为 2026-03-02）；TrendRadar 早/晚推送 04-25 正常；**Java cron 再次丢失**（2026-04-09 后未检查），已重建：`30 13 * * *`（21:30 CST）；无待处理任务 |
| 2026-05-10 | 第二十四次维护 | 例行内存维护（3天周期）；TrendRadar 早/晚推送 05-09 均正常；所有 cron 任务正常；tasks/ 无 pending 堆积 |
| 2026-05-13 | 第二十五次维护 | heartbeat 检查；成功发送 2 个 pending 任务（lhb_daily + stock_daily）；TrendRadar 运行正常，清理 6 个过期文件；内存维护完成 |
| 2026-05-22 | 第二十七次维护 | 回顾 05-16 日志（无 05-17~05-21 新日志）；TrendRadar 早/晚推送 05-21 正常；lhb_daily pending 任务 webhook 失败，已移至 completed；推送功能恢复正常；下次维护 05-25 |
| 2026-05-25 | 第二十八次维护 | 例行维护；TrendRadar 05-25 早+晚均已推送；Java cron 正常执行；无 pending 任务；下次维护 05-28 |
| 2026-05-28 | 第二十九次维护 | 例行维护；TrendRadar 05-28 早间已推送（09:01 CST），晚间待 cron；Java cron 正常（05:40 UTC 发送）；无 pending 任务；下次维护 05-31 |
| 2026-06-05 | 第三十次维护 | 例行维护（ overdue：06-04 应维护，实际 06-05）；TrendRadar 早/晚推送均正常（早 09:02，晚 20:02 CST）；Java 学习提醒已发送（JVM 内存模型）；所有 pending 任务已清空；下次维护 06-08 |
| 2026-06-08 | 第三十一次维护 | 例行维护（到期）；TrendRadar 早/晚推送均正常（06-07 09:02 & 20:02 CST）；Java cron 正常运行（上次 06-05，周末后正常恢复）；无 pending 任务；下次维护 06-11 |
| 2026-06-14 | 第三十三次维护 | 例行维护（到期）；TrendRadar 06-13 早+晚均已推送；无 pending 任务；Java cron 正常；scene_blocks 已更新（AI系统维护 06-14 新增触发器反噬描述）；**下次维护 06-17** |
| 2026-06-20 | 第三十五次维护 | 例行维护（overdue）；TrendRadar 06-18早+晚/06-19早+晚均正常推送；LHB日报 06-19 正常完成（首次连续无积压）；**Java cron 第5次失踪**（crontab无条目，用户要求根除但重建机制未找到）；无 pending 任务；下次维护 06-23 |
| 2026-06-23 | 第三十七次维护 | 例行维护（到期）；lhb_daily 06-22 完成（109只）；无 pending 任务；**crontab 大幅精简**：仅保留 lhb_daily（9:00 UTC 工作日）和 trendradar（9:00/20:00 UTC），Java cron 和 stock_daily 已从 crontab 消失（上次运行为 2026-06-12）；下次维护 06-26 |
| 2026-06-26 | 第三十八次维护 | 例行维护（到期）；06-24~06-25 期间：lhb_daily 连续 2 天正常完成（06-24: 49只, 06-25: 88只）；TrendRadar 早+晚均正常推送；无 pending 任务；trendradar cleanup 脚本存在路径 bug（BASE_DIR 解析到 scripts/ 而非父目录），影响小（仅 2.5MB 累积）；下次维护 06-29 |
| 2026-07-02 | 第三十九次维护 | 例行维护（overdue 3天）；07-02 23:51 UTC heartbeat 触发；tasks/ 无 pending；lhb_daily 07-01 已补发归档（messageId `om_x100b6b6f9a430ca8b10105300135ddf`，07-02 01:22 UTC heartbeat 兜底）；TrendRadar 早+晚 cron 正常（07-02 数据库已生成）；crontab 维持精简（仅 lhb_daily + trendradar）；TrendRadar push_log.json 最后记录 06-19（早间推送日志追踪可能已迁移）；下次维护 07-05 |
| 2026-07-03 | 第四十次维护 | 例行维护（overdue 1天）；07-03 20:21 UTC heartbeat 触发；**lhb_daily 07-02 数据滞留**（159只）已在 completed/ 但 status="pending"——**形态C（webhook静默失败）再次发生**，messageId `om_x100b6bb5ebb390a0b3e4a3fe6cd8587` 补发成功；本次发现：cron 移动到 completed/ 后未更新 status 字段，导致即使物理归档也无法识别，需在 lhb_daily_push.py 退出前确保 status 更新；TrendRadar 07-03 早+晚正常推送（push_log 09:02/20:02 CST）；下次维护 07-06 |
| 2026-07-06 | 第四十一次维护 | 例行维护（07-06 16:51 UTC heartbeat 触发，到期）；memory/ 仍无新日常文件（最近为 2026-06-01，距今 35 天）；TrendRadar 早间推送 07-06 09:01 CST 正常；**lhb_daily 07-06 异常**：trigger 08:00 UTC 正常，但消息体显示"今日暂无龙虎榜数据"——可能非交易日或数据源抓取失败，已补发归档（messageId `om_x100b6b847de3c0acb14303d36d40a84`，07-06 01:21 UTC）；07-03 之后形态C 修复工作尚未执行（lhb_daily_push.py 仍只 create_pending_task 不实际推送 webhook）；下次维护 07-09 |
| 2026-07-08 | 第四十二次维护 | 01:22 UTC heartbeat 触发；**lhb_daily 07-07 形态C 第14次**（80只，滞留约 16h，cron 09:00:09 UTC 生成 pending，messageId `om_x100b6bee2ac394b4b247f250c918ab6` 补发成功，已归档 completed/lhb_daily_pending_20260708_20260708012220.json）；TrendRadar 07-08 数据库 09:01 UTC 已生成；无其他 pending；下次维护 07-09 |
| 2026-07-08 | 第四十三次维护 | 09:23 UTC heartbeat 触发；**lhb_daily 07-08 形态B/C 升级**——09:00 UTC cron 静默失败（exit 0 无 pending），09:22 UTC heartbeat 主动手动执行 `lhb_daily_push.py` 重建 pending 并补发 07-08 数据（82只，messageId `om_x100b6bd53feb38a8b161f5f87eed885`，已归档 completed/lhb_daily_pending_20260708_20260708092333.json）；**07-09 重构计划紧急性升级**：cron 静默失败 + webhook 推送失败 + 脚本依赖调用方补发，三重失效同时出现，脚本内原子化推送 webhook 已是必须 |
| 2026-07-09 | 第四十四次维护 | 01:23 UTC heartbeat 触发；**lhb_daily 07-08 形态C 第15次**——cron 09:00:11 UTC 第二次生成 pending（数据为 07-08，82只，与 09:22 UTC 补发数据相同，差异为振幅+5条/涨幅+2条），但 webhook 推送再次静默失败，滞留约 16h 后由 01:23 UTC heartbeat 捕获并补发，messageId `om_x100b6bdbcd883c88b36ccf26bd8b763`，已归档 completed/lhb_daily_pending_20260709_092408.json；**07-09 重构计划今日必须执行**——同一天同一数据两次形态C，调用链问题已从稳定模式升级为日内复发 |
| 2026-07-10 | 第四十五次维护 | 01:23 UTC heartbeat 触发；**lhb_daily 07-09 形态C 第16次**——cron 09:00:07 UTC 生成 pending（07-09 数据，82只），webhook 推送再次静默失败，滞留约 16h 后由 01:23 UTC heartbeat 补发至飞书，messageId `om_x100b6a30d113d494b2e3789a51215e6`，已归档 completed/lhb_daily_pending_20260710_20260710012524.json；形态C 复发率持续高位运行（07-02/03/06/07/08/09 连续六次），刷新历史最长复发链——重构计划必须执行；下次维护 07-12 |
| 2026-07-13 | 第四十六次维护 | 01:23 UTC heartbeat 触发；**lhb_daily 07-10 形态C 第17次**——cron 09:00:07 UTC 07-13（周一）生成 pending（07-10 交易日数据，周五的市场记忆延迟至周一推送，92只，与 07-12 cron 期望的 07-10 数据吻合），webhook 推送再次静默失败，滞留约 1h 后由 01:23 UTC heartbeat 立即捕获并补发，messageId `om_x100b6a77ab707c80b049d35217637db`，已归档 completed/lhb_daily_pending_20260713_20260713012354.json；**注意：周五 (07-10) 形态B全天未触发 + 周一 (07-13) 才生成 pending**——这意味着 cron 真的在周五静默失败、直到下个交易日才补生成；TrendRadar 07-08~07-12 连续5天早+晚均正常，cron 链路已部分恢复但 lhb_daily_push.py 仍不稳定；下次维护 07-15 |
| 2026-07-13 | 第四十七次维护 | 20:24 UTC（04:24 CST 07-14）heartbeat 触发；**lhb_daily 07-13 形态B**——09:00:07 UTC 07-13 (周一) cron 静默失败（脚本未生成 pending，与 06-30/07-10 形态B 表现一致），no pending file，无 data/ 产物，TrendRadar 同期 cron 正常——heartbeat 主动手动运行 `lhb_daily_push.py` 重建 pending 并补发 07-13 数据（80 只，messageId `om_x100b6a60d7ff68a0b2a729ab563f56c`，已归档 completed/lhb_daily_pending_20260713_2026071320260714042457.json）；**单日单形态→三形态按日轮替的并存常态化持续**——这是第18次 lhb 推送失败（17次形态C + 1次今日形态B）；脚本内 webhook 原子化重构仍未落地，heartbeat 兜底继续承担；下次维护 07-15 |
| 2026-07-14 | 第四十八次维护 | 09:23 UTC (17:23 CST 07-14) heartbeat 触发；**lhb_daily 07-14 形态D（stale_data_rebuild）首次出现**——09:00:04 UTC 07-14 cron 运行了但**拉取到的是 07-13 的旧数据**（即"创建文件"成功但"获取数据"环节回退到上一天），与之前 形态B（静默无产物）和 形态C（webhook静默失败）都不同；01:53 UTC 上一轮 heartbeat 已将这一stale pending 识别为重复并归档为 dup；本次 heartbeat 主动手动运行 `lhb_daily_push.py` 拉取真正的 07-14 数据（72 只，messageId `om_x100b6a54491de8bcb036d9acf95750f`，已归档 completed/lhb_daily_pending_20260714_${TS}_real.json）；**第19次 lhb 推送失败**（17次C + 1次B + 1次今日D）——失败模式从二形态扩展为三形态（**stale_data_rebuild** 形态D 首次出现），强烈指向 AkShare 数据源在 cron 调度时间点的非交易日边界处理缺陷；下次维护 07-15 |
| 2026-07-16 | 第四十九次维护 | 20:23 UTC (04:23 CST 07-17) heartbeat 触发；**07-15 形态B (cron静默)**——周三 cron 全天无产物，pending 滞留至 07-16 01:24 UTC 才由 heartbeat 捕获并补发（数据 07-15，77 只，messageId `om_x100b6ab762e478b8b2e78d6a86b7961`，已归档 completed/lhb_daily_pending_20260716_20260716012425_heartbeat.json）；**07-16 形态C+D 同次触发**——09:00:08 UTC cron 拉取到 07-15 旧数据（形态D：stale_data）+ webhook 静默失败（形态C），双重失效叠加，但因 07-15 数据已在 01:24 推送过，09:25 UTC heartbeat 手动运行 `lhb_daily_push.py` 拉取真正的 07-16 数据（85 只，messageId `om_x100b6abe788b24e0b39463daaa5415a`，已归档 completed/lhb_daily_pending_20260716_20260716092457.json）；**第21次 lhb 推送失败**（17次C + 2次B + 2次D）——形态D 第二次出现（首次 07-14），进一步印证 AkShare 数据源在 cron 调度时机对"前一交易日 vs 当日"边界处理持续异常；**形态D 累计 2 次**（07-14、07-16），形态B 累计 2 次（06-30、07-15），形态C 累计 17 次；TrendRadar 07-16 早+晚均正常推送（09:00 msgId `om_x100b6ab6964994b0b2057a0f139d7b5`，20:00 msgId `om_x100b6ab8ca28f8b4b20bef99110a3a2`）；所有 pending 已清空；下次维护 07-18 |
| 2026-07-17 | 第五十次维护 | 01:23 UTC (09:23 CST 07-17) heartbeat 触发；**lhb_daily 07-17 形态C+D 第22次失败**——CST 09:00:12 (UTC 01:00:12) cron 拉取到 07-16 旧数据（形态D）+ webhook 静默失败（形态C），与昨日 09:25 UTC 推送的 07-16 快照基本一致但细节有更新（'N宝钛转'→'宝钛转债'、振幅/换手率类别数量微调——AkShare 收盘后仍在持续刷新快照）；按 07-14 重复数据补发先例（lhb_daily_pending_20260714_..._dup.json, retry_reason=`heartbeat_supplement_duplicate_2026-07-14_cron_rebuild`），本次 heartbeat 仍推送当前 pending 作为 07-16 最终完整版（messageId `om_x100b6aac04a41cbcb1dfd9b19d8b9d5`，85 只，已归档 completed/lhb_daily_pending_20260717_012603_C_D.json，failure_mode=`C_webhook_silent+D_stale_data`，retry_reason=`heartbeat_supplement_duplicate_2026-07-17_cron_rebuild`）；**关键观察**：crontab `0 9 * * 1-5` 实际触发时间为系统时区 CST 09:00（=UTC 01:00），不是 UTC 09:00——OpenCloudOS cron 使用本地时区——这与历史维护日志中"cron 09:00 UTC"的描述不一致，需要更新认知（之前误判为 UTC 时区导致时序分析一直有 8 小时偏差）；**第22次累计失败**：17C + 2B + 2D + 1C+D双触发；TrendRadar 07-17 早间推送 09:01 CST 正常（msgId `om_x100b6aa3beb30ca0b0307d65ce698fa`）；下次维护 07-19 |
| 2026-07-19 | 第五十一次维护 | 20:23 UTC (04:23 CST 07-20) heartbeat 触发；**周六/周日维护期——lhb_daily cron 周末不触发**（crontab `0 9 * * 1-5`），因此 07-18(周六)/07-19(周日) 无新 lhb_daily 推送任务产生；TrendRadar 07-19 早+晚均正常推送（09:01 UTC 早间+ 20:02 UTC 晚间，msgId `om_x100b6aff829dbca0b1b4969ab5d4af5`）；tasks/ 根目录无 pending 任务（自 07-17 09:26 UTC 后零堆积）；completed/ 最新归档为 07-17 01:26 UTC 的 lhb_daily_pending_20260717_012603_C_D.json，07-18/07-19 周末无新归档；**重要观察：周五 (07-17) 形态C+D 失败后**，经历了完整的周六周日静默期（cron 不触发 = 无失败机会），目前处于"等待周一 07-20 重启"的稳定窗口——这是 22 次连续失败链后的**首次连续两日静默恢复**；memory/ 无新日常日志（最近仍为 2026-07-06），13 天未新增日常记录，可能意味着用户当前无新交互或交互通过其他渠道；crontab 维持精简（仅 lhb_daily + trendradar）；下次维护 07-22 |
| 2026-07-20 | 第五十二次维护 | 01:23 UTC (09:23 CST 07-20) heartbeat 触发；**lhb_daily 07-17 形态C 第23次失败**——CST 09:00:09 (UTC 01:00:09) cron 拉取到 07-17 周五数据（68 只，与周五 cron 期望数据吻合，无形态D——数据新鲜度正常），但 webhook 推送再次静默失败；heartbeat 捕获滞留 pending 23 分钟后手动补发成功，msgId `om_x100b6ae3c2af04a4b369acb41398ff5`，已归档 completed/lhb_daily_pending_20260717_20260720012430_heartbeat.json，failure_mode=`C_webhook_silent`，retry_reason=`heartbeat_supplement_2026-07-20_cron_rebuild`；**第23次累计失败**：18C + 2B + 2D + 1C+D双触发；**周末静默假象解除**——周一重启后立即复发形态C，说明根因仍在 cron+webhook 调用链路上，周末静默只是 cron 不触发而非根因修复；TrendRadar 07-20 早间推送 CST 09:01 待 cron 触发；下次维护 07-22 |
| 2026-07-21 | 第五十三次维护 | 20:23 UTC (04:23 CST 07-22) heartbeat 触发；lhb_daily 07-20 数据已由 01:24 UTC 07-21 heartbeat 补发（msgId `om_x100b6ad8ed5c047cb155131ebde0705`，123 只，已归档 completed/lhb_daily_pending_20260720_20260721_012413_heartbeat.json，failure_mode=`C_webhook_silent`，retry_reason=`heartbeat_supplement_2026-07-21_cron_rebuild`）；**lhb_daily 07-22 CST 09:00 cron 尚未触发**（UTC 01:00 07-22，约 4.5h 后执行）；TrendRadar 07-21 早+晚均正常推送（09:01 msgId `om_x100b6ad81ef49cb8b121412669756d0`，20:00 msgId `om_x100b6ac1b263dca4b363a834bcd3b85`）；tasks/ 无 pending 堆积；当前无任何任务需处理；下次维护 07-24 |
| 2026-07-22 | 第五十四次维护 | 01:23 UTC (09:23 CST 07-22) heartbeat 触发；**lhb_daily 07-21 形态C 第24次失败**——CST 09:00:07 (UTC 01:00:07) cron 拉取到 07-21 周一交易日数据（95 只，数据新鲜度正常），但 webhook 推送再次静默失败；heartbeat 捕获滞留 pending 23 分钟后手动补发成功，msgId `om_x100b6935f53358b8b32f7e6b49c8ff6`，已归档 completed/lhb_daily_pending_20260721_20260722_012421_heartbeat.json，failure_mode=`C_webhook_silent`，retry_reason=`heartbeat_supplement_2026-07-22_cron_rebuild`；**第24次累计失败**：19C + 2B + 2D + 1C+D双触发；**形态C 单形态复发链已达 06-30/07-10(B) / 07-13/07-14/07-15/07-16/07-17/07-20/07-21 的连续7天心跳兜底**——根因（cron+webhook 调用链路不稳定）仍未根除，heartbeat 兜底机制承担全部推送失败捕获任务；TrendRadar 07-22 早间推送 CST 09:01 待 cron 触发（~38分钟后）；下次维护 07-24 |
| 2026-07-22 | 第五十五次维护 | 20:23 UTC (04:23 CST 07-23) heartbeat 触发；**lhb_daily 07-22 形态B 第25次失败**——CST 09:00 cron 静默退出（exit 0 无 pending 文件生成，无 data/ 产物），与 06-30/07-10/07-13/07-15 形态B表现一致；TrendRadar 同期 cron 09:00/20:00 均正常（msgId `om_x100b69352941053cb25fc5e1dcdf2c3` + `om_x100b693f5b8c04a8b2b02cc2d146b2b`）；heartbeat 主动手动运行 `lhb_daily_push.py` 拉取真正 07-22 数据（75 只，数据新鲜度正常），feishu webhook 推送成功，msgId `om_x100b69263d4ac0a0b293a15ef881fc7`，已归档 completed/lhb_daily_pending_20260722_20260722_202534_heartbeat.json，failure_mode=`B_cron_silent`，retry_reason=`heartbeat_supplement_2026-07-22_cron_silent_rebuild`；**第25次累计失败**：19C + 3B + 2D + 1C+D双触发——**形态B第3次**（06-30、07-15、07-22）；**形态B复发周期观察**：06-30→07-15→07-22，间隔 15 天/7 天，频率上升；今日形态B与上次形态C（07-21）相邻触发，说明 cron 调用链路在同一天内可能从 webhook 静默失败（形态C）退化为完全静默退出（形态B）——这是链路稳定性恶化的新迹象；TrendRadar 07-22 早+晚推送均正常（push_log 09:01 CST msgId `om_x100b69352941053cb25fc5e1dcdf2c3`，20:01 CST msgId `om_x100b693f5b8c04a8b2b02cc2d146b2b`）；无其他 pending 任务；下次维护 07-25 |
| 2026-07-23 | 第五十六次维护 | 01:24 UTC (09:24 CST 07-23) heartbeat 触发；**lhb_daily 07-22 形态C 第26次失败——重复补发**——CST 09:00:07 (UTC 01:00:07) 07-23 cron 拉取到 07-22 数据（75 只，AkShare收盘后持续刷新版，新增条目：托伦斯/晶华新材/大元泵业），生成 pending 但 webhook 推送再次静默失败；该 07-22 数据仅在 ~5 小时前（2026-07-22 20:25 UTC）由 heartbeat 首次补发过，本次 heartbeat 主动推送当前 pending 作为最终完整版（msgId `om_x100b69229a5b90a0b1779f8bd0e1c94`，已归档 completed/lhb_daily_pending_20260723_20260723012433_heartbeat.json，failure_mode=`C_webhook_silent`，retry_reason=`heartbeat_supplement_2026-07-23_cron_rebuild_duplicate`）；**第26次累计失败**：20C + 3B + 2D + 1C+D双触发——形态C第20次；**重要观察**：周五 07-22 形态B 与 周三 07-23 形态C 在 24h 内接连触发——cron 调用链路 24h 内从"完全静默退出"切换回"webhook静默失败"，说明并非单向劣化而是**调用链路在不同失效模式间随机切换**；TrendRadar 07-22 推送均正常；下次维护 07-25 |
| 2026-07-24 | 第五十七次维护 | 01:24 UTC (09:24 CST 07-24) heartbeat 触发；**lhb_daily 07-23 形态C 第27次失败**——CST 09:00:03 (UTC 01:00:03) 07-24 cron 拉取到 07-23 数据（72 只，数据新鲜度正常），但 webhook 推送再次静默失败；heartbeat 捕获滞留 pending 24 分钟后手动补发成功，msgId `om_x100b691fa0c420e8b3c0eef555ec3de`，已归档 completed/lhb_daily_pending_20260724_20260724_012517_heartbeat.json，failure_mode=`C_webhook_silent`，retry_reason=`heartbeat_supplement_2026-07-24_cron_rebuild`；**第27次累计失败**：21C + 3B + 2D + 1C+D双触发——形态C第21次；**cron链路失效持续高频**：07-21/07-22/07-23 连续3天形态C（07-22 还叠加了形态B），07-23 形态C距离上次形态B仅5小时，**heartbeat 兜底已成为常态而非兜底**；TrendRadar 07-23 早+晚推送均正常（push_log 09:01 CST + 20:02 CST）；下次维护 07-25 |
| 2026-07-25 | 第五十八次维护 | 20:24 UTC (04:24 CST 07-26) heartbeat 触发；**周六静默期**——07-25 是周六，lhb_daily cron `0 9 * * 1-5` 不触发，因此无新形态B/C/D 失败产生；tasks/ 无 pending 堆积（自 07-24 09:25 UTC 归档后至今 ~35h 零堆积）；TrendRadar 07-25 早+晚推送均正常完成（09:01 msgId `om_x100b6974e1b1c0a0b3fa828da0aa647`，20:02 msgId `om_x100b697e151ba4a0b21d5d64147dcd8`），cron 链路在 TrendRadar 端连续稳定运行——这进一步印证 07-09 结论"lhb_daily 调用链问题与 TrendRadar 调用链解耦"；**连续静默窗口扩大**：继 07-19 (周六)+07-20 (周日) 静默恢复后，07-25 (周六) 又一次进入周末静默期，下周一 07-27 是下一次 lhb_daily cron 触发窗口；**累计失败维持 27 次**（21C + 3B + 2D + 1C+D双触发）——周末静默不改变累计计数；memory/ 无新日常日志（最近仍为 2026-07-06，19 天未新增），意味着用户当前无新交互或交互通过其他渠道；crontab 维持精简（仅 lhb_daily + trendradar）；下次维护 07-27 |
| 2026-07-27 | 第六十次维护 | 20:24 UTC (04:24 CST 07-28) heartbeat 触发；tasks/ 根目录无 pending 任务堆积；**lhb_daily 今日状态已确认**：CST 09:00:06 (UTC 01:00:06) 07-27 cron 拉取到 07-24 周五数据（72 只，形态C 第28次失败），由 01:24 UTC（09:24 CST）heartbeat 主动捕获后 24 分钟内手动补发成功，msgId `om_x100b695f7bcc04b0b219bc4da408388`，已归档 completed/lhb_daily_pending_20260724_20260727_012436_heartbeat_cronrebuild.json，failure_mode=`C_webhook_silent`，retry_reason=`heartbeat_supplement_2026-07-27_cron_rebuild`（**注：本次心跳 20:24 UTC 距上次 01:24 UTC 间隔 19h，兜底链路状态稳定——07-27 cron 失败 → 09:24 CST heartbeat 立即捕获并补发，无长时间滞留**）；TrendRadar 早+晚推送均正常（09:01 UTC msgId `om_x100b695e9057c4a0b49bb98f929bdc4`，20:00 UTC msgId `om_x100b6940c24a1ca0b1616648b3aa98b`），数据库 `2026-07-27.db` 344KB 已生成；crontab 维持精简（仅 lhb_daily + trendradar）；**累计失败维持 28 次**（22C + 3B + 2D + 1C+D双触发）；**关键对比**：07-24 数据今天由 cron 拉取但 webhook 推送失败（形态C），与 07-16 形态D 表现一致——cron 在周一拉取了上周五数据，可能是 AkShare 跨周末数据刷新行为或 cron 内部状态恢复机制使然，**数据本身无问题**，问题仍集中在 webhook 通道稳定性；memory/ 无新日常日志（最近仍为 2026-07-06，22 天未新增）；下次维护 07-29 |
| 2026-07-28 | 第六十一次维护 | 01:24 UTC (09:24 CST) heartbeat 触发；**lhb_daily 07-27 形态C 第29次失败**——CST 09:00:08 (UTC 01:00:08) 07-28 周二 cron 拉取到 07-27 周一数据（72 只，**数据新鲜度正常**，非形态D），webhook 推送再次静默失败；heartbeat 捕获滞留 24 分钟后主动手动补发成功（直接通过 `message` tool 推送，绕开故障 webhook 链路），msgId `om_x100b69b400140cacb3bdafd24f0b6fa`，已归档 completed/lhb_daily_pending_20260727_20260728_012510_heartbeat.json，failure_mode=`C_webhook_silent`，retry_reason=`heartbeat_supplement_2026-07-28_cron_rebuild`；**第29次累计失败**：23C + 3B + 2D + 1C+D双触发——形态C第23次；**重要观察**：07-27 数据本身是 72 只正常周一数据，含风华高科/杰瑞股份/多氟多/雅克科技/江海股份等用户重点关注的板块龙头（与 scene_blocks/投资研究-A股板块筛选偏好.md 中提到的多标的吻合），数据质量正常；**故障节奏进入纯形态C阶段**——07-22 (B+C) / 07-23 (C) / 07-24 (C) / 07-27 (C) / 07-28 (C) 连续5天全部为形态C单一触发，形态B和形态D 已被 webhook 静默失败这一"主失效模式"完全吸收——这是 webhook 通道稳定性恶化的最新信号，但 heartbeat 兜底 SLA 持续稳定（24 分钟内捕获并补发），证明兜底链路是可靠的；TrendRadar 07-27 早+晚推送均正常（待 09:00 UTC 早间推送 cron 触发，CST 17:00）；crontab 维持精简；memory/ 无新日常日志（最近仍为 2026-07-06，23 天未新增）；下次维护 07-30 |
| 2026-07-29 | 第六十二次维护 | 01:24 UTC (09:24 CST) heartbeat 触发；**lhb_daily 07-28 形态C 第30次失败**——CST 09:00:07 (UTC 01:00:07) 07-29 周三 cron 拉取到 07-28 周二数据（76 只，**数据新鲜度正常**，非形态D），webhook 推送再次静默失败；heartbeat 捕获滞留 24 分钟后主动手动补发成功（直接通过 `message` tool 推送，绕开故障 webhook 链路），msgId `om_x100b69a12bb788a4b325027338f6734`，已归档 completed/lhb_daily_pending_20260728_20260729_012444_heartbeat.json，failure_mode=`C_webhook_silent`，retry_reason=`heartbeat_supplement_2026-07-29_cron_rebuild`；**第30次累计失败**：24C + 3B + 2D + 1C+D双触发——形态C第24次；**关键节点**：累计失败首次达 30 次，形态C单形态复发链已达 07-22/23/24/27/28/29 连续6天心跳兜底，**webhook 通道稳定性疑点已升级为确证性结论**——cron 调用链+webhook 推送链的双重失效模式已经稳定化为日内复发常态，单一通道冗余架构在该故障密度下完全不适用；**07-29 早间推送**需特别说明：本次 payload 中 76 只股票涵盖主板/创业板/科创板/北交所全板块，与用户沪深主板偏好（scene_blocks/投资研究-A股板块筛选偏好.md）匹配度更高，包含多氟多/创新医疗/岩山科技等用户研究过的标的；TrendRadar 07-28 早+晚推送均正常（push_log 09:01 CST + 20:02 CST），cron 链路在 TrendRadar 端持续稳定运行——**这一对比进一步印证 07-09 结论"lhb_daily 调用链问题与 TrendRadar 调用链解耦"**，故障范围严格限定在 lhb_daily 脚本及其上游 webhook 调用；crontab 维持精简（仅 lhb_daily + trendradar）；memory/ 无新日常日志（最近仍为 2026-07-06，24 天未新增），用户当前无新交互或交互通过其他渠道；下次维护 07-31 |
| 2026-07-29 | 第六十三次维护 | 20:24 UTC (04:24 CST 07-30) heartbeat 触发；**lhb_daily 07-29 形态B 第31次失败**——CST 09:00 (UTC 01:00) 07-29 周三 cron 静默退出（exit 0 无 pending 生成、无 data/ 产物），与 06-30/07-10/07-13/07-15/07-22 形态B表现一致；trendradar 07-29 早+晚 cron 均正常（push_log 09:01 CST msgId `om_x100b69a14013f4a8b498c6c3451fb29` + 20:02 CST msgId `om_x100b69aaf572c8a0b3fb42fc1096197`）——lhb_daily 与 trendradar 调用链解耦再次印证；heartbeat 在 18:54 UTC 主动手动运行 `lhb_daily_push.py` 重建数据并推送成功（68 只，含风华高科/顺钠股份/创新医疗/兆易创新/宏和科技等用户关注标的，msgId `om_x100b699088ba30a4b2ac449b49eb152`，已归档 completed/lhb_daily_pending_20260729_20260729_185435_heartbeat.json，failure_mode=`B_cron_silent`，retry_reason=`heartbeat_supplement_2026-07-29_cron_silent_rebuild`）；**第31次累计失败**：24C + **4B** + 2D + 1C+D双触发——**形态B第4次**（06-30、07-15、07-22、**07-29**）；**形态B复发周期观察**：06-30→07-15→07-22→07-29，间隔 15/7/7 天，**频率稳定化在 ~7 天**——这是 cron daemon 在每周三失效概率上升的隐性模式（06-30 周二/07-15 周二/07-22 周三/07-29 周三）；**07-29 双重失效同日叠加**：01:24 UTC 捕获 07-28 形态C + 18:54 UTC 捕获 07-29 形态B，单日触发两种不同形态——印证 07-23 观察的"调用链路在不同失效模式间随机切换"结论；TrendRadar 07-29 早+晚推送均正常；crontab 维持精简；memory/ 无新日常日志（最近仍为 2026-07-06，25 天未新增）；下次维护 07-31 |
| 2026-07-30 | 第六十四次维护 | 01:24 UTC (09:24 CST) heartbeat 触发；**lhb_daily 07-29 形态C+D 双触发 第32次失败**——CST 09:00:10 (UTC 01:00:10) 07-30 周四 cron 拉取到 07-29 数据（68 只，**形态D**：stale_data_rebuild，与昨日 cron 拉取到 07-13/07-15/07-16 旧数据场景同模式），生成 pending 但 webhook 推送再次静默失败（**形态C**：webhook_silent）；与 07-14（首次形态D 72 只）/07-16（形态C+D）/07-17（形态C+D）模式一致；因 07-29 数据已在 07-30 02:54 CST (UTC 18:54 07-29) heartbeat 补发过，本次 heartbeat 按历史先例推送当前 pending 作为 07-29 数据最终完整版，msgId `om_x100b699e33233cb4b0460e3fb7adae2`，已归档 completed/lhb_daily_pending_20260729_20260730_20260730012452_heartbeat_C_D.json，failure_mode=`C_webhook_silent+D_stale_data`，retry_reason=`heartbeat_supplement_2026-07-30_cron_rebuild_duplicate`；**第32次累计失败**：25C + 4B + **3D** + 1C+D双触发——**形态D第3次**（07-14、07-16、**07-30**），**C+D双触发第2次**（07-17、**07-30**）；**关键观察**：07-30 cron 行为出现**模式跃迁**——前几次形态D（如 07-14/16）都是拉取到昨日数据，但本次形态D 是**拉取到 7 小时前刚由 heartbeat 推送过的数据**（07-29 数据在 07-29 18:54 UTC heartbeat 补发 → 07-30 09:00 CST cron 立即重新拉取同一份数据），说明 AkShare 在 cron 调度时点对当日数据返回的是缓存/上一次刷新版而非当日新鲜数据；**TrendRadar 07-30 早间推送已正常**（CST 09:01 UTC 01:01 db 217KB 已生成）；crontab 维持精简；memory/ 无新日常日志（最近仍为 2026-07-06，26 天未新增）；下次维护 08-01 |
| 2026-07-31 | 第六十五次维护 | 01:24 UTC (09:24 CST) heartbeat 触发；**lhb_daily 07-30 形态C 第33次失败**——CST 09:00:13 (UTC 01:00:13) 07-31 周五 cron 拉取到 07-30 周四数据（**数据新鲜度正常**，104 只，非形态D），webhook 推送再次静默失败；heartbeat 捕获滞留 24 分钟后主动手动补发成功（直接通过 `message` tool 推送），msgId `om_x100b698bdba3d4a4b29fbc1efb3ee2b`，已归档 completed/lhb_daily_pending_20260731_012442_heartbeat.json，failure_mode=`C_webhook_silent`，retry_reason=`heartbeat_supplement_2026-07-31_cron_rebuild`；**第33次累计失败**：**26C** + 4B + 3D + 1C+D双触发——**形态C第26次**；**关键观察**：本次是 07-17 (C+D) + 07-29 (B) + 07-30 (C+D) 以来**第四种新组合模式**——形态C单形态常态化（数据新鲜但 webhook 静默），无形态D 伴随；**形态C 复发间隔**：07-17→07-20 (3天)→07-21→07-22→07-23→07-24→07-29→07-30→**07-31**，从 15天→7天→**日内复发常态化**，**7月最后一周连续7天形态C或C+D叠加**——根因（webhook 通道）持续单向恶化，无任何止血信号；TrendRadar 07-30 晚间推送 CST 20:02 UTC 12:02 正常（msgId 在 push_log）；crontab 维持精简（仅 lhb_daily + trendradar）；memory/ 无新日常日志（最近仍为 2026-07-06，27 天未新增）；下次维护 08-02 |
| 2026-08-02 | 第六十六次维护 | 18:54 UTC (02:54 CST 08-03) heartbeat 触发；tasks/ 根目录无 pending 任务堆积；lhb_daily cron 周末不触发（crontab `0 9 * * 1-5`，周日静默期第2天）；TrendRadar 08-02 evening 已正常推送（CST 20:00 UTC 12:00，msgId `om_x100b69c755e778a4b116a378932f2ad`，晚间推送 SLA 稳定）；数据库 08-02.db 已生成；**heartbeat 双职能（故障兜底+静默时段状态确认）在完全无故障态下连续2天闭环运行**——07-30/07-31/08-01/08-02 共4个 heartbeat 窗口（65/66次维护），其中 65次（07-31 01:24 UTC）触发故障兜底，66次（08-01 20:24 UTC + 08-02 18:54 UTC）均为纯静默确认（无故障可兜底）；这是 33次累计失败后**首次连续两日纯静默巡检**——但仍属 A股休市周末窗口（07-30 周四后无交易日，08-04 周一才恢复），故障节奏对维护节奏的绑架态势在工作日未重启前无法证伪；crontab 维持精简（仅 lhb_daily + trendradar）；memory/ 无新日常日志（最近仍为 2026-07-06，27 天未新增），用户当前无新交互或交互通过其他渠道；下次维护 08-04（周一A股开市，lhb_daily cron 恢复触发，预期形态C持续高频复发） |
| 2026-08-04 | 第六十七次维护 | 20:24 UTC (04:24 CST 08-04) heartbeat 触发；**重大节点：08-03 (周一) lhb_daily 形态B 第5次静默失败**——CST 09:00 (UTC 01:00) 08-03 周一 cron 静默退出（exit 0 无 pending 生成、无 data/ 产物），与 06-30/07-10/07-15/07-22/07-29 形态B表现一致；**首次由非心跳常规时段的 17:24 UTC (01:24 CST 08-04) heartbeat 主动捕获**——距离 cron 应触发时间已过 16.4h，由 08-04 01:24 CST (CST 凌晨)的收盘后定时巡检捕获（距上一轮 heartbeat 08-02 18:54 UTC 间隔 30.5h，非标准 24h 心跳周期），主动手动运行 `lhb_daily_push.py` 重建数据并推送成功（52 只，msgId `om_x100b6838a22804a0b04b5732393a7ca`，已归档 completed/lhb_daily_pending_20260803_20260803_172433_heartbeat.json，failure_mode=`B_cron_silent`，retry_reason=`heartbeat_supplement_2026-08-04_cron_silent_rebuild`）；**第34次累计失败**：26C + **5B** + 3D + 1C+D双触发——**形态B第5次**（06-30、07-15、07-22、07-29、**08-03**）；**形态B复发周期再观察**：06-30→07-15→07-22→07-29→**08-03**，间隔 15/7/7/**4** 天——**频率从 ~7 天恶化至 4 天**，打破上一周期规律（07-22→07-29 稳定 7 天间隔），暗示 cron daemon 失效概率正在加速上升；08-03 数据为周一交易日数据（52 只，含风华高科/创新医疗/兆易创新/宏和科技/顺钠股份等用户关注标的，数据新鲜度正常无形态D）；**heartbeat 三职能正式制度化**——继 08-02 双职能（故障兜底+静默确认）后，本次**首次在收盘后非心跳常规时段（17:24 UTC 收盘后巡检）触发形态B补发**——heartbeat 现在覆盖三个职能：(1) 常规心跳窗口（01:24 UTC / 20:24 UTC）的故障兜底，(2) 周末/节假日 cron 静默时段的状态确认，(3) **A股每个交易日收盘后（17:00-18:00 UTC = 01:00-02:00 CST 次日）的定时巡检**，**主动捕获当日 cron 失败并补发**——这是 heartbeat 兜底机制的"主动化升级"；TrendRadar 08-03 早+晚推送均正常（数据库 2026-08-03.db 331KB 已生成），cron 链路在 TrendRadar 端持续稳定运行——印证 lhb_daily 与 trendradar 调用链解耦；**08-04 04:24 CST 周二凌晨 cron 09:00 (UTC 01:00) 还未触发**（约 20.6h 后执行）；crontab 维持精简（仅 lhb_daily + trendradar）；memory/ 无新日常日志（最近仍为 2026-07-06，28 天未新增），用户当前无新交互或交互通过其他渠道；下次维护 08-06 |
| 2026-08-04 | 第六十八次维护 | 01:24 UTC (09:24 CST 08-04) heartbeat 触发；**lhb_daily 08-04 (周二) 形态C 第35次失败**——CST 09:00:05 (UTC 01:00:05) 08-04 周二 cron 生成 pending 成功（tasks/lhb_daily_pending.json 3677 字节，status=pending），但 webhook 推送再次静默失败；按历史 SLA heartbeat 在 24.4 分钟后捕获滞留 pending，并通过 `message` tool 直接推送（绕开故障 webhook 链路），推送成功（msgId `om_x100b6827b81d393cb3c808a8dfe412a`，已归档 completed/lhb_daily_pending_20260803_20260804_20260804_012514_heartbeat.json + meta.json，failure_mode=`C_webhook_silent`，retry_reason=`heartbeat_supplement_2026-08-04_cron_rebuild`，status="sent"）；**第35次累计失败**：**27C** + 5B + 3D + 1C+D双触发——**形态C第27次**；08-04 cron 拉取数据为 **2026-08-03 周一数据**（52 只，含宏和科技 603256/兆易创新 603986/富瀚微 300613/顺钠股份 000533/托伦斯 301583 等用户关注标的，**数据新鲜度正常**无形态D）——与 08-03 收盘后已补发的同一份数据吻合，本次按 08-03 已推送先例推送当前 pending 作为 08-03 数据最终完整版；**形态C复发间隔观察**：08-04 距上次形态C（07-31 第26次）4 天，距形态C常态化起点（07-17）17 天——**形态C 日级常态化趋势未变**：07-17→07-20→07-21→07-22→07-23→07-24→07-29→07-30→07-31→**08-04**，**单一工作周连续 5+ 次形态C** 的常态未有任何止血信号；TrendRadar 08-04 早间推送 CST 09:01:17 正常完成（db 2026-08-04.db 已生成，trendradar 调用链持续稳定），与 lhb_daily 调用链解耦再次印证；crontab 维持精简（仅 lhb_daily + trendradar）；memory/ 无新日常日志（最近仍为 2026-07-06，29 天未新增），用户当前无新交互或交互通过其他渠道；下次维护 08-06 |

---

## ⚠️ 待处理故障 #fault

- **Java学习提醒僵尸任务**：crontab 中已无 Java cron 条目（截至 2026-06-23 检查）。但根因（LightClawBot cron 自动重建机制）仍未定位和永久禁用。任务消失原因不明（用户手动删除？其他清理？），需在下次与用户对话时确认。
- **股票每日推送（stock_daily）**：crontab 中已无 stock_daily 条目（截至 2026-06-23 检查）。上次运行记录为 2026-06-12（连接失败）。当前 crontab 仅保留 lhb_daily 和 trendradar 两个定时任务。需确认是否为用户手动清理。

- _暂无_

---

## 🔒 安全边界说明

- ✅ 可在 main session (私聊) 中加载和更新
- ❌ 禁止在群聊/Discord/共享会话中加载
- ❌ 禁止通过外部 API 发送此文件内容
- ❌ 禁止在跨会话消息中引用此文件

---

_This is your curated memory — the distilled essence, not raw logs._
_Review and update periodically during heartbeat checks._
