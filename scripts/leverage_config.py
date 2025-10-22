"""
合约交易专用配置
针对合约交易优化的参数设置
"""
import os
from dataclasses import dataclass
from typing import Dict, List, Optional
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()

@dataclass
class FuturesConfig:
    """合约交易配置"""
    # 合约倍数设置
    max_leverage: float = 10.0  # 最大合约倍数
    default_leverage: float = 3.0  # 默认合约倍数
    leverage_levels: List[float] = None  # 合约等级
    
    # 风险控制
    max_position_ratio: float = 0.3  # 最大仓位比例（合约交易）
    stop_loss_pct: float = 0.01  # 止损百分比（1%）
    take_profit_pct: float = 0.02  # 止盈百分比（2%）
    liquidation_buffer: float = 0.05  # 强平缓冲（5%）
    
    # 资金管理
    initial_margin: float = 1000.0  # 初始保证金
    margin_ratio: float = 0.1  # 保证金比例
    maintenance_margin: float = 0.05  # 维持保证金比例
    
    # 交易参数
    min_trade_amount: float = 10.0  # 最小交易金额
    max_trade_amount: float = 10000.0  # 最大交易金额
    slippage_tolerance: float = 0.001  # 滑点容忍度（0.1%）
    
    # 缠论参数（合约交易优化）
    signal_threshold: float = 0.7  # 信号阈值（合约交易需要更高置信度）
    trend_strength_threshold: float = 0.8  # 趋势强度阈值
    divergence_threshold: float = 0.9  # 背驰阈值
    
    def __post_init__(self):
        if self.leverage_levels is None:
            self.leverage_levels = [1.0, 2.0, 3.0, 5.0, 10.0]

@dataclass
class FuturesRiskLimits:
    """合约交易风险限制"""
    max_daily_loss: float = 0.05  # 每日最大亏损（5%）
    max_drawdown: float = 0.15  # 最大回撤（15%）
    max_correlation: float = 0.6  # 最大相关性
    max_var: float = 0.02  # 最大VaR（2%）
    max_leverage_ratio: float = 0.8  # 最大杠杆使用率（80%）

@dataclass
class FuturesTradingPairs:
    """合约交易对配置"""
    # 主要交易对
    primary_pairs = ["BTC/USDT", "ETH/USDT"]
    
    # 合约交易对配置
    pair_configs = {
        "BTC/USDT": {
            "max_leverage": 10.0,
            "min_amount": 0.001,
            "tick_size": 0.01,
            "risk_level": "high"
        },
        "ETH/USDT": {
            "max_leverage": 10.0,
            "min_amount": 0.01,
            "tick_size": 0.01,
            "risk_level": "high"
        }
    }
    
    # 时间周期（合约交易需要更短周期）
    timeframes = ["1m", "3m", "5m", "15m", "1h"]
    
    # 缠论级别配置（合约交易优化）
    chan_levels = {
        "1m": {
            "min_swing": 0.0002,  # 更小的摆动阈值
            "trend_threshold": 0.001,
            "signal_weight": 0.3
        },
        "3m": {
            "min_swing": 0.0005,
            "trend_threshold": 0.002,
            "signal_weight": 0.4
        },
        "5m": {
            "min_swing": 0.001,
            "trend_threshold": 0.005,
            "signal_weight": 0.5
        },
        "15m": {
            "min_swing": 0.002,
            "trend_threshold": 0.01,
            "signal_weight": 0.6
        },
        "1h": {
            "min_swing": 0.005,
            "trend_threshold": 0.02,
            "signal_weight": 0.7
        }
    }

class FuturesTradingConfig:
    """合约交易主配置类"""
    
    def __init__(self):
        # 合约配置
        self.futures = FuturesConfig()
        
        # 风险限制
        self.risk_limits = FuturesRiskLimits()
        
        # 交易对配置
        self.pairs = FuturesTradingPairs()
        
        # 交易所配置
        self.exchanges = {
            "binance": {
                "name": "binance",
                "api_key": os.getenv("BINANCE_API_KEY", ""),
                "secret": os.getenv("BINANCE_SECRET", ""),
                "sandbox": True,  # 合约交易建议先在沙盒测试
                "rate_limit": 1200,
                "futures_support": True,
                "margin_support": True
            },
            "okx": {
                "name": "okx", 
                "api_key": os.getenv("OKX_API_KEY", ""),
                "secret": os.getenv("OKX_SECRET", ""),
                "sandbox": True,
                "rate_limit": 1200,
                "futures_support": True,
                "margin_support": True
            }
        }
        
        # 系统配置
        self.system = {
            "log_level": "INFO",
            "data_dir": "leverage_data",
            "log_dir": "leverage_logs", 
            "backup_dir": "leverage_backup",
            "enable_web_interface": True,
            "web_port": 8080,
            "enable_futures_ui": True
        }
    
    def get_leverage_for_pair(self, symbol: str) -> float:
        """获取交易对的推荐杠杆"""
        if symbol in self.pairs.pair_configs:
            return self.pairs.pair_configs[symbol]["max_leverage"]
        return self.leverage.default_leverage
    
    def get_risk_level(self, symbol: str) -> str:
        """获取交易对的风险等级"""
        if symbol in self.pairs.pair_configs:
            return self.pairs.pair_configs[symbol]["risk_level"]
        return "medium"
    
    def calculate_position_size(self, account_balance: float, leverage: float, 
                              risk_pct: float = 0.02) -> float:
        """计算合约交易仓位大小"""
        # 合约交易仓位计算
        available_margin = account_balance * self.futures.margin_ratio
        position_value = available_margin * leverage
        risk_amount = position_value * risk_pct
        
        return min(risk_amount, self.futures.max_trade_amount)
    
    def calculate_margin_requirement(self, position_size: float, leverage: float) -> float:
        """计算保证金需求"""
        return position_size / leverage
    
    def is_liquidation_risk(self, position_size: float, entry_price: float, 
                           current_price: float, leverage: float) -> bool:
        """检查强平风险"""
        if position_size == 0:
            return False
        
        # 计算价格变化百分比
        price_change_pct = abs(current_price - entry_price) / entry_price
        
        # 强平阈值 = 1 / 合约倍数
        liquidation_threshold = 1.0 / leverage
        
        return price_change_pct >= liquidation_threshold * (1 - self.futures.liquidation_buffer)

# 全局配置实例
futures_config = FuturesTradingConfig()
