#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
检查并发送 Java 学习提醒任务
由 heartbeat 机制调用
"""

import json
import sys
from pathlib import Path

WORKSPACE = Path("/root/.openclaw/workspace")
TASK_FILE = WORKSPACE / "tasks" / "java_study_pending.json"


def check_and_send():
    """检查并发送待处理任务"""
    
    if not TASK_FILE.exists():
        print("无待处理的 Java 学习任务")
        return False
    
    try:
        with open(TASK_FILE, 'r', encoding='utf-8') as f:
            task = json.load(f)
        
        if task.get('status') != 'pending':
            print(f"任务状态不是 pending: {task.get('status')}")
            return False
        
        message = task.get('message', '')
        
        if not message:
            print("任务消息为空")
            return False
        
        print("找到待发送的 Java 学习提醒:")
        print("=" * 60)
        print(message)
        print("=" * 60)
        
        # 标记为已处理
        task['status'] = 'sent'
        task['sent_at'] = datetime.now().isoformat()
        with open(TASK_FILE, 'w', encoding='utf-8') as f:
            json.dump(task, f, ensure_ascii=False, indent=2)
        
        print("\n✅ 任务已标记为已发送")
        print("\n⚠️  实际发送需要调用 OpenClaw message 工具")
        
        return True
        
    except Exception as e:
        print(f"处理任务失败：{e}", file=sys.stderr)
        return False


if __name__ == "__main__":
    from datetime import datetime
    success = check_and_send()
    sys.exit(0 if success else 1)
