# 缠论交易系统 (Chanluan Trading System)

基于缠论理论的数字货币量化交易系统，支持BTC/ETH等主流币种的自动化交易。

## 🎯 项目特点

- **缠论分析**: 完整实现缠论理论，包括分型、笔、线段、中枢识别
- **多级别分析**: 支持1分钟到4小时的多级别笔分析
- **状态管理**: 完整的交易状态持久化和恢复机制
- **风险控制**: 完善的止损、止盈、仓位管理
- **高可用**: Redis+MySQL双层存储，支持高并发
- **监控告警**: 实时健康监控和异常告警
- **容器化部署**: Docker一键部署，支持生产环境

## 🏗️ 系统架构

```
数据源 → 缠论分析 → 交易引擎 → 风险管理
   ↓         ↓         ↓         ↓
存储系统 ← 状态管理 ← 健康监控 ← 重试管理
   ↓
配置管理 ← 主启动系统 ← 信号处理
```

### 核心组件

- **数据源管理**: 支持Binance等主流交易所
- **缠论分析器**: 多级别分型、笔、线段、中枢识别
- **交易引擎**: 自动化交易执行
- **风险管理**: 止损、止盈、仓位管理
- **状态管理**: 交易状态持久化和恢复
- **存储系统**: Redis+MySQL双层存储
- **健康监控**: 系统健康状态监控
- **重试管理**: 智能重试和错误处理

## 🚀 快速开始

### 环境要求

- Python 3.11+
- Docker & Docker Compose
- 8GB+ 内存
- 10GB+ 磁盘空间

### 安装部署

1. **克隆项目**
```bash
git clone https://github.com/yourusername/chanluan-trading.git
cd chanluan-trading
```

2. **安装依赖**
```bash
pip install -r requirements.txt
```

3. **启动存储服务**
```bash
docker-compose up -d
```

4. **配置环境变量**
```bash
export BINANCE_API_KEY=your_api_key
export BINANCE_SECRET=your_secret
```

5. **启动交易系统**
```bash
python main.py
```

### 管理界面

- **phpMyAdmin**: http://localhost:8082 (MySQL管理)
- **Redis Commander**: http://localhost:8081 (Redis管理)
- **系统Web界面**: http://localhost:8080 (交易系统)

## 📊 功能特性

### 缠论分析
- ✅ 分型识别: 顶分型、底分型自动识别
- ✅ 笔识别: 多级别笔的自动识别
- ✅ 线段识别: 线段的自动识别和确认
- ✅ 中枢识别: 中枢的自动识别和分析
- ✅ 背驰分析: 背驰信号的识别
- ✅ 买卖点: 一类、二类买卖点识别

### 交易功能
- ✅ 自动化交易: 基于缠论信号的自动交易
- ✅ 风险管理: 止损、止盈、仓位管理
- ✅ 状态管理: 交易状态的持久化和恢复
- ✅ 多币种支持: BTC/ETH等主流币种
- ✅ 多时间周期: 1分钟到4小时多级别分析

### 系统特性
- ✅ 高可用: Redis+MySQL双层存储
- ✅ 高性能: 支持高并发访问
- ✅ 监控告警: 实时系统监控
- ✅ 错误处理: 智能重试和异常处理
- ✅ 容器化: Docker一键部署

## 📁 项目结构

```
chanluan-trading/
├── src/                    # 源代码
│   ├── core/              # 核心模块
│   ├── analysis/          # 缠论分析
│   ├── trading/           # 交易模块
│   ├── storage/           # 存储模块
│   └── web/               # Web界面
├── config/                 # 配置文件
├── tests/                  # 测试文件
├── docs/                   # 文档
├── scripts/                # 脚本文件
├── main.py                 # 主程序
├── docker-compose.yml      # Docker编排
├── Dockerfile             # Docker镜像
└── requirements.txt       # 依赖包
```

## 🔧 配置说明

### 交易配置 (config/trading_config.yml)

```yaml
trading:
  symbols: ["BTC/USDT", "ETH/USDT"]
  timeframe: "1h"
  mode: "live"  # live, paper, backtest
  
  risk:
    max_position_size: 0.1      # 最大仓位比例
    stop_loss: 0.02             # 止损比例
    take_profit: 0.04           # 止盈比例
    max_daily_loss: 0.05        # 最大日亏损
```

### 存储配置 (config/storage_config.py)

```python
# MySQL配置
MYSQL_CONFIG = {
    "host": "localhost",
    "port": 3306,
    "user": "chanluan",
    "password": "chanluan123",
    "database": "chanluan_trading"
}

# Redis配置
REDIS_CONFIG = {
    "host": "localhost",
    "port": 6379,
    "db": 0
}
```

## 📈 性能指标

### 预期性能
- **写入性能**: 10,000 TPS
- **读取性能**: 50,000 QPS
- **响应时间**: < 10ms (缓存), < 100ms (数据库)
- **并发连接**: 支持1000+并发连接

### 存储容量
- **K线数据**: 约1GB/年 (1分钟级别)
- **分析数据**: 约500MB/年
- **缓存数据**: 约100MB (实时数据)

## 🛡️ 安全特性

- **数据加密**: 敏感数据加密存储
- **访问控制**: API密钥安全管理
- **备份恢复**: 自动备份和恢复机制
- **审计日志**: 完整的操作日志记录
- **错误处理**: 健壮的错误处理机制

## 📚 文档

- [系统改进计划](docs/系统改进计划.md)
- [存储架构设计](docs/存储架构设计.md)
- [系统改进实施总结](docs/系统改进实施总结.md)
- [存储系统性能优化报告](docs/存储系统性能优化报告.md)
- [测试总结报告](测试总结报告.md)

## 🧪 测试

### 运行测试

```bash
# 基础系统测试
python tests/test_system_basic.py

# Docker部署测试
python tests/test_docker_basic.py

# 主程序测试
python test_main_simple.py
```

### 测试结果
- **基础系统测试**: 8/8 通过 (100%)
- **Docker部署测试**: 9/9 通过 (100%)
- **主程序测试**: 7/7 通过 (100%)

## 🤝 贡献指南

1. Fork 项目
2. 创建特性分支 (`git checkout -b feature/AmazingFeature`)
3. 提交更改 (`git commit -m 'Add some AmazingFeature'`)
4. 推送到分支 (`git push origin feature/AmazingFeature`)
5. 打开 Pull Request

## 📄 许可证

本项目采用 MIT 许可证 - 查看 [LICENSE](LICENSE) 文件了解详情

## ⚠️ 免责声明

本项目仅供学习和研究使用，不构成投资建议。数字货币交易存在风险，请谨慎投资。

## 📞 联系方式

- 项目链接: [https://github.com/yourusername/chanluan-trading](https://github.com/yourusername/chanluan-trading)
- 问题反馈: [Issues](https://github.com/yourusername/chanluan-trading/issues)

---

**🎉 基于缠论理论的数字货币量化交易系统！**
