#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
保存每日选股结果到历史数据库
用于后续回测分析
"""

import json
import os
from datetime import datetime
from pathlib import Path
import shutil

# 项目根目录
PROJECT_ROOT = Path(__file__).parent.parent
DATA_DIR = PROJECT_ROOT / "data"
HISTORY_DIR = DATA_DIR / "history"
REPORTS_DIR = DATA_DIR / "reports"

def save_daily_report(report_date: str = None):
    """
    保存每日报告到历史数据库
    
    Args:
        report_date: 报告日期 (默认今天)
    """
    if not report_date:
        report_date = datetime.now().strftime('%Y-%m-%d')
    
    # 确保目录存在
    HISTORY_DIR.mkdir(parents=True, exist_ok=True)
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    
    # 查找今日报告
    today_report = None
    for f in REPORTS_DIR.glob(f"report_{report_date}*.json"):
        with open(f, 'r', encoding='utf-8') as file:
            today_report = json.load(file)
            break
    
    if not today_report:
        print(f"❌ 未找到 {report_date} 的报告文件")
        return None
    
    # 保存到历史目录
    history_file = HISTORY_DIR / f"report_{report_date}.json"
    with open(history_file, 'w', encoding='utf-8') as f:
        json.dump(today_report, f, ensure_ascii=False, indent=2)
    
    print(f"✅ 已保存 {report_date} 报告到历史数据库")
    print(f"   路径：{history_file}")
    
    return str(history_file)


def list_history_reports(limit: int = 10):
    """
    列出历史报告
    
    Args:
        limit: 最多显示数量
    """
    if not HISTORY_DIR.exists():
        print("📭 暂无历史报告")
        return []
    
    reports = sorted(HISTORY_DIR.glob("report_*.json"), reverse=True)[:limit]
    
    if not reports:
        print("📭 暂无历史报告")
        return []
    
    print(f"📚 最近 {len(reports)} 份历史报告:")
    print("-" * 50)
    
    report_list = []
    for f in reports:
        date = f.stem.replace('report_', '')
        with open(f, 'r', encoding='utf-8') as file:
            data = json.load(file)
        
        agg_stocks = len(data.get('aggressive', {}).get('stocks', []))
        cons_stocks = len(data.get('conservative', {}).get('stocks', []))
        
        print(f"   📅 {date}: 激进 {agg_stocks}只 | 稳健 {cons_stocks}只")
        report_list.append({
            'date': date,
            'file': str(f),
            'aggressive_count': agg_stocks,
            'conservative_count': cons_stocks
        })
    
    return report_list


def generate_mock_history(days: int = 30):
    """
    生成模拟历史数据 (用于测试回测功能)
    
    Args:
        days: 生成天数
    """
    import random
    
    HISTORY_DIR.mkdir(parents=True, exist_ok=True)
    
    base_date = datetime.now()
    stocks_pool = [
        {'code': '300750', 'name': '宁德时代', 'base_price': 180},
        {'code': '000858', 'name': '五 粮 液', 'base_price': 130},
        {'code': '601318', 'name': '中国平安', 'base_price': 42},
        {'code': '600519', 'name': '贵州茅台', 'base_price': 1650},
        {'code': '600036', 'name': '招商银行', 'base_price': 35},
        {'code': '002594', 'name': '比亚迪', 'base_price': 215},
        {'code': '600276', 'name': '恒瑞医药', 'base_price': 44},
        {'code': '000001', 'name': '平安银行', 'base_price': 10.5},
        {'code': '600000', 'name': '浦发银行', 'base_price': 8.3},
        {'code': '000002', 'name': '万科 A', 'base_price': 7.2},
    ]
    
    print(f"🔄 生成 {days} 天模拟历史数据...")
    
    for i in range(days):
        date = (base_date - timedelta(days=i)).strftime('%Y-%m-%d')
        
        # 随机生成当日股票数据
        aggressive_stocks = []
        conservative_stocks = []
        
        shuffled = stocks_pool.copy()
        random.shuffle(shuffled)
        
        for stock in shuffled[:5]:
            price = stock['base_price'] * (1 + random.uniform(-0.1, 0.15))
            aggressive_stocks.append({
                'code': stock['code'],
                'name': stock['name'],
                'price': round(price, 2),
                'change_pct': round(random.uniform(-5, 10), 2),
                'volume': random.randint(100000, 1000000),
                'turnover': random.randint(10000000, 1000000000),
                'timestamp': f"{date}T09:30:00",
                'block_name': random.choice(['科技', '金融', '消费', '制造']),
                'block_change_pct': round(random.uniform(-2, 8), 2)
            })
        
        for stock in shuffled[5:10]:
            price = stock['base_price'] * (1 + random.uniform(-0.05, 0.08))
            conservative_stocks.append({
                'code': stock['code'],
                'name': stock['name'],
                'price': round(price, 2),
                'change_pct': round(random.uniform(-3, 6), 2),
                'volume': random.randint(100000, 1000000),
                'turnover': random.randint(10000000, 1000000000),
                'timestamp': f"{date}T09:30:00",
                'block_name': random.choice(['银行', '保险', '地产', '公用']),
                'block_change_pct': round(random.uniform(-1, 4), 2)
            })
        
        report = {
            'date': date,
            'aggressive': {
                'stocks': aggressive_stocks,
                'blocks': []
            },
            'conservative': {
                'stocks': conservative_stocks,
                'blocks': []
            },
            'generated_at': f"{date}T09:00:00"
        }
        
        # 保存到历史目录
        history_file = HISTORY_DIR / f"report_{date}.json"
        with open(history_file, 'w', encoding='utf-8') as f:
            json.dump(report, f, ensure_ascii=False, indent=2)
        
        # 同时保存到 reports 目录
        report_file = REPORTS_DIR / f"report_{date}.json"
        with open(report_file, 'w', encoding='utf-8') as f:
            json.dump(report, f, ensure_ascii=False, indent=2)
    
    print(f"✅ 已生成 {days} 天模拟数据")
    print(f"   路径：{HISTORY_DIR}")


if __name__ == '__main__':
    import argparse
    from datetime import timedelta
    
    parser = argparse.ArgumentParser(description='历史数据管理工具')
    parser.add_argument('action', type=str, 
                        choices=['save', 'list', 'mock'],
                        help='操作类型')
    parser.add_argument('--date', type=str, default=None,
                        help='报告日期 (YYYY-MM-DD)')
    parser.add_argument('--days', type=int, default=30,
                        help='生成模拟数据的天数')
    
    args = parser.parse_args()
    
    if args.action == 'save':
        save_daily_report(args.date)
    elif args.action == 'list':
        list_history_reports()
    elif args.action == 'mock':
        generate_mock_history(args.days)
