#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
HackerNews 热门新闻推送
每天推送前 10 条热门新闻到飞书
"""

import json
import requests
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
    try:
        # 获取热门故事 ID 列表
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
                print(f"获取故事 {story_id} 失败：{e}")
                continue
        
        return stories
    
    except Exception as e:
        print(f"获取热门列表失败：{e}")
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
        
        # 缩短 URL 显示
        if url:
            from urllib.parse import urlparse
            domain = urlparse(url).netloc
            lines.append(f"{i}. **{title}**")
            lines.append(f"   🔗 {domain} | ⭐ {score} | 💬 {comments}")
        else:
            lines.append(f"{i}. **{title}**")
            lines.append(f"   ⭐ {score} | 💬 {comments}")
    
    message = f"""📰 HackerNews 热门 - {now}

{chr(10).join(lines)}

🔗 https://news.ycombinator.com/
"""
    return message


def save_data(stories, filename_prefix):
    """保存数据"""
    timestamp = datetime.now().strftime('%Y%m%d_%H%M')
    filepath = DATA_DIR / f"{filename_prefix}_{timestamp}.json"
    with open(filepath, 'w', encoding='utf-8') as f:
        json.dump(stories, f, ensure_ascii=False, indent=2)
    print(f"数据已保存：{filepath}")


def send_feishu_message(message):
    """发送飞书消息"""
    # 使用 OpenClaw message 工具
    # 这个函数会被外部调用，实际发送由 shell 脚本处理
    print(message)
    return message


def main():
    """主函数"""
    print(f"开始获取 HackerNews 热门... {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    stories = get_top_stories(10)
    
    if not stories:
        print("未能获取新闻数据")
        return None
    
    print(f"获取到 {len(stories)} 条新闻")
    
    # 保存数据
    save_data(stories, "hn_top")
    
    # 生成消息
    message = format_message(stories)
    
    print("\n" + "=" * 60)
    print(message)
    print("=" * 60)
    
    return message


if __name__ == "__main__":
    main()
