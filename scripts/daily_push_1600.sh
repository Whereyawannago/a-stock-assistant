#!/bin/bash
# A 股选股每日推送 - 16:00 版本
# 收盘后自动运行，分析板块资金流向，推送选股报告

set -e

WORKSPACE="/root/.openclaw/workspace"
PROJECT_DIR="$WORKSPACE/projects/a-stock-assistant"
LOG_FILE="$PROJECT_DIR/logs/daily_push_1600.log"

echo "[$(date '+%Y-%m-%d %H:%M:%S')] ============================================================" >> "$LOG_FILE"
echo "[$(date '+%Y-%m-%d %H:%M:%S')] 开始运行 16:00 选股推送任务" >> "$LOG_FILE"

cd "$PROJECT_DIR"

# 运行选股主程序
echo "[$(date '+%Y-%m-%d %H:%M:%S')] 运行选股程序..." >> "$LOG_FILE"
python3 main.py >> "$LOG_FILE" 2>&1

if [ $? -eq 0 ]; then
    echo "[$(date '+%Y-%m-%d %H:%M:%S')] ✅ 选股程序运行成功" >> "$LOG_FILE"
    
    # 检查是否创建了任务文件
    TASK_FILE="$PROJECT_DIR/tasks/stock_report_pending.json"
    if [ -f "$TASK_FILE" ]; then
        echo "[$(date '+%Y-%m-%d %H:%M:%S')] 📋 任务文件已创建：$TASK_FILE" >> "$LOG_FILE"
        echo "[$(date '+%Y-%m-%d %H:%M:%S')] ⏳ 等待 OpenClaw 主会话处理发送..." >> "$LOG_FILE"
    else
        echo "[$(date '+%Y-%m-%d %H:%M:%S')] ⚠️ 任务文件未找到" >> "$LOG_FILE"
    fi
else
    echo "[$(date '+%Y-%m-%d %H:%M:%S')] ❌ 选股程序运行失败" >> "$LOG_FILE"
fi

echo "[$(date '+%Y-%m-%d %H:%M:%S')] ============================================================" >> "$LOG_FILE"
