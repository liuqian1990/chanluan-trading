#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
系统测试脚本
测试各个模块是否正常工作
"""
import asyncio
import sys
import os
from datetime import datetime, timedelta
import pandas as pd
import numpy as np

# 添加项目根目录到Python路径
project_root = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, project_root)

from models import *
from chan_analysis import ChanAnalyzer
from config import config

def test_config():
    """测试配置模块"""
    print("🔧 测试配置模块...")
    try:
        print(f"  ✓ 支持交易对: {config.supported_symbols}")
        print(f"  ✓ 支持时间周期: {config.supported_timeframes}")
        print(f"  ✓ 初始余额: {config.trading.initial_balance}")
        print(f"  ✓ 最大仓位: {config.trading.max_position_size}")
        return True
    except Exception as e:
        print(f"  ❌ 配置测试失败: {e}")
        return False

def test_models():
    """测试数据模型"""
    print("\n📊 测试数据模型...")
    try:
        # 测试K线模型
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
        print(f"  ✓ K线模型: {kline.symbol} @ {kline.close}")
        
        # 测试分型模型
        fractal = Fractal(
            timestamp=datetime.now(),
            price=51000.0,
            fractal_type="top",
            level="1m",
            strength=0.8
        )
        print(f"  ✓ 分型模型: {fractal.fractal_type} @ {fractal.price}")
        
        # 测试交易信号模型
        signal = TradingSignal(
            timestamp=datetime.now(),
            symbol="BTC/USDT",
            signal_type=SignalType.BUY,
            price=50000.0,
            level="1m",
            confidence=0.9,
            reason="底分型确认"
        )
        print(f"  ✓ 交易信号: {signal.signal_type.value} @ {signal.price}")
        
        return True
    except Exception as e:
        print(f"  ❌ 模型测试失败: {e}")
        return False

def test_chan_analyzer():
    """测试缠论分析器"""
    print("\n🧠 测试缠论分析器...")
    try:
        # 创建分析器
        analyzer = ChanAnalyzer("BTC/USDT", "1m")
        print(f"  ✓ 分析器创建: {analyzer.symbol} {analyzer.timeframe}")
        
        # 生成测试K线数据
        test_klines = generate_test_klines()
        print(f"  ✓ 生成测试数据: {len(test_klines)} 条K线")
        
        # 添加K线数据
        for kline in test_klines:
            analyzer.add_kline(kline)
        
        print(f"  ✓ 标准K线数量: {len(analyzer.standard_klines)}")
        print(f"  ✓ 分型数量: {len(analyzer.fractals)}")
        print(f"  ✓ 笔数量: {len(analyzer.strokes)}")
        print(f"  ✓ 线段数量: {len(analyzer.segments)}")
        print(f"  ✓ 中枢数量: {len(analyzer.centers)}")
        
        # 获取交易信号
        signals = analyzer.get_trading_signals()
        print(f"  ✓ 交易信号数量: {len(signals)}")
        
        # 获取市场结构
        market_structure = analyzer.get_market_structure()
        print(f"  ✓ 市场结构: 趋势={market_structure.current_trend.value}")
        
        return True
    except Exception as e:
        print(f"  ❌ 缠论分析器测试失败: {e}")
        return False

def generate_test_klines():
    """生成测试K线数据"""
    klines = []
    base_price = 50000.0
    current_time = datetime.now() - timedelta(hours=1)
    
    for i in range(60):  # 生成60条K线
        # 模拟价格波动
        price_change = np.random.normal(0, 0.01)  # 1%的标准差
        base_price *= (1 + price_change)
        
        # 生成OHLC数据
        open_price = base_price
        high_price = open_price * (1 + abs(np.random.normal(0, 0.005)))
        low_price = open_price * (1 - abs(np.random.normal(0, 0.005)))
        close_price = open_price * (1 + np.random.normal(0, 0.002))
        
        kline = Kline(
            timestamp=current_time + timedelta(minutes=i),
            open=open_price,
            high=high_price,
            low=low_price,
            close=close_price,
            volume=np.random.uniform(50, 200),
            symbol="BTC/USDT",
            timeframe="1m"
        )
        klines.append(kline)
    
    return klines

def test_data_processing():
    """测试数据处理"""
    print("\n📈 测试数据处理...")
    try:
        # 生成测试数据
        test_klines = generate_test_klines()
        
        # 转换为DataFrame
        df_data = []
        for kline in test_klines:
            df_data.append({
                'timestamp': kline.timestamp,
                'open': kline.open,
                'high': kline.high,
                'low': kline.low,
                'close': kline.close,
                'volume': kline.volume
            })
        
        df = pd.DataFrame(df_data)
        print(f"  ✓ DataFrame创建: {len(df)} 行数据")
        
        # 计算基本指标
        df['price_change'] = df['close'].pct_change()
        df['volatility'] = df['price_change'].rolling(5).std()
        
        print(f"  ✓ 价格变化统计: 平均={df['price_change'].mean():.4f}")
        print(f"  ✓ 波动率统计: 平均={df['volatility'].mean():.4f}")
        
        return True
    except Exception as e:
        print(f"  ❌ 数据处理测试失败: {e}")
        return False

def test_risk_management():
    """测试风险管理"""
    print("\n🛡️ 测试风险管理...")
    try:
        from risk_manager import RiskManager
        
        risk_manager = RiskManager()
        print(f"  ✓ 风险管理器创建")
        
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
        
        position_size = risk_manager.calculate_position_size(
            signal, 10000.0, {}
        )
        print(f"  ✓ 仓位大小计算: {position_size:.2f}")
        
        # 测试止损计算
        stop_loss = risk_manager.calculate_stop_loss(50000.0, "long")
        print(f"  ✓ 止损价格: {stop_loss:.2f}")
        
        # 测试止盈计算
        take_profit = risk_manager.calculate_take_profit(50000.0, "long")
        print(f"  ✓ 止盈价格: {take_profit:.2f}")
        
        return True
    except Exception as e:
        print(f"  ❌ 风险管理测试失败: {e}")
        return False

def test_system_integration():
    """测试系统集成"""
    print("\n🔗 测试系统集成...")
    try:
        # 测试配置加载
        print(f"  ✓ 配置加载: {len(config.supported_symbols)} 个交易对")
        
        # 测试模型导入
        from models import Kline, Fractal, TradingSignal, SignalType
        print(f"  ✓ 模型导入成功")
        
        # 测试分析器导入
        from chan_analysis import ChanAnalyzer
        print(f"  ✓ 分析器导入成功")
        
        # 测试交易引擎导入
        from trading_engine import TradingEngine, ChanTradingStrategy
        print(f"  ✓ 交易引擎导入成功")
        
        # 测试风险管理导入
        from risk_manager import RiskManager
        print(f"  ✓ 风险管理导入成功")
        
        return True
    except Exception as e:
        print(f"  ❌ 系统集成测试失败: {e}")
        return False

def run_all_tests():
    """运行所有测试"""
    print("🧪 开始系统测试...")
    print("=" * 50)
    
    tests = [
        ("配置模块", test_config),
        ("数据模型", test_models),
        ("缠论分析器", test_chan_analyzer),
        ("数据处理", test_data_processing),
        ("风险管理", test_risk_management),
        ("系统集成", test_system_integration)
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
        return True
    else:
        print("⚠️ 部分测试失败，请检查系统配置")
        return False

if __name__ == "__main__":
    print("🚀 BTC/ETH 缠论交易系统测试")
    print("=" * 50)
    
    # 创建必要的目录
    os.makedirs('logs', exist_ok=True)
    os.makedirs('data', exist_ok=True)
    os.makedirs('backup', exist_ok=True)
    
    # 运行测试
    success = run_all_tests()
    
    if success:
        print("\n✅ 系统测试完成，可以启动交易系统")
        print("💡 运行命令: python start_btc_eth.py")
    else:
        print("\n❌ 系统测试失败，请检查错误信息")
        sys.exit(1)
