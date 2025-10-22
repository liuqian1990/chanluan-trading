# BTC/ETH 缠论交易系统

## 🎯 系统简介

这是一个基于缠论理论的数字货币交易系统，支持现货和合约交易。系统能够自动分析市场走势，识别买卖信号，并执行交易。

## 🚀 快速开始

### 一键安装（推荐）

#### 方式1：Python安装脚本
```bash
python setup.py
```

#### 方式2：Shell脚本（Linux/Mac）
```bash
chmod +x install.sh
./install.sh
```

#### 方式3：批处理脚本（Windows）
```cmd
install.bat
```

#### 方式4：快速初始化
```bash
python init.py
```

### 统一管理方式

我们提供了统一的管理工具，让您轻松管理整个系统：

```bash
# 查看所有可用命令
python manage.py help

# 检查系统状态
python manage.py status

# 安装依赖
python manage.py install

# 创建配置文件
python manage.py config
```

### 完整使用流程

#### 第一步：安装和配置
```bash
# 1. 安装依赖
python manage.py install

# 2. 创建配置文件
python manage.py config

# 3. 编辑配置文件，填入API密钥
# 编辑 .env 文件，填入币安API密钥

# 4. 检查系统状态
python manage.py status
```

#### 第二步：启动系统

**方式1：Web界面（推荐新手）**
```bash
python manage.py start web
```
访问：http://localhost:8080

**方式2：现货交易**
```bash
python manage.py start spot
```

**方式3：合约交易**
```bash
python manage.py start futures
```

## 📊 系统功能

### 缠论分析引擎
- ✅ K线包含关系处理
- ✅ 分型识别（顶分型/底分型）
- ✅ 笔识别
- ✅ 线段识别
- ✅ 中枢识别
- ✅ 背驰检测
- ✅ 三类买卖点识别

### 交易功能
- ✅ 实时信号生成
- ✅ 自动交易执行
- ✅ 风险管理
- ✅ 止损止盈
- ✅ 仓位管理

### 合约交易功能
- ✅ 杠杆交易支持（1-10倍）
- ✅ 双向交易（做多/做空）
- ✅ 强平风险监控
- ✅ 保证金管理

## 🎮 使用方式

### Web界面使用
1. 启动Web界面：`python manage.py start web`
2. 访问：http://localhost:8080
3. 配置API密钥和交易参数
4. 选择交易模式（手动/自动）
5. 启动系统开始交易

### 命令行使用
1. 现货交易：`python manage.py start spot`
2. 合约交易：`python manage.py start futures`
3. 系统会自动分析市场并执行交易

## ⚙️ 配置说明

### API配置
- 需要币安API密钥
- 需要现货交易权限
- 合约交易需要合约交易权限

### 交易参数
- 最大仓位：10-30%
- 止损比例：1-2%
- 止盈比例：2-4%
- 杠杆倍数：1-10倍（合约交易）

### 支持交易对
- BTC/USDT
- ETH/USDT

### 时间周期
- 现货：1m, 5m, 15m, 1h, 4h
- 合约：1m, 3m, 5m, 15m, 1h

## 🛡️ 风险管理

### 风险控制
- 实时风险监控
- 自动止损止盈
- 强平风险预警
- 仓位大小控制

### 安全建议
1. 合理设置杠杆倍数
2. 设置合理的止损点
3. 不要满仓操作
4. 定期检查系统状态

## 📚 详细文档

- [使用指南](使用指南.md) - 完整的使用指南
- [快速开始](quick_start.md) - 快速开始指南
- [合约交易指南](README_FUTURES.md) - 合约交易详细说明
- [Web界面指南](README_UI.md) - Web界面使用说明

## 🔧 系统管理

### 状态检查
```bash
python manage.py status
```

### 系统测试
```bash
python manage.py test
```

### 依赖管理
```bash
python manage.py install
```

### 配置管理
```bash
python manage.py config
```

## 📈 系统架构

```
缠论交易系统
├── 数据源 (币安API)
├── 缠论分析引擎
│   ├── K线处理
│   ├── 分型识别
│   ├── 笔识别
│   ├── 线段识别
│   ├── 中枢识别
│   └── 背驰检测
├── 交易引擎
│   ├── 现货交易
│   ├── 合约交易
│   └── 风险管理
└── Web界面
    ├── 实时监控
    ├── 配置管理
    └── 手动交易
```

## 🚨 重要提醒

### 风险提示
- 数字货币交易存在高风险
- 合约交易风险更高
- 建议先在测试环境运行
- 合理控制仓位大小

### 免责声明
本系统仅供学习和研究使用，不构成投资建议。数字货币交易存在高风险，请谨慎投资。

## 📞 技术支持

如有问题，请：
1. 查看系统日志
2. 检查错误信息
3. 运行系统测试
4. 联系技术支持

---

**系统已准备就绪，可以开始交易！** 🚀