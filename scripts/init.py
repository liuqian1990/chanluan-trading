#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
BTC/ETH 缠论交易系统 - 快速初始化脚本
一键完成系统安装、配置和启动
"""
import os
import sys
import subprocess
import webbrowser
import time
from pathlib import Path

def run_command(command, description):
    """运行命令并显示结果"""
    print(f"🔄 {description}...")
    try:
        result = subprocess.run(command, shell=True, capture_output=True, text=True)
        if result.returncode == 0:
            print(f"✅ {description} 完成")
            return True
        else:
            print(f"❌ {description} 失败: {result.stderr}")
            return False
    except Exception as e:
        print(f"❌ {description} 异常: {e}")
        return False

def main():
    """主函数"""
    print("🚀 BTC/ETH 缠论交易系统 - 快速初始化")
    print("=" * 60)
    
    # 检查Python版本
    if sys.version_info < (3, 8):
        print("❌ Python版本过低，需要Python 3.8或更高版本")
        sys.exit(1)
    
    print(f"✅ Python版本: {sys.version_info.major}.{sys.version_info.minor}")
    
    # 步骤1：安装依赖
    print("\n📦 步骤1: 安装依赖包")
    if not run_command(f"{sys.executable} setup.py", "安装系统依赖"):
        print("⚠️ 依赖安装失败，尝试手动安装...")
        if not run_command(f"{sys.executable} -m pip install -r requirements.txt", "手动安装依赖"):
            print("❌ 依赖安装失败，请手动运行: pip install -r requirements.txt")
            return False
    
    # 步骤2：检查配置
    print("\n⚙️ 步骤2: 检查配置文件")
    config_file = Path(".env")
    if not config_file.exists():
        print("📝 创建配置文件...")
        run_command(f"{sys.executable} manage.py config", "创建配置文件")
    
    # 检查API配置
    with open(config_file, 'r') as f:
        content = f.read()
    
    if "your_binance_api_key_here" in content:
        print("\n⚠️ 需要配置API密钥")
        print("请编辑 .env 文件，填入真实的币安API密钥")
        
        # 询问是否现在配置
        response = input("\n是否现在配置API密钥？(y/n): ").lower()
        if response == 'y':
            api_key = input("请输入币安API Key: ").strip()
            api_secret = input("请输入币安Secret: ").strip()
            
            if api_key and api_secret:
                # 更新配置文件
                new_content = content.replace("your_binance_api_key_here", api_key)
                new_content = new_content.replace("your_binance_secret_here", api_secret)
                
                with open(config_file, 'w') as f:
                    f.write(new_content)
                
                print("✅ API密钥配置完成")
            else:
                print("⚠️ API密钥为空，请稍后手动配置")
        else:
            print("⚠️ 请稍后手动配置API密钥")
    
    # 步骤3：系统测试
    print("\n🧪 步骤3: 系统测试")
    if not run_command(f"{sys.executable} manage.py test", "运行系统测试"):
        print("⚠️ 系统测试失败，但系统可能仍可运行")
    
    # 步骤4：选择启动方式
    print("\n🚀 步骤4: 选择启动方式")
    print("1. Web界面 (推荐新手)")
    print("2. 现货交易")
    print("3. 合约交易")
    print("4. 仅检查状态")
    
    choice = input("\n请选择 (1-4): ").strip()
    
    if choice == "1":
        print("\n🌐 启动Web界面...")
        print("Web界面将在 http://localhost:8080 启动")
        print("按 Ctrl+C 停止服务")
        
        # 延迟启动浏览器
        def open_browser():
            time.sleep(3)
            try:
                webbrowser.open("http://localhost:8080")
            except:
                pass
        
        import threading
        browser_thread = threading.Thread(target=open_browser)
        browser_thread.daemon = True
        browser_thread.start()
        
        # 启动Web服务
        os.system(f"{sys.executable} manage.py start web")
        
    elif choice == "2":
        print("\n📈 启动现货交易...")
        os.system(f"{sys.executable} manage.py start spot")
        
    elif choice == "3":
        print("\n⚡ 启动合约交易...")
        print("⚠️ 合约交易风险较高，请谨慎操作")
        os.system(f"{sys.executable} manage.py start futures")
        
    elif choice == "4":
        print("\n📊 检查系统状态...")
        os.system(f"{sys.executable} manage.py status")
        
    else:
        print("❌ 无效选择")
    
    print("\n🎉 初始化完成！")
    print("=" * 60)
    print("📚 更多信息:")
    print("  python manage.py help     # 查看帮助")
    print("  python manage.py guide    # 详细使用指南")
    print("=" * 60)

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n👋 用户中断，退出初始化")
    except Exception as e:
        print(f"\n❌ 初始化失败: {e}")
        sys.exit(1)
