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


def run_browser(commands):
    """执行一系列 agent-browser 命令"""
    for cmd in commands:
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=15)
        if result.returncode != 0:
            print(f"命令失败：{' '.join(cmd)}")
            print(f"错误：{result.stderr}")
            return False
    return True


def get_industry_blocks():
    """使用 agent-browser 获取腾讯财经行业板块数据"""
    try:
        # 1. 打开腾讯财经行业页面
        print("打开腾讯财经行业页面...")
        run_browser([
            ["agent-browser", "open", "https://stockapp.finance.qq.com/mstats/?id=stats_index", "--timeout", "15"]
        ])
        
        # 2. 获取初始快照，找到行业链接
        print("获取页面快照...")
        result = subprocess.run(
            ["agent-browser", "snapshot", "-i", "--timeout", "10"],
            capture_output=True, text=True, timeout=15
        )
        
        # 3. 找到"行业"链接的 ref
        industry_ref = None
        for line in result.stdout.split('\n'):
            if '"行业"' in line and '[ref=' in line:
                match = re.search(r'\[ref=(e\d+)\]', line)
                if match:
                    industry_ref = match.group(1)
                    break
        
        if not industry_ref:
            print("未找到行业链接")
            return []
        
        print(f"找到行业链接：@{industry_ref}")
        
        # 4. 点击行业链接
        print("点击行业链接...")
        run_browser([
            ["agent-browser", "click", f"@{industry_ref}", "--timeout", "10"]
        ])
        
        # 5. 等待数据加载
        print("等待数据加载...")
        subprocess.run(
            ["agent-browser", "wait", "--load", "networkidle", "--timeout", "10"],
            capture_output=True, timeout=15
        )
        
        # 6. 获取更新后的快照
        print("获取行业数据快照...")
        result = subprocess.run(
            ["agent-browser", "snapshot", "-i", "--timeout", "10"],
            capture_output=True, text=True, timeout=15
        )
        
        # 7. 解析板块数据
        blocks = parse_blocks_from_snapshot(result.stdout)
        print(f"解析到 {len(blocks)} 个板块数据")
        
        # 8. 关闭浏览器
        subprocess.run(["agent-browser", "close"], capture_output=True, timeout=10)
        
        return blocks
        
    except Exception as e:
        print(f"获取板块数据失败：{e}")
        # 确保关闭浏览器
        subprocess.run(["agent-browser", "close"], capture_output=True, timeout=5)
        return []


def parse_blocks_from_snapshot(text):
    """从快照文本中解析板块数据"""
    blocks = []
    lines = text.split('\n')
    
    # 查找板块数据模式：
    # - link "01801125" [ref=e22]
    # - link "白酒Ⅱ" [ref=e23]
    # 板块代码格式：018 开头的 7 位数字
    
    i = 0
    while i < len(lines):
        line = lines[i]
        
        # 查找板块代码行 - 匹配 link "数字" 格式
        code_match = re.search(r'link "(\d+)"', line)
        if code_match:
            code = code_match.group(1)
            # 检查是否是板块代码（018 开头，8 位）
            if code.startswith('018') and len(code) == 8:
                # 下一行应该是板块名称
                if i + 1 < len(lines):
                    name_match = re.search(r'link "([^"]+)"', lines[i + 1])
                    if name_match:
                        name = name_match.group(1)
                        blocks.append({
                            "code": code,
                            "name": name,
                            "change_pct": 0.0  # 涨跌幅需要从其他位置获取
                        })
        i += 1
    
    return blocks


def get_market_indices():
    """获取主要指数"""
    try:
        # 打开首页
        subprocess.run(
            ["agent-browser", "open", "https://stockapp.finance.qq.com/mstats/?id=stats_index", "--timeout", "15"],
            capture_output=True, timeout=20
        )
        
        result = subprocess.run(
            ["agent-browser", "snapshot", "-i", "--timeout", "10"],
            capture_output=True, text=True, timeout=15
        )
        
        indices = {}
        text = result.stdout
        
        # 从快照中提取指数
        index_names = ["上证指数", "深证成指", "恒生指数", "道琼斯", "纳斯达克"]
        
        for line in text.split('\n'):
            for name in index_names:
                if name in line and 'link' in line:
                    # 提取指数名称和可能的数值
                    indices[name] = {"value": 0, "change": 0}
                    break
        
        subprocess.run(["agent-browser", "close"], capture_output=True, timeout=5)
        return indices
        
    except Exception as e:
        print(f"获取指数数据失败：{e}")
        return {}


def analyze_sentiment(blocks):
    """分析市场情绪"""
    if not blocks:
        return "数据不足", 50, 0
    
    # 简化版：基于板块数量判断
    num_blocks = len(blocks)
    
    if num_blocks > 50:
        sentiment = "😊 数据充足"
    elif num_blocks > 20:
        sentiment = "😐 数据一般"
    else:
        sentiment = "⚠️ 数据较少"
    
    return sentiment, 50, 0


def format_message(blocks, indices, sentiment, up_ratio, avg_change):
    """格式化消息"""
    now = datetime.now().strftime("%Y-%m-%d %H:%M")
    
    # 涨幅前五（按名称排序示例）
    top5_lines = []
    for i, b in enumerate(blocks[:5]):
        top5_lines.append(f"{i+1}. {b['name']} ({b['code']})")
    
    message = f"""📊 A 股板块监控 - {now}

🏆 监测到的板块:
{chr(10).join(top5_lines)}

💡 市场情绪:
• 状态：{sentiment}
• 监测板块数：{len(blocks)}

💭 说明:
数据来源于腾讯财经，通过 agent-browser 无头浏览器获取。
"""
    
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
    
    print(f"数据已保存至 {blocks_file}")


def main():
    """主函数"""
    print(f"开始获取 A 股板块数据... {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    # 获取板块数据
    blocks = get_industry_blocks()
    
    if not blocks:
        print("未能获取板块数据")
        return None
    
    # 获取指数数据
    indices = get_market_indices()
    
    # 分析情绪
    sentiment, up_ratio, avg_change = analyze_sentiment(blocks)
    
    # 生成消息
    message = format_message(blocks, indices, sentiment, up_ratio, avg_change)
    
    # 保存数据
    save_data(blocks, indices, "tencent")
    
    # 输出结果
    print("\n" + "=" * 60)
    print(message)
    print("=" * 60)
    
    return message


if __name__ == "__main__":
    main()
