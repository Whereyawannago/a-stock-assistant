#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试集合竞价功能
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

print("=" * 60)
print("A 股集合竞价功能 - 测试脚本")
print("=" * 60)

# 检查依赖
print("\n1️⃣  检查依赖...")
try:
    import subprocess
    result = subprocess.run(["agent-browser", "--version"], capture_output=True, text=True, timeout=5)
    print(f"   ✅ agent-browser 已安装：{result.stdout.strip()}")
except Exception as e:
    print(f"   ❌ agent-browser 未安装或不可用：{e}")
    print("   请运行：npm install -g agent-browser")

try:
    from config import config
    print(f"   ✅ 配置文件已加载")
    if hasattr(config, 'FEISHU_WEBHOOK') and config.FEISHU_WEBHOOK:
        print(f"   ✅ 飞书 Webhook 已配置")
    else:
        print(f"   ⚠️  飞书 Webhook 未配置（推送功能将不可用）")
except Exception as e:
    print(f"   ❌ 配置文件加载失败：{e}")

# 检查文件
print("\n2️⃣  检查文件...")
files_to_check = [
    "main_call_auction.py",
    "scripts/fetch_call_auction.py",
    "scripts/analyze_call_auction.py",
    "scripts/report_call_auction.py",
    "docs/call_auction_strategy.md"
]

for file in files_to_check:
    filepath = Path(__file__).parent.parent / file
    if filepath.exists():
        print(f"   ✅ {file}")
    else:
        print(f"   ❌ {file} 不存在")

# 检查目录
print("\n3️⃣  检查目录...")
dirs_to_check = ["data/blocks", "data/stocks", "logs"]
for dir_name in dirs_to_check:
    dirpath = Path(__file__).parent.parent / dir_name
    if dirpath.exists():
        print(f"   ✅ {dir_name}")
    else:
        print(f"   ⚠️  {dir_name} 不存在（将自动创建）")

# 测试配置导入
print("\n4️⃣  测试配置导入...")
try:
    from config import config
    print(f"   ✅ 配置导入成功")
    print(f"   - 数据源：{config.DATA_SOURCE}")
    print(f"   - 飞书推送：{'启用' if config.ENABLE_FEISHU_PUSH else '禁用'}")
except Exception as e:
    print(f"   ❌ 配置导入失败：{e}")

print("\n" + "=" * 60)
print("测试完成！")
print("=" * 60)
print("\n📝 使用说明:")
print("1. 确保 agent-browser 已安装并可用")
print("2. 配置飞书 Webhook（可选，用于推送）")
print("3. 运行：python3 main_call_auction.py")
print("4. 或设置定时任务：cd scripts && ./setup_cron.sh")
print("\n⏰ 建议设置定时任务：每个交易日 9:25 自动运行")
print("=" * 60)
