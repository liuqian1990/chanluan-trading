"""
数字货币交易系统配置文件
"""
import os
from dataclasses import dataclass
from typing import Dict, List, Optional
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()

@dataclass
class ExchangeConfig:
    """交易所配置"""
    name: str
    api_key: str
    secret: str
    sandbox: bool = True
    rate_limit: int = 1200  # 每分钟请求限制

@dataclass
class TradingConfig:
    """交易配置"""
    symbol: str = "BTC/USDT"
    timeframe: str = "1m"
    initial_balance: float = 10000.0
    max_position_size: float = 0.1  # 最大仓位比例
    stop_loss_pct: float = 0.02  # 止损百分比
    take_profit_pct: float = 0.04  # 止盈百分比
    min_trade_amount: float = 10.0  # 最小交易金额

@dataclass
class ChanConfig:
    """缠论配置"""
    min_swing_pct: float = 0.001  # 最小摆动百分比
    max_swing_pct: float = 0.1    # 最大摆动百分比
    divergence_threshold: float = 0.8  # 背驰阈值
    trend_strength_threshold: float = 0.6  # 趋势强度阈值

@dataclass
class SystemConfig:
    """系统配置"""
    log_level: str = "INFO"
    data_dir: str = "data"
    log_dir: str = "logs"
    backup_dir: str = "backup"
    max_log_files: int = 10
    enable_web_interface: bool = True
    web_port: int = 8080

class Config:
    """主配置类"""
    
    def __init__(self):
        # 交易所配置
        self.exchanges = {
            "binance": ExchangeConfig(
                name="binance",
                api_key=os.getenv("BINANCE_API_KEY", ""),
                secret=os.getenv("BINANCE_SECRET", ""),
                sandbox=True
            ),
            "okx": ExchangeConfig(
                name="okx",
                api_key=os.getenv("OKX_API_KEY", ""),
                secret=os.getenv("OKX_SECRET", ""),
                sandbox=True
            )
        }
        
        # 交易配置
        self.trading = TradingConfig()
        
        # 缠论配置
        self.chan = ChanConfig()
        
        # 系统配置
        self.system = SystemConfig()
        
        # 支持的交易对 - 专注于BTC和ETH
        self.supported_symbols = [
            "BTC/USDT", "ETH/USDT"
        ]
        
        # 支持的时间周期 - 优化为常用周期
        self.supported_timeframes = [
            "1m", "5m", "15m", "1h", "4h"
        ]
        
        # 缠论级别配置
        self.chan_levels = {
            "1m": {"min_swing": 0.0005, "trend_threshold": 0.002},
            "5m": {"min_swing": 0.001, "trend_threshold": 0.005},
            "15m": {"min_swing": 0.002, "trend_threshold": 0.01},
            "30m": {"min_swing": 0.003, "trend_threshold": 0.015},
            "1h": {"min_swing": 0.005, "trend_threshold": 0.02},
            "4h": {"min_swing": 0.01, "trend_threshold": 0.04},
            "1d": {"min_swing": 0.02, "trend_threshold": 0.08}
        }

# 全局配置实例
config = Config()
