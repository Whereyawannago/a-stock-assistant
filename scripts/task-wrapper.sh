#!/bin/bash
# 任务执行包装脚本 - 带超时检测和状态追踪

set -e

TASK_NAME="$1"
TIMEOUT_SEC="${2:-120}"
COMMAND="$3"

TASK_FILE="memory/task-state.json"
LOG_FILE="memory/task-log.jsonl"
START_TIME=$(date +%s%3N)

# 创建任务状态文件
cat > "$TASK_FILE" << EOF
{
  "currentTask": {
    "name": "$TASK_NAME",
    "startTime": $START_TIME,
    "timeout": $((TIMEOUT_SEC * 1000)),
    "status": "running",
    "command": "$COMMAND"
  },
  "lastCompletedTask": null
}
EOF

# 记录任务开始
echo "{\"task\":\"$TASK_NAME\",\"action\":\"start\",\"time\":$START_TIME}" >> "$LOG_FILE"

# 执行命令（带超时）
if timeout "$TIMEOUT_SEC" bash -c "$COMMAND"; then
  END_TIME=$(date +%s%3N)
  STATUS="success"
  echo "{\"task\":\"$TASK_NAME\",\"action\":\"end\",\"time\":$END_TIME,\"status\":\"$STATUS\"}" >> "$LOG_FILE"
  
  # 更新状态文件
  cat > "$TASK_FILE" << EOF
{
  "currentTask": null,
  "lastCompletedTask": {
    "name": "$TASK_NAME",
    "endTime": $END_TIME,
    "status": "$STATUS"
  }
}
EOF
  exit 0
else
  EXIT_CODE=$?
  END_TIME=$(date +%s%3N)
  
  if [ $EXIT_CODE -eq 124 ]; then
    STATUS="timeout"
    REASON="任务执行超时（${TIMEOUT_SEC}秒）"
  else
    STATUS="error"
    REASON="命令执行失败（退出码：$EXIT_CODE）"
  fi
  
  echo "{\"task\":\"$TASK_NAME\",\"action\":\"end\",\"time\":$END_TIME,\"status\":\"$STATUS\",\"reason\":\"$REASON\"}" >> "$LOG_FILE"
  
  # 更新状态文件
  cat > "$TASK_FILE" << EOF
{
  "currentTask": null,
  "lastCompletedTask": {
    "name": "$TASK_NAME",
    "endTime": $END_TIME,
    "status": "$STATUS",
    "reason": "$REASON"
  },
  "failedTask": {
    "name": "$TASK_NAME",
    "status": "$STATUS",
    "reason": "$REASON",
    "endTime": $END_TIME
  }
}
EOF
  
  echo "任务失败：$REASON" >&2
  exit 1
fi
