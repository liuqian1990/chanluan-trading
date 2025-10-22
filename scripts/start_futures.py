#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
启动合约交易系统
"""
import sys
import os
from pathlib import Path

# 添加src目录到Python路径
project_root = Path(__file__).parent.parent
src_path = project_root / "src"
sys.path.insert(0, str(src_path))

from futures_trading import main

if __name__ == "__main__":
    print("🚀 启动BTC/ETH合约交易系统")
    print("=" * 60)
    print("📊 交易对: BTC/USDT, ETH/USDT")
    print("⏰ 时间周期: 1m, 3m, 5m, 15m, 1h")
    print("🏦 数据源: 币安合约")
    print("🧠 分析: 缠论理论")
    print("⚡ 交易类型: 合约交易")
    print("=" * 60)
    print("💡 合约交易优势:")
    print("  ✅ 支持杠杆交易")
    print("  ✅ 双向交易（做多/做空）")
    print("  ✅ 更精确的风险控制")
    print("  ✅ 更快的信号响应")
    print("  ✅ 更小的滑点")
    print("  ✅ 24小时交易")
    print("=" * 60)
    print("⚠️ 风险提示:")
    print("  - 合约交易风险较高")
    print("  - 请合理设置杠杆倍数")
    print("  - 建议先在测试环境运行")
    print("  - 严格控制仓位大小")
    print("=" * 60)
    
    try:
        # 运行主程序
        import asyncio
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n👋 合约交易系统已停止")
    except Exception as e:
        print(f"❌ 系统错误: {e}")
        sys.exit(1)