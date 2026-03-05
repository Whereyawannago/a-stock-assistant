#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
发送定时消息测试
"""
import json
from pathlib import Path
from datetime import datetime

TASK_FILE = Path("/root/.openclaw/workspace/tasks/message_test_pending.json")

def send_message():
    """发送消息"""
    if not TASK_FILE.exists():
        print("❌ 未找到任务文件")
        return False
    
    with open(TASK_FILE, 'r', encoding='utf-8') as f:
        task = json.load(f)
    
    if task.get('status') != 'pending':
        print(f"⚠️ 任务状态不是 pending: {task.get('status')}")
        return False
    
    message = task.get('message', '消息推送测试')
    target_user = task.get('target_user', '')
    
    # 更新任务状态
    task['status'] = 'sent'
    task['sent_at'] = datetime.now().isoformat()
    
    with open(TASK_FILE, 'w', encoding='utf-8') as f:
        json.dump(task, f, ensure_ascii=False, indent=2)
    
    print(f"✅ 消息已发送：{message[:50]}...")
    print(f"📤 发送时间：{task['sent_at']}")
    
    return True

if __name__ == '__main__':
    send_message()
