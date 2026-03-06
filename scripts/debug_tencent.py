#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
调试腾讯财经页面结构
"""

import subprocess
import time
import json

print("=" * 60)
print("腾讯财经页面结构分析")
print("=" * 60)

# 1. 打开页面
print("\n1. 打开页面...")
result = subprocess.run(
    ["agent-browser", "open", "https://stockapp.finance.qq.com/mstats/?id=stats_index"],
    capture_output=True, text=True, timeout=15
)
print(f"   状态：{result.returncode}")
time.sleep(3)

# 2. 获取页面快照
print("\n2. 获取页面快照...")
result = subprocess.run(
    ["agent-browser", "snapshot"],
    capture_output=True, text=True, timeout=10
)
print(f"   快照：{result.stdout[:500] if result.stdout else '无'}")

# 3. 获取页面 HTML
print("\n3. 获取页面 HTML...")
result = subprocess.run(
    ["agent-browser", "eval", "document.body.innerHTML"],
    capture_output=True, text=True, timeout=10
)
if result.stdout:
    html = result.stdout.strip().strip('"')
    print(f"   HTML 长度：{len(html)}")
    print(f"   前 1000 字符：{html[:1000]}")
else:
    print("   无输出")

# 4. 获取页面文本
print("\n4. 获取页面文本...")
result = subprocess.run(
    ["agent-browser", "eval", "document.body.innerText"],
    capture_output=True, text=True, timeout=10
)
if result.stdout:
    text = result.stdout.strip().strip('"')
    print(f"   文本长度：{len(text)}")
    print(f"   前 2000 字符：\n{text[:2000]}")
else:
    print("   无输出")

# 5. 尝试点击行业链接
print("\n5. 尝试查找行业链接...")
result = subprocess.run(
    ["agent-browser", "eval", "Array.from(document.querySelectorAll('a')).map(a => ({text: a.innerText, href: a.href})).filter(x => x.text.includes('行业'))"],
    capture_output=True, text=True, timeout=10
)
if result.stdout:
    print(f"   行业链接：{result.stdout[:500]}")

print("\n" + "=" * 60)
print("分析完成")
print("=" * 60)
