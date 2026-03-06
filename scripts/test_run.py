#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试 3 月 2 日数据筛选
"""

import json
import sys
from pathlib import Path
from datetime import datetime

# 添加路径
sys.path.insert(0, str(Path(__file__).parent.parent))

from config import config

def load_blocks():
    """加载板块数据"""
    data_file = Path("data/blocks/blocks_20260303.json")
    if not data_file.exists():
        print("❌ 数据文件不存在，请先运行 fetch_blocks.py")
        return []
    
    with open(data_file, 'r', encoding='utf-8') as f:
        return json.load(f)


def analyze_blocks(blocks_data):
    """分析板块"""
    # 激进型：涨幅前 N
    aggressive = blocks_data[:config.AGGRESSIVE_BLOCK_TOP]
    
    # 稳健型：涨幅中等但稳定（这里简化为第 6-10 名）
    conservative = blocks_data[5:5+config.CONSERVATIVE_BLOCK_TOP]
    
    return aggressive, conservative


def generate_report(date, aggressive_blocks, conservative_blocks):
    """生成选股报告"""
    report = f"""📊 A 股选股报告 - {date}

🚀 激进型策略
━━━━━━━━━━━━━━━━
强势板块:
"""
    
    for i, block in enumerate(aggressive_blocks[:5], 1):
        report += f"{i}. {block['name']}: {block['change_pct']:+.2f}%\n"
    
    report += f"""
🛡️ 稳健型策略
━━━━━━━━━━━━━━━━
稳健板块:
"""
    
    for i, block in enumerate(conservative_blocks[:5], 1):
        report += f"{i}. {block['name']}: {block['change_pct']:+.2f}%\n"
    
    report += f"""

💡 操作建议:
• 激进型适合风险承受能力强的投资者
• 稳健型适合追求稳定收益的投资者
• 请结合自己的判断，不要盲目跟风

⚠️ 免责声明：本报告仅供参考，不构成投资建议。股市有风险，投资需谨慎！

生成时间：{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
"""
    
    return report


def main():
    """主函数"""
    print("=" * 60)
    print("A 股选股系统 - 测试运行")
    print("=" * 60)
    
    # 加载数据
    print("\n📂 加载板块数据...")
    blocks = load_blocks()
    
    if not blocks:
        print("❌ 加载失败")
        return False
    
    print(f"✅ 加载到 {len(blocks)} 个板块")
    
    # 分析板块
    print("\n📈 分析板块...")
    aggressive, conservative = analyze_blocks(blocks)
    
    print(f"✅ 激进型板块：{len(aggressive)} 个")
    print(f"✅ 稳健型板块：{len(conservative)} 个")
    
    # 生成报告
    print("\n📝 生成报告...")
    date = datetime.now().strftime("%Y-%m-%d")
    report = generate_report(date, aggressive, conservative)
    
    # 保存报告
    report_dir = Path("data/reports")
    report_dir.mkdir(parents=True, exist_ok=True)
    report_file = report_dir / f"report_{date}.md"
    
    with open(report_file, 'w', encoding='utf-8') as f:
        f.write(report)
    
    print(f"✅ 报告已保存：{report_file}")
    
    # 显示报告
    print("\n" + "=" * 60)
    print(report)
    print("=" * 60)
    
    return True


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
