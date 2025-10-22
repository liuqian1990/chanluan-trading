#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
BTC/ETH 缠论交易系统 - 主入口
"""
import sys
import os
from pathlib import Path

# 添加src目录到Python路径
project_root = Path(__file__).parent
src_path = project_root / "src"
sys.path.insert(0, str(src_path))

from core.config import config
from core.models import Kline, Fractal, TradingSignal, SignalType
from analysis.chan_analysis import ChanAnalyzer
from trading.trading_engine import TradingEngine
from trading.risk_manager import RiskManager
from trading.futures_config import futures_config
from web.web_ui import app

def main():
    """主函数"""
    print("🚀 BTC/ETH 缠论交易系统")
    print("=" * 50)
    print("📊 支持交易对:", config.supported_symbols)
    print("⏰ 支持时间周期:", config.supported_timeframes)
    print("🎯 系统状态: 已就绪")
    print("=" * 50)
    
    # 这里可以添加系统启动逻辑
    print("💡 使用方式:")
    print("  python manage.py start web      # 启动Web界面")
    print("  python manage.py start spot     # 启动现货交易")
    print("  python manage.py start futures  # 启动合约交易")

if __name__ == "__main__":
    main()
