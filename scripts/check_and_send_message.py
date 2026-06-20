#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
检查并发送定时消息任务
"""
import json
import subprocess
import sys
from pathlib import Path
from datetime import datetime

TASKS_DIR = Path("/root/.openclaw/workspace/tasks")
LOG_DIR = Path("/root/.openclaw/workspace/logs")

def log(message):
    """记录日志"""
    timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    log_msg = f"[{timestamp}] {message}"
    print(log_msg)
    
    # 写入日志文件
    LOG_DIR.mkdir(parents=True, exist_ok=True)
    log_file = LOG_DIR / "scheduled_messages.log"
    with open(log_file, 'a', encoding='utf-8') as f:
        f.write(log_msg + '\n')


def send_feishu_message(message, target_user):
    """使用 openclaw message 命令发送飞书消息"""
    try:
        cmd = [
            "/usr/local/bin/openclaw", "message", "send",
            "--channel", "feishu",
            "--target", f"user:{target_user}",
            "--message", message
        ]
        
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
        
        if result.returncode == 0:
            log(f"✅ 消息发送成功")
            return True
        else:
            log(f"❌ 发送失败：{result.stderr}")
            return False
            
    except Exception as e:
        log(f"❌ 发送异常：{e}")
        return False


def check_and_send_task(task_file):
    """检查并发送单个任务"""
    try:
        with open(task_file, 'r', encoding='utf-8') as f:
            task = json.load(f)
        
        # 检查状态
        if task.get('status') != 'pending':
            log(f"⚠️ 任务 {task_file.name} 状态不是 pending: {task.get('status')}")
            return False
        
        # 检查是否是今天的任务
        scheduled_time = task.get('scheduled_time', '')
        today = datetime.now().strftime('%Y-%m-%d')
        
        if not scheduled_time.startswith(today):
            log(f"⚠️ 任务 {task_file.name} 不是今天的：{scheduled_time}")
            return False
        
        # 检查时间是否已到
        scheduled_dt = datetime.strptime(scheduled_time, '%Y-%m-%d %H:%M:%S')
        now = datetime.now()
        
        if now < scheduled_dt:
            log(f"⏰ 任务 {task_file.name} 时间未到：{scheduled_time} (当前：{now.strftime('%H:%M')})")
            return False
        
        # 发送消息
        message = task.get('message', '')
        target_user = task.get('target_user', '')
        
        log(f"📤 开始发送任务：{task.get('task_id', 'unknown')}")
        log(f"📝 消息内容：{message[:50]}...")
        
        if send_feishu_message(message, target_user):
            # 更新状态
            task['status'] = 'sent'
            task['sent_at'] = datetime.now().isoformat()
            
            with open(task_file, 'w', encoding='utf-8') as f:
                json.dump(task, f, ensure_ascii=False, indent=2)
            
            log(f"✅ 任务完成，状态已更新为 sent")
            
            # 移动已完成的任务到 completed 目录
            completed_dir = TASKS_DIR / "completed"
            completed_dir.mkdir(parents=True, exist_ok=True)
            task_file.rename(completed_dir / task_file.name)
            log(f"📁 任务文件已移动到 completed 目录")
            
            return True
        else:
            log(f"❌ 消息发送失败")
            return False
            
    except Exception as e:
        log(f"❌ 处理任务异常：{e}")
        import traceback
        log(traceback.format_exc())
        return False


def check_and_send_new_task(task_file):
    """检查并发送新格式的任务文件（hn_daily_pending.json, java_study_pending.json, stock_report_*.json 等）"""
    try:
        with open(task_file, 'r', encoding='utf-8') as f:
            task = json.load(f)
        
        # 检查状态
        if task.get('status') != 'pending':
            log(f"⚠️ 任务 {task_file.name} 状态不是 pending: {task.get('status')}")
            return False
        
        # 获取消息内容
        message = task.get('message', '')
        if not message:
            log(f"❌ 任务 {task_file.name} 没有消息内容")
            return False
        
        # 获取 target（如果有的话）
        target = task.get('target', '')
        
        # 使用 openclaw message 命令发送
        log(f"📤 开始发送任务：{task.get('type', 'unknown')}")
        log(f"📝 消息内容：{message[:50]}...")
        
        try:
            # 优先使用任务文件中的 target，否则使用默认配置
            if not target:
                target = "ou_efdd3e7debbcc2b63b75f24ca4902998"
            
            cmd = [
                "/usr/local/bin/openclaw", "message", "send",
                "--channel", "feishu",
                "--target", f"user:{target}",
                "--message", message
            ]
            
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
            
            if result.returncode == 0:
                log(f"✅ 消息发送成功")
                
                # 更新状态
                task['status'] = 'sent'
                task['sent_at'] = datetime.now().isoformat()
                
                with open(task_file, 'w', encoding='utf-8') as f:
                    json.dump(task, f, ensure_ascii=False, indent=2)
                
                log(f"✅ 任务状态已更新为 sent")
                
                # 移动已完成的任务到 completed 目录
                completed_dir = TASKS_DIR / "completed"
                completed_dir.mkdir(parents=True, exist_ok=True)
                task_file.rename(completed_dir / task_file.name)
                log(f"📁 任务文件已移动到 completed 目录")
                
                return True
            else:
                log(f"❌ 发送失败：{result.stderr}")
                return False
                
        except Exception as e:
            log(f"❌ 发送异常：{e}")
            return False
            
    except Exception as e:
        log(f"❌ 处理任务异常：{e}")
        import traceback
        log(traceback.format_exc())
        return False


def main():
    """主函数"""
    log("=" * 60)
    log("定时消息检查任务开始")
    log("=" * 60)
    
    # 确保目录存在
    TASKS_DIR.mkdir(parents=True, exist_ok=True)
    LOG_DIR.mkdir(parents=True, exist_ok=True)
    
    success_count = 0
    total_count = 0
    
    # 查找所有 pending 任务（包括新格式）
    all_tasks = []
    
    # 1. 主任务目录：/root/.openclaw/workspace/tasks/
    #    - 旧格式：message_*.json
    task_files = list(TASKS_DIR.glob("message_*.json"))
    #    - 新格式：*_pending.json
    new_task_files = [f for f in TASKS_DIR.glob("*_pending.json") if f.name != "message_1500_test.json"]
    all_tasks.extend(task_files + new_task_files)
    
    # 2. 股票项目任务目录：/root/.openclaw/workspace/projects/a-stock-assistant/tasks/
    stock_tasks_dir = Path("/root/.openclaw/workspace/projects/a-stock-assistant/tasks")
    if stock_tasks_dir.exists():
        stock_task_files = list(stock_tasks_dir.glob("stock_report_*.json"))
        all_tasks.extend(stock_task_files)
        log(f"📊 股票项目任务目录：{stock_tasks_dir} (找到 {len(stock_task_files)} 个文件)")
    
    if not all_tasks:
        log("📭 未找到待处理的消息任务")
        return 0
    
    log(f"📋 找到 {len(all_tasks)} 个任务文件")
    
    for task_file in all_tasks:
        total_count += 1
        # 判断是新格式还是旧格式
        if task_file.name.endswith("_pending.json") or task_file.name.startswith("stock_report_"):
            if check_and_send_new_task(task_file):
                success_count += 1
        else:
            if check_and_send_task(task_file):
                success_count += 1
    
    log("=" * 60)
    log(f"定时消息检查任务完成，成功 {success_count}/{total_count}")
    log("=" * 60)
    
    return 0


if __name__ == '__main__':
    sys.exit(main())
