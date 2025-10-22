#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
BTC/ETH 缠论交易系统 - 安装脚本
"""
import os
import sys
import subprocess
import platform
from pathlib import Path

class SystemInstaller:
    """系统安装器"""
    
    def __init__(self):
        self.project_root = Path(__file__).parent
        self.python_executable = sys.executable
        
    def check_python_version(self):
        """检查Python版本"""
        print("🔍 检查Python版本...")
        version = sys.version_info
        if version.major < 3 or (version.major == 3 and version.minor < 8):
            print(f"❌ Python版本过低: {version.major}.{version.minor}")
            print("💡 请安装Python 3.8或更高版本")
            return False
        print(f"✅ Python版本: {version.major}.{version.minor}.{version.micro}")
        return True
    
    def upgrade_pip(self):
        """升级pip"""
        print("📦 升级pip...")
        try:
            subprocess.run([
                self.python_executable, "-m", "pip", "install", "--upgrade", "pip"
            ], check=True, capture_output=True)
            print("✅ pip升级完成")
            return True
        except subprocess.CalledProcessError as e:
            print(f"❌ pip升级失败: {e}")
            return False
    
    def install_requirements(self):
        """安装依赖包"""
        print("📦 安装依赖包...")
        requirements_file = self.project_root / "requirements.txt"
        
        try:
            subprocess.run([
                self.python_executable, "-m", "pip", "install", "-r", str(requirements_file)
            ], check=True)
            print("✅ 依赖包安装完成")
            return True
        except subprocess.CalledProcessError as e:
            print(f"❌ 依赖包安装失败: {e}")
            print("💡 尝试单独安装核心依赖...")
            return self._install_core_dependencies()
    
    def _install_core_dependencies(self):
        """安装核心依赖"""
        core_packages = [
            "ccxt>=4.0.0",
            "pandas>=1.3.0", 
            "numpy>=1.21.0",
            "requests>=2.25.0",
            "python-dotenv>=1.0.0",
            "fastapi>=0.100.0",
            "uvicorn>=0.22.0",
            "python-multipart>=0.0.20"
        ]
        
        for package in core_packages:
            try:
                subprocess.run([
                    self.python_executable, "-m", "pip", "install", package
                ], check=True, capture_output=True)
                print(f"✅ {package} 安装成功")
            except subprocess.CalledProcessError:
                print(f"❌ {package} 安装失败")
                return False
        
        print("✅ 核心依赖安装完成")
        return True
    
    def create_directories(self):
        """创建必要的目录"""
        print("📁 创建必要的目录...")
        
        directories = [
            "logs",
            "data", 
            "backup",
            "templates",
            "static/css",
            "static/js"
        ]
        
        for directory in directories:
            dir_path = self.project_root / directory
            dir_path.mkdir(parents=True, exist_ok=True)
            print(f"✅ 创建目录: {directory}")
        
        return True
    
    def create_config_file(self):
        """创建配置文件"""
        print("📝 创建配置文件...")
        
        config_file = self.project_root / ".env"
        if config_file.exists():
            print("⚠️ 配置文件已存在，跳过创建")
            return True
        
        config_content = """# 数字货币交易系统配置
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

# 合约交易配置
MAX_LEVERAGE=10.0
DEFAULT_LEVERAGE=3.0
MARGIN_RATIO=0.1
LIQUIDATION_BUFFER=0.05
"""
        
        with open(config_file, 'w', encoding='utf-8') as f:
            f.write(config_content)
        
        print("✅ 配置文件已创建")
        return True
    
    def run_tests(self):
        """运行系统测试"""
        print("🧪 运行系统测试...")
        
        try:
            result = subprocess.run([
                self.python_executable, "simple_test.py"
            ], capture_output=True, text=True, cwd=self.project_root)
            
            if result.returncode == 0:
                print("✅ 系统测试通过")
                return True
            else:
                print("⚠️ 系统测试失败，但系统可能仍可正常运行")
                print("错误信息:", result.stderr)
                return False
                
        except Exception as e:
            print(f"⚠️ 测试运行异常: {e}")
            return False
    
    def install(self):
        """执行完整安装"""
        print("🚀 BTC/ETH 缠论交易系统 - 自动安装")
        print("=" * 50)
        
        steps = [
            ("检查Python版本", self.check_python_version),
            ("升级pip", self.upgrade_pip),
            ("安装依赖包", self.install_requirements),
            ("创建目录", self.create_directories),
            ("创建配置文件", self.create_config_file),
            ("运行测试", self.run_tests)
        ]
        
        success_count = 0
        total_steps = len(steps)
        
        for step_name, step_func in steps:
            print(f"\n📋 {step_name}...")
            if step_func():
                success_count += 1
            else:
                print(f"❌ {step_name} 失败")
        
        print("\n" + "=" * 50)
        print(f"📊 安装结果: {success_count}/{total_steps} 成功")
        
        if success_count == total_steps:
            print("🎉 安装完成！系统已准备就绪")
            self._show_next_steps()
            return True
        else:
            print("⚠️ 安装部分失败，但核心功能可能可用")
            self._show_next_steps()
            return False
    
    def _show_next_steps(self):
        """显示下一步操作"""
        print("\n📋 下一步操作：")
        print("1. 编辑 .env 文件，填入真实的API密钥")
        print("2. 运行 python manage.py status 检查系统状态")
        print("3. 运行 python manage.py start web 启动Web界面")
        print("\n💡 快速开始：")
        print("   python manage.py help     # 查看帮助")
        print("   python manage.py guide    # 详细使用指南")
        print("=" * 50)

def main():
    """主函数"""
    installer = SystemInstaller()
    success = installer.install()
    
    if not success:
        sys.exit(1)

if __name__ == "__main__":
    main()
