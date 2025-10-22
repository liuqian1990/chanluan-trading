@echo off
REM BTC/ETH 缠论交易系统 - Windows自动安装脚本

echo 🚀 BTC/ETH 缠论交易系统 - 自动安装脚本
echo ==================================================

REM 检查Python版本
echo 🔍 检查Python版本...
python --version
if errorlevel 1 (
    echo ❌ Python未安装，请先安装Python 3.8+
    pause
    exit /b 1
)

REM 检查pip
echo 🔍 检查pip...
pip --version >nul 2>&1
if errorlevel 1 (
    echo ❌ pip未安装，请先安装pip
    pause
    exit /b 1
)
echo ✅ pip已安装

REM 升级pip
echo 📦 升级pip...
python -m pip install --upgrade pip

REM 安装依赖包
echo 📦 安装依赖包...
pip install ccxt>=4.0.0 pandas>=1.3.0 numpy>=1.21.0 requests>=2.25.0 python-dotenv>=1.0.0 fastapi>=0.100.0 uvicorn>=0.22.0 python-multipart>=0.0.20 websocket-client>=1.6.0 matplotlib>=3.5.0 seaborn>=0.11.0 plotly>=5.0.0 schedule>=1.2.0 loguru>=0.7.0 pydantic>=2.0.0

if errorlevel 1 (
    echo ❌ 依赖包安装失败
    pause
    exit /b 1
)
echo ✅ 依赖包安装完成

REM 创建必要的目录
echo 📁 创建必要的目录...
if not exist logs mkdir logs
if not exist data mkdir data
if not exist backup mkdir backup
if not exist templates mkdir templates
if not exist static mkdir static
if not exist static\css mkdir static\css
if not exist static\js mkdir static\js
echo ✅ 目录创建完成

REM 创建配置文件
echo 📝 创建配置文件...
if not exist .env (
    echo # 数字货币交易系统配置 > .env
    echo BINANCE_API_KEY=your_binance_api_key_here >> .env
    echo BINANCE_SECRET=your_binance_secret_here >> .env
    echo. >> .env
    echo # 系统配置 >> .env
    echo LOG_LEVEL=INFO >> .env
    echo DATA_DIR=data >> .env
    echo LOG_DIR=logs >> .env
    echo BACKUP_DIR=backup >> .env
    echo. >> .env
    echo # 交易配置 >> .env
    echo INITIAL_BALANCE=10000.0 >> .env
    echo MAX_POSITION_SIZE=0.1 >> .env
    echo STOP_LOSS_PCT=0.02 >> .env
    echo TAKE_PROFIT_PCT=0.04 >> .env
    echo. >> .env
    echo # 合约交易配置 >> .env
    echo MAX_LEVERAGE=10.0 >> .env
    echo DEFAULT_LEVERAGE=3.0 >> .env
    echo MARGIN_RATIO=0.1 >> .env
    echo LIQUIDATION_BUFFER=0.05 >> .env
    echo ✅ 配置文件已创建
) else (
    echo ⚠️ 配置文件已存在，跳过创建
)

REM 运行系统测试
echo 🧪 运行系统测试...
python simple_test.py

if errorlevel 1 (
    echo ⚠️ 系统测试失败，但系统可能仍可正常运行
) else (
    echo ✅ 系统测试通过
)

echo.
echo 🎉 安装完成！
echo ==================================================
echo 📋 下一步操作：
echo 1. 编辑 .env 文件，填入真实的API密钥
echo 2. 运行 python manage.py status 检查系统状态
echo 3. 运行 python manage.py start web 启动Web界面
echo.
echo 💡 快速开始：
echo    python manage.py help     # 查看帮助
echo    python manage.py guide    # 详细使用指南
echo ==================================================
pause
