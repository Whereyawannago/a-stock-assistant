# 飞书定时推送任务问题排查报告

**日期:** 2026-03-04  
**问题:** 设置了飞书信息定时推送任务但没有推送到用户

---

## 🔍 问题根因

### 1. 任务文件格式不匹配
- **现象:** `hn_daily_pending.json` 和 `java_study_pending.json` 已创建且状态为 `pending`
- **原因:** `check_and_send_message.py` 脚本只查找 `message_*.json` 格式的文件
- **结果:** 脚本无法识别和处理新格式的任务文件

### 2. openclaw message 命令缺少必需参数
- **现象:** 发送失败，错误：`required option '-t, --target <dest>' not specified`
- **原因:** `openclaw message send` 命令必须指定 `--target` 参数
- **结果:** 即使任务被识别，也无法成功发送

### 3. 缺少自动化处理机制
- **现象:** 任务文件创建了，但没有及时发送
- **原因:** 
  - crontab 每分钟执行 `check_and_send_message.py`
  - 但脚本无法处理新格式任务
  - heartbeat 机制没有实现读取任务文件的逻辑

---

## ✅ 解决方案

### 修改 1: 扩展任务文件识别范围
**文件:** `scripts/check_and_send_message.py`

```python
# 旧代码只识别 message_*.json
task_files = list(TASKS_DIR.glob("message_*.json"))

# 新代码同时识别 *_pending.json
task_files = list(TASKS_DIR.glob("message_*.json"))
new_task_files = [f for f in TASKS_DIR.glob("*_pending.json") if f.name != "message_1500_test.json"]
all_tasks = task_files + new_task_files
```

### 修改 2: 添加 target 参数
**文件:** `scripts/check_and_send_message.py`

```python
# 使用 TOOLS.md 中配置的飞书用户 OpenId
target_user = "ou_efdd3e7debbcc2b63b75f24ca4902998"
cmd = [
    "openclaw", "message", "send",
    "--channel", "feishu",
    "--target", f"user:{target_user}",
    "--message", message
]
```

### 修改 3: 新增处理函数
添加了 `check_and_send_new_task()` 函数专门处理新格式的任务文件（HN 推送、Java 学习提醒等）

---

## 📋 当前状态

### ✅ 已修复
- [x] 脚本可以识别 `*_pending.json` 格式的任务文件
- [x] 发送命令包含正确的 `--target` 参数
- [x] HN 每日推送测试成功发送
- [x] 任务完成后自动移动到 `completed/` 目录

### 📊 任务文件状态
| 任务文件 | 类型 | 状态 | 备注 |
|---------|------|------|------|
| `hn_daily_pending.json` | HackerNews 推送 | ✅ sent | 已发送到 completed |
| `java_study_pending.json` | Java 学习提醒 | ✅ sent | 之前测试时已发送 |
| `message_1500_test.json` | 测试消息 | ✅ sent | 刚刚测试成功 |

### ⏰ Crontab 配置
```bash
*/1 * * * * /usr/bin/python3 /root/.openclaw/workspace/scripts/check_and_send_message.py
```
每分钟自动检查并发送 pending 任务

---

## 🔄 工作流程

### HackerNews 每日推送 (每天 9:00)
1. `hn_daily_task.py` 获取 HN 热门新闻
2. 生成消息并创建 `hn_daily_pending.json`
3. `check_and_send_message.py` 检测到 pending 任务
4. 调用 `openclaw message send` 发送到飞书
5. 任务状态更新为 `sent`，文件移动到 `completed/`

### Java 学习提醒 (每天 21:30)
1. `java_study_reminder.py` 生成学习主题和消息
2. 创建 `java_study_pending.json`
3. `check_and_send_message.py` 检测并发送
4. 同时保存学习记录到 `data/java_study/`

---

## 🛠️ 维护建议

### 定期检查
1. **查看任务目录:** `ls -la /root/.openclaw/workspace/tasks/`
2. **检查日志:** `tail -20 /root/.openclaw/workspace/logs/scheduled_messages.log`
3. **验证 crontab:** `crontab -l`

### 故障排查
如果任务没有发送：
1. 检查任务文件状态：`cat tasks/*_pending.json`
2. 查看日志文件：`cat logs/scheduled_messages.log`
3. 手动执行脚本：`python3 scripts/check_and_send_message.py`
4. 检查 openclaw 状态：`openclaw status`

### 注意事项
- 确保飞书用户 OpenId 正确（在 `TOOLS.md` 中配置）
- 任务文件必须是有效的 JSON 格式
- 消息内容不能为空
- 网络问题可能导致发送失败（会记录在日志中）

---

## 📝 相关文件

### 脚本文件
- `/root/.openclaw/workspace/scripts/check_and_send_message.py` - 主检查发送脚本
- `/root/.openclaw/workspace/scripts/hn_daily_task.py` - HN 推送生成脚本
- `/root/.openclaw/workspace/scripts/java_study_reminder.py` - Java 学习提醒脚本

### 数据目录
- `/root/.openclaw/workspace/tasks/` - 任务文件目录
- `/root/.openclaw/workspace/tasks/completed/` - 已完成任务
- `/root/.openclaw/workspace/logs/scheduled_messages.log` - 发送日志
- `/root/.openclaw/workspace/data/hn/` - HN 数据
- `/root/.openclaw/workspace/data/java_study/` - Java 学习记录

### 配置文件
- `/root/.openclaw/workspace/TOOLS.md` - 飞书用户配置
- `/root/.openclaw/workspace/HEARTBEAT.md` - heartbeat 任务说明

---

**下次维护日期:** 2026-03-07（检查任务执行情况）
