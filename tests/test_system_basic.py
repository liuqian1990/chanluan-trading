#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
系统基础测试
不依赖外部包的简化测试
"""
import sys
import os
from pathlib import Path
from datetime import datetime, timedelta
import json

# 添加项目根目录到Python路径
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(project_root, "src"))

def test_project_structure():
    """测试项目结构"""
    print("📁 测试项目结构...")
    
    try:
        # 检查关键目录
        required_dirs = [
            "src/core",
            "src/analysis", 
            "src/trading",
            "src/storage",
            "src/web",
            "config",
            "tests",
            "docs"
        ]
        
        for dir_path in required_dirs:
            full_path = Path(dir_path)
            if full_path.exists():
                print(f"✅ 目录存在: {dir_path}")
            else:
                print(f"❌ 目录缺失: {dir_path}")
                return False
        
        # 检查关键文件
        required_files = [
            "main.py",
            "requirements.txt",
            "docker-compose.yml",
            "Dockerfile",
            "config/trading_config.yml",
            "config/storage_config.py"
        ]
        
        for file_path in required_files:
            full_path = Path(file_path)
            if full_path.exists():
                print(f"✅ 文件存在: {file_path}")
            else:
                print(f"❌ 文件缺失: {file_path}")
                return False
        
        print("✅ 项目结构完整")
        return True
        
    except Exception as e:
        print(f"❌ 项目结构测试失败: {e}")
        return False

def test_config_files():
    """测试配置文件"""
    print("\n🔧 测试配置文件...")
    
    try:
        # 测试trading_config.yml
        config_file = Path("config/trading_config.yml")
        if config_file.exists():
            with open(config_file, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # 检查关键配置项
            required_configs = [
                "trading:",
                "exchange:",
                "storage:",
                "monitoring:"
            ]
            
            for config in required_configs:
                if config in content:
                    print(f"✅ 配置项存在: {config}")
                else:
                    print(f"❌ 配置项缺失: {config}")
                    return False
        else:
            print("❌ 配置文件不存在: config/trading_config.yml")
            return False
        
        # 测试storage_config.py
        storage_config = Path("config/storage_config.py")
        if storage_config.exists():
            print("✅ 存储配置文件存在")
        else:
            print("❌ 存储配置文件不存在")
            return False
        
        print("✅ 配置文件完整")
        return True
        
    except Exception as e:
        print(f"❌ 配置文件测试失败: {e}")
        return False

def test_python_files():
    """测试Python文件语法"""
    print("\n🐍 测试Python文件语法...")
    
    try:
        import ast
        
        # 关键Python文件
        python_files = [
            "main.py",
            "src/core/models.py",
            "src/core/config.py",
            "src/analysis/chan_analysis.py",
            "src/trading/trading_engine.py",
            "src/trading/risk_manager.py",
            "src/storage/database.py",
            "src/storage/cache.py",
            "src/storage/storage_manager.py"
        ]
        
        for file_path in python_files:
            full_path = Path(file_path)
            if full_path.exists():
                try:
                    with open(full_path, 'r', encoding='utf-8') as f:
                        content = f.read()
                    
                    # 检查语法
                    ast.parse(content)
                    print(f"✅ 语法正确: {file_path}")
                    
                except SyntaxError as e:
                    print(f"❌ 语法错误: {file_path} - {e}")
                    return False
                except Exception as e:
                    print(f"⚠️ 解析错误: {file_path} - {e}")
            else:
                print(f"❌ 文件不存在: {file_path}")
                return False
        
        print("✅ Python文件语法正确")
        return True
        
    except Exception as e:
        print(f"❌ Python文件测试失败: {e}")
        return False

def test_docker_config():
    """测试Docker配置"""
    print("\n🐳 测试Docker配置...")
    
    try:
        # 检查docker-compose.yml
        compose_file = Path("docker-compose.yml")
        if compose_file.exists():
            with open(compose_file, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # 检查关键服务
            required_services = [
                "mysql:",
                "redis:",
                "phpmyadmin:",
                "redis-commander:"
            ]
            
            for service in required_services:
                if service in content:
                    print(f"✅ 服务配置: {service}")
                else:
                    print(f"❌ 服务缺失: {service}")
                    return False
        else:
            print("❌ docker-compose.yml不存在")
            return False
        
        # 检查Dockerfile
        dockerfile = Path("Dockerfile")
        if dockerfile.exists():
            print("✅ Dockerfile存在")
        else:
            print("❌ Dockerfile不存在")
            return False
        
        print("✅ Docker配置完整")
        return True
        
    except Exception as e:
        print(f"❌ Docker配置测试失败: {e}")
        return False

def test_requirements():
    """测试依赖文件"""
    print("\n📋 测试依赖文件...")
    
    try:
        # 检查requirements.txt
        req_file = Path("requirements.txt")
        if req_file.exists():
            with open(req_file, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # 检查关键依赖
            required_deps = [
                "ccxt",
                "pandas",
                "numpy",
                "fastapi",
                "uvicorn",
                "sqlalchemy",
                "redis"
            ]
            
            for dep in required_deps:
                if dep in content:
                    print(f"✅ 依赖存在: {dep}")
                else:
                    print(f"❌ 依赖缺失: {dep}")
                    return False
        else:
            print("❌ requirements.txt不存在")
            return False
        
        print("✅ 依赖文件完整")
        return True
        
    except Exception as e:
        print(f"❌ 依赖文件测试失败: {e}")
        return False

def test_documentation():
    """测试文档文件"""
    print("\n📚 测试文档文件...")
    
    try:
        # 检查关键文档
        doc_files = [
            "docs/README.md",
            "docs/系统改进计划.md",
            "docs/存储架构设计.md",
            "docs/系统改进实施总结.md"
        ]
        
        for doc_file in doc_files:
            full_path = Path(doc_file)
            if full_path.exists():
                print(f"✅ 文档存在: {doc_file}")
            else:
                print(f"❌ 文档缺失: {doc_file}")
                return False
        
        print("✅ 文档文件完整")
        return True
        
    except Exception as e:
        print(f"❌ 文档文件测试失败: {e}")
        return False

def test_data_directories():
    """测试数据目录"""
    print("\n💾 测试数据目录...")
    
    try:
        # 检查数据目录
        data_dirs = [
            "data",
            "logs",
            "backup"
        ]
        
        for data_dir in data_dirs:
            full_path = Path(data_dir)
            if full_path.exists():
                print(f"✅ 数据目录存在: {data_dir}")
            else:
                print(f"❌ 数据目录缺失: {data_dir}")
                return False
        
        print("✅ 数据目录完整")
        return True
        
    except Exception as e:
        print(f"❌ 数据目录测试失败: {e}")
        return False

def test_import_structure():
    """测试导入结构"""
    print("\n📦 测试导入结构...")
    
    try:
        # 测试核心模块导入
        sys.path.insert(0, str(Path("src")))
        
        # 测试基础模块导入（不执行）
        import importlib.util
        
        modules_to_test = [
            "core.config",
            "core.models", 
            "analysis.chan_analysis",
            "trading.trading_engine",
            "storage.database"
        ]
        
        for module_name in modules_to_test:
            try:
                spec = importlib.util.find_spec(module_name)
                if spec is not None:
                    print(f"✅ 模块可导入: {module_name}")
                else:
                    print(f"❌ 模块不可导入: {module_name}")
                    return False
            except Exception as e:
                print(f"⚠️ 模块导入警告: {module_name} - {e}")
        
        print("✅ 导入结构正确")
        return True
        
    except Exception as e:
        print(f"❌ 导入结构测试失败: {e}")
        return False

def main():
    """主测试函数"""
    print("🚀 缠论交易系统基础测试")
    print("=" * 50)
    
    tests = [
        ("项目结构", test_project_structure),
        ("配置文件", test_config_files),
        ("Python文件", test_python_files),
        ("Docker配置", test_docker_config),
        ("依赖文件", test_requirements),
        ("文档文件", test_documentation),
        ("数据目录", test_data_directories),
        ("导入结构", test_import_structure)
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
        print("🎉 所有基础测试通过！系统结构完整")
        print("\n🚀 下一步建议:")
        print("  1. 安装依赖: pip install -r requirements.txt")
        print("  2. 启动存储: docker-compose up -d")
        print("  3. 运行系统: python main.py")
    else:
        print("⚠️ 部分测试失败，请检查系统结构")
    
    return passed == total

if __name__ == "__main__":
    main()
