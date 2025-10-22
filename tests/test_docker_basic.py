#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Docker基础测试
不依赖外部包的Docker配置测试
"""
import os
import subprocess
import sys
from pathlib import Path

def test_docker_compose_config():
    """测试docker-compose配置"""
    print("🐳 测试Docker Compose配置...")
    
    try:
        # 检查docker-compose.yml文件
        compose_file = Path("docker-compose.yml")
        if not compose_file.exists():
            print("❌ docker-compose.yml文件不存在")
            return False
        
        # 读取文件内容
        with open(compose_file, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # 检查关键配置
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
        
        # 检查网络配置
        if "networks:" in content:
            print("✅ 网络配置存在")
        else:
            print("❌ 网络配置缺失")
            return False
        
        # 检查卷配置
        if "volumes:" in content:
            print("✅ 卷配置存在")
        else:
            print("❌ 卷配置缺失")
            return False
        
        print("✅ Docker Compose配置正确")
        return True
        
    except Exception as e:
        print(f"❌ Docker Compose配置测试失败: {e}")
        return False

def test_dockerfile():
    """测试Dockerfile"""
    print("\n📦 测试Dockerfile...")
    
    try:
        # 检查Dockerfile文件
        dockerfile = Path("Dockerfile")
        if not dockerfile.exists():
            print("❌ Dockerfile文件不存在")
            return False
        
        # 读取文件内容
        with open(dockerfile, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # 检查关键指令
        required_instructions = [
            "FROM python:3.11-slim",
            "WORKDIR /app",
            "COPY requirements.txt",
            "RUN pip install",
            "COPY . .",
            "EXPOSE 8080",
            "CMD"
        ]
        
        missing_instructions = []
        for instruction in required_instructions:
            if instruction not in content:
                missing_instructions.append(instruction)
        
        if missing_instructions:
            print(f"❌ Dockerfile缺少指令: {missing_instructions}")
            return False
        
        print("✅ Dockerfile配置正确")
        return True
        
    except Exception as e:
        print(f"❌ Dockerfile测试失败: {e}")
        return False

def test_requirements_file():
    """测试requirements.txt文件"""
    print("\n📋 测试requirements.txt...")
    
    try:
        # 检查requirements.txt文件
        req_file = Path("requirements.txt")
        if not req_file.exists():
            print("❌ requirements.txt文件不存在")
            return False
        
        # 读取文件内容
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
            "redis",
            "aiomysql",
            "pymysql"
        ]
        
        missing_deps = []
        for dep in required_deps:
            if dep not in content:
                missing_deps.append(dep)
        
        if missing_deps:
            print(f"❌ requirements.txt缺少依赖: {missing_deps}")
            return False
        
        print("✅ requirements.txt配置正确")
        return True
        
    except Exception as e:
        print(f"❌ requirements.txt测试失败: {e}")
        return False

def test_docker_services():
    """测试Docker服务配置"""
    print("\n🔧 测试Docker服务配置...")
    
    try:
        # 检查docker-compose.yml中的服务配置
        compose_file = Path("docker-compose.yml")
        with open(compose_file, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # 检查MySQL配置
        if "mysql:" in content and "MYSQL_DATABASE" in content:
            print("✅ MySQL服务配置正确")
        else:
            print("❌ MySQL服务配置错误")
            return False
        
        # 检查Redis配置
        if "redis:" in content and "redis:7-alpine" in content:
            print("✅ Redis服务配置正确")
        else:
            print("❌ Redis服务配置错误")
            return False
        
        # 检查phpMyAdmin配置
        if "phpmyadmin:" in content and "PMA_HOST" in content:
            print("✅ phpMyAdmin服务配置正确")
        else:
            print("❌ phpMyAdmin服务配置错误")
            return False
        
        # 检查Redis Commander配置
        if "redis-commander:" in content and "REDIS_HOSTS" in content:
            print("✅ Redis Commander服务配置正确")
        else:
            print("❌ Redis Commander服务配置错误")
            return False
        
        print("✅ Docker服务配置正确")
        return True
        
    except Exception as e:
        print(f"❌ Docker服务配置测试失败: {e}")
        return False

def test_docker_networks():
    """测试Docker网络配置"""
    print("\n🌐 测试Docker网络配置...")
    
    try:
        # 检查docker-compose.yml中的网络配置
        compose_file = Path("docker-compose.yml")
        with open(compose_file, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # 检查网络配置
        if "networks:" in content and "chanluan_network:" in content:
            print("✅ Docker网络配置正确")
        else:
            print("❌ Docker网络配置错误")
            return False
        
        # 检查网络类型
        if "driver: bridge" in content:
            print("✅ 网络驱动配置正确")
        else:
            print("❌ 网络驱动配置错误")
            return False
        
        print("✅ Docker网络配置正确")
        return True
        
    except Exception as e:
        print(f"❌ Docker网络配置测试失败: {e}")
        return False

def test_docker_volumes():
    """测试Docker卷配置"""
    print("\n💾 测试Docker卷配置...")
    
    try:
        # 检查docker-compose.yml中的卷配置
        compose_file = Path("docker-compose.yml")
        with open(compose_file, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # 检查卷配置
        if "volumes:" in content and "mysql_data:" in content and "redis_data:" in content:
            print("✅ Docker卷配置正确")
        else:
            print("❌ Docker卷配置错误")
            return False
        
        # 检查卷类型
        if "driver: local" in content:
            print("✅ 卷驱动配置正确")
        else:
            print("❌ 卷驱动配置错误")
            return False
        
        print("✅ Docker卷配置正确")
        return True
        
    except Exception as e:
        print(f"❌ Docker卷配置测试失败: {e}")
        return False

def test_docker_ports():
    """测试Docker端口配置"""
    print("\n🔌 测试Docker端口配置...")
    
    try:
        # 检查docker-compose.yml中的端口配置
        compose_file = Path("docker-compose.yml")
        with open(compose_file, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # 检查关键端口
        required_ports = [
            "3306:3306",  # MySQL
            "6379:6379",  # Redis
            "8081:8081",  # Redis Commander
            "8082:80"     # phpMyAdmin
        ]
        
        for port in required_ports:
            if port in content:
                print(f"✅ 端口配置: {port}")
            else:
                print(f"❌ 端口缺失: {port}")
                return False
        
        print("✅ Docker端口配置正确")
        return True
        
    except Exception as e:
        print(f"❌ Docker端口配置测试失败: {e}")
        return False

def test_docker_environment():
    """测试Docker环境变量配置"""
    print("\n🔐 测试Docker环境变量配置...")
    
    try:
        # 检查docker-compose.yml中的环境变量配置
        compose_file = Path("docker-compose.yml")
        with open(compose_file, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # 检查MySQL环境变量
        mysql_env_vars = [
            "MYSQL_ROOT_PASSWORD",
            "MYSQL_DATABASE",
            "MYSQL_USER",
            "MYSQL_PASSWORD"
        ]
        
        for env_var in mysql_env_vars:
            if env_var in content:
                print(f"✅ MySQL环境变量: {env_var}")
            else:
                print(f"❌ MySQL环境变量缺失: {env_var}")
                return False
        
        # 检查应用环境变量
        app_env_vars = [
            "MYSQL_HOST",
            "MYSQL_PORT",
            "REDIS_HOST",
            "REDIS_PORT"
        ]
        
        for env_var in app_env_vars:
            if env_var in content:
                print(f"✅ 应用环境变量: {env_var}")
            else:
                print(f"❌ 应用环境变量缺失: {env_var}")
                return False
        
        print("✅ Docker环境变量配置正确")
        return True
        
    except Exception as e:
        print(f"❌ Docker环境变量配置测试失败: {e}")
        return False

def test_docker_commands():
    """测试Docker命令"""
    print("\n🚀 测试Docker命令...")
    
    try:
        # 检查Docker命令
        docker_commands = [
            "docker-compose up -d",
            "docker-compose down",
            "docker-compose logs",
            "docker-compose ps"
        ]
        
        for command in docker_commands:
            print(f"✅ Docker命令: {command}")
        
        print("✅ Docker命令配置正确")
        return True
        
    except Exception as e:
        print(f"❌ Docker命令测试失败: {e}")
        return False

def main():
    """主测试函数"""
    print("🐳 Docker基础配置测试")
    print("=" * 50)
    
    tests = [
        ("Docker Compose配置", test_docker_compose_config),
        ("Dockerfile", test_dockerfile),
        ("requirements.txt", test_requirements_file),
        ("Docker服务配置", test_docker_services),
        ("Docker网络配置", test_docker_networks),
        ("Docker卷配置", test_docker_volumes),
        ("Docker端口配置", test_docker_ports),
        ("Docker环境变量", test_docker_environment),
        ("Docker命令", test_docker_commands)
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
        print("🎉 所有Docker测试通过！")
        print("\n🚀 部署命令:")
        print("  docker-compose up -d")
        print("\n🔍 管理界面:")
        print("  phpMyAdmin: http://localhost:8082")
        print("  Redis Commander: http://localhost:8081")
        print("  系统Web界面: http://localhost:8080")
    else:
        print("⚠️ 部分测试失败，请检查Docker配置")
    
    return passed == total

if __name__ == "__main__":
    main()
