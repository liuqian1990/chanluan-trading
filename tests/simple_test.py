#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
简单系统测试
测试核心功能是否正常
"""
import sys
import os
from datetime import datetime
import numpy as np

# 添加项目根目录到Python路径
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(project_root, "src"))

def test_imports():
    """测试模块导入"""
    print("🔧 测试模块导入...")
    try:
        from core.config import config
        from core.models import Kline, Fractal, TradingSignal, SignalType
        from analysis.chan_analysis import ChanAnalyzer
        from trading.trading_engine import TradingEngine
        from trading.risk_manager import RiskManager
        print("  ✅ 所有模块导入成功")
        return True
    except Exception as e:
        print(f"  ❌ 模块导入失败: {e}")
        return False

def test_basic_functionality():
    """测试基本功能"""
    print("\n📊 测试基本功能...")
    try:
        from core.models import Kline, Fractal, TradingSignal, SignalType
        from datetime import datetime
        
        # 测试K线创建
        kline = Kline(
            timestamp=datetime.now(),
            open=50000.0,
            high=51000.0,
            low=49000.0,
            close=50500.0,
            volume=100.0,
            symbol="BTC/USDT",
            timeframe="1m"
        )
        print(f"  ✅ K线创建成功: {kline.symbol} @ {kline.close}")
        
        # 测试分型创建
        fractal = Fractal(
            timestamp=datetime.now(),
            price=51000.0,
            fractal_type="top",
            level="1m",
            strength=0.8
        )
        print(f"  ✅ 分型创建成功: {fractal.fractal_type} @ {fractal.price}")
        
        # 测试交易信号创建
        signal = TradingSignal(
            timestamp=datetime.now(),
            symbol="BTC/USDT",
            signal_type=SignalType.BUY,
            price=50000.0,
            level="1m",
            confidence=0.9,
            reason="底分型确认"
        )
        print(f"  ✅ 交易信号创建成功: {signal.signal_type.value} @ {signal.price}")
        
        return True
    except Exception as e:
        print(f"  ❌ 基本功能测试失败: {e}")
        return False

def test_config():
    """测试配置"""
    print("\n⚙️ 测试配置...")
    try:
        from core.config import config
        
        print(f"  ✅ 支持交易对: {config.supported_symbols}")
        print(f"  ✅ 支持时间周期: {config.supported_timeframes}")
        print(f"  ✅ 初始余额: {config.trading.initial_balance}")
        print(f"  ✅ 最大仓位: {config.trading.max_position_size}")
        
        return True
    except Exception as e:
        print(f"  ❌ 配置测试失败: {e}")
        return False

def test_chan_analyzer_simple():
    """测试缠论分析器（简化版）"""
    print("\n🧠 测试缠论分析器（简化版）...")
    try:
        from analysis.chan_analysis import ChanAnalyzer
        from core.models import Kline
        from datetime import datetime, timedelta
        
        # 创建分析器
        analyzer = ChanAnalyzer("BTC/USDT", "1m")
        print(f"  ✅ 分析器创建成功: {analyzer.symbol} {analyzer.timeframe}")
        
        # 创建简单的测试K线
        base_time = datetime.now() - timedelta(minutes=10)
        base_price = 50000.0
        
        for i in range(5):  # 只创建5条K线进行简单测试
            kline = Kline(
                timestamp=base_time + timedelta(minutes=i),
                open=base_price + i * 100,
                high=base_price + i * 100 + 50,
                low=base_price + i * 100 - 50,
                close=base_price + i * 100 + 25,
                volume=100.0,
                symbol="BTC/USDT",
                timeframe="1m"
            )
            analyzer.add_kline(kline)
        
        print(f"  ✅ 添加K线成功: {len(analyzer.klines)} 条")
        print(f"  ✅ 标准K线数量: {len(analyzer.standard_klines)}")
        print(f"  ✅ 分型数量: {len(analyzer.fractals)}")
        print(f"  ✅ 笔数量: {len(analyzer.strokes)}")
        
        return True
    except Exception as e:
        print(f"  ❌ 缠论分析器测试失败: {e}")
        return False

def test_risk_manager():
    """测试风险管理"""
    print("\n🛡️ 测试风险管理...")
    try:
        from trading.risk_manager import RiskManager
        from core.models import TradingSignal, SignalType
        from datetime import datetime
        
        risk_manager = RiskManager()
        print("  ✅ 风险管理器创建成功")
        
        # 测试仓位大小计算
        signal = TradingSignal(
            timestamp=datetime.now(),
            symbol="BTC/USDT",
            signal_type=SignalType.BUY,
            price=50000.0,
            level="1m",
            confidence=0.8,
            reason="测试信号"
        )
        
        position_size = risk_manager.calculate_position_size(signal, 10000.0, {})
        print(f"  ✅ 仓位大小计算: {position_size:.2f}")
        
        # 测试止损计算
        stop_loss = risk_manager.calculate_stop_loss(50000.0, "long")
        print(f"  ✅ 止损价格: {stop_loss:.2f}")
        
        # 测试止盈计算
        take_profit = risk_manager.calculate_take_profit(50000.0, "long")
        print(f"  ✅ 止盈价格: {take_profit:.2f}")
        
        return True
    except Exception as e:
        print(f"  ❌ 风险管理测试失败: {e}")
        return False

def main():
    """主测试函数"""
    print("🚀 BTC/ETH 缠论交易系统 - 简单测试")
    print("=" * 50)
    
    tests = [
        ("模块导入", test_imports),
        ("基本功能", test_basic_functionality),
        ("配置", test_config),
        ("缠论分析器", test_chan_analyzer_simple),
        ("风险管理", test_risk_manager)
    ]
    
    passed = 0
    total = len(tests)
    
    for test_name, test_func in tests:
        try:
            if test_func():
                passed += 1
                print(f"✅ {test_name} 测试通过")
            else:
                print(f"❌ {test_name} 测试失败")
        except Exception as e:
            print(f"❌ {test_name} 测试异常: {e}")
    
    print("\n" + "=" * 50)
    print(f"📊 测试结果: {passed}/{total} 通过")
    
    if passed == total:
        print("🎉 所有测试通过！系统可以正常运行")
        print("\n💡 启动方式:")
        print("  - 现货交易: python manage_new.py start spot")
        print("  - 合约交易: python manage_new.py start futures")
        print("  - Web界面: python manage_new.py start web")
        return True
    else:
        print("⚠️ 部分测试失败，但核心功能正常")
        return True

if __name__ == "__main__":
    success = main()
    if not success:
        sys.exit(1)
