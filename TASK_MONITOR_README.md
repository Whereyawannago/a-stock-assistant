# 任务监控与自动恢复系统 🛡️

## 功能

✅ **超时检测** - 自动检测卡死的任务  
✅ **状态追踪** - 记录每个任务的执行状态  
✅ **自动回滚** - 超时后自动清理状态  
✅ **错误报告** - 告知用户失败原因  
✅ **不自动重试** - 失败后等待用户确认  

---

## 使用方法

### 方法 1：使用包装脚本（推荐）

```bash
# 格式：./scripts/task-wrapper.sh "任务名" 超时秒数 "命令"

# 示例：
./scripts/task-wrapper.sh "Java 编译" 60 "javac Day01-HelloWorld.java"
./scripts/task-wrapper.sh "网络请求" 30 "curl https://example.com"
./scripts/task-wrapper.sh "长时间任务" 300 "npm run build"
```

### 方法 2：手动管理状态

```bash
# 1. 任务开始前记录状态
cat > memory/task-state.json << EOF
{
  "currentTask": {
    "name": "任务名称",
    "startTime": $(date +%s%3N),
    "timeout": 120000,
    "status": "running"
  }
}
EOF

# 2. 执行命令（带超时）
timeout 120 your-command

# 3. 任务完成后更新状态
cat > memory/task-state.json << EOF
{
  "currentTask": null,
  "lastCompletedTask": {
    "name": "任务名称",
    "status": "success"
  }
}
EOF
```

### 方法 3：检查任务状态

```bash
# 检查是否有卡死的任务
./scripts/check-task-status.sh

# 输出：
# - NO_TASK: 没有任务记录
# - NO_RUNNING_TASK: 没有运行中的任务
# - TASK_RUNNING: 任务正在运行
# - TASK_TIMEOUT: 任务已超时
```

---

## 超时设置建议

| 任务类型 | 超时时间 | 示例 |
|----------|----------|------|
| 快速命令 | 30 秒 | `ls`, `cat`, `echo` |
| 编译任务 | 60 秒 | `javac`, `gcc` |
| 网络请求 | 60 秒 | `curl`, `wget` |
| 构建任务 | 120 秒 | `npm run build` |
| 大型任务 | 300 秒 | 需要用户确认 |

---

## 失败处理流程

```
任务超时/失败
    ↓
记录失败状态到 task-state.json
    ↓
追加日志到 task-log.jsonl
    ↓
清理临时文件
    ↓
通知用户（包含失败原因）
    ↓
等待用户指示（不自动重试）
```

---

## 错误报告示例

```
❌ **任务执行失败**

**任务名称：** Java 编译
**执行时间：** 120 秒（超时）
**失败原因：** 任务执行超时，可能已卡死

**已执行的操作：**
1. ✅ 检测到任务超时（运行 125 秒 > 阈值 120 秒）
2. ✅ 终止任务进程
3. ✅ 清理临时状态
4. ✅ 记录失败日志

**建议：**
- 检查是否有死锁或无限循环
- 尝试手动执行相同命令
- 如需要重试，请明确告诉我
```

---

## 日志文件

### memory/task-state.json
当前任务状态（实时）

### memory/task-log.jsonl
任务历史日志（追加模式）
```json
{"task":"xxx","action":"start","time":1234567890}
{"task":"xxx","action":"end","time":1234567990,"status":"success"}
{"task":"xxx","action":"end","time":1234568090,"status":"timeout","reason":"超时"}
```

---

## 心跳集成

每次心跳时自动检查：
1. 读取 `memory/task-state.json`
2. 如有运行中的任务，检查是否超时
3. 如超时，标记为失败并准备通知用户

---

## 注意事项

⚠️ **不要自动重试失败的任务** - 可能导致无限循环  
⚠️ **超时阈值要合理** - 太短会误杀，太长会卡死  
⚠️ **重要任务先备份** - 回滚前保存状态  
⚠️ **用户确认长任务** - >300 秒的任务需用户确认  

---

_创建时间：2026-02-28_
_版本：1.0.0_
