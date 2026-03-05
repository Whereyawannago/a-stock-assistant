#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Java 学习提醒 - 独立执行版本
直接生成消息并保存记录，不依赖任务文件
"""

import json
import sys
from datetime import datetime
from pathlib import Path
import random

# 配置
WORKSPACE = Path("/root/.openclaw/workspace")
DATA_DIR = WORKSPACE / "data" / "java_study"
TASK_FILE = WORKSPACE / "tasks" / "java_study_pending.json"
DATA_DIR.mkdir(parents=True, exist_ok=True)

# Java 学习主题库
JAVA_TOPICS = [
    "Java 基础语法回顾",
    "面向对象编程 (OOP)",
    "集合框架 (Collection Framework)",
    "异常处理 (Exception Handling)",
    "IO/NIO",
    "多线程与并发",
    "JVM 内存模型",
    "设计模式",
    "Spring Framework",
    "Spring Boot",
    "数据库连接 (JDBC)",
    "函数式编程 (Lambda/Stream)",
    "单元测试 (JUnit)",
    "构建工具 (Maven/Gradle)",
    "Git 版本控制",
]

# 励志语录
MOTIVATIONS = [
    "💪 每天进步一点点，一年下来就是巨大的飞跃！",
    "🚀 坚持就是胜利，今天的努力是明天的底气！",
    "📚 学习如逆水行舟，不进则退。加油！",
    "🎯 目标清晰，行动坚定，你一定能行！",
    "⚡ 代码写多了，自然就成了高手！",
    "🌟 每一个优秀的程序员，都是从 Hello World 开始的！",
    "🔥 保持热情，持续学习，未来可期！",
    "💎 把简单的事情做到极致，就是成功！",
]


def get_daily_topic():
    """根据日期选择一个学习主题"""
    day_of_year = datetime.now().timetuple().tm_yday
    topic_index = day_of_year % len(JAVA_TOPICS)
    return JAVA_TOPICS[topic_index]


def get_motivation():
    """随机获取一条励志语录"""
    return random.choice(MOTIVATIONS)


def get_study_plan(topic):
    """根据主题生成学习建议"""
    plans = {
        "Java 基础语法回顾": "复习变量、数据类型、运算符、控制流程",
        "面向对象编程 (OOP)": "深入理解封装、继承、多态、抽象",
        "集合框架 (Collection Framework)": "List/Set/Map 的使用和源码分析",
        "异常处理 (Exception Handling)": "try-catch-finally、自定义异常",
        "IO/NIO": "文件操作、序列化、NIO 非阻塞 IO",
        "多线程与并发": "Thread、Runnable、线程池、锁机制",
        "JVM 内存模型": "堆、栈、方法区、垃圾回收",
        "设计模式": "单例、工厂、代理、观察者等常用模式",
        "Spring Framework": "IOC、AOP、Bean 生命周期",
        "Spring Boot": "自动配置、Starter、RESTful API",
        "数据库连接 (JDBC)": "Connection、Statement、ResultSet、事务",
        "函数式编程 (Lambda/Stream)": "Lambda 表达式、Stream API",
        "单元测试 (JUnit)": "编写测试用例、Mock 对象",
        "构建工具 (Maven/Gradle)": "依赖管理、构建配置",
        "Git 版本控制": "分支管理、合并、冲突解决",
    }
    return plans.get(topic, "复习已学内容，做笔记总结")


def create_message():
    """生成学习提醒消息"""
    now = datetime.now()
    topic = get_daily_topic()
    motivation = get_motivation()
    plan = get_study_plan(topic)
    
    message = f"""📚 Java 学习提醒 - {now.strftime('%Y-%m-%d %H:%M')}

{motivation}

🎯 今日学习主题：{topic}

📝 学习建议:
{plan}

⏰ 建议学习时长：30-60 分钟

💡 小贴士:
• 专注当下，不要贪多
• 动手写代码，不要只看
• 做好笔记，方便复习
• 遇到问题先思考，再查资料

加油！你正在成为更好的自己！💪
"""
    return message, topic, plan


def save_record(topic, plan):
    """保存学习记录"""
    now = datetime.now()
    record_file = DATA_DIR / f"java_study_{now.strftime('%Y%m%d')}.json"
    record = {
        "date": now.strftime('%Y-%m-%d'),
        "topic": topic,
        "plan": plan,
        "created": now.isoformat(),
        "completed": False,
        "notes": ""
    }
    with open(record_file, 'w', encoding='utf-8') as f:
        json.dump(record, f, ensure_ascii=False, indent=2)
    return record_file


def create_task_file(message, topic):
    """创建任务文件（供 OpenClaw 主会话处理发送）"""
    now = datetime.now()
    task = {
        "type": "java_study_reminder",
        "created": now.isoformat(),
        "topic": topic,
        "message": message,
        "status": "pending",
        "target": "user:ou_efdd3e7debbcc2b63b75f24ca4902998"  # 飞书用户 ID
    }
    
    with open(TASK_FILE, 'w', encoding='utf-8') as f:
        json.dump(task, f, ensure_ascii=False, indent=2)
    
    return TASK_FILE


def main():
    """主函数"""
    print(f"创建 Java 学习提醒... {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 60)
    
    # 生成消息
    message, topic, plan = create_message()
    
    print(message)
    print("=" * 60)
    
    # 保存学习记录
    record_file = save_record(topic, plan)
    print(f"📂 学习记录已保存：{record_file}")
    
    # 创建任务文件（由 OpenClaw 主会话处理发送）
    task_file = create_task_file(message, topic)
    print(f"📂 任务文件已创建：{task_file}")
    
    print("\n" + "=" * 60)
    print("✅ Java 学习提醒已准备就绪！")
    print("=" * 60)
    print("\n⚠️  注意：任务文件已创建，需要 OpenClaw 主会话处理发送")
    print("💡 可以通过以下方式之一发送:")
    print("   1. 等待 heartbeat 机制自动处理")
    print("   2. 手动检查任务文件并发送")
    print("   3. 使用 openclaw CLI 工具发送")
    print("\n📝 任务文件内容:")
    print(f"   路径：{task_file}")
    print(f"   状态：pending")
    print(f"   主题：{topic}")
    
    return 0


if __name__ == "__main__":
    sys.exit(main())
