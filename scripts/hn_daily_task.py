#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
HackerNews 每日推送 - 生成任务版本
此脚本生成一个任务，由 OpenClaw 主会话处理发送
"""

import json
import sys
from datetime import datetime
from pathlib import Path
import requests

# 配置
WORKSPACE = Path("/root/.openclaw/workspace")
DATA_DIR = WORKSPACE / "data" / "hn"
TASK_FILE = WORKSPACE / "tasks" / "hn_daily_pending.json"
DATA_DIR.mkdir(parents=True, exist_ok=True)
WORKSPACE.joinpath("tasks").mkdir(parents=True, exist_ok=True)

# HackerNews API
HN_TOP_STORIES = "https://hacker-news.firebaseio.com/v0/topstories.json"
HN_ITEM = "https://hacker-news.firebaseio.com/v0/item/{id}.json"


def get_top_stories(limit=10):
    """获取热门新闻"""
    try:
        resp = requests.get(HN_TOP_STORIES, timeout=10)
        story_ids = resp.json()[:limit]
        
        stories = []
        for story_id in story_ids:
            try:
                item_resp = requests.get(HN_ITEM.format(id=story_id), timeout=5)
                item = item_resp.json()
                
                if item and 'title' in item:
                    stories.append({
                        'id': story_id,
                        'title': item.get('title', 'N/A'),
                        'url': item.get('url', ''),
                        'score': item.get('score', 0),
                        'by': item.get('by', ''),
                        'descendants': item.get('descendants', 0),
                    })
            except Exception:
                continue
        
        return stories
    except Exception as e:
        print(f"获取失败：{e}", file=sys.stderr)
        return []


def format_message(stories):
    """格式化消息"""
    now = datetime.now().strftime("%Y-%m-%d %H:%M")
    
    lines = []
    for i, story in enumerate(stories, 1):
        title = story['title']
        score = story['score']
        comments = story['descendants']
        url = story['url']
        
        if url:
            from urllib.parse import urlparse
            domain = urlparse(url).netloc
            lines.append(f"{i}. **{title}**")
            lines.append(f"   🔗 {domain} | ⭐ {score} | 💬 {comments}")
        else:
            lines.append(f"{i}. **{title}**")
            lines.append(f"   ⭐ {score} | 💬 {comments}")
    
    message = f"""📰 HackerNews 每日热门 - {now}

{chr(10).join(lines)}

🔗 https://news.ycombinator.com/
"""
    return message


def create_task(message):
    """创建待发送任务"""
    task = {
        "type": "hn_daily_push",
        "created": datetime.now().isoformat(),
        "message": message,
        "status": "pending",
        "target": "user:ou_efdd3e7debbcc2b63b75f24ca4902998"  # 飞书用户 ID
    }
    
    with open(TASK_FILE, 'w', encoding='utf-8') as f:
        json.dump(task, f, ensure_ascii=False, indent=2)
    
    print(f"任务已创建：{TASK_FILE}")
    return True


def main():
    """主函数"""
    print(f"开始获取 HackerNews... {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    stories = get_top_stories(10)
    
    if not stories:
        print("未能获取新闻数据", file=sys.stderr)
        sys.exit(1)
    
    print(f"获取到 {len(stories)} 条新闻")
    
    # 保存数据
    timestamp = datetime.now().strftime('%Y%m%d_%H%M')
    data_file = DATA_DIR / f"hn_top_{timestamp}.json"
    with open(data_file, 'w', encoding='utf-8') as f:
        json.dump(stories, f, ensure_ascii=False, indent=2)
    print(f"数据已保存：{data_file}")
    
    # 生成消息并创建任务
    message = format_message(stories)
    create_task(message)
    
    print("\n✅ 任务创建成功！等待 OpenClaw 主会话处理发送...")
    print("\n消息预览:")
    print("=" * 60)
    print(message)
    print("=" * 60)
    
    return 0


if __name__ == "__main__":
    sys.exit(main())
