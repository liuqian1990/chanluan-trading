#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
启动Web界面
"""
import sys
import os
from pathlib import Path

# 添加src目录到Python路径
project_root = Path(__file__).parent.parent
src_path = project_root / "src"
sys.path.insert(0, str(src_path))

import uvicorn
from web.web_ui import app

if __name__ == "__main__":
    print("🚀 启动BTC/ETH缠论交易系统Web界面")
    print("=" * 50)
    print("🌐 访问地址: http://localhost:8080")
    print("📊 功能: 实时信号监控、手动/自动交易、风险管理")
    print("=" * 50)
    print("💡 使用说明:")
    print("  1. 在浏览器中打开 http://localhost:8080")
    print("  2. 配置API密钥和交易参数")
    print("  3. 选择交易模式（手动/自动）")
    print("  4. 启动系统开始交易")
    print("=" * 50)
    print("⚠️ 按 Ctrl+C 停止服务")
    print("=" * 50)
    
    try:
        uvicorn.run(app, host="0.0.0.0", port=8080, reload=False)
    except KeyboardInterrupt:
        print("\n👋 Web界面已停止")
    except Exception as e:
        print(f"❌ 启动失败: {e}")
        sys.exit(1)