#!/bin/bash
# 测试所有数据源可用性

echo "============================================================"
echo "A 股数据源可用性测试"
echo "============================================================"
echo ""

cd /root/.openclaw/workspace/projects/a-stock-assistant

echo "1️⃣  测试腾讯财经 (板块)"
echo "------------------------------------------------------------"
timeout 30 python3 -c "
from scripts.fetch_blocks_v2 import fetch_tencent_blocks
result = fetch_tencent_blocks()
print(f'结果：{len(result) if result else 0} 个板块')
" 2>&1 | grep -E "(✅|⚠️|❌|结果)"

echo ""
echo "2️⃣  测试新浪财经 (板块)"
echo "------------------------------------------------------------"
timeout 15 python3 -c "
from scripts.fetch_blocks_v2 import fetch_sina_blocks
result = fetch_sina_blocks()
print(f'结果：{len(result) if result else 0} 个板块')
" 2>&1 | grep -E "(✅|⚠️|❌|结果)"

echo ""
echo "3️⃣  测试东方财富 (板块)"
echo "------------------------------------------------------------"
timeout 15 python3 -c "
from scripts.fetch_blocks_v2 import fetch_eastmoney_blocks
result = fetch_eastmoney_blocks()
print(f'结果：{len(result) if result else 0} 个板块')
" 2>&1 | grep -E "(✅|⚠️|❌|结果)"

echo ""
echo "4️⃣  测试本地缓存 (板块)"
echo "------------------------------------------------------------"
timeout 10 python3 -c "
from scripts.fetch_blocks_v2 import fetch_cached_blocks
result = fetch_cached_blocks(days_back=3)
print(f'结果：{len(result) if result else 0} 个板块')
" 2>&1 | grep -E "(✅|⚠️|❌|结果)"

echo ""
echo "5️⃣  完整流程测试 (多数据源自动降级)"
echo "------------------------------------------------------------"
timeout 60 python3 scripts/fetch_blocks_v2.py 2>&1 | grep -E "(尝试数据源|✅|⚠️|❌|成功获取)"

echo ""
echo "============================================================"
echo "测试完成"
echo "============================================================"
