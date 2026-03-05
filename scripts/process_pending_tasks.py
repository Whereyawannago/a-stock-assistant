#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
处理待发送任务 - 由 heartbeat 调用
检查任务文件并发送消息
"""

import json
import sys
from pathlib import Path
from datetime import datetime

WORKSPACE = Path("/root/.openclaw/workspace")
TASKS_DIR = WORKSPACE / "tasks"

def process_task(task_file):
    """处理单个任务文件"""
    try:
        with open(task_file, 'r', encoding='utf-8') as f:
            task = json.load(f)
        
        # 检查状态
        if task.get('status') != 'pending':
            print(f"⏭️ 跳过 {task_file.name} - 状态：{task.get('status')}")
            return False
        
        # 获取消息内容
        message = task.get('message', '')
        if not message:
            print(f"⚠️ {task_file.name} 消息为空")
            return False
        
        # 输出消息（由调用者决定如何发送）
        print(f"✅ 找到待发送任务：{task.get('type')}")
        print(f"📝 消息预览：{message[:100]}...")
        
        # 标记为已处理
        task['status'] = 'processed'
        task['processed_at'] = datetime.now().isoformat()
        
        with open(task_file, 'w', encoding='utf-8') as f:
            json.dump(task, f, ensure_ascii=False, indent=2)
        
        print(f"✅ 任务已标记为 processed")
        return True
        
    except Exception as e:
        print(f"❌ 处理失败：{e}")
        # 标记为失败
        try:
            with open(task_file, 'r', encoding='utf-8') as f:
                task = json.load(f)
            task['status'] = 'failed'
            task['error'] = str(e)
            with open(task_file, 'w', encoding='utf-8') as f:
                json.dump(task, f, ensure_ascii=False, indent=2)
        except:
            pass
        return False


def main():
    """主函数"""
    print(f"🔍 检查待处理任务... {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    if not TASKS_DIR.exists():
        print("📭 任务目录不存在")
        return 0
    
    processed_count = 0
    
    # 遍历所有任务文件
    for task_file in TASKS_DIR.glob("*_pending.json"):
        if process_task(task_file):
            processed_count += 1
    
    print(f"\n✅ 处理完成：{processed_count} 个任务")
    
    if processed_count == 0:
        print("📭 无待处理任务")
    
    return processed_count


if __name__ == "__main__":
    count = main()
    sys.exit(0 if count > 0 else 1)
