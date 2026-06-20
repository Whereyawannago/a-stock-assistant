#!/usr/bin/env python3
"""
龙虎榜数据推送脚本 - 基于 AkShare
获取最新龙虎榜数据并推送到飞书
"""
import json
import os
import sys
from datetime import datetime, timedelta
from pathlib import Path

try:
    import akshare as ak
except ImportError:
    print("请先安装：pip install akshare")
    sys.exit(1)

# 配置
WORKSPACE = Path("/root/.openclaw/workspace")
TASKS_DIR = WORKSPACE / "tasks"
DATA_DIR = WORKSPACE / "data" / "stock"
PENDING_FILE = TASKS_DIR / "lhb_daily_pending.json"


def get_latest_lhb():
    """获取最新龙虎榜数据"""
    try:
        # 获取最近几天的龙虎榜
        today = datetime.now()
        end_date = today.strftime('%Y%m%d')
        start_date = (today - timedelta(days=10)).strftime('%Y%m%d')
        
        print(f"查询日期范围：{start_date} - {end_date}")
        
        df = ak.stock_lhb_detail_em(start_date=start_date, end_date=end_date)
        
        if df.empty:
            return None, None
        
        # 获取最新的上榜日期
        latest_date = df['上榜日'].max()
        print(f"最新上榜日期：{latest_date}")
        
        # 筛选最新日期的数据
        latest_df = df[df['上榜日'] == latest_date].drop_duplicates(subset=['代码', '名称'])
        
        return latest_df, latest_date
        
    except Exception as e:
        print(f"获取龙虎榜失败：{e}")
        return None, None


def format_lhb_message(df, date):
    """格式化龙虎榜消息"""
    if df is None or df.empty:
        return f"📊 龙虎榜日报 - {datetime.now().strftime('%Y-%m-%d')}\n\n⚠️ 今日暂无龙虎榜数据\n\n可能原因：\n• 非交易日\n• 无股票上榜\n• 数据源维护中"
    
    message = f"📊 龙虎榜日报 - {date}\n\n"
    message += f"✨ 共 {len(df)} 只股票上榜\n\n"
    
    # 按上榜原因分组
    if '上榜原因' in df.columns:
        groups = df.groupby('上榜原因')
        
        for reason, group in groups:
            message += f"📌 **{reason}** ({len(group)}只)\n"
            
            for _, row in group.head(5).iterrows():
                # 判断涨跌幅符号
                if '涨跌幅' in row and pd.notna(row['涨跌幅']):
                    change = float(row['涨跌幅'])
                    symbol = "🟢" if change > 0 else "🔴" if change < 0 else "➖"
                else:
                    symbol = "📈"
                
                message += f"  {symbol} {row['名称']} ({row['代码']})"
                
                if '收盘价' in row and pd.notna(row['收盘价']):
                    message += f" ¥{row['收盘价']}"
                
                message += "\n"
            
            message += "\n"
    else:
        # 简单展示
        for _, row in df.head(10).iterrows():
            message += f"• {row['名称']} ({row['代码']})\n"
        message += "\n"
    
    message += "⚠️ 风险提示：\n"
    message += "• 龙虎榜数据仅供参考\n"
    message += "• 机构席位动向不代表未来走势\n"
    message += "• 投资需谨慎，独立判断\n"
    
    message += "\n🔗 数据来源：东方财富网 via AkShare"
    
    return message


def create_pending_task(message):
    """创建待发送任务"""
    task = {
        "type": "lhb_daily_push",
        "created": datetime.now().isoformat(),
        "message": message,
        "status": "pending",
        "target": "user:ou_efdd3e7debbcc2b63b75f24ca4902998"
    }
    
    TASKS_DIR.mkdir(parents=True, exist_ok=True)
    
    with open(PENDING_FILE, 'w', encoding='utf-8') as f:
        json.dump(task, f, ensure_ascii=False, indent=2)
    
    print(f"任务已创建：{PENDING_FILE}")
    return task


def save_lhb_data(df, date):
    """保存龙虎榜数据"""
    if df is None or df.empty:
        return
    
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    # date 可能是字符串或 Timestamp
    if hasattr(date, 'strftime'):
        date_str = date.strftime('%Y%m%d')
    else:
        date_str = str(date).replace('-', '')
    data_file = DATA_DIR / f"lhb_{date_str}.json"
    
    try:
        records = df.to_dict(orient='records')
        with open(data_file, 'w', encoding='utf-8') as f:
            json.dump({
                "date": date,
                "count": len(df),
                "data": records,
                "generated_at": datetime.now().isoformat()
            }, f, ensure_ascii=False, indent=2, default=str)
        
        print(f"数据已保存：{data_file}")
    except Exception as e:
        print(f"保存数据失败：{e}")


def main():
    """主函数"""
    print(f"=== 龙虎榜推送 - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} ===\n")
    
    # 获取龙虎榜数据
    print("正在获取龙虎榜数据...")
    df, date = get_latest_lhb()
    
    if df is not None:
        print(f"获取到 {len(df)} 条记录")
        save_lhb_data(df, date)
    else:
        print("未获取到数据")
        date = datetime.now().strftime('%Y-%m-%d')
    
    # 格式化消息
    message = format_lhb_message(df, date)
    print(f"\n推送消息预览:\n{message}\n")
    
    # 创建任务
    create_pending_task(message)
    
    print("\n=== 完成 ===")


if __name__ == '__main__':
    import pandas as pd
    main()
