#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
TrendRadar 手动推送测试脚本（修复版）
- 强制推送，不检查时间
- 使用 subprocess 调用 openclaw message
"""

import os
import sys
import json
import sqlite3
import subprocess
from datetime import datetime, timedelta
from pathlib import Path

BASE_DIR = Path(__file__).parent.parent.resolve()
TRENDRADAR_DIR = BASE_DIR / "TrendRadar"
OUTPUT_DIR = TRENDRADAR_DIR / "output" / "news"
PUSH_LOG_FILE = TRENDRADAR_DIR / "push_log.json"

TARGET_USER = "ou_efdd3e7debbcc2b63b75f24ca4902998"


def get_today_db():
    today = datetime.now().strftime("%Y-%m-%d")
    db_path = OUTPUT_DIR / f"{today}.db"
    if db_path.exists():
        return db_path
    return None


def get_platform_stats(db_path, limit_per_platform=5):
    if not db_path.exists():
        return []
    
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    
    cursor.execute(f"""
        SELECT platform_id, title, rank, url
        FROM news_items
        ORDER BY platform_id, rank
        LIMIT {limit_per_platform * 20}
    """)
    
    rows = cursor.fetchall()
    
    platforms = {}
    for row in rows:
        pid = row["platform_id"]
        if pid not in platforms:
            platforms[pid] = []
        platforms[pid].append({
            "title": row["title"],
            "rank": row["rank"],
            "url": row["url"]
        })
    
    conn.close()
    
    result = []
    for pid, news_list in sorted(platforms.items(), key=lambda x: len(x[1]), reverse=True)[:10]:
        result.append({
            "platform": pid,
            "count": len(news_list),
            "news": news_list[:limit_per_platform]
        })
    
    return result


def format_message(platform_stats):
    if not platform_stats:
        return "📊 TrendRadar 热点推送\n\n暂无数据"
    
    platform_names = {
        "toutiao": "今日头条",
        "baidu": "百度热搜",
        "weibo": "微博",
        "zhihu": "知乎",
        "douyin": "抖音",
        "bilibili-hot-search": "B 站热搜",
        "wallstreetcn-hot": "华尔街见闻",
        "cls-hot": "财联社",
        "thepaper": "澎湃新闻",
        "ifeng": "凤凰网",
        "tieba": "贴吧"
    }
    
    lines = ["📊 **TrendRadar 热点推送**"]
    lines.append(f"🕐 更新时间：{datetime.now().strftime('%Y-%m-%d %H:%M')}")
    lines.append("")
    
    for platform_data in platform_stats:
        pid = platform_data["platform"]
        name = platform_names.get(pid, pid)
        count = platform_data["count"]
        news_list = platform_data["news"]
        
        if not news_list:
            continue
        
        emoji = "🔥" if len(news_list) >= 5 else "📈"
        lines.append(f"{emoji} **{name}** ({count}条)")
        
        for i, news in enumerate(news_list, 1):
            title = news["title"]
            rank = news["rank"]
            url = news["url"]
            
            if len(title) > 32:
                title = title[:30] + "..."
            
            if url:
                lines.append(f"  {i}. [#{rank}] [{title}]({url})")
            else:
                lines.append(f"  {i}. [#{rank}] {title}")
        
        lines.append("")
    
    lines.append("━━━━━━━━━━━━━━━━━━")
    lines.append("💡 点击标题查看原文，回复关键词查看详细信息")
    lines.append("")
    lines.append("**📌 推送安排:** 每天早 9 点、晚 8 点各推送一次")
    
    return "\n".join(lines)


def send_via_openclaw(message, target):
    """通过 openclaw message 发送"""
    
    # 使用正确的命令格式
    cmd = [
        "openclaw", "message", "send",
        "--target", target,
        "--message", message
    ]
    
    try:
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=30,
            cwd=BASE_DIR
        )
        
        if result.returncode == 0:
            print("✅ 飞书推送成功")
            # 尝试解析返回的 JSON
            try:
                output = json.loads(result.stdout)
                msg_id = output.get("result", {}).get("messageId", "unknown")
                return True, msg_id
            except:
                return True, "unknown"
        else:
            print(f"❌ 飞书推送失败：{result.stderr}")
            print(f"   stdout: {result.stdout}")
            return False, None
    except Exception as e:
        print(f"❌ 发送失败：{e}")
        return False, None


def log_push(message_id, period="test"):
    try:
        data = {"pushes": []}
        if PUSH_LOG_FILE.exists():
            with open(PUSH_LOG_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
        
        data["pushes"].append({
            "time": datetime.now().isoformat(),
            "type": "test",
            "period": period,
            "message_id": message_id
        })
        
        cutoff = datetime.now() - timedelta(days=7)
        data["pushes"] = [
            p for p in data["pushes"]
            if datetime.fromisoformat(p["time"]) >= cutoff
        ]
        
        with open(PUSH_LOG_FILE, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        
        print(f"📝 推送日志已记录")
    except Exception as e:
        print(f"⚠️ 记录推送日志失败：{e}")


def main():
    print("=" * 60)
    print("  TrendRadar 手动推送测试")
    print(f"  测试时间：{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 60)
    print()
    
    # 获取今日数据库
    db_path = get_today_db()
    if not db_path:
        print("❌ 未找到今日数据库，先运行 TrendRadar 采集...")
        subprocess.run(
            [sys.executable, "-m", "trendradar"],
            cwd=TRENDRADAR_DIR,
            capture_output=True
        )
        db_path = get_today_db()
        if not db_path:
            print("❌ 仍然未找到数据库")
            return 1
    
    print(f"📁 数据库：{db_path}")
    
    # 获取平台统计
    platform_stats = get_platform_stats(db_path, limit_per_platform=5)
    print(f"📊 平台数量：{len(platform_stats)}个")
    
    if not platform_stats:
        print("⚠️ 未获取到新闻数据")
        return 1
    
    # 格式化消息
    message = format_message(platform_stats)
    
    # 发送
    print(f"📤 正在推送给用户：{TARGET_USER}")
    success, message_id = send_via_openclaw(message, TARGET_USER)
    
    if success:
        log_push(message_id, "test")
        print(f"✅ 测试推送完成！消息 ID: {message_id}")
    else:
        print("❌ 推送失败")
        return 1
    
    print()
    print("=" * 60)
    print("  测试完成")
    print("=" * 60)
    
    return 0


if __name__ == "__main__":
    sys.exit(main())
