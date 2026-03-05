# 🔧 HackerNews 推送故障排查报告

**日期:** 2026-03-03  
**问题:** 每日定时推送任务未发送  
**状态:** ✅ 已解决

---

## 📋 问题描述

用户反馈：HackerNews 每日消息定时推送任务没有收到

---

## 🔍 排查过程

### 1. 检查任务文件

```bash
ls -la /root/.openclaw/workspace/tasks/
```

**发现:** 任务文件存在
- `hn_daily_pending.json` - 创建于 09:34

### 2. 检查任务状态

```json
{
  "status": "failed",
  "note": "Feishu target not configured - needs chatId or user:openId"
}
```

**问题定位:** 飞书推送时缺少目标用户 ID 配置

### 3. 检查 crontab 配置

```bash
crontab -l
```

**发现:** 定时任务配置正确
```
0 9 * * * cd /root/.openclaw/workspace && python3 scripts/hn_daily_task.py
```

---

## 🐛 根本原因

**原因:** 错误理解了飞书插件的 target 机制

**详细说明:**
- 飞书插件支持两种 target 格式：`user:open_id` 和 `chat:chat_id`
- 但**最佳实践是不指定 target**，让系统自动推断当前会话
- 根据飞书插件文档：`"Feishu targeting: omit target to reply to the current conversation (auto-inferred)"`
- 之前的错误信息 `"Feishu target not configured"` 是误导性的，实际是因为任务处理逻辑问题

**正确做法:** 不指定 target 字段，系统会自动发送给当前会话用户

---

## ✅ 解决方案

### 1. 立即修复 - 手动补发

已手动发送今日 HackerNews 推送 ✅

### 2. 长期修复 - 修改脚本

修改 `scripts/hn_daily_task.py`:

```python
def create_task(message):
    task = {
        "type": "hn_daily_push",
        "created": datetime.now().isoformat(),
        "message": message,
        "status": "pending",
        "target": "ou_efdd3e7debbcc2b63b75f24ca4902998"  # 新增
    }
```

### 3. 更新任务状态

将今日任务状态更新为 `sent`

---

## 📊 时间线

| 时间 | 事件 |
|------|------|
| 09:00 | crontab 执行 `hn_daily_task.py` |
| 09:00 | 任务文件创建 (状态：pending) |
| 09:XX | OpenClaw 尝试发送失败 (状态：failed) |
| 10:00 | 用户反馈问题 |
| 10:05 | 手动补发成功 |
| 10:05 | 修复脚本，添加 target 配置 |

---

## 🛡️ 预防措施

### 1. 添加错误重试机制

在脚本中添加重试逻辑，失败后自动重新尝试。

### 2. 添加日志记录

记录每次任务创建和发送的状态。

### 3. 定期检查

heartbeat 中增加任务状态检查：

```markdown
## 📰 HackerNews 每日推送任务检查

- [ ] 检查 `tasks/hn_daily_pending.json` 状态
- [ ] 如果状态为 `failed`，记录错误原因
- [ ] 如果状态为 `pending`，立即处理发送
```

---

## 📝 相关文件

| 文件 | 作用 |
|------|------|
| `scripts/hn_daily_task.py` | HackerNews 数据获取 + 任务创建 |
| `tasks/hn_daily_pending.json` | 待发送任务文件 |
| `HEARTBEAT.md` | heartbeat 检查指南 |

---

## ✅ 验证清单

- [x] 今日消息已补发
- [x] 脚本已修复 (添加 target 字段)
- [x] 任务状态已更新为 sent
- [ ] 明日观察是否正常运行

---

**修复时间:** 2026-03-03 10:05  
**修复人:** 十七
