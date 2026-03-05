#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
A 股板块实时监控 - agent-browser 版本
使用 agent-browser 无头浏览器获取腾讯财经数据
"""

import json
import subprocess
import re
from datetime import datetime
from pathlib import Path

# 配置
WORKSPACE = Path("/root/.openclaw/workspace")
DATA_DIR = WORKSPACE / "data" / "stock"
DATA_DIR.mkdir(parents=True, exist_ok=True)


def get_industry_blocks():
    """使用 agent-browser 获取腾讯财经行业板块数据"""
    # 打开腾讯财经行业页面
    subprocess.run(["agent-browser", "open", "https://stockapp.finance.qq.com/mstats/?id=stats_index"], 
                   capture_output=True, timeout=15)
    
    # 点击行业链接
    subprocess.run(["agent-browser", "click", "@e13"], 
                   capture_output=True, timeout=10)
    
    # 获取页面文本
    result = subprocess.run(["agent-browser", "eval", "document.body.innerText"], 
                           capture_output=True, text=True, timeout=10)
    
    text = result.stdout.strip().strip('"')
    return parse_blocks(text)


def parse_blocks(text):
    """解析板块数据"""
    blocks = []
    
    # 按行解析
    lines = text.split('\\n')
    
    i = 0
    while i < len(lines):
        line = lines[i]
        
        # 查找板块代码行（018 开头的 7 位数字）
        if re.match(r'^018\d{4}$', line):
            code = line
            if i + 5 < len(lines):
                try:
                    name = lines[i + 1]
                    latest = lines[i + 2]
                    change_pct_str = lines[i + 3]
                    
                    # 解析涨跌幅
                    change_pct = float(change_pct_str.replace('%', ''))
                    latest_price = float(latest.replace(',', ''))
                    
                    blocks.append({
                        "code": code,
                        "name": name,
                        "latest": latest_price,
                        "change_pct": change_pct
                    })
                except (ValueError, IndexError):
                    pass
        i += 1
    
    # 按涨跌幅排序
    blocks.sort(key=lambda x: x["change_pct"], reverse=True)
    return blocks


def get_market_indices():
    """获取主要指数"""
    result = subprocess.run(["agent-browser", "eval", "document.body.innerText"], 
                           capture_output=True, text=True, timeout=10)
    
    text = result.stdout.strip().strip('"')
    indices = {}
    
    # 提取指数数据
    index_patterns = [
        (r'上证指数:([\d.]+)([+-][\d.]+)%', "上证指数"),
        (r'深证成指:([\d.]+)([+-][\d.]+)%', "深证成指"),
        (r'恒生指数:([\d.]+)([+-][\d.]+)%', "恒生指数"),
    ]
    
    for pattern, name in index_patterns:
        match = re.search(pattern, text)
        if match:
            value = float(match.group(1))
            change = float(match.group(2))
            indices[name] = {
                "value": value,
                "change": change
            }
    
    return indices


def analyze_sentiment(indices, blocks):
    """分析市场情绪"""
    if not blocks:
        return "数据不足", 50
    
    # 计算平均涨跌幅
    avg_change = sum(b["change_pct"] for b in blocks) / len(blocks)
    
    # 上涨板块数量
    up_blocks = sum(1 for b in blocks if b["change_pct"] > 0)
    up_ratio = up_blocks / len(blocks) * 100
    
    # 判断情绪
    if avg_change > 2:
        sentiment = "🔥 极度亢奋"
    elif avg_change > 1:
        sentiment = "😊 情绪高涨"
    elif avg_change > 0.5:
        sentiment = "😐 偏暖"
    elif avg_change > -0.5:
        sentiment = "😐 中性"
    elif avg_change > -1:
        sentiment = "😟 偏弱"
    elif avg_change > -2:
        sentiment = "😨 情绪低迷"
    else:
        sentiment = "❄️ 极度冰点"
    
    return sentiment, round(up_ratio, 1), round(avg_change, 2)


def format_message(blocks, indices, sentiment, up_ratio, avg_change):
    """格式化消息"""
    now = datetime.now().strftime("%Y-%m-%d %H:%M")
    
    # 涨幅前五
    top5_lines = []
    for i, b in enumerate(blocks[:5]):
        change_str = f"{b['change_pct']:+.2f}%"
        top5_lines.append(f"{i+1}. {b['name']}: {change_str}")
    
    # 指数行情
    index_lines = []
    for name, data in indices.items():
        change_str = f"{data['change']:+.2f}%"
        index_lines.append(f"• {name}: {change_str}")
    
    message = f"""📊 A 股板块监控 - {now}

📈 主要指数:
{chr(10).join(index_lines)}

🏆 涨幅前五板块:
{chr(10).join(top5_lines)}

💡 市场情绪:
• 状态：{sentiment}
• 上涨板块比例：{up_ratio}%
• 平均涨跌幅：{avg_change:+.2f}%

💭 操作建议:
"""
    
    # 根据情绪给出建议
    if "亢奋" in sentiment or "高涨" in sentiment:
        message += "市场热度高，注意追高风险，可适当止盈"
    elif "冰点" in sentiment or "低迷" in sentiment:
        message += "市场情绪差，关注超跌反弹机会，谨慎抄底"
    elif "偏暖" in sentiment or "中性" in sentiment:
        message += "市场平稳，精选个股，控制仓位"
    else:
        message += "市场偏弱，防守为主，等待明确信号"
    
    return message


def save_data(blocks, indices, filename_prefix):
    """保存数据"""
    timestamp = datetime.now().strftime('%Y%m%d_%H%M')
    
    # 保存板块数据
    blocks_file = DATA_DIR / f"{filename_prefix}_blocks_{timestamp}.json"
    with open(blocks_file, 'w', encoding='utf-8') as f:
        json.dump(blocks, f, ensure_ascii=False, indent=2)
    
    # 保存指数数据
    indices_file = DATA_DIR / f"{filename_prefix}_indices_{timestamp}.json"
    with open(indices_file, 'w', encoding='utf-8') as f:
        json.dump(indices, f, ensure_ascii=False, indent=2)
    
    print(f"数据已保存至 {DATA_DIR}")


def main():
    """主函数"""
    print(f"开始获取 A 股板块数据... {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    try:
        # 获取板块数据
        blocks = get_industry_blocks()
        print(f"获取到 {len(blocks)} 个板块数据")
        
        if not blocks:
            print("未能获取板块数据")
            return None
        
        # 获取指数数据
        indices = get_market_indices()
        print(f"获取到 {len(indices)} 个指数数据")
        
        # 分析情绪
        sentiment, up_ratio, avg_change = analyze_sentiment(indices, blocks)
        
        # 生成消息
        message = format_message(blocks, indices, sentiment, up_ratio, avg_change)
        
        # 保存数据
        save_data(blocks, indices, "tencent")
        
        # 输出结果
        print("\n" + "=" * 60)
        print(message)
        print("=" * 60)
        
        return message
        
    except Exception as e:
        print(f"获取数据失败：{e}")
        return None


if __name__ == "__main__":
    main()
