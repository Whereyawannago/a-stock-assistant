#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
保存每日选股结果到回测数据库
"""

import json
from pathlib import Path
from datetime import datetime

PROJECT_ROOT = Path(__file__).parent.parent
DATA_DIR = PROJECT_ROOT / "data"
HISTORY_DIR = DATA_DIR / "history"
BACKTEST_DIR = DATA_DIR / "backtest"

def save_backtest_data(report_date: str = None):
    """
    保存回测数据
    
    Args:
        report_date: 报告日期 (默认今天)
    """
    if not report_date:
        report_date = datetime.now().strftime('%Y-%m-%d')
    
    # 确保目录存在
    BACKTEST_DIR.mkdir(parents=True, exist_ok=True)
    HISTORY_DIR.mkdir(parents=True, exist_ok=True)
    
    # 查找今日历史报告
    history_file = HISTORY_DIR / f"report_{report_date}.json"
    
    if not history_file.exists():
        print(f"❌ 未找到 {report_date} 的历史报告")
        return None
    
    with open(history_file, 'r', encoding='utf-8') as f:
        report_data = json.load(f)
    
    # 构建回测数据
    backtest_data = {
        "date": report_date,
        "saved_at": datetime.now().isoformat(),
        "aggressive": {
            "blocks": report_data.get("aggressive", {}).get("blocks", []),
            "stocks": report_data.get("aggressive", {}).get("stocks", [])
        },
        "conservative": {
            "blocks": report_data.get("conservative", {}).get("blocks", []),
            "stocks": report_data.get("conservative", {}).get("stocks", [])
        },
        "push_info": {
            "status": "saved",
            "note": f"数据已保存到回测库"
        }
    }
    
    # 保存到回测目录
    backtest_file = BACKTEST_DIR / f"backtest_{report_date.replace('-', '')}.json"
    with open(backtest_file, 'w', encoding='utf-8') as f:
        json.dump(backtest_data, f, ensure_ascii=False, indent=2)
    
    print(f"✅ 回测数据已保存：{backtest_file}")
    return str(backtest_file)


if __name__ == '__main__':
    import sys
    date = sys.argv[1] if len(sys.argv) > 1 else None
    save_backtest_data(date)
