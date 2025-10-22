"""
风险管理模块
实现资金管理、风险控制和止损止盈策略
"""
import logging
from typing import Dict, List, Optional, Tuple
from datetime import datetime, timedelta
from dataclasses import dataclass
from enum import Enum
import numpy as np
import pandas as pd

from core.models import *
from core.config import config

logger = logging.getLogger(__name__)

class RiskLevel(Enum):
    """风险等级枚举"""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"

@dataclass
class RiskMetrics:
    """风险指标模型"""
    var_95: float  # 95% VaR
    var_99: float  # 99% VaR
    max_drawdown: float  # 最大回撤
    sharpe_ratio: float  # 夏普比率
    calmar_ratio: float  # 卡尔玛比率
    sortino_ratio: float  # 索提诺比率
    beta: float  # 贝塔系数
    correlation: float  # 相关性

@dataclass
class RiskLimit:
    """风险限制模型"""
    max_position_size: float  # 最大仓位大小
    max_daily_loss: float  # 每日最大亏损
    max_drawdown: float  # 最大回撤限制
    max_correlation: float  # 最大相关性
    max_var: float  # 最大VaR
    max_leverage: float  # 最大杠杆

class RiskManager:
    """风险管理器"""
    
    def __init__(self):
        self.risk_limits = self._init_risk_limits()
        self.risk_metrics = RiskMetrics(0, 0, 0, 0, 0, 0, 0, 0)
        self.daily_pnl = 0.0
        self.total_pnl = 0.0
        self.max_balance = 0.0
        self.risk_level = RiskLevel.LOW
        
    def _init_risk_limits(self) -> RiskLimit:
        """初始化风险限制"""
        return RiskLimit(
            max_position_size=config.trading.max_position_size,
            max_daily_loss=config.trading.initial_balance * 0.05,  # 5%最大日亏损
            max_drawdown=config.trading.initial_balance * 0.15,    # 15%最大回撤
            max_correlation=0.8,  # 最大相关性
            max_var=config.trading.initial_balance * 0.02,  # 2%最大VaR
            max_leverage=1.0  # 最大杠杆
        )
    
    def calculate_position_size(self, signal: TradingSignal, account_balance: float, 
                              current_positions: Dict[str, Position]) -> float:
        """计算仓位大小"""
        # 基础仓位大小
        base_size = account_balance * self.risk_limits.max_position_size
        
        # 根据信号强度调整
        confidence_multiplier = signal.confidence
        adjusted_size = base_size * confidence_multiplier
        
        # 根据当前持仓调整
        total_exposure = sum(pos.size * pos.entry_price for pos in current_positions.values())
        available_balance = account_balance - total_exposure
        
        # 确保不超过可用余额
        max_size = available_balance / signal.price
        final_size = min(adjusted_size, max_size)
        
        # 应用最小交易金额限制
        min_size = config.trading.min_trade_amount / signal.price
        final_size = max(final_size, min_size)
        
        return final_size
    
    def calculate_stop_loss(self, entry_price: float, side: str, volatility: float = 0.02) -> float:
        """计算止损价格"""
        if side == "long":
            # 多头止损：入场价 - 波动率 * 入场价
            stop_loss = entry_price * (1 - volatility)
        else:
            # 空头止损：入场价 + 波动率 * 入场价
            stop_loss = entry_price * (1 + volatility)
        
        return stop_loss
    
    def calculate_take_profit(self, entry_price: float, side: str, risk_reward_ratio: float = 2.0) -> float:
        """计算止盈价格"""
        if side == "long":
            # 多头止盈：入场价 + 风险回报比 * 风险
            take_profit = entry_price * (1 + risk_reward_ratio * 0.02)
        else:
            # 空头止盈：入场价 - 风险回报比 * 风险
            take_profit = entry_price * (1 - risk_reward_ratio * 0.02)
        
        return take_profit
    
    def check_risk_limits(self, new_position: Position, current_positions: Dict[str, Position], 
                         account_balance: float) -> Tuple[bool, str]:
        """检查风险限制"""
        # 检查仓位大小限制
        if new_position.size > account_balance * self.risk_limits.max_position_size:
            return False, "Position size exceeds maximum limit"
        
        # 检查总暴露限制
        total_exposure = sum(pos.size * pos.entry_price for pos in current_positions.values())
        total_exposure += new_position.size * new_position.entry_price
        
        if total_exposure > account_balance * 0.8:  # 80%最大暴露
            return False, "Total exposure exceeds limit"
        
        # 检查相关性限制
        if self._check_correlation_limit(new_position, current_positions):
            return False, "Correlation limit exceeded"
        
        # 检查VaR限制
        if self._check_var_limit(new_position, current_positions, account_balance):
            return False, "VaR limit exceeded"
        
        return True, "Risk limits OK"
    
    def _check_correlation_limit(self, new_position: Position, current_positions: Dict[str, Position]) -> bool:
        """检查相关性限制"""
        # 简化实现：检查是否有相同方向的持仓
        same_side_positions = [pos for pos in current_positions.values() 
                              if pos.side == new_position.side]
        
        return len(same_side_positions) >= 3  # 最多3个同方向持仓
    
    def _check_var_limit(self, new_position: Position, current_positions: Dict[str, Position], 
                        account_balance: float) -> bool:
        """检查VaR限制"""
        # 简化实现：基于历史波动率计算VaR
        estimated_var = new_position.size * new_position.entry_price * 0.02  # 2% VaR
        
        return estimated_var > self.risk_limits.max_var
    
    def update_risk_metrics(self, trades: List[Trade], positions: Dict[str, Position]):
        """更新风险指标"""
        if not trades:
            return
        
        # 计算PnL序列
        pnl_series = [trade.pnl for trade in trades]
        
        if len(pnl_series) < 10:  # 需要足够的数据
            return
        
        # 计算VaR
        self.risk_metrics.var_95 = np.percentile(pnl_series, 5)
        self.risk_metrics.var_99 = np.percentile(pnl_series, 1)
        
        # 计算最大回撤
        cumulative_pnl = np.cumsum(pnl_series)
        running_max = np.maximum.accumulate(cumulative_pnl)
        drawdown = cumulative_pnl - running_max
        self.risk_metrics.max_drawdown = abs(np.min(drawdown))
        
        # 计算夏普比率
        if len(pnl_series) > 1:
            mean_pnl = np.mean(pnl_series)
            std_pnl = np.std(pnl_series)
            self.risk_metrics.sharpe_ratio = mean_pnl / std_pnl if std_pnl > 0 else 0
        
        # 更新风险等级
        self._update_risk_level()
    
    def _update_risk_level(self):
        """更新风险等级"""
        if self.risk_metrics.max_drawdown > config.trading.initial_balance * 0.1:
            self.risk_level = RiskLevel.CRITICAL
        elif self.risk_metrics.max_drawdown > config.trading.initial_balance * 0.05:
            self.risk_level = RiskLevel.HIGH
        elif self.risk_metrics.max_drawdown > config.trading.initial_balance * 0.02:
            self.risk_level = RiskLevel.MEDIUM
        else:
            self.risk_level = RiskLevel.LOW
    
    def should_stop_trading(self) -> Tuple[bool, str]:
        """判断是否应该停止交易"""
        # 检查每日亏损限制
        if self.daily_pnl < -self.risk_limits.max_daily_loss:
            return True, "Daily loss limit exceeded"
        
        # 检查最大回撤限制
        if self.risk_metrics.max_drawdown > self.risk_limits.max_drawdown:
            return True, "Maximum drawdown exceeded"
        
        # 检查风险等级
        if self.risk_level == RiskLevel.CRITICAL:
            return True, "Critical risk level reached"
        
        return False, "Trading allowed"
    
    def get_risk_report(self) -> Dict:
        """获取风险报告"""
        return {
            "risk_level": self.risk_level.value,
            "daily_pnl": self.daily_pnl,
            "total_pnl": self.total_pnl,
            "max_drawdown": self.risk_metrics.max_drawdown,
            "var_95": self.risk_metrics.var_95,
            "var_99": self.risk_metrics.var_99,
            "sharpe_ratio": self.risk_metrics.sharpe_ratio,
            "risk_limits": {
                "max_position_size": self.risk_limits.max_position_size,
                "max_daily_loss": self.risk_limits.max_daily_loss,
                "max_drawdown": self.risk_limits.max_drawdown,
                "max_var": self.risk_limits.max_var
            }
        }
    
    def reset_daily_metrics(self):
        """重置每日指标"""
        self.daily_pnl = 0.0
    
    def update_daily_pnl(self, pnl: float):
        """更新每日PnL"""
        self.daily_pnl += pnl
        self.total_pnl += pnl
        
        # 更新最大余额
        if self.total_pnl > 0:
            self.max_balance = max(self.max_balance, self.total_pnl)

class PortfolioManager:
    """投资组合管理器"""
    
    def __init__(self, risk_manager: RiskManager):
        self.risk_manager = risk_manager
        self.positions: Dict[str, Position] = {}
        self.target_allocation: Dict[str, float] = {}
        self.rebalance_threshold = 0.05  # 5%再平衡阈值
    
    def add_position(self, position: Position):
        """添加持仓"""
        self.positions[position.symbol] = position
    
    def remove_position(self, symbol: str):
        """移除持仓"""
        if symbol in self.positions:
            del self.positions[symbol]
    
    def calculate_portfolio_metrics(self) -> Dict:
        """计算投资组合指标"""
        if not self.positions:
            return {}
        
        total_value = sum(pos.size * pos.current_price for pos in self.positions.values())
        total_pnl = sum(pos.unrealized_pnl for pos in self.positions.values())
        
        # 计算各资产权重
        weights = {}
        for symbol, pos in self.positions.items():
            weights[symbol] = (pos.size * pos.current_price) / total_value
        
        return {
            "total_value": total_value,
            "total_pnl": total_pnl,
            "weights": weights,
            "position_count": len(self.positions)
        }
    
    def should_rebalance(self) -> bool:
        """判断是否需要再平衡"""
        if not self.target_allocation:
            return False
        
        current_metrics = self.calculate_portfolio_metrics()
        current_weights = current_metrics.get("weights", {})
        
        # 检查是否偏离目标配置
        for symbol, target_weight in self.target_allocation.items():
            current_weight = current_weights.get(symbol, 0)
            if abs(current_weight - target_weight) > self.rebalance_threshold:
                return True
        
        return False
    
    def get_rebalance_orders(self) -> List[Dict]:
        """获取再平衡订单"""
        if not self.should_rebalance():
            return []
        
        orders = []
        current_metrics = self.calculate_portfolio_metrics()
        total_value = current_metrics["total_value"]
        current_weights = current_metrics["weights"]
        
        for symbol, target_weight in self.target_allocation.items():
            current_weight = current_weights.get(symbol, 0)
            weight_diff = target_weight - current_weight
            
            if abs(weight_diff) > self.rebalance_threshold:
                target_value = total_value * target_weight
                current_value = total_value * current_weight
                value_diff = target_value - current_value
                
                if value_diff > 0:
                    # 需要买入
                    orders.append({
                        "symbol": symbol,
                        "side": "buy",
                        "amount": value_diff,
                        "type": "rebalance"
                    })
                else:
                    # 需要卖出
                    orders.append({
                        "symbol": symbol,
                        "side": "sell",
                        "amount": abs(value_diff),
                        "type": "rebalance"
                    })
        
        return orders
