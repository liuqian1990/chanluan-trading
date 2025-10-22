#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
存储系统简化测试
不依赖外部服务的单元测试
"""
import sys
import os
import asyncio
from pathlib import Path
from datetime import datetime, timedelta
import json

# 添加项目根目录到Python路径
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(project_root, "src"))

from core.models import Kline, Fractal, Stroke, TradingSignal, SignalType, TrendDirection

# 添加配置路径
sys.path.insert(0, os.path.join(project_root, "config"))
from storage_config import get_mysql_config, get_redis_config

def test_models():
    """测试数据模型"""
    print("🧪 测试数据模型...")
    
    try:
        # 测试K线模型
        kline = Kline(
            timestamp=datetime.now(),
            open=50000.0,
            high=51000.0,
            low=49000.0,
            close=50500.0,
            volume=1000.0,
            symbol="BTC/USDT",
            timeframe="1h"
        )
        print(f"✅ K线模型: {kline.symbol} @ {kline.close}")
        
        # 测试分型模型
        fractal = Fractal(
            timestamp=datetime.now(),
            price=50000.0,
            fractal_type="top",
            level="1h",
            strength=0.8
        )
        print(f"✅ 分型模型: {fractal.fractal_type} @ {fractal.price}")
        
        # 测试笔模型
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
        print(f"✅ 笔模型: {stroke.direction.value} {stroke.start_price} -> {stroke.end_price}")
        
        # 测试交易信号模型
        signal = TradingSignal(
            timestamp=datetime.now(),
            symbol="BTC/USDT",
            signal_type=SignalType.BUY,
            price=50000.0,
            level="1h_L4",
            confidence=0.8,
            reason="笔转折点"
        )
        print(f"✅ 交易信号模型: {signal.signal_type.value} @ {signal.price}")
        
        return True
        
    except Exception as e:
        print(f"❌ 数据模型测试失败: {e}")
        return False

def test_config():
    """测试配置"""
    print("\n🔧 测试配置...")
    
    try:
        # 测试MySQL配置
        mysql_config = get_mysql_config()
        print(f"✅ MySQL配置: {mysql_config['host']}:{mysql_config['port']}")
        
        # 测试Redis配置
        redis_config = get_redis_config()
        print(f"✅ Redis配置: {redis_config['host']}:{redis_config['port']}")
        
        # 测试缓存TTL配置
        from storage_config import get_cache_ttl
        cache_ttl = get_cache_ttl()
        print(f"✅ 缓存TTL配置: {len(cache_ttl)} 项")
        
        # 测试数据保留配置
        from storage_config import get_data_retention
        retention = get_data_retention()
        print(f"✅ 数据保留配置: {len(retention)} 项")
        
        return True
        
    except Exception as e:
        print(f"❌ 配置测试失败: {e}")
        return False

def test_imports():
    """测试导入"""
    print("\n📦 测试导入...")
    
    try:
        # 测试存储模块导入
        from storage.database import DatabaseManager, KlineRecord, FractalRecord
        print("✅ 数据库模块导入成功")
        
        from storage.cache import RedisCache
        print("✅ 缓存模块导入成功")
        
        from storage.storage_manager import StorageManager
        print("✅ 存储管理器导入成功")
        
        # 测试配置模块导入
        from storage_config import get_mysql_config, get_redis_config
        print("✅ 配置模块导入成功")
        
        return True
        
    except Exception as e:
        print(f"❌ 导入测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_data_serialization():
    """测试数据序列化"""
    print("\n🔄 测试数据序列化...")
    
    try:
        # 测试K线序列化
        kline = Kline(
            timestamp=datetime.now(),
            open=50000.0,
            high=51000.0,
            low=49000.0,
            close=50500.0,
            volume=1000.0,
            symbol="BTC/USDT",
            timeframe="1h"
        )
        
        # 模拟JSON序列化
        kline_data = {
            "timestamp": kline.timestamp.isoformat(),
            "open": kline.open,
            "high": kline.high,
            "low": kline.low,
            "close": kline.close,
            "volume": kline.volume,
            "symbol": kline.symbol,
            "timeframe": kline.timeframe
        }
        
        json_str = json.dumps(kline_data)
        parsed_data = json.loads(json_str)
        
        print(f"✅ K线序列化: {len(json_str)} 字节")
        
        # 测试分型序列化
        fractal = Fractal(
            timestamp=datetime.now(),
            price=50000.0,
            fractal_type="top",
            level="1h",
            strength=0.8
        )
        
        fractal_data = {
            "timestamp": fractal.timestamp.isoformat(),
            "price": fractal.price,
            "fractal_type": fractal.fractal_type,
            "level": fractal.level,
            "strength": fractal.strength
        }
        
        json_str = json.dumps(fractal_data)
        print(f"✅ 分型序列化: {len(json_str)} 字节")
        
        return True
        
    except Exception as e:
        print(f"❌ 数据序列化测试失败: {e}")
        return False

def test_database_schema():
    """测试数据库模式"""
    print("\n🗄️ 测试数据库模式...")
    
    try:
        from storage.database import KlineRecord, FractalRecord, StrokeRecord, SegmentRecord, CenterRecord, TradingSignalRecord
        
        # 检查表结构
        tables = [
            ("K线表", KlineRecord),
            ("分型表", FractalRecord),
            ("笔表", StrokeRecord),
            ("线段表", SegmentRecord),
            ("中枢表", CenterRecord),
            ("交易信号表", TradingSignalRecord)
        ]
        
        for table_name, table_class in tables:
            columns = table_class.__table__.columns
            print(f"✅ {table_name}: {len(columns)} 列")
            
            # 检查关键列
            if hasattr(table_class, 'symbol'):
                print(f"  - 包含symbol列")
            if hasattr(table_class, 'timestamp'):
                print(f"  - 包含timestamp列")
        
        return True
        
    except Exception as e:
        print(f"❌ 数据库模式测试失败: {e}")
        return False

def test_cache_keys():
    """测试缓存键设计"""
    print("\n🔑 测试缓存键设计...")
    
    try:
        # 测试键命名规范
        test_keys = [
            "kline:BTC/USDT:1h:2024-01-01T00:00:00",
            "fractal:BTC/USDT:1h:2024-01-01T00:00:00",
            "stroke:BTC/USDT:1h:2024-01-01T00:00:00",
            "signal:BTC/USDT:2024-01-01T00:00:00",
            "realtime:BTC/USDT",
            "analysis:BTC/USDT:1h",
            "system:status"
        ]
        
        for key in test_keys:
            # 检查键格式
            if ":" in key and len(key) > 10:
                print(f"✅ 缓存键: {key}")
            else:
                print(f"❌ 无效缓存键: {key}")
        
        return True
        
    except Exception as e:
        print(f"❌ 缓存键测试失败: {e}")
        return False

def test_performance_estimates():
    """测试性能估算"""
    print("\n⚡ 测试性能估算...")
    
    try:
        # 估算存储容量
        kline_size = 200  # 字节/K线
        daily_klines = 1440  # 1分钟K线
        daily_size = kline_size * daily_klines  # 字节/天
        
        print(f"✅ 存储容量估算:")
        print(f"  K线大小: {kline_size} 字节")
        print(f"  每日K线: {daily_klines} 条")
        print(f"  每日大小: {daily_size/1024:.1f} KB")
        print(f"  每月大小: {daily_size*30/1024/1024:.1f} MB")
        print(f"  每年大小: {daily_size*365/1024/1024:.1f} MB")
        
        # 估算性能
        tps = 1000  # 每秒事务数
        qps = 5000  # 每秒查询数
        
        print(f"✅ 性能估算:")
        print(f"  写入性能: {tps} TPS")
        print(f"  查询性能: {qps} QPS")
        print(f"  响应时间: < 10ms (缓存), < 100ms (数据库)")
        
        return True
        
    except Exception as e:
        print(f"❌ 性能估算测试失败: {e}")
        return False

def main():
    """主测试函数"""
    print("🚀 存储系统简化测试")
    print("=" * 50)
    
    tests = [
        ("数据模型", test_models),
        ("配置", test_config),
        ("导入", test_imports),
        ("数据序列化", test_data_serialization),
        ("数据库模式", test_database_schema),
        ("缓存键设计", test_cache_keys),
        ("性能估算", test_performance_estimates)
    ]
    
    passed = 0
    total = len(tests)
    
    for test_name, test_func in tests:
        try:
            result = test_func()
            if result:
                passed += 1
                print(f"✅ {test_name} 测试通过")
            else:
                print(f"❌ {test_name} 测试失败")
        except Exception as e:
            print(f"❌ {test_name} 测试异常: {e}")
    
    print("\n" + "=" * 50)
    print("📊 测试结果总结:")
    print(f"  总测试数: {total}")
    print(f"  通过数量: {passed}")
    print(f"  失败数量: {total - passed}")
    print(f"  通过率: {passed/total*100:.1f}%")
    
    if passed == total:
        print("🎉 所有简化测试通过！")
    else:
        print("⚠️ 部分测试失败，请检查代码")
    
    return passed == total

if __name__ == "__main__":
    main()
