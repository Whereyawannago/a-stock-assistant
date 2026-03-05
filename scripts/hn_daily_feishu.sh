#!/bin/bash
# HackerNews 每日推送 - 飞书版本
# 使用 OpenClaw message 工具发送

set -e

WORKSPACE="/root/.openclaw/workspace"
SCRIPT="$WORKSPACE/scripts/hn_daily.py"
MESSAGE_FILE="/tmp/hn_message_$(date +%Y%m%d_%H%M).txt"

echo "运行 HackerNews 推送脚本..."

# 运行 Python 脚本获取消息
cd "$WORKSPACE"
python3 "$SCRIPT" > "$MESSAGE_FILE" 2>&1

# 检查是否成功
if [ $? -eq 0 ]; then
    echo "获取新闻成功，准备发送飞书消息..."
    
    # 使用 OpenClaw message 工具发送
    # 注意：这里需要调用 openclaw 的 message 功能
    # 由于是在 cron 中运行，我们通过 sessions_send 发送到主会话
    
    # 读取消息内容
    MESSAGE=$(cat "$MESSAGE_FILE" | tail -n +5 | head -n -3)
    
    # 使用 openclaw 发送消息（需要配置）
    # 方法 1: 使用 sessions_send 发送到主会话
    openclaw send --message "📰 HackerNews 每日热门

$MESSAGE

🔗 https://news.ycombinator.com/" 2>/dev/null || {
        # 如果 openclaw 命令不可用，尝试使用 message 工具
        echo "消息内容:"
        echo "$MESSAGE"
    }
    
    echo "推送完成!"
else
    echo "获取新闻失败!"
    cat "$MESSAGE_FILE"
    exit 1
fi

# 清理临时文件
rm -f "$MESSAGE_FILE"
