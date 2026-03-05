#!/bin/bash
# A 股选股回测工具
# 用法：./backtest.sh [选项]

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(dirname "$SCRIPT_DIR")"
PYTHON=${PYTHON:-python3}

# 颜色定义
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

show_help() {
    echo -e "${BLUE}========================================${NC}"
    echo -e "${BLUE}   A 股选股策略历史回测工具${NC}"
    echo -e "${BLUE}========================================${NC}"
    echo ""
    echo "用法：$0 [选项]"
    echo ""
    echo "选项:"
    echo "  -s, --strategy TYPE   策略类型 (aggressive|conservative)"
    echo "                        默认：aggressive (激进型)"
    echo ""
    echo "  --start DATE          开始日期 (YYYY-MM-DD)"
    echo "                        默认：30 天前"
    echo ""
    echo "  --end DATE            结束日期 (YYYY-MM-DD)"
    echo "                        默认：今天"
    echo ""
    echo "  -c, --capital NUM     初始资金 (元)"
    echo "                        默认：1000000 (100 万)"
    echo ""
    echo "  -d, --hold-days NUM   持仓天数"
    echo "                        默认：5 天"
    echo ""
    echo "  -o, --output FILE     输出文件路径 (JSON 格式)"
    echo ""
    echo "  --mock DAYS           生成模拟历史数据 (用于测试)"
    echo "                        默认生成 30 天"
    echo ""
    echo "  -l, --list            列出历史报告"
    echo ""
    echo "  -h, --help            显示帮助信息"
    echo ""
    echo "示例:"
    echo "  $0 -s aggressive --start 2026-02-01 --end 2026-03-01"
    echo "  $0 -s conservative -c 500000 -d 3"
    echo "  $0 --mock 60  # 生成 60 天模拟数据"
    echo "  $0 -l         # 列出历史报告"
    echo ""
}

# 解析参数
STRATEGY="aggressive"
START_DATE=""
END_DATE=""
CAPITAL=1000000
HOLD_DAYS=5
OUTPUT_FILE=""
MOCK_DAYS=""
LIST_REPORTS=false

while [[ $# -gt 0 ]]; do
    case $1 in
        -s|--strategy)
            STRATEGY="$2"
            shift 2
            ;;
        --start)
            START_DATE="$2"
            shift 2
            ;;
        --end)
            END_DATE="$2"
            shift 2
            ;;
        -c|--capital)
            CAPITAL="$2"
            shift 2
            ;;
        -d|--hold-days)
            HOLD_DAYS="$2"
            shift 2
            ;;
        -o|--output)
            OUTPUT_FILE="$2"
            shift 2
            ;;
        --mock)
            MOCK_DAYS="${2:-30}"
            shift 2
            ;;
        -l|--list)
            LIST_REPORTS=true
            shift
            ;;
        -h|--help)
            show_help
            exit 0
            ;;
        *)
            echo -e "${RED}❌ 未知选项：$1${NC}"
            echo "使用 -h 查看帮助"
            exit 1
            ;;
    esac
done

# 执行操作
if [ "$LIST_REPORTS" = true ]; then
    echo -e "${GREEN}📚 历史报告列表:${NC}"
    $PYTHON "$SCRIPT_DIR/save_history.py" list
    exit 0
fi

if [ -n "$MOCK_DAYS" ]; then
    echo -e "${YELLOW}🔄 生成 $MOCK_DAYS 天模拟历史数据...${NC}"
    $PYTHON "$SCRIPT_DIR/save_history.py" mock --days "$MOCK_DAYS"
    exit 0
fi

# 构建回测命令
BACKTEST_CMD="$PYTHON $SCRIPT_DIR/backtest.py -s $STRATEGY -c $CAPITAL -d $HOLD_DAYS"

if [ -n "$START_DATE" ]; then
    BACKTEST_CMD="$BACKTEST_CMD --start $START_DATE"
fi

if [ -n "$END_DATE" ]; then
    BACKTEST_CMD="$BACKTEST_CMD --end $END_DATE"
fi

if [ -n "$OUTPUT_FILE" ]; then
    BACKTEST_CMD="$BACKTEST_CMD -o $OUTPUT_FILE"
fi

# 显示回测配置
echo -e "${BLUE}========================================${NC}"
echo -e "${BLUE}   回测配置${NC}"
echo -e "${BLUE}========================================${NC}"
echo -e "策略：$([ "$STRATEGY" = "aggressive" ] && echo "🔥 激进型" || echo "🛡️ 稳健型")"
echo -e "初始资金：¥$(printf "%'d" $CAPITAL)"
echo -e "持仓周期：$HOLD_DAYS 天"
[ -n "$START_DATE" ] && echo -e "开始日期：$START_DATE"
[ -n "$END_DATE" ] && echo -e "结束日期：$END_DATE"
[ -n "$OUTPUT_FILE" ] && echo -e "输出文件：$OUTPUT_FILE"
echo ""

# 执行回测
echo -e "${GREEN}🚀 开始回测...${NC}"
echo ""
eval "$BACKTEST_CMD"
