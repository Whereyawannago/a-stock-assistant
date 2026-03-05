#!/bin/bash

# A 股实时查询脚本（使用腾讯财经 API）
# 用法：./stock.sh 600519 或 ./stock.sh sh600519

STOCK_CODE=$1

if [ -z "$STOCK_CODE" ]; then
    echo "❌ 请提供股票代码"
    echo "用法：./stock.sh 600519"
    exit 1
fi

# 自动判断交易所前缀
if [[ $STOCK_CODE =~ ^sh ]]; then
    FULL_CODE=$STOCK_CODE
elif [[ $STOCK_CODE =~ ^sz ]]; then
    FULL_CODE=$STOCK_CODE
elif [[ $STOCK_CODE =~ ^6 ]]; then
    FULL_CODE="sh$STOCK_CODE"
elif [[ $STOCK_CODE =~ ^[03] ]]; then
    FULL_CODE="sz$STOCK_CODE"
else
    echo "❌ 无法识别股票代码格式（6 开头=沪，0/3 开头=深）"
    exit 1
fi

# 获取数据（腾讯财经 API，返回 GBK 编码）
RESPONSE=$(curl -s "http://qt.gtimg.cn/q=$FULL_CODE" 2>/dev/null | iconv -f gbk -t utf8)

if [ -z "$RESPONSE" ]; then
    echo "❌ 网络请求失败，请检查网络连接"
    exit 1
fi

# 解析数据（腾讯格式：v_sh600519="市场~名称~代码~当前价~昨收~开盘~...")
DATA=$(echo "$RESPONSE" | sed 's/.*"\(.*\)".*/\1/')

if [ -z "$DATA" ]; then
    echo "❌ 查询失败，请检查股票代码是否正确"
    exit 1
fi

# 解析字段（~分隔）
# 0:市场 1:名称 2:代码 3:当前价 4:昨收 5:开盘 6:成交量 ... 29:最高 30:最低
IFS='~' read -ra FIELDS <<< "$DATA"

NAME="${FIELDS[1]}"
CODE="${FIELDS[2]}"
CURRENT="${FIELDS[3]}"
CLOSE_YESTERDAY="${FIELDS[4]}"
OPEN="${FIELDS[5]}"
VOLUME="${FIELDS[6]}"
HIGH="${FIELDS[29]}"
LOW="${FIELDS[30]}"

# 检查数据有效性
if [ -z "$CURRENT" ] || [ "$CURRENT" == "0" ]; then
    echo "❌ 未获取到有效数据，可能是非交易时间或代码错误"
    exit 1
fi

# 计算涨跌
CHANGE=$(awk "BEGIN {printf \"%.2f\", $CURRENT - $CLOSE_YESTERDAY}")
CHANGE_PCT=$(awk "BEGIN {printf \"%.2f\", ($CURRENT - $CLOSE_YESTERDAY) / $CLOSE_YESTERDAY * 100}")

# 涨跌符号
if (( $(awk "BEGIN {print ($CHANGE > 0) ? 1 : 0}") )); then
    SYMBOL="🟢"
    SIGN="+"
elif (( $(awk "BEGIN {print ($CHANGE < 0) ? 1 : 0}") )); then
    SYMBOL="🔴"
    SIGN=""
else
    SYMBOL="➖"
    SIGN=""
fi

# 格式化成交量（股->手，1 手=100 股）
VOLUME_SHOU=$(awk "BEGIN {printf \"%.0f\", $VOLUME / 100}")

# 输出结果
echo "📈 $NAME ($FULL_CODE)"
echo ""
echo "💰 当前价：$CURRENT 元"
echo "$SYMBOL 涨跌：$SIGN$CHANGE_PCT% ($SIGN$CHANGE 元)"
echo "📊 今开：$OPEN | 昨收：$CLOSE_YESTERDAY"
if [ -n "$HIGH" ] && [ "$HIGH" != "0" ]; then
    echo "📈 最高：$HIGH | 最低：$LOW"
fi
echo "📦 成交：${VOLUME_SHOU}手"
echo "📅 数据时间：$(date '+%Y-%m-%d %H:%M:%S')"
echo ""
echo "⚠️ 非交易时间显示为最新收盘价"
