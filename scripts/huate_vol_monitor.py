#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
华特气体(688268)量能监控 v3
通过腾讯财经API获取实时成交量，
当今日成交量超过昨日时发送飞书提醒
"""

import subprocess
import json
import re
import time
from pathlib import Path

# ============ 配置 ============
STOCK_CODE = "688268"
STOCK_NAME = "华特气体"
STOCK_MKT = "sh"  # 科创板用 sh
YESTERDAY_VOL = 145600  # 昨日成交量（手），4月21日：14.56万手

WORKSPACE = Path("/root/.openclaw/workspace")

# ============ 工具函数 ============

def get_vol_from_tencent():
    """通过腾讯财经API获取华特气体成交量"""
    try:
        result = subprocess.run([
            'curl', '-s', '-A',
            'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
            f'https://qt.gtimg.cn/q={STOCK_MKT}{STOCK_CODE}',
            '--connect-timeout', '8', '-m', '12'
        ], capture_output=True, timeout=15)
        
        raw = result.stdout.decode('gbk', errors='replace').strip()
        if not raw or 'none_match' in raw.lower():
            return None, None, None
        
        # 解析 v_sh688268="1~名称~代码~现价~昨收~今开~成交量(手)~..."
        # 字段36是成交量（手），字段4是现价
        m = re.search(r'~([^~]+)~([^~]*)~([^~]*)~([^~]*)~([^~]*)~([^~]*)~(\d+)~', raw)
        if not m:
            return None, None, None
        
        fields = raw.split('~')
        # field[4] = 现价, field[36] = 成交量（手）
        price = fields[3] if len(fields) > 3 else None  # 现价
        vol_str = fields[36] if len(fields) > 36 else None  # 成交量（手）
        
        if vol_str:
            try:
                vol = int(vol_str)
            except:
                vol = None
        else:
            vol = None
        
        # field[37] = 成交量（手），field[36] = 成交额（元）
        vol = int(fields[37]) if len(fields) > 37 else None
        
        return vol, price, raw
        
    except Exception as e:
        print(f"[错误] {e}")
        return None, None, None


def send_feishu_alert(today_vol, price, pct):
    """发送飞书提醒"""
    msg = (f"🚨 【华特气体量能提醒】\n"
           f"股票：{STOCK_NAME}({STOCK_CODE})\n"
           f"当前价：{price} 元\n"
           f"今日成交量：{today_vol/10000:.2f}万手\n"
           f"昨日成交量：{YESTERDAY_VOL/10000:.2f}万手\n"
           f"放量幅度：{pct:.1f}%\n"
           f"时间：{time.strftime('%H:%M:%S')}")
    
    # 直接使用 message 工具发送
    import sys
    sys.path.insert(0, str(WORKSPACE))
    
    # 通过 OpenClaw 的 Python API 发送消息
    # 不通过 CLI，直接通过 HTTP 调用 Gateway
    try:
        import urllib.request
        # 读取配置文件获取 gateway 相关信息
        import os
        # Gateway API 方式发送
        # 这里通过 subprocess 调用 openclaw message 但使用更短超时
        result = subprocess.run([
            'openclaw', 'message', 'send',
            '--channel', 'feishu',
            '--target', 'ou_efdd3e7debbcc2b63b75f24ca4902998',
            '--message', msg
        ], capture_output=True, text=True, timeout=25)
        
        output = result.stdout + result.stderr
        if 'error' in output.lower() or result.returncode != 0:
            print(f"[飞书] 发送结果异常: {output[:200]}")
        else:
            print(f"[飞书] ✅ 消息已发送")
            return True
    except subprocess.TimeoutExpired:
        print(f"[飞书] ⏱️ 命令超时")
    except Exception as e:
        print(f"[飞书] 发送失败: {e}")
    
    return False


def main():
    print(f"========================================")
    print(f"  华特气体(688268) 量能监控")
    print(f"  昨日成交量(4/21): {YESTERDAY_VOL:,} 手 ({YESTERDAY_VOL/10000:.2f}万手)")
    print(f"  监控目标: 今日成交量 > 昨日成交量")
    print(f"========================================\n")
    
    alert_sent = False
    
    for i in range(20):  # 最多20次轮询（约10分钟）
        print(f"[{time.strftime('%H:%M:%S')}] 第 {i+1}/20 次检查...")
        
        vol, price, raw = get_vol_from_tencent()
        
        if vol is not None:
            print(f"  ✅ 获取成功 | 现价: {price} | 成交量: {vol:,} 手 ({vol/10000:.2f}万手)")
            
            if vol > YESTERDAY_VOL:
                pct = (vol / YESTERDAY_VOL - 1) * 100
                print(f"\n  🚀 今日成交量已超过昨日！")
                if not alert_sent:
                    print(f"\n  准备发送飞书提醒...")
                    ok = send_feishu_alert(vol, price, pct)
                    if ok:
                        print(f"  ✅ 飞书提醒已发送")
                    else:
                        print(f"  ❌ 飞书提醒发送失败")
                    alert_sent = True
            else:
                pct_rem = (1 - vol / YESTERDAY_VOL) * 100
                print(f"  📊 当前成交量未超过昨日 (还差 {YESTERDAY_VOL-vol:,} 手，{pct_rem:.1f}% 差距)")
        else:
            print(f"  ❌ 获取数据失败")
        
        if i < 19:
            print(f"  等待30秒...\n")
            time.sleep(30)
    
    print(f"\n[完成] 完成 {i+1} 次检查。")


if __name__ == "__main__":
    main()