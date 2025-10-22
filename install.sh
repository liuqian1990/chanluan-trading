#!/bin/bash
# BTC/ETH 缠论交易系统 - 自动安装脚本

echo "🚀 BTC/ETH 缠论交易系统 - 自动安装脚本"
echo "=================================================="

# 检查Python版本
echo "🔍 检查Python版本..."
python_version=$(python3 --version 2>&1)
echo "  当前Python版本: $python_version"

# 检查pip
echo "🔍 检查pip..."
if ! command -v pip3 &> /dev/null; then
    echo "❌ pip3 未安装，请先安装pip"
    exit 1
fi
echo "✅ pip3 已安装"

# 创建虚拟环境（可选）
read -p "是否创建虚拟环境？(y/n): " create_venv
if [ "$create_venv" = "y" ] || [ "$create_venv" = "Y" ]; then
    echo "📦 创建虚拟环境..."
    python3 -m venv venv
    source venv/bin/activate
    echo "✅ 虚拟环境已创建并激活"
fi

# 升级pip
echo "📦 升级pip..."
pip3 install --upgrade pip

# 安装依赖包
echo "📦 安装依赖包..."
pip3 install \
    ccxt>=4.0.0 \
    pandas>=1.3.0 \
    numpy>=1.21.0 \
    requests>=2.25.0 \
    python-dotenv>=1.0.0 \
    fastapi>=0.100.0 \
    uvicorn>=0.22.0 \
    python-multipart>=0.0.20 \
    websocket-client>=1.6.0 \
    matplotlib>=3.5.0 \
    seaborn>=0.11.0 \
    plotly>=5.0.0 \
    schedule>=1.2.0 \
    loguru>=0.7.0 \
    pydantic>=2.0.0

if [ $? -eq 0 ]; then
    echo "✅ 依赖包安装完成"
else
    echo "❌ 依赖包安装失败"
    exit 1
fi

# 创建必要的目录
echo "📁 创建必要的目录..."
mkdir -p logs data backup templates static/css static/js
echo "✅ 目录创建完成"

# 创建配置文件
echo "📝 创建配置文件..."
if [ ! -f .env ]; then
    cat > .env << EOF
# 数字货币交易系统配置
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
EOF
    echo "✅ 配置文件已创建"
else
    echo "⚠️ 配置文件已存在，跳过创建"
fi

# 运行系统测试
echo "🧪 运行系统测试..."
python3 simple_test.py

if [ $? -eq 0 ]; then
    echo "✅ 系统测试通过"
else
    echo "⚠️ 系统测试失败，但系统可能仍可正常运行"
fi

echo ""
echo "🎉 安装完成！"
echo "=================================================="
echo "📋 下一步操作："
echo "1. 编辑 .env 文件，填入真实的API密钥"
echo "2. 运行 python3 manage.py status 检查系统状态"
echo "3. 运行 python3 manage.py start web 启动Web界面"
echo ""
echo "💡 快速开始："
echo "   python3 manage.py help     # 查看帮助"
echo "   python3 manage.py guide    # 详细使用指南"
echo "=================================================="
