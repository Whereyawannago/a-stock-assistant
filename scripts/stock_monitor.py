#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
A 股板块实时监控脚本
功能：获取板块涨幅排行，分析市场情绪，推送飞书消息
"""

import json
import sys
from datetime import datetime
from pathlib import Path

try:
    import akshare as ak
    import pandas as pd
    import requests
except ImportError as e:
    print(f"缺少依赖：{e}")
    print("请运行：pip3 install akshare pandas requests")
    sys.exit(1)


# 配置
WORKSPACE = Path("/root/.openclaw/workspace")
DATA_DIR = WORKSPACE / "data" / "stock"
DATA_DIR.mkdir(parents=True, exist_ok=True)

# 飞书配置（从环境变量或配置文件读取）
FEISHU_WEBHOOK = None  # 可选：配置飞书 webhook


def get_industry_blocks_em():
    """获取东方财富行业板块涨幅排行"""
    try:
        df = ak.stock_board_industry_name_em()
        # 按涨跌幅排序
        df = df.sort_values("涨跌幅", ascending=False)
        return df.head(20)
    except Exception as e:
        print(f"东方财富行业板块获取失败：{e}")
        return None


def get_concept_blocks_em():
    """获取东方财富概念板块涨幅排行"""
    try:
        df = ak.stock_board_concept_name_em()
        df = df.sort_values("涨跌幅", ascending=False)
        return df.head(20)
    except Exception as e:
        print(f"东方财富概念板块获取失败：{e}")
        return None


def get_market_sentiment():
    """获取市场情绪指标"""
    try:
        # 获取涨跌家数
        df = ak.stock_zh_a_spot_em()
        total = len(df)
        up = len(df[df["涨跌幅"] > 0])
        down = len(df[df["涨跌幅"] < 0])
        flat = total - up - down
        
        # 涨停跌停统计
        limit_up = len(df[df["涨跌幅"] >= 9.8])
        limit_down = len(df[df["涨跌幅"] <= -9.8])
        
        return {
            "total": total,
            "up": up,
            "down": down,
            "flat": flat,
            "limit_up": limit_up,
            "limit_down": limit_down,
            "up_ratio": round(up / total * 100, 2) if total > 0 else 0
        }
    except Exception as e:
        print(f"市场情绪获取失败：{e}")
        return None


def analyze_sentiment(sentiment_data):
    """分析市场情绪"""
    if not sentiment_data:
        return "数据不足"
    
    up_ratio = sentiment_data["up_ratio"]
    limit_up = sentiment_data["limit_up"]
    limit_down = sentiment_data["limit_down"]
    
    if up_ratio > 80 and limit_up > 50:
        return "🔥 极度亢奋"
    elif up_ratio > 60 and limit_up > 30:
        return "😊 情绪高涨"
    elif up_ratio > 50:
        return "😐 偏暖"
    elif up_ratio > 40:
        return "😐 中性"
    elif up_ratio > 30:
        return "😟 偏弱"
    elif up_ratio > 20:
        return "😨 情绪低迷"
    else:
        return "❄️ 极度冰点"


def format_message(top_blocks, sentiment):
    """格式化飞书消息"""
    now = datetime.now().strftime("%Y-%m-%d %H:%M")
    
    # 板块表格
    block_lines = []
    for i, row in top_blocks.iterrows():
        name = row.get("板块名称", row.get("板块代码", "未知"))
        change = row.get("涨跌幅", 0)
        change_str = f"{change:+.2f}%" if isinstance(change, (int, float)) else str(change)
        block_lines.append(f"{i+1}. {name}: {change_str}")
    
    # 情绪分析
    sentiment_text = analyze_sentiment(sentiment)
    up_ratio = sentiment["up_ratio"] if sentiment else 0
    limit_up = sentiment["limit_up"] if sentiment else 0
    limit_down = sentiment["limit_down"] if sentiment else 0
    
    message = f"""📊 A 股板块监控 - {now}

🏆 今日涨幅前五板块:
{chr(10).join(block_lines[:5])}

📈 市场情绪分析:
• 情绪状态：{sentiment_text}
• 上涨比例：{up_ratio}%
• 涨停家数：{limit_up} 家
• 跌停家数：{limit_down} 家

💡 操作建议:
"""
    
    # 根据情绪给出建议
    if "亢奋" in sentiment_text or "高涨" in sentiment_text:
        message += "市场热度高，注意追高风险，可适当止盈"
    elif "冰点" in sentiment_text or "低迷" in sentiment_text:
        message += "市场情绪差，关注超跌反弹机会，谨慎抄底"
    elif "偏暖" in sentiment_text or "中性" in sentiment_text:
        message += "市场平稳，精选个股，控制仓位"
    else:
        message += "市场偏弱，防守为主，等待明确信号"
    
    return message


def send_feishu_message(message):
    """发送飞书消息"""
    if not FEISHU_WEBHOOK:
        print("未配置飞书 webhook，仅输出到控制台")
        print(message)
        return
    
    try:
        payload = {
            "msg_type": "text",
            "content": {
                "text": message
            }
        }
        response = requests.post(FEISHU_WEBHOOK, json=payload, timeout=10)
        if response.status_code == 200:
            print("飞书消息发送成功")
        else:
            print(f"飞书消息发送失败：{response.status_code}")
    except Exception as e:
        print(f"发送飞书消息异常：{e}")


def save_data(data, filename):
    """保存数据到文件"""
    filepath = DATA_DIR / filename
    if isinstance(data, pd.DataFrame):
        data.to_csv(filepath, index=False, encoding='utf-8-sig')
    else:
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
    print(f"数据已保存：{filepath}")


def main():
    """主函数"""
    print(f"开始获取 A 股板块数据... {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    # 获取行业板块
    industry_df = get_industry_blocks_em()
    if industry_df is not None:
        save_data(industry_df, f"industry_{datetime.now().strftime('%Y%m%d_%H%M')}.csv")
    
    # 获取概念板块
    concept_df = get_concept_blocks_em()
    if concept_df is not None:
        save_data(concept_df, f"concept_{datetime.now().strftime('%Y%m%d_%H%M')}.csv")
    
    # 获取市场情绪
    sentiment = get_market_sentiment()
    if sentiment:
        save_data(sentiment, f"sentiment_{datetime.now().strftime('%Y%m%d_%H%M')}.json")
    
    # 生成消息
    top_blocks = industry_df if industry_df is not None else concept_df
    if top_blocks is not None:
        message = format_message(top_blocks, sentiment)
        send_feishu_message(message)
    else:
        print("未能获取板块数据，请检查网络连接")
        sys.exit(1)
    
    print("监控完成")


if __name__ == "__main__":
    main()
