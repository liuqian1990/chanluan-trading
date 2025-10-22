#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
存储系统测试
测试Redis+MySQL存储功能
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
from storage.storage_manager import StorageManager
from storage.database import DatabaseManager
from storage.cache import RedisCache
from core.models import Kline, Fractal, Stroke, TradingSignal, SignalType, TrendDirection
from config.storage_config import get_mysql_config, get_redis_config

async def test_storage_system():
    """测试存储系统"""
    print("🗄️ 测试Redis+MySQL存储系统...")
    
    try:
        # 创建存储管理器
        mysql_config = get_mysql_config()
        redis_config = get_redis_config()
        
        storage_manager = StorageManager(mysql_config, redis_config)
        print("✅ 存储管理器创建成功")
        
        # 健康检查
        print("🔍 执行健康检查...")
        health = await storage_manager.health_check()
        print(f"  系统状态: {health['status']}")
        
        for component, status in health.get('components', {}).items():
            print(f"  {component}: {status['status']}")
        
        if health['status'] != 'healthy':
            print("⚠️ 存储系统不健康，跳过测试")
            return False
        
        # 测试K线数据存储
        print("\n📊 测试K线数据存储...")
        
        # 创建币安交易所实例
        exchange = ccxt.binance({
            'apiKey': '',
            'secret': '',
            'sandbox': False,
            'rateLimit': 1200,
        })
        
        # 获取BTC/USDT 1小时K线数据
        ohlcv = exchange.fetch_ohlcv("BTC/USDT", "1h", limit=10)
        
        klines = []
        for data in ohlcv:
            kline = Kline(
                timestamp=datetime.fromtimestamp(data[0] / 1000),
                open=data[1],
                high=data[2],
                low=data[3],
                close=data[4],
                volume=data[5],
                symbol="BTC/USDT",
                timeframe="1h"
            )
            klines.append(kline)
        
        print(f"✅ 获取 {len(klines)} 条K线数据")
        
        # 批量保存K线数据
        success_count, error_count = await storage_manager.batch_save_klines(klines)
        print(f"✅ 批量保存完成: 成功 {success_count}, 失败 {error_count}")
        
        # 测试从缓存获取数据
        print("\n🔍 测试缓存数据获取...")
        cached_klines = await storage_manager.get_latest_klines("BTC/USDT", "1h", limit=5)
        print(f"✅ 从缓存获取 {len(cached_klines)} 条K线数据")
        
        if cached_klines:
            latest = cached_klines[-1]
            print(f"  最新价格: {latest.close:.2f} USDT")
        
        # 测试分型数据存储
        print("\n🔍 测试分型数据存储...")
        
        # 创建模拟分型
        fractal = Fractal(
            timestamp=datetime.now(),
            price=50000.0,
            fractal_type="top",
            level="1h",
            strength=0.8
        )
        
        success = await storage_manager.save_fractal(fractal, "BTC/USDT", "1h")
        print(f"✅ 分型数据保存: {'成功' if success else '失败'}")
        
        # 测试笔数据存储
        print("\n📏 测试笔数据存储...")
        
        # 创建模拟笔
        stroke = Stroke(
            start_time=datetime.now() - timedelta(hours=2),
            end_time=datetime.now(),
            start_price=49000.0,
            end_price=51000.0,
            direction=TrendDirection.UP,
            level=4,
            strength=0.7,
            confirmed=True
        )
        
        success = await storage_manager.save_stroke(stroke, "BTC/USDT", "1h")
        print(f"✅ 笔数据保存: {'成功' if success else '失败'}")
        
        # 测试交易信号存储
        print("\n🎯 测试交易信号存储...")
        
        signal = TradingSignal(
            timestamp=datetime.now(),
            symbol="BTC/USDT",
            signal_type=SignalType.BUY,
            price=50000.0,
            level="1h_L4",
            confidence=0.8,
            reason="笔转折点"
        )
        
        success = await storage_manager.save_trading_signal(signal)
        print(f"✅ 交易信号保存: {'成功' if success else '失败'}")
        
        # 测试实时数据
        print("\n⚡ 测试实时数据...")
        
        realtime_data = {
            "price": 50000.0,
            "volume": 1000.0,
            "change_24h": 0.05,
            "market_cap": 1000000000
        }
        
        success = await storage_manager.update_realtime_data("BTC/USDT", realtime_data)
        print(f"✅ 实时数据更新: {'成功' if success else '失败'}")
        
        # 获取实时数据
        retrieved_data = await storage_manager.get_realtime_data("BTC/USDT")
        if retrieved_data:
            print(f"  实时价格: {retrieved_data.get('price', 'N/A')}")
        
        # 测试分析结果存储
        print("\n🧠 测试分析结果存储...")
        
        analysis_result = {
            "fractals_count": 5,
            "strokes_count": 3,
            "segments_count": 1,
            "centers_count": 0,
            "latest_price": 50000.0,
            "trend": "up",
            "strength": 0.7
        }
        
        success = await storage_manager.save_analysis_result("BTC/USDT", "1h", analysis_result)
        print(f"✅ 分析结果保存: {'成功' if success else '失败'}")
        
        # 获取分析结果
        retrieved_result = await storage_manager.get_analysis_result("BTC/USDT", "1h")
        if retrieved_result:
            print(f"  分型数量: {retrieved_result.get('fractals_count', 'N/A')}")
            print(f"  笔数量: {retrieved_result.get('strokes_count', 'N/A')}")
        
        # 测试系统状态
        print("\n📊 测试系统状态...")
        
        system_status = {
            "running": True,
            "mode": "live",
            "symbols": ["BTC/USDT", "ETH/USDT"],
            "uptime": 3600,
            "memory_usage": 0.5
        }
        
        success = await storage_manager.update_system_status(system_status)
        print(f"✅ 系统状态更新: {'成功' if success else '失败'}")
        
        # 获取存储统计信息
        print("\n📈 存储统计信息...")
        stats = await storage_manager.get_storage_stats()
        print(f"  Redis状态: {stats.get('cache', {}).get('connected_clients', 'N/A')} 连接")
        print(f"  内存使用: {stats.get('cache', {}).get('used_memory_human', 'N/A')}")
        print(f"  数据库状态: {stats.get('database', {}).get('status', 'N/A')}")
        
        print("\n✅ 存储系统测试完成！")
        
        # 关闭连接
        await storage_manager.close()
        
        return True
        
    except Exception as e:
        print(f"❌ 存储系统测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False

async def test_database_only():
    """测试仅数据库功能"""
    print("\n🗄️ 测试MySQL数据库功能...")
    
    try:
        mysql_config = get_mysql_config()
        db_manager = DatabaseManager(**mysql_config)
        print("✅ 数据库管理器创建成功")
        
        # 测试数据库连接
        session = db_manager.get_session()
        session.execute("SELECT 1")
        session.close()
        print("✅ 数据库连接正常")
        
        return True
        
    except Exception as e:
        print(f"❌ 数据库测试失败: {e}")
        return False

async def test_redis_only():
    """测试仅Redis功能"""
    print("\n🔴 测试Redis缓存功能...")
    
    try:
        redis_config = get_redis_config()
        cache_manager = RedisCache(**redis_config)
        print("✅ Redis缓存管理器创建成功")
        
        # 测试Redis连接
        redis = await cache_manager.get_redis()
        await redis.ping()
        print("✅ Redis连接正常")
        
        # 测试基本操作
        await redis.set("test_key", "test_value", ex=60)
        value = await redis.get("test_key")
        print(f"✅ Redis基本操作: {value}")
        
        # 获取统计信息
        stats = await cache_manager.get_cache_stats()
        print(f"✅ Redis统计: {stats.get('connected_clients', 'N/A')} 连接")
        
        await cache_manager.close()
        return True
        
    except Exception as e:
        print(f"❌ Redis测试失败: {e}")
        return False

async def main():
    """主测试函数"""
    print("🚀 Redis+MySQL存储系统测试")
    print("=" * 60)
    
    # 测试各个组件
    tests = [
        ("Redis缓存", test_redis_only),
        ("MySQL数据库", test_database_only),
        ("完整存储系统", test_storage_system)
    ]
    
    results = []
    for test_name, test_func in tests:
        print(f"\n🧪 测试 {test_name}...")
        try:
            result = await test_func()
            results.append((test_name, result))
            print(f"{'✅' if result else '❌'} {test_name} 测试{'通过' if result else '失败'}")
        except Exception as e:
            print(f"❌ {test_name} 测试异常: {e}")
            results.append((test_name, False))
    
    # 总结
    print("\n" + "=" * 60)
    print("📊 测试结果总结:")
    
    passed = 0
    total = len(results)
    
    for test_name, result in results:
        status = "✅ 通过" if result else "❌ 失败"
        print(f"  {test_name}: {status}")
        if result:
            passed += 1
    
    print(f"\n📈 总体结果: {passed}/{total} 通过")
    
    if passed == total:
        print("🎉 所有存储系统测试通过！")
    else:
        print("⚠️ 部分测试失败，请检查配置")

if __name__ == "__main__":
    asyncio.run(main())
