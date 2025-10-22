#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
启动BTC/ETH现货交易系统
"""
import sys
import os
from pathlib import Path

# 添加src目录到Python路径
project_root = Path(__file__).parent.parent
src_path = project_root / "src"
sys.path.insert(0, str(src_path))

from btc_eth_trading import main

if __name__ == "__main__":
    print("🚀 启动BTC/ETH现货交易系统")
    print("=" * 50)
    print("📊 交易对: BTC/USDT, ETH/USDT")
    print("⏰ 时间周期: 1m, 5m, 15m, 1h, 4h")
    print("🏦 数据源: 币安现货")
    print("🧠 分析: 缠论理论")
    print("⚡ 交易类型: 现货交易")
    print("=" * 50)
    print("💡 现货交易优势:")
    print("  ✅ 相对安全")
    print("  ✅ 适合新手")
    print("  ✅ 风险可控")
    print("  ✅ 长期投资")
    print("=" * 50)
    print("⚠️ 风险提示:")
    print("  - 数字货币交易存在风险")
    print("  - 请合理设置止损止盈")
    print("  - 建议先用小资金测试")
    print("  - 严格控制仓位大小")
    print("=" * 50)
    
    try:
        # 运行主程序
        import asyncio
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n👋 现货交易系统已停止")
    except Exception as e:
        print(f"❌ 系统错误: {e}")
        sys.exit(1)