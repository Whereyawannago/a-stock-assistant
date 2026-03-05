#!/bin/bash
# 检查任务状态 - 检测超时任务

TASK_FILE="memory/task-state.json"
TIMEOUT_MS=120000  # 默认超时 120 秒

if [ ! -f "$TASK_FILE" ]; then
  echo "NO_TASK"
  exit 0
fi

# 读取当前任务
CURRENT_TASK=$(jq -r '.currentTask' "$TASK_FILE")

if [ "$CURRENT_TASK" = "null" ]; then
  echo "NO_RUNNING_TASK"
  exit 0
fi

# 获取任务信息
TASK_NAME=$(jq -r '.currentTask.name' "$TASK_FILE")
START_TIME=$(jq -r '.currentTask.startTime' "$TASK_FILE")
TASK_TIMEOUT=$(jq -r '.currentTask.timeout' "$TASK_FILE")

# 计算运行时间
NOW=$(date +%s%3N)
ELAPSED=$((NOW - START_TIME))

# 使用任务自己的超时值，如果没有则用默认值
if [ "$TASK_TIMEOUT" = "null" ] || [ "$TASK_TIMEOUT" = "" ]; then
  TASK_TIMEOUT=$TIMEOUT_MS
fi

if [ $ELAPSED -gt $TASK_TIMEOUT ]; then
  # 任务超时
  echo "TASK_TIMEOUT"
  echo "任务名称：$TASK_NAME"
  echo "运行时间：$((ELAPSED / 1000)) 秒"
  echo "超时阈值：$((TASK_TIMEOUT / 1000)) 秒"
  
  # 标记为超时
  jq '.currentTask.status = "timeout"' "$TASK_FILE" > "${TASK_FILE}.tmp"
  mv "${TASK_FILE}.tmp" "$TASK_FILE"
  
  exit 1
else
  echo "TASK_RUNNING"
  echo "任务名称：$TASK_NAME"
  echo "已运行：$((ELAPSED / 1000)) 秒"
  echo "剩余时间：$(( (TASK_TIMEOUT - ELAPSED) / 1000 )) 秒"
  exit 0
fi
