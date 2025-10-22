#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
统一管理系统
提供统一的启动、配置和管理功能
"""
import asyncio
import sys
import os
import subprocess
import argparse
from pathlib import Path
from typing import Dict, List, Optional

class TradingSystemManager:
    """交易系统管理器"""
    
    def __init__(self):
        self.project_root = Path(__file__).parent
        self.config_file = self.project_root / ".env"
        self.log_dir = self.project_root / "logs"
        self.data_dir = self.project_root / "data"
        self.backup_dir = self.project_root / "backup"
        
        # 确保目录存在
        self._ensure_directories()
    
    def _ensure_directories(self):
        """确保必要的目录存在"""
        for directory in [self.log_dir, self.data_dir, self.backup_dir]:
            directory.mkdir(exist_ok=True)
    
    def check_dependencies(self) -> bool:
        """检查依赖是否安装"""
        print("🔍 检查系统依赖...")
        
        required_packages = [
            "ccxt", "pandas", "numpy", "requests", 
            "python-dotenv", "fastapi", "uvicorn"
        ]
        
        missing_packages = []
        for package in required_packages:
            try:
                __import__(package)
                print(f"  ✅ {package}")
            except ImportError:
                missing_packages.append(package)
                print(f"  ❌ {package} (缺失)")
        
        if missing_packages:
            print(f"\n⚠️ 缺少依赖包: {', '.join(missing_packages)}")
            print("💡 运行以下命令安装依赖:")
            print(f"pip install {' '.join(missing_packages)}")
            return False
        
        print("✅ 所有依赖已安装")
        return True
    
    def install_dependencies(self):
        """安装依赖"""
        print("📦 安装系统依赖...")
        
        try:
            subprocess.run([
                sys.executable, "-m", "pip", "install", 
                "ccxt", "pandas", "numpy", "requests", 
                "python-dotenv", "fastapi", "uvicorn"
            ], check=True)
            print("✅ 依赖安装完成")
        except subprocess.CalledProcessError as e:
            print(f"❌ 依赖安装失败: {e}")
            return False
        
        return True
    
    def check_config(self) -> bool:
        """检查配置文件"""
        print("⚙️ 检查系统配置...")
        
        if not self.config_file.exists():
            print("❌ 配置文件不存在")
            print("💡 请运行以下命令创建配置:")
            print("python manage.py config")
            return False
        
        # 检查配置内容
        with open(self.config_file, 'r') as f:
            content = f.read()
            
        if "your_binance_api_key_here" in content:
            print("⚠️ 请配置真实的API密钥")
            print("💡 编辑 .env 文件，填入真实的API密钥")
            return False
        
        print("✅ 配置文件正常")
        return True
    
    def create_config(self):
        """创建配置文件"""
        print("📝 创建配置文件...")
        
        env_example = self.project_root / "env_example.txt"
        if env_example.exists():
            # 复制示例文件
            with open(env_example, 'r') as f:
                content = f.read()
            
            with open(self.config_file, 'w') as f:
                f.write(content)
            
            print(f"✅ 配置文件已创建: {self.config_file}")
            print("💡 请编辑配置文件，填入真实的API密钥")
        else:
            # 创建默认配置
            default_config = """# 数字货币交易系统配置
BINANCE_API_KEY=your_binance_api_key_here
BINANCE_SECRET=your_binance_secret_here

# 系统配置
LOG_LEVEL=INFO
DATA_DIR=data
LOG_DIR=logs
BACKUP_DIR=backup

# 交易配置
INITIAL_BALANCE=10000.0
MAX_POSITION_SIZE=0.1
STOP_LOSS_PCT=0.02
TAKE_PROFIT_PCT=0.04
"""
            with open(self.config_file, 'w') as f:
                f.write(default_config)
            
            print(f"✅ 默认配置文件已创建: {self.config_file}")
    
    def test_system(self) -> bool:
        """测试系统"""
        print("🧪 测试系统功能...")
        
        try:
            # 运行简单测试
            result = subprocess.run([
                sys.executable, "simple_test.py"
            ], capture_output=True, text=True, cwd=self.project_root)
            
            if result.returncode == 0:
                print("✅ 系统测试通过")
                return True
            else:
                print("❌ 系统测试失败")
                print(result.stdout)
                print(result.stderr)
                return False
                
        except Exception as e:
            print(f"❌ 测试失败: {e}")
            return False
    
    def start_spot_trading(self):
        """启动现货交易"""
        print("🚀 启动现货交易系统...")
        try:
            subprocess.run([sys.executable, "start_btc_eth.py"], cwd=self.project_root)
        except KeyboardInterrupt:
            print("\n👋 现货交易系统已停止")
    
    def start_futures_trading(self):
        """启动合约交易"""
        print("🚀 启动合约交易系统...")
        try:
            subprocess.run([sys.executable, "start_futures.py"], cwd=self.project_root)
        except KeyboardInterrupt:
            print("\n👋 合约交易系统已停止")
    
    def start_web_ui(self):
        """启动Web界面"""
        print("🚀 启动Web界面...")
        try:
            subprocess.run([sys.executable, "start_web_ui.py"], cwd=self.project_root)
        except KeyboardInterrupt:
            print("\n👋 Web界面已停止")
    
    def show_status(self):
        """显示系统状态"""
        print("📊 系统状态")
        print("=" * 50)
        
        # 检查依赖
        deps_ok = self.check_dependencies()
        
        # 检查配置
        config_ok = self.check_config()
        
        # 检查测试
        test_ok = self.test_system()
        
        print("\n📋 状态总结:")
        print(f"  依赖检查: {'✅ 通过' if deps_ok else '❌ 失败'}")
        print(f"  配置检查: {'✅ 通过' if config_ok else '❌ 失败'}")
        print(f"  系统测试: {'✅ 通过' if test_ok else '❌ 失败'}")
        
        if deps_ok and config_ok and test_ok:
            print("\n🎉 系统状态良好，可以开始交易！")
        else:
            print("\n⚠️ 系统需要修复，请运行相应的修复命令")
    
    def show_help(self):
        """显示帮助信息"""
        print("""
🚀 BTC/ETH 缠论交易系统 - 统一管理器

📋 可用命令:

🔧 系统管理:
  python manage.py status          # 检查系统状态
  python manage.py install         # 安装依赖
  python manage.py config          # 创建配置文件
  python manage.py test            # 测试系统

🚀 启动系统:
  python manage.py start spot      # 启动现货交易
  python manage.py start futures   # 启动合约交易
  python manage.py start web       # 启动Web界面

📚 帮助信息:
  python manage.py help            # 显示帮助
  python manage.py guide           # 详细使用指南

💡 快速开始:
  1. python manage.py install      # 安装依赖
  2. python manage.py config       # 创建配置
  3. python manage.py status       # 检查状态
  4. python manage.py start web    # 启动Web界面
""")

def main():
    """主函数"""
    parser = argparse.ArgumentParser(description="BTC/ETH 缠论交易系统管理器")
    subparsers = parser.add_subparsers(dest='command', help='可用命令')
    
    # 状态检查
    subparsers.add_parser('status', help='检查系统状态')
    
    # 安装依赖
    subparsers.add_parser('install', help='安装依赖')
    
    # 配置管理
    subparsers.add_parser('config', help='创建配置文件')
    
    # 系统测试
    subparsers.add_parser('test', help='测试系统')
    
    # 启动系统
    start_parser = subparsers.add_parser('start', help='启动系统')
    start_parser.add_argument('mode', choices=['spot', 'futures', 'web'], 
                             help='启动模式: spot(现货), futures(合约), web(Web界面)')
    
    # 帮助信息
    subparsers.add_parser('help', help='显示帮助')
    subparsers.add_parser('guide', help='详细使用指南')
    
    args = parser.parse_args()
    
    manager = TradingSystemManager()
    
    if args.command == 'status':
        manager.show_status()
    elif args.command == 'install':
        manager.install_dependencies()
    elif args.command == 'config':
        manager.create_config()
    elif args.command == 'test':
        manager.test_system()
    elif args.command == 'start':
        if args.mode == 'spot':
            manager.start_spot_trading()
        elif args.mode == 'futures':
            manager.start_futures_trading()
        elif args.mode == 'web':
            manager.start_web_ui()
    elif args.command == 'help':
        manager.show_help()
    elif args.command == 'guide':
        show_detailed_guide()
    else:
        manager.show_help()

def show_detailed_guide():
    """显示详细使用指南"""
    print("""
📚 BTC/ETH 缠论交易系统 - 详细使用指南

🎯 系统概述:
  这是一个基于缠论理论的数字货币交易系统，支持现货和合约交易。
  系统能够自动分析市场走势，识别买卖信号，并执行交易。

🔧 安装和配置:

1️⃣ 安装依赖:
   python manage.py install

2️⃣ 创建配置:
   python manage.py config
   
   然后编辑 .env 文件，填入币安API密钥:
   BINANCE_API_KEY=你的API密钥
   BINANCE_SECRET=你的密钥

3️⃣ 检查系统状态:
   python manage.py status

🚀 启动系统:

方式1: Web界面（推荐新手）
   python manage.py start web
   访问: http://localhost:8080
   
   功能:
   - 可视化操作界面
   - 实时信号监控
   - 手动/自动交易模式
   - 风险指标显示

方式2: 现货交易
   python manage.py start spot
   
   特点:
   - 支持BTC/USDT, ETH/USDT
   - 时间周期: 1m, 5m, 15m, 1h, 4h
   - 基于缠论的自动交易

方式3: 合约交易
   python manage.py start futures
   
   特点:
   - 支持杠杆交易（1-10倍）
   - 支持做多/做空
   - 强平风险监控
   - 更快的信号响应

📊 系统功能:

缠论分析:
  ✅ K线包含关系处理
  ✅ 分型识别（顶分型/底分型）
  ✅ 笔识别
  ✅ 线段识别
  ✅ 中枢识别
  ✅ 背驰检测
  ✅ 三类买卖点识别

交易功能:
  ✅ 实时信号生成
  ✅ 自动交易执行
  ✅ 风险管理
  ✅ 止损止盈
  ✅ 仓位管理

风险控制:
  ✅ 实时风险监控
  ✅ 强平风险预警
  ✅ 保证金水平监控
  ✅ 仓位大小控制

⚠️ 重要提醒:

1. 风险提示:
   - 数字货币交易存在高风险
   - 合约交易风险更高
   - 建议先在测试环境运行
   - 合理控制仓位大小

2. 安全建议:
   - 设置合理的止损点
   - 不要满仓操作
   - 定期检查系统状态
   - 保护API密钥安全

3. 使用建议:
   - 新手建议使用Web界面
   - 现货交易相对安全
   - 合约交易需要经验
   - 建议从小资金开始

🔍 故障排除:

常见问题:
1. 依赖安装失败: 检查Python版本和网络
2. API连接失败: 检查密钥和网络
3. 系统运行异常: 查看日志文件
4. 交易执行失败: 检查账户余额

日志文件:
  - logs/btc_eth_trading.log (现货交易)
  - logs/futures_trading.log (合约交易)
  - logs/trading_system.log (系统日志)

📞 技术支持:
  如有问题，请检查日志文件或联系技术支持。

免责声明:
  本系统仅供学习和研究使用，不构成投资建议。
  数字货币交易存在高风险，请谨慎投资。
""")

if __name__ == "__main__":
    main()
