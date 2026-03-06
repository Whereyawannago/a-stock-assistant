#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
生成集合竞价分析报告并推送飞书
"""

import sys
import json
from pathlib import Path
from datetime import datetime

sys.path.insert(0, '..')
from config import config


def generate_call_auction_report(top_blocks, selected_stocks):
    """
    生成集合竞价分析报告
    
    参数:
        top_blocks: 资金流入前 5 板块
        selected_stocks: 精选股票列表
    
    返回:
        report: 格式化报告文本
    """
    date = datetime.now().strftime("%Y-%m-%d %H:%M")
    
    # 报告标题
    report = f"""📊 A 股集合竞价分析报告
⏰ 时间：{date}
━━━━━━━━━━━━━━━━━━━━━━

💰 集合竞价资金流入前 5 板块
━━━━━━━━━━━━━━━━━━━━━━
"""
    
    for i, block in enumerate(top_blocks, 1):
        report += f"{i}. 🏆 {block['name']}\n"
        report += f"   涨幅：{block['change_pct']:+.2f}%\n"
        report += f"   成交：{block['turnover']/100000000:.2f}亿\n"
        report += f"   评分：{block.get('money_flow_score', 0)/100000000:.2f}\n\n"
    
    report += """
🔥 资金买入意愿强烈股票
━━━━━━━━━━━━━━━━━━━━━━
"""
    
    for i, stock in enumerate(selected_stocks, 1):
        score = calculate_score(stock)
        report += f"{i}. 🚀 {stock['name']} ({stock['code']})\n"
        report += f"   所属板块：{stock['block_name']}\n"
        report += f"   涨幅：{stock['change_pct']:+.2f}%\n"
        report += f"   成交：{stock['turnover']/1000000:.1f}万\n"
        report += f"   得分：{score}\n\n"
    
    report += """
💡 操作建议
━━━━━━━━━━━━━━━━━━━━━━
✅ 关注资金流入前 3 板块的龙头股
✅ 集合竞价涨幅 3%-7% 为最佳区间
✅ 成交量放大 2 倍以上更可靠
⚠️ 注意：9:30 开盘后需观察实际走势
⚠️ 本分析仅供参考，不构成投资建议

━━━━━━━━━━━━━━━━━━━━━━
📈 数据来源：腾讯财经
🤖 分析工具：A 股交易辅助系统
"""
    
    return report


def calculate_score(stock):
    """计算股票综合得分"""
    change_pct = stock.get('change_pct', 0)
    volume = stock.get('volume', 0)
    turnover = stock.get('turnover', 0)
    buy_willingness = stock.get('buy_willingness', 0)
    
    # 简化评分
    change_score = min(100, change_pct * 15)
    volume_score = min(100, (volume / 50000) * 100)
    turnover_score = min(100, (turnover / 50000000) * 100)
    buy_score = min(100, (buy_willingness / 100000000) * 100)
    
    total = change_score * 0.3 + volume_score * 0.25 + turnover_score * 0.25 + buy_score * 0.2
    return round(total, 1)


def send_feishu_push(report, target_user="ou_efdd3e7debbcc2b63b75f24ca4902998"):
    """发送飞书推送"""
    if not config.ENABLE_FEISHU_PUSH:
        print("⚠️ 飞书推送未启用")
        return False
    
    try:
        # 优先使用 openclaw message 命令（不需要 Webhook）
        import subprocess
        
        cmd = [
            "openclaw", "message", "send",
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
            # 降级尝试使用 Webhook
            if hasattr(config, 'FEISHU_WEBHOOK') and config.FEISHU_WEBHOOK:
                print("  尝试使用 Webhook 方式...")
                return send_via_webhook(report, config.FEISHU_WEBHOOK)
            return False
            
    except Exception as e:
        print(f"❌ 发送飞书推送异常：{e}")
        # 降级尝试使用 Webhook
        if hasattr(config, 'FEISHU_WEBHOOK') and config.FEISHU_WEBHOOK:
            print("  尝试使用 Webhook 方式...")
            return send_via_webhook(report, config.FEISHU_WEBHOOK)
        return False


def send_via_webhook(report, webhook_url):
    """通过 Webhook 发送（降级方案）"""
    try:
        import requests
        
        payload = {
            "msg_type": "text",
            "content": {
                "text": report
            }
        }
        
        response = requests.post(
            webhook_url,
            json=payload,
            timeout=10
        )
        
        if response.status_code == 200:
            print("✅ Webhook 推送成功")
            return True
        else:
            print(f"❌ Webhook 推送失败：{response.status_code}")
            return False
            
    except Exception as e:
        print(f"❌ Webhook 发送异常：{e}")
        return False


def load_call_auction_analysis():
    """加载集合竞价分析结果"""
    data_dir = Path("data")
    
    # 查找最新的分析文件
    files = list(data_dir.glob("call_auction_analysis_*.json"))
    if not files:
        print("❌ 未找到分析结果文件")
        return None, None
    
    latest_file = max(files, key=lambda x: x.stat().st_mtime)
    
    print(f"📁 加载分析结果：{latest_file}")
    
    with open(latest_file, 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    return data.get('top_blocks', []), data.get('selected_stocks', [])


if __name__ == "__main__":
    print("=" * 60)
    print("生成集合竞价分析报告")
    print("=" * 60)
    
    # 加载分析结果
    top_blocks, selected_stocks = load_call_auction_analysis()
    
    if top_blocks and selected_stocks:
        # 生成报告
        report = generate_call_auction_report(top_blocks, selected_stocks)
        
        print("\n" + report)
        
        # 发送飞书推送
        print("\n📤 正在发送飞书推送...")
        if send_feishu_push(report):
            print("✅ 推送完成")
        else:
            print("⚠️ 推送失败，请检查配置")
    else:
        print("❌ 请先运行 fetch_call_auction.py 和 analyze_call_auction.py")
