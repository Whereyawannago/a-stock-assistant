# MEMORY.md - Long-Term Memory

_Last updated: 2026-03-01_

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

---

## 🎯 长期目标 #goal

<!-- 记录长期目标、里程碑（不是日常 todo） -->

- _暂无_

---

## 📚 知识库 #knowledge

<!-- 记录有价值的信息、参考资源、技能笔记 -->

- _暂无_

---

## 🗓️ 记忆维护日志 #maintenance

| 日期 | 操作 | 备注 |
|------|------|------|
| 2026-03-01 | 初始化创建 | 初始模板建立 |
| 2026-03-02 | 第一次维护 | 添加 A 股盯盘项目、用户工作习惯、经验教训 |
| 2026-03-05 | 第二次维护 | 检查记忆文件，内容已完整，无新增 |

---

## 🔒 安全边界说明

- ✅ 可在 main session (私聊) 中加载和更新
- ❌ 禁止在群聊/Discord/共享会话中加载
- ❌ 禁止通过外部 API 发送此文件内容
- ❌ 禁止在跨会话消息中引用此文件

---

_This is your curated memory — the distilled essence, not raw logs._
_Review and update periodically during heartbeat checks._
