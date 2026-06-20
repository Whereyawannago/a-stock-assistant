#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
选股助手健康检查脚本
每日检查数据获取状态，失败时发送告警通知
"""

import sys
import json
import logging
from pathlib import Path
from datetime import datetime, timedelta
import subprocess

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler("logs/health_check.log")
    ]
)
logger = logging.getLogger("HealthCheck")

PROJECT_DIR = Path(__file__).parent.parent
# 支持多个数据目录
DATA_DIRS = [
    PROJECT_DIR / "data" / "blocks",
    Path("/root/.openclaw/workspace/data/stock"),  # agent-browser 版本
]
LOGS_DIR = PROJECT_DIR / "logs"
TASKS_DIR = PROJECT_DIR / "tasks"


def check_agent_browser():
    """检查 agent-browser 工具是否可用"""
    import shutil
    import os

    # 确保 NODE 环境变量正确（修复 cron 下 node not found 问题）
    env = os.environ.copy()
    if "NODE_PATH" not in env:
        nvm_node = "/root/.nvm/versions/node/v22.22.0/bin"
        if os.path.isfile(f"{nvm_node}/node"):
            env["PATH"] = f"{nvm_node}:" + env.get("PATH", "")

    def _run(cmd):
        return subprocess.run(
            [cmd, "--version"],
            capture_output=True, text=True, timeout=5,
            env=env
        )

    # 先用 which 动态查找（适配各种环境）
    found_path = shutil.which("agent-browser")
    if found_path:
        try:
            result = _run(found_path)
            if result.returncode == 0:
                logger.info(f"✅ agent-browser 可用：{result.stdout.strip()} ({found_path})")
                return True
        except Exception as e:
            logger.warning(f"⚠️ {found_path} 检查失败：{e}")

    # 兜底：尝试常见路径
    fallback_paths = [
        "/usr/local/bin/agent-browser",
        "/usr/bin/agent-browser",
    ]

    for cmd in fallback_paths:
        try:
            result = _run(cmd)
            if result.returncode == 0:
                logger.info(f"✅ agent-browser 可用：{result.stdout.strip()} ({cmd})")
                return True
        except FileNotFoundError:
            continue
        except Exception as e:
            logger.warning(f"⚠️ {cmd} 检查失败：{e}")
            continue

    logger.error("❌ agent-browser 未找到 - 请检查安装")
    return False


def check_latest_data():
    """检查是否有今日数据"""
    import glob
    
    today = datetime.now().strftime('%Y%m%d')
    
    # 检查所有数据目录
    for data_dir in DATA_DIRS:
        # 检查今日数据文件（支持多种格式）
        today_patterns = [
            str(data_dir / f"blocks_{today}.json"),
            str(data_dir / f"tencent_blocks_{today}_*.json"),
            str(data_dir / f"stock_daily_{today}.json"),
        ]
        
        for pattern in today_patterns:
            if '*' in pattern:
                matches = list(glob.glob(pattern))
                if matches:
                    latest_file = max(matches, key=lambda x: x)
                    try:
                        with open(latest_file, 'r', encoding='utf-8') as f:
                            data = json.load(f)
                        # 兼容列表格式(blocks)和字典格式(stock_daily)
                        data_len = len(data.get('stocks', data) if isinstance(data, dict) else data)
                        if data_len > 0:
                            logger.info(f"✅ 今日数据已存在：{latest_file} ({data_len} 条记录)")
                            return True
                    except Exception as e:
                        logger.warning(f"⚠️ 读取数据文件失败：{e}")
            else:
                if Path(pattern).exists():
                    try:
                        with open(pattern, 'r', encoding='utf-8') as f:
                            data = json.load(f)
                        # 兼容列表格式(blocks)和字典格式(stock_daily)
                        data_len = len(data.get('stocks', data) if isinstance(data, dict) else data)
                        if data_len > 0:
                            logger.info(f"✅ 今日数据已存在：{pattern} ({data_len} 条记录)")
                            return True
                    except Exception as e:
                        logger.warning(f"⚠️ 读取数据文件失败：{e}")
    
    # 检查昨日数据（如果是早上检查）
    yesterday = (datetime.now() - timedelta(days=1)).strftime('%Y%m%d')
    for data_dir in DATA_DIRS:
        yesterday_patterns = [
            str(data_dir / f"blocks_{yesterday}.json"),
            str(data_dir / f"tencent_blocks_{yesterday}_*.json"),
            str(data_dir / f"stock_daily_{yesterday}.json"),
        ]
        for pattern in yesterday_patterns:
            if '*' in pattern:
                matches = list(glob.glob(pattern))
                if matches:
                    logger.info(f"ℹ️ 今日数据尚未生成，最后数据：{yesterday}")
                    return True
            else:
                if Path(pattern).exists():
                    logger.info(f"ℹ️ 今日数据尚未生成，最后数据：{yesterday}")
                    return True
    
    # 检查最近 3 天是否有数据
    for i in range(1, 4):
        date = (datetime.now() - timedelta(days=i)).strftime('%Y%m%d')
        for data_dir in DATA_DIRS:
            file = data_dir / f"blocks_{date}.json"
            if file.exists():
                logger.warning(f"⚠️ 数据缺失：最近数据为 {date} 天前")
                return False
    
    logger.error("❌ 数据严重缺失：过去 3 天无数据")
    return False


def check_main_script():
    """检查主程序是否可运行"""
    main_py = PROJECT_DIR / "main.py"
    if not main_py.exists():
        logger.error(f"❌ 主程序不存在：{main_py}")
        return False
    
    # 检查依赖
    req_file = PROJECT_DIR / "requirements.txt"
    if req_file.exists():
        logger.info(f"✅ 依赖文件存在：{req_file}")
    
    logger.info(f"✅ 主程序存在：{main_py}")
    return True


def check_crontab():
    """检查 crontab 配置"""
    try:
        result = subprocess.run(
            ["crontab", "-l"],
            capture_output=True, text=True, timeout=5
        )
        if "a-stock-assistant" in result.stdout or "daily_push" in result.stdout:
            logger.info("✅ crontab 配置存在")
            # 检查是否有选股相关任务
            for line in result.stdout.split('\n'):
                if 'a-stock-assistant' in line or 'daily_push' in line:
                    logger.info(f"  📅 {line.strip()}")
            return True
        else:
            logger.warning("⚠️ crontab 中未找到选股任务配置")
            return False
    except Exception as e:
        logger.error(f"❌ 检查 crontab 失败：{e}")
        return False


def send_alert(message):
    """发送告警通知到飞书"""
    alert_file = TASKS_DIR / "health_alert_pending.json"
    
    alert_data = {
        "type": "health_alert",
        "created": datetime.now().isoformat(),
        "message": message,
        "status": "pending"
    }
    
    try:
        with open(alert_file, 'w', encoding='utf-8') as f:
            json.dump(alert_data, f, ensure_ascii=False, indent=2)
        logger.info(f"✅ 告警已写入：{alert_file}")
        return True
    except Exception as e:
        logger.error(f"❌ 写入告警失败：{e}")
        return False


def generate_report():
    """生成健康检查报告"""
    checks = {
        "agent_browser": check_agent_browser(),
        "latest_data": check_latest_data(),
        "main_script": check_main_script(),
        "crontab": check_crontab()
    }
    
    all_passed = all(checks.values())
    
    report = {
        "timestamp": datetime.now().isoformat(),
        "status": "healthy" if all_passed else "unhealthy",
        "checks": checks,
        "summary": {
            "total": len(checks),
            "passed": sum(checks.values()),
            "failed": len(checks) - sum(checks.values())
        }
    }
    
    # 保存报告
    report_file = LOGS_DIR / f"health_report_{datetime.now().strftime('%Y%m%d')}.json"
    with open(report_file, 'w', encoding='utf-8') as f:
        json.dump(report, f, ensure_ascii=False, indent=2)
    
    logger.info(f"📊 健康报告已保存：{report_file}")
    
    # 如果有检查失败，发送告警
    if not all_passed:
        failed_checks = [k for k, v in checks.items() if not v]
        alert_msg = f"⚠️ 选股助手健康检查失败\n\n故障项：{', '.join(failed_checks)}\n\n请立即检查系统状态。"
        send_alert(alert_msg)
    
    return all_passed


def main():
    """主函数"""
    logger.info("=" * 60)
    logger.info("选股助手健康检查 - 开始")
    logger.info("=" * 60)
    
    # 切换到项目目录
    import os
    os.chdir(PROJECT_DIR)
    
    try:
        success = generate_report()
        
        logger.info("=" * 60)
        if success:
            logger.info("✅ 健康检查通过 - 系统运行正常")
        else:
            logger.error("❌ 健康检查失败 - 请检查告警信息")
        logger.info("=" * 60)
        
        return 0 if success else 1
        
    except Exception as e:
        logger.error(f"❌ 健康检查异常：{e}", exc_info=True)
        send_alert(f"❌ 选股助手健康检查异常：{e}")
        return 1


if __name__ == "__main__":
    sys.exit(main())
