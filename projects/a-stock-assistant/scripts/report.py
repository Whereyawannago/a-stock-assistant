#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
生成选股报告并推送 - 完整版（包含个股推荐）
"""

import json
import subprocess
from pathlib import Path
from datetime import datetime
import sys

sys.path.insert(0, '..')
from scripts.analyze import calculate_stock_score


def generate_report(date, aggressive_blocks, conservative_blocks, 
                   aggressive_stocks, conservative_stocks, shortline_stocks=None):
    """生成完整的选股报告"""
    
    if shortline_stocks is None:
        shortline_stocks = []
    
    report = f"""📊 A 股选股报告 - {date}

━━━━━━━━━━━━━━━━━━━━━━━━━━━━
🚀 激进型策略（高风险高收益）
━━━━━━━━━━━━━━━━━━━━━━━━━━━━

📈 强势板块:
"""
    
    for i, block in enumerate(aggressive_blocks[:5], 1):
        report += f"{i}. {block['name']}: {block['change_pct']:+.2f}%\n"
    
    report += "\n🎯 推荐个股:\n"
    for i, stock in enumerate(aggressive_stocks[:6], 1):
        score = calculate_stock_score(stock, "aggressive")
        market_cap = stock.get('market_cap', 0)
        # 判断市值分层
        if market_cap < 200:
            cap_tag = "小盘"
        elif market_cap < 1000:
            cap_tag = "中盘"
        else:
            cap_tag = "大盘"
        report += f"{i}. **{stock['name']}** ({stock['code']}) [{cap_tag}]\n"
        report += f"   💰 {stock['change_pct']:+.2f}% | 📊 成交额:{stock.get('turnover', 0)/100000000:.1f}亿 | 💼 流通:{market_cap}亿 | 得分:{score}\n"
        report += f"   📁 所属：{stock.get('block_name', 'N/A')}\n\n"
    
    report += """━━━━━━━━━━━━━━━━━━━━━━━━━━━━
🛡️ 稳健型策略（中低风险稳定收益）
━━━━━━━━━━━━━━━━━━━━━━━━━━━━

📈 稳健板块:
"""
    
    for i, block in enumerate(conservative_blocks[:5], 1):
        report += f"{i}. {block['name']}: {block['change_pct']:+.2f}%\n"
    
    report += "\n🎯 推荐个股:\n"
    for i, stock in enumerate(conservative_stocks[:6], 1):
        score = calculate_stock_score(stock, "conservative")
        market_cap = stock.get('market_cap', 0)
        # 判断市值分层
        if market_cap < 200:
            cap_tag = "小盘"
        elif market_cap < 1000:
            cap_tag = "中盘"
        else:
            cap_tag = "大盘"
        report += f"{i}. **{stock['name']}** ({stock['code']}) [{cap_tag}]\n"
        report += f"   💰 {stock['change_pct']:+.2f}% | 📊 成交额:{stock.get('turnover', 0)/100000000:.1f}亿 | 💼 流通:{market_cap}亿 | 得分:{score}\n"
        report += f"   📁 所属：{stock.get('block_name', 'N/A')}\n\n"
    
    # 添加短线策略部分
    if shortline_stocks:
        report += """
━━━━━━━━━━━━━━━━━━━━━━━━━━━━
🔥 短线策略（连板/弱转强/凹字板）
━━━━━━━━━━━━━━━━━━━━━━━━━━━━

📋 策略要点:
1. 首板不看，二板留意
2. 主做 2-3、3-4 连板，关注高位风向标
3. 一字板不做，重点做爆量后的弱转强
4. 精通市场凹字板，弱转强的把握
5. 只做模式内交易，交易计划计划交易

🎯 精选个股:
"""
        for i, stock in enumerate(shortline_stocks[:10], 1):
            from strategies.shortline_strategy import ShortLineStrategy
            score = ShortLineStrategy().calculate_score(stock)
            board = stock.get('board_count', 1)
            weak = "弱转强" if stock.get('is_weak_to_strong') else ""
            aizi = "凹字板" if stock.get('is_aizi_pattern') else ""
            tags = " | ".join(filter(None, [weak, aizi]))
            
            report += f"{i}. **{stock['name']}** ({stock['code']})\n"
            report += f"   💰 {stock['change_pct']:+.2f}% | 📊 成交额:{stock.get('turnover', 0)/100000000:.1f}亿 | 得分:{score}\n"
            report += f"   📁 所属：{stock.get('block_name', 'N/A')} | {board}连板"
            if tags:
                report += f" | {tags}"
            report += "\n\n"
    
    report += f"""
━━━━━━━━━━━━━━━━━━━━━━━━━━━━
💡 操作建议
━━━━━━━━━━━━━━━━━━━━━━━━━━━━

🚀 激进型:
• 适合风险承受能力强的短线投资者
• 快进快出，设置 5% 止损
• 关注板块龙头，追强势股

🛡️ 稳健型:
• 适合追求稳定收益的中线投资者
• 分批建仓，设置 8% 止损
• 关注低位启动，成交量放大

🔥 短线策略:
• 首板不看，二板留意
• 主做 2-4 连板，关注高位风向标
• 重点做爆量后的弱转强、凹字板
• 严格模式内交易，计划交易

⚠️ 风险提示:
• 本报告仅供参考，不构成投资建议
• 股市有风险，投资需谨慎
• 请结合自己的判断，不要盲目跟风
• 过往表现不代表未来收益

📊 数据说明:
• 数据来源：腾讯财经
• 更新时间：{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
• 策略版本：v0.5.0 (分层筛选：小/中/大盘)
• 筛选条件：
  - 小盘股：50-200 亿 (每层 2 只)
  - 中盘股：200-1000 亿 (每层 2 只)
  - 大盘股：1000-5000 亿 (每层 2 只)
  - 仅上交所/深交所股票
"""
    
    # 保存报告
    report_dir = Path("data/reports")
    report_dir.mkdir(parents=True, exist_ok=True)
    report_file = report_dir / f"report_{date}.md"
    
    with open(report_file, 'w', encoding='utf-8') as f:
        f.write(report)
    
    print(f"✅ 报告已保存：{report_file}")
    
    # 保存详细数据（JSON 格式）
    data_file = report_dir / f"report_{date}.json"
    report_data = {
        "date": date,
        "aggressive": {
            "blocks": aggressive_blocks[:5],
            "stocks": aggressive_stocks[:5]
        },
        "conservative": {
            "blocks": conservative_blocks[:5],
            "stocks": conservative_stocks[:5]
        },
        "generated_at": datetime.now().isoformat()
    }
    
    with open(data_file, 'w', encoding='utf-8') as f:
        json.dump(report_data, f, ensure_ascii=False, indent=2)
    
    print(f"✅ 数据已保存：{data_file}")
    
    return report


def send_feishu_push(report, target_user="ou_efdd3e7debbcc2b63b75f24ca4902998"):
    """发送飞书推送"""
    try:
        # 使用 openclaw message 命令直接发送（使用完整路径，适配 cron 环境）
        import subprocess
        
        cmd = [
            "/usr/local/bin/openclaw", "message", "send",
            "--channel", "feishu",
            "--target", f"user:{target_user}",
            "--message", report
        ]
        
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
        
        if result.returncode == 0:
            print("✅ 飞书推送成功")
            return True
        else:
            print(f"❌ 飞书推送失败：{result.stderr}")
            # 降级尝试创建任务文件
            return create_push_task(report)
        
    except Exception as e:
        print(f"❌ 发送飞书推送异常：{e}")
        # 降级尝试创建任务文件
        return create_push_task(report)


def create_push_task(report):
    """创建推送任务文件（降级方案）"""
    try:
        from pathlib import Path
        import json
        from datetime import datetime
        
        workspace = Path(__file__).parent.parent
        task_file = workspace / "tasks" / "stock_report_pending.json"
        task_file.parent.mkdir(parents=True, exist_ok=True)
        
        task = {
            "type": "stock_report_push",
            "created": datetime.now().isoformat(),
            "message": report,
            "status": "pending"
        }
        
        with open(task_file, 'w', encoding='utf-8') as f:
            json.dump(task, f, ensure_ascii=False, indent=2)
        
        print(f"✅ 推送任务已创建（降级方案）：{task_file}")
        return True
        
    except Exception as e:
        print(f"创建任务失败：{e}")
        return False


def format_short_report(aggressive_stocks, conservative_stocks):
    """生成简短版报告（适合飞书推送）"""
    
    short_report = f"""📊 A 股选股速报 - {datetime.now().strftime('%Y-%m-%d')}

🚀 激进型推荐:
"""
    
    for i, stock in enumerate(aggressive_stocks[:3], 1):
        short_report += f"{i}. {stock['name']} ({stock['code']}): {stock['change_pct']:+.2f}%\n"
    
    short_report += f"\n🛡️ 稳健型推荐:\n"
    for i, stock in enumerate(conservative_stocks[:3], 1):
        short_report += f"{i}. {stock['name']} ({stock['code']}): {stock['change_pct']:+.2f}%\n"
    
    short_report += f"\n⚠️ 仅供参考，不构成投资建议。股市有风险，投资需谨慎！"
    
    return short_report


if __name__ == "__main__":
    # 测试
    from datetime import datetime
    
    test_data = {
        "date": datetime.now().strftime("%Y-%m-%d"),
        "aggressive_blocks": [
            {"name": "贵金属", "change_pct": 10.24},
            {"name": "航天装备Ⅱ", "change_pct": 6.45},
        ],
        "conservative_blocks": [
            {"name": "其他电源设备Ⅱ", "change_pct": 1.48},
            {"name": "航空装备Ⅱ", "change_pct": 1.44},
        ],
        "aggressive_stocks": [
            {"name": "晓程科技", "code": "300139", "change_pct": 19.42, "turnover": 500000000, "block_name": "贵金属"},
            {"name": "航天环宇", "code": "688523", "change_pct": 14.39, "turnover": 300000000, "block_name": "航天装备Ⅱ"},
        ],
        "conservative_stocks": [
            {"name": "盛弘股份", "code": "300693", "change_pct": 8.00, "turnover": 200000000, "block_name": "其他电源设备Ⅱ"},
            {"name": "中无人机", "code": "688297", "change_pct": 6.30, "turnover": 150000000, "block_name": "航空装备Ⅱ"},
        ]
    }
    
    report = generate_report(**test_data)
    
    print("\n" + "=" * 60)
    print("简短版报告:")
    print("=" * 60)
    short = format_short_report(test_data["aggressive_stocks"], test_data["conservative_stocks"])
    print(short)
