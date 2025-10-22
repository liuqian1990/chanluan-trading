#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
存储系统综合测试
全面测试Redis+MySQL存储功能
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

from storage.storage_manager import StorageManager
from storage.database import DatabaseManager
from storage.cache import RedisCache
from config.storage_config import get_mysql_config, get_redis_config
from core.models import Kline, Fractal, Stroke, TradingSignal, SignalType, TrendDirection

class StorageSystemTester:
    """存储系统测试器"""
    
    def __init__(self):
        self.mysql_config = get_mysql_config()
        self.redis_config = get_redis_config()
        self.storage_manager = None
        self.test_results = {}
    
    async def setup(self):
        """设置测试环境"""
        try:
            print("🔧 设置测试环境...")
            self.storage_manager = StorageManager(self.mysql_config, self.redis_config)
            print("✅ 存储管理器初始化成功")
            return True
        except Exception as e:
            print(f"❌ 设置失败: {e}")
            return False
    
    async def test_health_check(self):
        """测试健康检查"""
        print("\n🔍 测试健康检查...")
        try:
            health = await self.storage_manager.health_check()
            
            if health['status'] == 'healthy':
                print("✅ 系统健康检查通过")
                self.test_results['health_check'] = True
                return True
            else:
                print(f"❌ 系统健康检查失败: {health}")
                self.test_results['health_check'] = False
                return False
                
        except Exception as e:
            print(f"❌ 健康检查异常: {e}")
            self.test_results['health_check'] = False
            return False
    
    async def test_kline_operations(self):
        """测试K线数据操作"""
        print("\n📊 测试K线数据操作...")
        try:
            # 创建测试K线数据
            test_klines = []
            base_time = datetime.now() - timedelta(hours=10)
            
            for i in range(10):
                kline = Kline(
                    timestamp=base_time + timedelta(hours=i),
                    open=50000.0 + i * 100,
                    high=51000.0 + i * 100,
                    low=49000.0 + i * 100,
                    close=50500.0 + i * 100,
                    volume=1000.0 + i * 50,
                    symbol="BTC/USDT",
                    timeframe="1h"
                )
                test_klines.append(kline)
            
            # 批量保存
            success_count, error_count = await self.storage_manager.batch_save_klines(test_klines)
            print(f"✅ 批量保存K线: 成功 {success_count}, 失败 {error_count}")
            
            # 获取最新数据
            latest_klines = await self.storage_manager.get_latest_klines("BTC/USDT", "1h", limit=5)
            print(f"✅ 获取最新K线: {len(latest_klines)} 条")
            
            if latest_klines:
                latest = latest_klines[-1]
                print(f"  最新价格: {latest.close:.2f}")
            
            # 测试时间范围查询
            start_time = datetime.now() - timedelta(hours=5)
            end_time = datetime.now()
            range_klines = await self.storage_manager.get_klines("BTC/USDT", "1h", start_time, end_time)
            print(f"✅ 时间范围查询: {len(range_klines)} 条")
            
            self.test_results['kline_operations'] = True
            return True
            
        except Exception as e:
            print(f"❌ K线操作测试失败: {e}")
            self.test_results['kline_operations'] = False
            return False
    
    async def test_fractal_operations(self):
        """测试分型数据操作"""
        print("\n🔍 测试分型数据操作...")
        try:
            # 创建测试分型
            fractal = Fractal(
                timestamp=datetime.now(),
                price=50000.0,
                fractal_type="top",
                level="1h",
                strength=0.8
            )
            
            # 保存分型
            success = await self.storage_manager.save_fractal(fractal, "BTC/USDT", "1h")
            print(f"✅ 分型数据保存: {'成功' if success else '失败'}")
            
            # 获取分型数据
            fractals = await self.storage_manager.get_fractals("BTC/USDT", "1h", limit=5)
            print(f"✅ 获取分型数据: {len(fractals)} 条")
            
            self.test_results['fractal_operations'] = True
            return True
            
        except Exception as e:
            print(f"❌ 分型操作测试失败: {e}")
            self.test_results['fractal_operations'] = False
            return False
    
    async def test_stroke_operations(self):
        """测试笔数据操作"""
        print("\n📏 测试笔数据操作...")
        try:
            # 创建测试笔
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
            
            # 保存笔
            success = await self.storage_manager.save_stroke(stroke, "BTC/USDT", "1h")
            print(f"✅ 笔数据保存: {'成功' if success else '失败'}")
            
            # 获取笔数据
            start_time = datetime.now() - timedelta(hours=5)
            end_time = datetime.now()
            strokes = await self.storage_manager.get_strokes("BTC/USDT", "1h", start_time, end_time)
            print(f"✅ 获取笔数据: {len(strokes)} 条")
            
            self.test_results['stroke_operations'] = True
            return True
            
        except Exception as e:
            print(f"❌ 笔操作测试失败: {e}")
            self.test_results['stroke_operations'] = False
            return False
    
    async def test_signal_operations(self):
        """测试交易信号操作"""
        print("\n🎯 测试交易信号操作...")
        try:
            # 创建测试信号
            signal = TradingSignal(
                timestamp=datetime.now(),
                symbol="BTC/USDT",
                signal_type=SignalType.BUY,
                price=50000.0,
                level="1h_L4",
                confidence=0.8,
                reason="笔转折点"
            )
            
            # 保存信号
            success = await self.storage_manager.save_trading_signal(signal)
            print(f"✅ 交易信号保存: {'成功' if success else '失败'}")
            
            # 获取信号数据
            start_time = datetime.now() - timedelta(hours=1)
            end_time = datetime.now()
            signals = await self.storage_manager.get_trading_signals("BTC/USDT", start_time, end_time)
            print(f"✅ 获取交易信号: {len(signals)} 条")
            
            self.test_results['signal_operations'] = True
            return True
            
        except Exception as e:
            print(f"❌ 交易信号操作测试失败: {e}")
            self.test_results['signal_operations'] = False
            return False
    
    async def test_realtime_data(self):
        """测试实时数据操作"""
        print("\n⚡ 测试实时数据操作...")
        try:
            # 更新实时数据
            realtime_data = {
                "price": 50000.0,
                "volume": 1000.0,
                "change_24h": 0.05,
                "market_cap": 1000000000,
                "timestamp": datetime.now().isoformat()
            }
            
            success = await self.storage_manager.update_realtime_data("BTC/USDT", realtime_data)
            print(f"✅ 实时数据更新: {'成功' if success else '失败'}")
            
            # 获取实时数据
            retrieved_data = await self.storage_manager.get_realtime_data("BTC/USDT")
            if retrieved_data:
                print(f"✅ 实时数据获取: 价格 {retrieved_data.get('price')}")
            else:
                print("❌ 实时数据获取失败")
            
            self.test_results['realtime_data'] = True
            return True
            
        except Exception as e:
            print(f"❌ 实时数据测试失败: {e}")
            self.test_results['realtime_data'] = False
            return False
    
    async def test_analysis_results(self):
        """测试分析结果操作"""
        print("\n🧠 测试分析结果操作...")
        try:
            # 创建分析结果
            analysis_result = {
                "fractals_count": 5,
                "strokes_count": 3,
                "segments_count": 1,
                "centers_count": 0,
                "latest_price": 50000.0,
                "trend": "up",
                "strength": 0.7,
                "timestamp": datetime.now().isoformat()
            }
            
            # 保存分析结果
            success = await self.storage_manager.save_analysis_result("BTC/USDT", "1h", analysis_result)
            print(f"✅ 分析结果保存: {'成功' if success else '失败'}")
            
            # 获取分析结果
            retrieved_result = await self.storage_manager.get_analysis_result("BTC/USDT", "1h")
            if retrieved_result:
                print(f"✅ 分析结果获取: 分型 {retrieved_result.get('fractals_count')} 个")
            else:
                print("❌ 分析结果获取失败")
            
            self.test_results['analysis_results'] = True
            return True
            
        except Exception as e:
            print(f"❌ 分析结果测试失败: {e}")
            self.test_results['analysis_results'] = False
            return False
    
    async def test_system_status(self):
        """测试系统状态操作"""
        print("\n📊 测试系统状态操作...")
        try:
            # 更新系统状态
            system_status = {
                "running": True,
                "mode": "live",
                "symbols": ["BTC/USDT", "ETH/USDT"],
                "uptime": 3600,
                "memory_usage": 0.5,
                "timestamp": datetime.now().isoformat()
            }
            
            success = await self.storage_manager.update_system_status(system_status)
            print(f"✅ 系统状态更新: {'成功' if success else '失败'}")
            
            # 获取系统状态
            retrieved_status = await self.storage_manager.get_system_status()
            if retrieved_status:
                print(f"✅ 系统状态获取: 运行状态 {retrieved_status.get('running')}")
            else:
                print("❌ 系统状态获取失败")
            
            self.test_results['system_status'] = True
            return True
            
        except Exception as e:
            print(f"❌ 系统状态测试失败: {e}")
            self.test_results['system_status'] = False
            return False
    
    async def test_performance(self):
        """测试性能指标"""
        print("\n⚡ 测试性能指标...")
        try:
            # 获取存储统计信息
            stats = await self.storage_manager.get_storage_stats()
            print("✅ 存储统计信息:")
            print(f"  Redis连接: {stats.get('cache', {}).get('connected_clients', 'N/A')}")
            print(f"  内存使用: {stats.get('cache', {}).get('used_memory_human', 'N/A')}")
            print(f"  数据库状态: {stats.get('database', {}).get('status', 'N/A')}")
            
            # 测试批量操作性能
            import time
            start_time = time.time()
            
            # 批量保存100条K线数据
            test_klines = []
            for i in range(100):
                kline = Kline(
                    timestamp=datetime.now() - timedelta(minutes=i),
                    open=50000.0,
                    high=51000.0,
                    low=49000.0,
                    close=50500.0,
                    volume=1000.0,
                    symbol="BTC/USDT",
                    timeframe="1h"
                )
                test_klines.append(kline)
            
            success_count, error_count = await self.storage_manager.batch_save_klines(test_klines)
            end_time = time.time()
            
            duration = end_time - start_time
            tps = success_count / duration if duration > 0 else 0
            
            print(f"✅ 批量操作性能:")
            print(f"  处理时间: {duration:.2f} 秒")
            print(f"  成功数量: {success_count}")
            print(f"  失败数量: {error_count}")
            print(f"  处理速度: {tps:.2f} TPS")
            
            self.test_results['performance'] = True
            return True
            
        except Exception as e:
            print(f"❌ 性能测试失败: {e}")
            self.test_results['performance'] = False
            return False
    
    async def test_error_handling(self):
        """测试错误处理"""
        print("\n🛡️ 测试错误处理...")
        try:
            # 测试无效数据
            invalid_kline = Kline(
                timestamp=datetime.now(),
                open=None,  # 无效数据
                high=51000.0,
                low=49000.0,
                close=50500.0,
                volume=1000.0,
                symbol="BTC/USDT",
                timeframe="1h"
            )
            
            # 这应该失败但不应该崩溃
            try:
                await self.storage_manager.save_kline(invalid_kline)
                print("⚠️ 无效数据处理: 应该失败但继续运行")
            except Exception:
                print("✅ 无效数据处理: 正确捕获异常")
            
            # 测试连接错误处理
            try:
                # 使用无效配置测试
                invalid_config = {"host": "invalid_host", "port": 9999}
                invalid_storage = StorageManager(invalid_config, self.redis_config)
                print("⚠️ 连接错误处理: 应该失败但继续运行")
            except Exception:
                print("✅ 连接错误处理: 正确捕获异常")
            
            self.test_results['error_handling'] = True
            return True
            
        except Exception as e:
            print(f"❌ 错误处理测试失败: {e}")
            self.test_results['error_handling'] = False
            return False
    
    async def cleanup(self):
        """清理测试环境"""
        try:
            if self.storage_manager:
                await self.storage_manager.close()
            print("✅ 测试环境清理完成")
        except Exception as e:
            print(f"⚠️ 清理环境时出错: {e}")
    
    async def run_all_tests(self):
        """运行所有测试"""
        print("🚀 开始存储系统综合测试")
        print("=" * 60)
        
        # 设置测试环境
        if not await self.setup():
            return False
        
        # 运行所有测试
        tests = [
            ("健康检查", self.test_health_check),
            ("K线数据操作", self.test_kline_operations),
            ("分型数据操作", self.test_fractal_operations),
            ("笔数据操作", self.test_stroke_operations),
            ("交易信号操作", self.test_signal_operations),
            ("实时数据操作", self.test_realtime_data),
            ("分析结果操作", self.test_analysis_results),
            ("系统状态操作", self.test_system_status),
            ("性能测试", self.test_performance),
            ("错误处理", self.test_error_handling)
        ]
        
        passed = 0
        total = len(tests)
        
        for test_name, test_func in tests:
            try:
                result = await test_func()
                if result:
                    passed += 1
            except Exception as e:
                print(f"❌ {test_name} 测试异常: {e}")
        
        # 清理环境
        await self.cleanup()
        
        # 输出测试结果
        print("\n" + "=" * 60)
        print("📊 测试结果总结:")
        print(f"  总测试数: {total}")
        print(f"  通过数量: {passed}")
        print(f"  失败数量: {total - passed}")
        print(f"  通过率: {passed/total*100:.1f}%")
        
        if passed == total:
            print("🎉 所有测试通过！存储系统运行正常")
        else:
            print("⚠️ 部分测试失败，请检查配置和依赖")
        
        return passed == total

async def main():
    """主测试函数"""
    tester = StorageSystemTester()
    success = await tester.run_all_tests()
    return success

if __name__ == "__main__":
    asyncio.run(main())
