#!/usr/bin/env python3
"""
数字货币交易系统启动脚本
提供简化的启动接口和配置选项
"""
import asyncio
import sys
import os
from pathlib import Path

# 添加项目根目录到Python路径
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from main import main

if __name__ == "__main__":
    print("🚀 启动基于缠论的数字货币交易系统")
    print("=" * 50)
    
    # 检查环境变量
    if not os.path.exists('.env'):
        print("⚠️  警告: 未找到 .env 文件")
        print("请复制 env_example.txt 为 .env 并配置API密钥")
        print("cp env_example.txt .env")
        sys.exit(1)
    
    # 检查必要的目录
    os.makedirs('data', exist_ok=True)
    os.makedirs('logs', exist_ok=True)
    os.makedirs('backup', exist_ok=True)
    
    print("✅ 环境检查完成")
    print("📊 系统功能:")
    print("  - 缠论K线分析")
    print("  - 分型识别")
    print("  - 笔和线段识别")
    print("  - 中枢识别")
    print("  - 背驰检测")
    print("  - 自动交易")
    print("  - 风险管理")
    print("=" * 50)
    
    try:
        # 运行主程序
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n👋 系统已停止")
    except Exception as e:
        print(f"❌ 系统错误: {e}")
        sys.exit(1)
