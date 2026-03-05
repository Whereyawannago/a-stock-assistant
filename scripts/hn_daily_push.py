#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
HackerNews 每日推送 - 直接调用 OpenClaw API
"""

import json
import subprocess
import sys
from datetime import datetime
from pathlib import Path

# 配置
WORKSPACE = Path("/root/.openclaw/workspace")
DATA_DIR = WORKSPACE / "data" / "hn"
DATA_DIR.mkdir(parents=True, exist_ok=True)

# HackerNews API
HN_TOP_STORIES = "https://hacker-news.firebaseio.com/v0/topstories.json"
HN_ITEM = "https://hacker-news.firebaseio.com/v0/item/{id}.json"


def get_top_stories(limit=10):
    """获取热门新闻"""
    import requests
    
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
            except Exception as e:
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


def send_via_openclaw(message):
    """通过 OpenClaw 发送消息"""
    # 使用 sessions_send 发送到主会话
    # 需要知道 sessionKey 或使用 label
    
    cmd = [
        "openclaw",
        "agent",
        "--message", f"请发送以下 HackerNews 每日热门到飞书：\n\n{message}"
    ]
    
    try:
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
        if result.returncode == 0:
            print("消息发送成功")
            return True
        else:
            print(f"发送失败：{result.stderr}", file=sys.stderr)
            return False
    except Exception as e:
        print(f"发送异常：{e}", file=sys.stderr)
        return False


def save_data(stories):
    """保存数据"""
    timestamp = datetime.now().strftime('%Y%m%d_%H%M')
    filepath = DATA_DIR / f"hn_top_{timestamp}.json"
    with open(filepath, 'w', encoding='utf-8') as f:
        json.dump(stories, f, ensure_ascii=False, indent=2)
    print(f"数据已保存：{filepath}")


def main():
    """主函数"""
    print(f"开始获取 HackerNews 热门... {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    stories = get_top_stories(10)
    
    if not stories:
        print("未能获取新闻数据", file=sys.stderr)
        sys.exit(1)
    
    print(f"获取到 {len(stories)} 条新闻")
    
    # 保存数据
    save_data(stories)
    
    # 生成消息
    message = format_message(stories)
    
    print("\n" + "=" * 60)
    print(message)
    print("=" * 60)
    
    # 发送消息
    if send_via_openclaw(message):
        print("\n✅ 推送完成!")
    else:
        print("\n⚠️ 获取成功但发送失败，消息内容已输出到控制台")
    
    return 0


if __name__ == "__main__":
    sys.exit(main())
