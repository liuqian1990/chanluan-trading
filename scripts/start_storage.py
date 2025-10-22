#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
存储系统快速启动脚本
启动Redis+MySQL存储环境并测试
"""
import sys
import os
import asyncio
from pathlib import Path

# 添加项目根目录到Python路径
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root / "src"))

from storage.storage_manager import StorageManager
from config.storage_config import get_mysql_config, get_redis_config
from core.models import Kline
from datetime import datetime

async def test_basic_storage():
    """测试基本存储功能"""
    print("🚀 启动存储系统测试...")
    
    try:
        # 获取配置
        mysql_config = get_mysql_config()
        redis_config = get_redis_config()
        
        print("📋 配置信息:")
        print(f"  MySQL: {mysql_config['host']}:{mysql_config['port']}")
        print(f"  Redis: {redis_config['host']}:{redis_config['port']}")
        
        # 创建存储管理器
        storage = StorageManager(mysql_config, redis_config)
        print("✅ 存储管理器创建成功")
        
        # 健康检查
        print("\n🔍 执行健康检查...")
        health = await storage.health_check()
        
        if health['status'] == 'healthy':
            print("✅ 存储系统健康")
            
            # 测试基本功能
            print("\n📊 测试基本存储功能...")
            
            # 创建测试K线
            test_kline = Kline(
                timestamp=datetime.now(),
                open=50000.0,
                high=51000.0,
                low=49000.0,
                close=50500.0,
                volume=1000.0,
                symbol="BTC/USDT",
                timeframe="1h"
            )
            
            # 保存K线
            success = await storage.save_kline(test_kline)
            print(f"✅ K线数据保存: {'成功' if success else '失败'}")
            
            # 获取K线
            klines = await storage.get_latest_klines("BTC/USDT", "1h", limit=1)
            if klines:
                print(f"✅ K线数据获取: 最新价格 {klines[0].close}")
            else:
                print("❌ K线数据获取失败")
            
            # 测试实时数据
            realtime_data = {
                "price": 50500.0,
                "volume": 1000.0,
                "change_24h": 0.05
            }
            
            await storage.update_realtime_data("BTC/USDT", realtime_data)
            retrieved_data = await storage.get_realtime_data("BTC/USDT")
            
            if retrieved_data:
                print(f"✅ 实时数据: 价格 {retrieved_data.get('price')}")
            else:
                print("❌ 实时数据获取失败")
            
            # 获取存储统计
            stats = await storage.get_storage_stats()
            print(f"\n📈 存储统计:")
            print(f"  Redis连接: {stats.get('cache', {}).get('connected_clients', 'N/A')}")
            print(f"  内存使用: {stats.get('cache', {}).get('used_memory_human', 'N/A')}")
            print(f"  数据库状态: {stats.get('database', {}).get('status', 'N/A')}")
            
            print("\n🎉 存储系统测试完成！")
            
        else:
            print("❌ 存储系统不健康")
            for component, status in health.get('components', {}).items():
                print(f"  {component}: {status['status']}")
                if 'error' in status:
                    print(f"    错误: {status['error']}")
        
        # 关闭连接
        await storage.close()
        
    except Exception as e:
        print(f"❌ 存储系统测试失败: {e}")
        import traceback
        traceback.print_exc()

def print_usage():
    """打印使用说明"""
    print("""
🚀 缠论交易系统 - 存储系统启动

使用方法:
  python scripts/start_storage.py

环境要求:
  - MySQL 8.0+ (默认: localhost:3306)
  - Redis 7+ (默认: localhost:6379)

快速部署:
  docker-compose up -d

管理界面:
  - phpMyAdmin: http://localhost:8082
  - Redis Commander: http://localhost:8081

配置说明:
  修改 config/storage_config.py 中的配置
  或设置环境变量:
    MYSQL_HOST, MYSQL_PORT, MYSQL_USER, MYSQL_PASSWORD
    REDIS_HOST, REDIS_PORT, REDIS_DB
""")

async def main():
    """主函数"""
    if len(sys.argv) > 1 and sys.argv[1] in ['-h', '--help', 'help']:
        print_usage()
        return
    
    print("=" * 60)
    print("🗄️ 缠论交易系统 - 存储系统")
    print("=" * 60)
    
    await test_basic_storage()

if __name__ == "__main__":
    asyncio.run(main())
