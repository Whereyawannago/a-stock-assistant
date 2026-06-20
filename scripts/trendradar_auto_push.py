#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
TrendRadar 自动推送脚本（修复版）
- 通过 message 工具发送飞书消息
- 修复 openclaw 命令找不到的问题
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

# 推送时间配置
MORNING_TIME = "09:00"
EVENING_TIME = "20:00"
TIME_WINDOW_MINUTES = 30

# 用户 ID
TARGET_USER = "ou_efdd3e7debbcc2b63b75f24ca4902998"


def get_current_period():
    """获取当前推送时段"""
    now = datetime.now()
    current_time = now.strftime("%H:%M")
    current = datetime.strptime(current_time, "%H:%M")
    
    morning_start = datetime.strptime(MORNING_TIME, "%H:%M")
    morning_end = morning_start + timedelta(minutes=TIME_WINDOW_MINUTES)
    morning_start_check = morning_start - timedelta(minutes=TIME_WINDOW_MINUTES)
    
    if morning_start_check <= current <= morning_end:
        return "morning"
    
    evening_start = datetime.strptime(EVENING_TIME, "%H:%M")
    evening_end = evening_start + timedelta(minutes=TIME_WINDOW_MINUTES)
    evening_start_check = evening_start - timedelta(minutes=TIME_WINDOW_MINUTES)
    
    if evening_start_check <= current <= evening_end:
        return "evening"
    
    return None


def has_pushed_today(period):
    """检查今日是否已推送"""
    if not PUSH_LOG_FILE.exists():
        return False
    
    try:
        with open(PUSH_LOG_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
        
        today = datetime.now().date()
        
        for push in data.get("pushes", []):
            push_time_str = push["time"]
            # 处理时区
            if "+" in push_time_str:
                push_time_str = push_time_str.split("+")[0]
            push_time = datetime.fromisoformat(push_time_str)
            
            if push_time.date() == today and push.get("period") == period:
                return True
        
        return False
    except Exception as e:
        print(f"检查推送记录失败：{e}")
        return False


def run_trendradar():
    """运行 TrendRadar 采集数据"""
    print("🔄 正在运行 TrendRadar 采集数据...")
    result = subprocess.run(
        [sys.executable, "-m", "trendradar"],
        cwd=TRENDRADAR_DIR,
        capture_output=True,
        text=True
    )
    if result.returncode == 0:
        print("✅ TrendRadar 采集成功")
        return True
    else:
        print(f"❌ TrendRadar 采集失败")
        return False


def get_today_db():
    """获取今日数据库"""
    today = datetime.now().strftime("%Y-%m-%d")
    db_path = OUTPUT_DIR / f"{today}.db"
    return db_path if db_path.exists() else None


def get_platform_stats(db_path, limit=5):
    """获取平台新闻统计"""
    if not db_path.exists():
        return []
    
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    
    cursor.execute(f"""
        SELECT platform_id, title, rank, url
        FROM news_items
        ORDER BY platform_id, rank
        LIMIT {limit * 20}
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
            "news": news_list[:limit]
        })
    
    return result


def format_message(platform_stats):
    """格式化推送消息"""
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


def send_feishu_message(message, target):
    """通过 message 工具发送飞书消息"""
    # 使用 openclaw message CLI 命令发送
    try:
        # 调用 openclaw message 命令（使用完整路径，适配 cron 环境）
        result = subprocess.run(
            ["/usr/local/bin/openclaw", "message", "send", "--channel", "feishu", "--target", target, "--message", message],
            capture_output=True,
            text=True,
            timeout=30
        )
        
        if result.returncode == 0:
            print("✅ 飞书推送成功")
            # 尝试从输出中提取 message_id
            msg_id = "unknown"
            if "om_" in result.stdout:
                for part in result.stdout.split():
                    if part.startswith("om_"):
                        msg_id = part
                        break
            return True, msg_id
        else:
            print(f"❌ 飞书推送失败：{result.stderr}")
            return False, None
    except subprocess.TimeoutExpired:
        print("❌ 发送超时")
        return False, None
    except Exception as e:
        print(f"❌ 发送失败：{e}")
        return False, None


def log_push(message_id, period):
    """记录推送日志"""
    try:
        data = {"pushes": []}
        if PUSH_LOG_FILE.exists():
            with open(PUSH_LOG_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
        
        data["pushes"].append({
            "time": datetime.now().isoformat(),
            "type": "auto",
            "period": period,
            "message_id": message_id
        })
        
        # 保留最近 7 天
        cutoff = datetime.now() - timedelta(days=7)
        data["pushes"] = [
            p for p in data["pushes"]
            if datetime.fromisoformat(p["time"].split("+")[0]) >= cutoff
        ]
        
        with open(PUSH_LOG_FILE, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        
        print(f"📝 推送日志已记录")
    except Exception as e:
        print(f"⚠️ 记录推送日志失败：{e}")


def main():
    """主函数"""
    print("=" * 60)
    print("  TrendRadar 自动推送检查")
    print(f"  检查时间：{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 60)
    print()
    
    # 1. 检查时段
    period = get_current_period()
    if not period:
        print("⏰ 当前时间不在推送时段内，跳过")
        print(f"   推送时段：{MORNING_TIME} 或 {EVENING_TIME}（前后{TIME_WINDOW_MINUTES}分钟）")
        return 0
    
    print(f"📅 当前时段：{period}")
    
    # 2. 检查是否已推送
    if has_pushed_today(period):
        print(f"✅ 今日{period}时段已推送过，跳过")
        return 0
    
    print(f"⏳ 今日{period}时段尚未推送")
    
    # 3. 采集数据
    if not run_trendradar():
        return 1
    
    # 4. 获取数据库
    db_path = get_today_db()
    if not db_path:
        print("❌ 未找到今日数据库")
        return 1
    
    print(f"📁 数据库：{db_path}")
    
    # 5. 获取新闻
    platform_stats = get_platform_stats(db_path, limit=5)
    print(f"📊 平台数量：{len(platform_stats)}个")
    
    if not platform_stats:
        print("⚠️ 未获取到新闻数据")
        return 1
    
    # 6. 格式化消息
    message = format_message(platform_stats)
    
    # 7. 发送
    print(f"📤 正在推送给用户：{TARGET_USER}")
    success, message_id = send_feishu_message(message, TARGET_USER)
    
    if success:
        log_push(message_id, period)
        print(f"✅ 推送完成！消息 ID: {message_id}")
    else:
        print("❌ 推送失败")
        return 1
    
    print()
    print("=" * 60)
    print("  自动推送完成")
    print("=" * 60)
    
    return 0


if __name__ == "__main__":
    sys.exit(main())
