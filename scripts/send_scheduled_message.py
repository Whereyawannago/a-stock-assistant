#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
发送定时消息到飞书
"""
import json
import subprocess
from pathlib import Path
from datetime import datetime

TASK_FILE = Path("/root/.openclaw/workspace/tasks/message_test_pending.json")

def send_feishu_message(message: str, target_user: str):
    """使用 openclaw message 工具发送飞书消息"""
    try:
        # 使用 openclaw message 命令发送
        cmd = [
            "openclaw", "message", "send",
            "--channel", "feishu",
            "--target", f"user:{target_user}",
            "--message", message
        ]
        
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
        
        if result.returncode == 0:
            print(f"✅ 消息发送成功")
            return True
        else:
            print(f"❌ 发送失败：{result.stderr}")
            return False
            
    except Exception as e:
        print(f"❌ 发送异常：{e}")
        return False


def main():
    """主函数"""
    from datetime import datetime
    
    # 确保日志目录存在
    log_dir = Path("/root/.openclaw/workspace/logs")
    log_dir.mkdir(parents=True, exist_ok=True)
    
    print("=" * 60)
    print("定时消息发送任务")
    print(f"执行时间：{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 60)
    
    if not TASK_FILE.exists():
        print("❌ 未找到任务文件")
        return False
    
    with open(TASK_FILE, 'r', encoding='utf-8') as f:
        task = json.load(f)
    
    # 检查任务状态
    if task.get('status') != 'pending':
        print(f"⚠️ 任务已完成，状态：{task.get('status')}")
        return False
    
    # 检查是否是今天的任务
    scheduled_time = task.get('scheduled_time', '')
    if not scheduled_time.startswith('2026-03-04'):
        print(f"⚠️ 不是今天的任务：{scheduled_time}")
        return False
    
    message = task.get('message', '消息推送测试')
    target_user = task.get('target_user', '')
    
    print(f"📝 消息内容：{message[:50]}...")
    print(f"👤 目标用户：{target_user}")
    print(f"⏰ 计划时间：{scheduled_time}")
    
    # 发送消息
    if send_feishu_message(message, target_user):
        # 更新任务状态
        task['status'] = 'sent'
        task['sent_at'] = datetime.now().isoformat()
        
        with open(TASK_FILE, 'w', encoding='utf-8') as f:
            json.dump(task, f, ensure_ascii=False, indent=2)
        
        print(f"✅ 任务完成，状态已更新为 sent")
        return True
    else:
        print("❌ 消息发送失败")
        return False


if __name__ == '__main__':
    success = main()
    exit(0 if success else 1)
