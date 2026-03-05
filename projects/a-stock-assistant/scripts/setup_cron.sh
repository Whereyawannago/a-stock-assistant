#!/bin/bash
# 设置集合竞价定时任务脚本

echo "=================================================="
echo "A 股集合竞价系统 - 定时任务设置"
echo "=================================================="

# 获取项目路径
PROJECT_PATH="/root/.openclaw/workspace/projects/a-stock-assistant"

# 检查 crontab 是否已存在
EXISTING=$(crontab -l 2>/dev/null | grep "main_call_auction.py" | wc -l)

if [ $EXISTING -gt 0 ]; then
    echo "⚠️  检测到已存在定时任务"
    echo "   是否删除旧任务并重新添加？(y/n)"
    read -r response
    if [[ "$response" =~ ^[yY]$ ]]; then
        crontab -l 2>/dev/null | grep -v "main_call_auction.py" | crontab -
        echo "✅ 已删除旧任务"
    else
        echo "❌ 取消操作"
        exit 0
    fi
fi

# 添加新的定时任务
CRON_JOB="25 9 * * 1-5 cd $PROJECT_PATH && /usr/bin/python3 $PROJECT_PATH/main_call_auction.py >> $PROJECT_PATH/logs/call_auction_cron.log 2>&1"

# 添加到 crontab
(crontab -l 2>/dev/null; echo "$CRON_JOB") | crontab -

echo ""
echo "✅ 定时任务已添加:"
echo "   $CRON_JOB"
echo ""
echo "📋 当前所有定时任务:"
crontab -l
echo ""
echo "=================================================="
echo "提示："
echo "1. 每个交易日 9:25 自动运行"
echo "2. 日志文件：$PROJECT_PATH/logs/call_auction_cron.log"
echo "3. 使用 'crontab -e' 可手动编辑任务"
echo "4. 使用 'crontab -r' 可删除所有任务"
echo "=================================================="
