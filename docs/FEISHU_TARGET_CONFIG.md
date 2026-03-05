# 📋 飞书 Target 配置说明

**更新日期:** 2026-03-03  
**问题:** HackerNews 推送任务 target 配置问题

---

## 🎯 核心结论

**飞书推送时，最佳实践是：不指定 target 字段**

系统会自动推断当前会话用户并发送。

---

## 📖 飞书 Target 格式

### 支持的格式

| 格式 | 说明 | 示例 |
|------|------|------|
| `user:open_id` | 发送给个人 | `user:ou_efdd3e7debbcc2b63b75f24ca4902998` |
| `chat:chat_id` | 发送给群聊 | `chat:oc_a1b2c3d4e5f6` |
| **不指定** | 自动推断当前会话 | ✅ **推荐** |

### 飞书插件官方说明

根据飞书插件代码 (`openclaw/extensions/feishu/src/channel.ts`):

```typescript
agentPrompt: {
  messageToolHints: () => [
    "- Feishu targeting: omit `target` to reply to the current conversation (auto-inferred).",
    "- Feishu supports interactive cards for rich messages.",
  ],
}
```

**翻译:** 飞书定位：省略 `target` 会自动回复到当前对话（自动推断）。

---

## ✅ 正确的任务格式

### HackerNews 推送任务

```json
{
  "type": "hn_daily_push",
  "created": "2026-03-03T09:00:00.000000",
  "message": "📰 HackerNews 每日热门...",
  "status": "pending"
  // 不指定 target，系统自动发送
}
```

### Java 学习提醒任务

```json
{
  "type": "java_study_reminder",
  "created": "2026-03-03T21:30:00.000000",
  "message": "📚 Java 学习提醒...",
  "status": "pending"
  // 不指定 target
}
```

---

## ❌ 错误的做法

### 错误 1: 指定错误的 target 格式

```json
{
  "target": "ou_efdd3e7debbcc2b63b75f24ca4902998"  // ❌ 缺少 user: 前缀
}
```

### 错误 2: 不必要的显式指定

```json
{
  "target": "user:ou_efdd3e7debbcc2b63b75f24ca4902998"  // ⚠️ 不推荐（虽然能工作）
}
```

---

## 🔧 HEARTBEAT.md 中的正确说明
