# 任务监控与自动恢复机制

## 问题
长时间执行的任务可能卡死，导致 AI 无响应。

## 解决方案

### 1. 任务超时设置
所有 exec 命令必须设置 `timeout` 参数：
- 短任务：30 秒
- 中等任务：120 秒
- 长任务：300 秒（需用户确认）

### 2. 任务状态追踪
任务开始前记录到 `memory/task-state.json`：
```json
{
  "currentTask": {
    "name": "任务名称",
    "startTime": 1709078400000,
    "timeout": 120000,
    "status": "running"
  },
  "lastCompletedTask": {
    "name": "上一个任务",
    "endTime": 1709078300000,
    "status": "success"
  }
}
```

### 3. 心跳检测
每次会话开始时检查：
- 是否有未完成的任务
- 任务是否超时
- 如有超时，标记为失败并通知用户

### 4. 失败恢复
任务失败时：
1. 记录失败原因
2. 清理临时状态
3. 通知用户
4. 不自动重试（需用户确认）

---

## 使用规范

### 执行命令前
```bash
# 1. 记录任务开始
echo '{"task":"xxx","start":1234567890}' >> memory/task-log.jsonl

# 2. 设置超时执行
exec command --timeout 120

# 3. 记录任务完成
echo '{"task":"xxx","end":1234567990,"status":"success"}' >> memory/task-log.jsonl
```

### 会话开始时
```bash
# 检查是否有卡死的任务
if [ -f memory/task-state.json ]; then
  # 检查任务是否超时
  # 如果超时，标记为失败
fi
```

---

## 错误报告模板

```
❌ **任务执行失败**

**任务名称：** xxx
**执行时间：** 120 秒（超时）
**失败原因：** 任务执行超时，可能已卡死

**已执行的操作：**
1. 检测到任务超时
2. 终止任务进程
3. 清理临时状态

**建议：**
- 检查任务依赖是否正常
- 尝试手动执行相同命令
- 如需要，可以重试（但我不会自动重试）
```

---

## 自动检测脚本

```bash
#!/bin/bash
# 检查任务状态

TASK_FILE="memory/task-state.json"
TIMEOUT_MS=120000

if [ -f "$TASK_FILE" ]; then
  START_TIME=$(jq -r '.currentTask.startTime' "$TASK_FILE")
  NOW=$(date +%s%3N)
  ELAPSED=$((NOW - START_TIME))
  
  if [ $ELAPSED -gt $TIMEOUT_MS ]; then
    echo "TASK_TIMEOUT"
    # 更新状态为失败
    jq '.currentTask.status = "timeout"' "$TASK_FILE" > tmp.json
    mv tmp.json "$TASK_FILE"
  fi
fi
```
