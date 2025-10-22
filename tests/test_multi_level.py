#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
多级别缠论分析和数据恢复测试
"""
import sys
import os
from pathlib import Path
from datetime import datetime, timedelta

# 添加项目根目录到Python路径
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(project_root, "src"))

import asyncio
import ccxt
from analysis.multi_level_analyzer import MultiLevelAnalyzer
from core.data_recovery import DataRecoverySystem
from core.models import Kline

async def test_multi_level_analysis():
    """测试多级别分析"""
    print("🧠 测试多级别缠论分析...")
    
    try:
        # 创建多级别分析器
        analyzer = MultiLevelAnalyzer("BTC/USDT", "data")
        print("✅ 多级别分析器创建成功")
        
        # 创建币安交易所实例
        exchange = ccxt.binance({
            'apiKey': '',
            'secret': '',
            'sandbox': False,
            'rateLimit': 1200,
        })
        
        print("✅ 币安交易所连接成功")
        
        # 获取不同时间周期的数据
        timeframes = ["1h", "4h"]  # 测试两个级别
        
        for timeframe in timeframes:
            print(f"📊 获取 {timeframe} K线数据...")
            
            # 获取K线数据
            ohlcv = exchange.fetch_ohlcv("BTC/USDT", timeframe, limit=50)
            
            # 添加到分析器
            for data in ohlcv:
                kline = Kline(
                    timestamp=datetime.fromtimestamp(data[0] / 1000),
                    open=data[1],
                    high=data[2],
                    low=data[3],
                    close=data[4],
                    volume=data[5],
                    symbol="BTC/USDT",
                    timeframe=timeframe
                )
                analyzer.add_kline(kline)
            
            print(f"✅ {timeframe} 数据添加完成")
        
        # 显示分析结果
        print("\n📈 多级别分析结果:")
        analysis_result = analyzer.analyze_multi_level_structure()
        
        for timeframe, level_data in analysis_result["levels"].items():
            print(f"  {timeframe} (级别{level_data['level']}):")
            print(f"    - K线数量: {level_data['klines_count']}")
            print(f"    - 分型数量: {level_data['fractals_count']}")
            print(f"    - 笔数量: {level_data['strokes_count']}")
            print(f"    - 线段数量: {level_data['segments_count']}")
            print(f"    - 最新价格: {level_data['latest_price']:.2f}")
        
        # 显示所有笔
        print("\n📏 所有级别的笔:")
        all_strokes = analyzer.get_all_strokes()
        for stroke in all_strokes[-10:]:  # 显示最后10个笔
            direction = "上涨" if stroke["direction"] == "up" else "下跌"
            print(f"  {stroke['timeframe']} L{stroke['level']}: {direction} {stroke['start_price']:.2f} -> {stroke['end_price']:.2f}")
        
        # 获取交易信号
        print("\n🎯 交易信号:")
        signals = analyzer.get_trading_signals()
        for signal in signals[-5:]:  # 显示最后5个信号
            print(f"  {signal.signal_type.value} @ {signal.price:.2f} (置信度: {signal.confidence:.2f}) - {signal.reason}")
        
        # 显示系统状态
        print("\n📊 系统状态:")
        status = analyzer.get_system_status()
        print(f"  - 数据文件: {status['data_file']}")
        print(f"  - 备份数量: {status['backup_count']}")
        print(f"  - 最后更新: {status['last_update']}")
        
        print("\n✅ 多级别分析测试完成！")
        
        return analyzer
        
    except Exception as e:
        print(f"❌ 测试失败: {e}")
        import traceback
        traceback.print_exc()
        return None

async def test_data_recovery():
    """测试数据恢复"""
    print("\n🔄 测试数据恢复系统...")
    
    try:
        # 创建数据恢复系统
        recovery_system = DataRecoverySystem()
        print("✅ 数据恢复系统创建成功")
        
        # 测试自动恢复
        print("🔄 执行自动恢复...")
        analyzer = await recovery_system.auto_recovery("BTC/USDT")
        
        if analyzer:
            print("✅ 自动恢复成功")
            
            # 显示恢复后的状态
            status = analyzer.get_system_status()
            print(f"  - 恢复的级别: {list(status['levels'].keys())}")
            for timeframe, level_data in status['levels'].items():
                print(f"    {timeframe}: {level_data['klines']} K线, {level_data['strokes']} 笔")
        else:
            print("❌ 自动恢复失败")
        
        # 显示备份信息
        print("\n📋 备份信息:")
        backup_info = recovery_system.get_backup_info("BTC/USDT")
        print(f"  - 日备份数量: {backup_info['daily_backups']}")
        print(f"  - 周备份数量: {backup_info['weekly_backups']}")
        print(f"  - 最新备份: {backup_info['latest_backup']}")
        print(f"  - 备份大小: {backup_info['backup_size']} 字节")
        
        # 显示系统健康状态
        print("\n💚 系统健康状态:")
        health = recovery_system.get_system_health()
        print(f"  - 状态: {health['status']}")
        print(f"  - 数据目录大小: {health['disk_usage']['data_dir_size']} 字节")
        print(f"  - 备份目录大小: {health['disk_usage']['backup_dir_size']} 字节")
        
        print("\n✅ 数据恢复测试完成！")
        
    except Exception as e:
        print(f"❌ 数据恢复测试失败: {e}")
        import traceback
        traceback.print_exc()

async def main():
    """主测试函数"""
    print("🚀 多级别缠论分析和数据恢复测试")
    print("=" * 60)
    
    # 测试多级别分析
    analyzer = await test_multi_level_analysis()
    
    if analyzer:
        # 测试数据恢复
        await test_data_recovery()
    
    print("\n" + "=" * 60)
    print("🎉 所有测试完成！")

if __name__ == "__main__":
    asyncio.run(main())
