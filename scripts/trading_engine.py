"""
交易引擎模块
实现基于缠论的交易策略和订单管理
"""
import asyncio
import logging
from typing import List, Dict, Optional, Tuple
from datetime import datetime, timedelta
from dataclasses import dataclass
from enum import Enum
import ccxt
import pandas as pd
import numpy as np

from models import *
from chan_analysis import ChanAnalyzer
from config import config

logger = logging.getLogger(__name__)

class OrderStatus(Enum):
    """订单状态枚举"""
    PENDING = "pending"
    FILLED = "filled"
    CANCELLED = "cancelled"
    REJECTED = "rejected"

class OrderType(Enum):
    """订单类型枚举"""
    MARKET = "market"
    LIMIT = "limit"
    STOP = "stop"
    STOP_LIMIT = "stop_limit"

class OrderSide(Enum):
    """订单方向枚举"""
    BUY = "buy"
    SELL = "sell"

@dataclass
class Order:
    """订单模型"""
    id: str
    symbol: str
    side: OrderSide
    type: OrderType
    amount: float
    price: Optional[float]
    status: OrderStatus
    timestamp: datetime
    filled_amount: float = 0.0
    filled_price: Optional[float] = None
    stop_price: Optional[float] = None
    time_in_force: str = "GTC"  # Good Till Cancelled

@dataclass
class Position:
    """持仓模型"""
    symbol: str
    side: str  # "long" 或 "short"
    size: float
    entry_price: float
    current_price: float
    unrealized_pnl: float
    stop_loss: Optional[float] = None
    take_profit: Optional[float] = None
    entry_time: Optional[datetime] = None

class TradingStrategy:
    """交易策略基类"""
    
    def __init__(self, name: str):
        self.name = name
        self.enabled = True
        self.risk_params = {
            'max_position_size': 0.1,  # 最大仓位比例
            'stop_loss_pct': 0.02,     # 止损百分比
            'take_profit_pct': 0.04,   # 止盈百分比
            'max_daily_trades': 10     # 每日最大交易次数
        }
    
    def should_open_position(self, market_data: MarketStructure, signals: List[TradingSignal]) -> Tuple[bool, Optional[TradingSignal]]:
        """判断是否应该开仓"""
        raise NotImplementedError
    
    def should_close_position(self, position: Position, market_data: MarketStructure, signals: List[TradingSignal]) -> bool:
        """判断是否应该平仓"""
        raise NotImplementedError
    
    def calculate_position_size(self, account_balance: float, signal: TradingSignal) -> float:
        """计算仓位大小"""
        max_size = account_balance * self.risk_params['max_position_size']
        return min(max_size, signal.price * 0.1)  # 简化计算

class ChanTradingStrategy(TradingStrategy):
    """基于缠论的交易策略"""
    
    def __init__(self):
        super().__init__("Chan Trading Strategy")
        self.chan_analyzer = None
        self.last_signal_time = None
        self.daily_trade_count = 0
        self.last_trade_date = None
    
    def set_chan_analyzer(self, analyzer: ChanAnalyzer):
        """设置缠论分析器"""
        self.chan_analyzer = analyzer
    
    def should_open_position(self, market_data: MarketStructure, signals: List[TradingSignal]) -> Tuple[bool, Optional[TradingSignal]]:
        """基于缠论信号判断是否开仓"""
        if not signals:
            return False, None
        
        # 检查每日交易限制
        current_date = datetime.now().date()
        if self.last_trade_date != current_date:
            self.daily_trade_count = 0
            self.last_trade_date = current_date
        
        if self.daily_trade_count >= self.risk_params['max_daily_trades']:
            return False, None
        
        # 选择最佳信号
        best_signal = self._select_best_signal(signals)
        if not best_signal:
            return False, None
        
        # 检查信号强度
        if best_signal.confidence < 0.6:  # 最低置信度要求
            return False, None
        
        # 检查趋势一致性
        if not self._check_trend_consistency(best_signal, market_data):
            return False, None
        
        return True, best_signal
    
    def should_close_position(self, position: Position, market_data: MarketStructure, signals: List[TradingSignal]) -> bool:
        """基于缠论信号判断是否平仓"""
        # 检查止损
        if self._check_stop_loss(position):
            return True
        
        # 检查止盈
        if self._check_take_profit(position):
            return True
        
        # 检查反向信号
        if self._check_reverse_signal(position, signals):
            return True
        
        # 检查趋势变化
        if self._check_trend_change(position, market_data):
            return True
        
        return False
    
    def _select_best_signal(self, signals: List[TradingSignal]) -> Optional[TradingSignal]:
        """选择最佳信号"""
        if not signals:
            return None
        
        # 按置信度排序
        sorted_signals = sorted(signals, key=lambda x: x.confidence, reverse=True)
        
        # 选择置信度最高的信号
        return sorted_signals[0]
    
    def _check_trend_consistency(self, signal: TradingSignal, market_data: MarketStructure) -> bool:
        """检查趋势一致性"""
        if signal.signal_type == SignalType.BUY:
            return market_data.current_trend in [TrendDirection.UP, TrendDirection.SIDEWAYS]
        elif signal.signal_type == SignalType.SELL:
            return market_data.current_trend in [TrendDirection.DOWN, TrendDirection.SIDEWAYS]
        
        return False
    
    def _check_stop_loss(self, position: Position) -> bool:
        """检查止损条件"""
        if not position.stop_loss:
            return False
        
        if position.side == "long":
            return position.current_price <= position.stop_loss
        else:
            return position.current_price >= position.stop_loss
    
    def _check_take_profit(self, position: Position) -> bool:
        """检查止盈条件"""
        if not position.take_profit:
            return False
        
        if position.side == "long":
            return position.current_price >= position.take_profit
        else:
            return position.current_price <= position.take_profit
    
    def _check_reverse_signal(self, position: Position, signals: List[TradingSignal]) -> bool:
        """检查反向信号"""
        for signal in signals:
            if position.side == "long" and signal.signal_type == SignalType.SELL:
                return True
            elif position.side == "short" and signal.signal_type == SignalType.BUY:
                return True
        
        return False
    
    def _check_trend_change(self, position: Position, market_data: MarketStructure) -> bool:
        """检查趋势变化"""
        if position.side == "long" and market_data.current_trend == TrendDirection.DOWN:
            return True
        elif position.side == "short" and market_data.current_trend == TrendDirection.UP:
            return True
        
        return False

class TradingEngine:
    """交易引擎"""
    
    def __init__(self, exchange_name: str = "binance"):
        self.exchange_name = exchange_name
        self.exchange = None
        self.strategies: List[TradingStrategy] = []
        self.positions: Dict[str, Position] = {}
        self.orders: Dict[str, Order] = {}
        self.account_balance = 0.0
        self.is_running = False
        
        # 初始化交易所
        self._init_exchange()
    
    def _init_exchange(self):
        """初始化交易所连接"""
        try:
            exchange_config = config.exchanges.get(self.exchange_name)
            if not exchange_config:
                raise ValueError(f"Exchange {self.exchange_name} not configured")
            
            # 创建交易所实例
            exchange_class = getattr(ccxt, exchange_config.name)
            self.exchange = exchange_class({
                'apiKey': exchange_config.api_key,
                'secret': exchange_config.secret,
                'sandbox': exchange_config.sandbox,
                'rateLimit': exchange_config.rate_limit,
                'enableRateLimit': True,
            })
            
            logger.info(f"Initialized {self.exchange_name} exchange")
            
        except Exception as e:
            logger.error(f"Failed to initialize exchange: {e}")
            raise
    
    def add_strategy(self, strategy: TradingStrategy):
        """添加交易策略"""
        self.strategies.append(strategy)
        logger.info(f"Added strategy: {strategy.name}")
    
    async def start(self):
        """启动交易引擎"""
        self.is_running = True
        logger.info("Trading engine started")
        
        # 启动主循环
        while self.is_running:
            try:
                await self._trading_loop()
                await asyncio.sleep(1)  # 1秒循环
            except Exception as e:
                logger.error(f"Trading loop error: {e}")
                await asyncio.sleep(5)  # 错误时等待5秒
    
    async def stop(self):
        """停止交易引擎"""
        self.is_running = False
        logger.info("Trading engine stopped")
    
    async def _trading_loop(self):
        """交易主循环"""
        # 更新账户余额
        await self._update_account_balance()
        
        # 更新持仓信息
        await self._update_positions()
        
        # 处理策略信号
        for strategy in self.strategies:
            if not strategy.enabled:
                continue
            
            try:
                await self._process_strategy(strategy)
            except Exception as e:
                logger.error(f"Strategy {strategy.name} error: {e}")
    
    async def _update_account_balance(self):
        """更新账户余额"""
        try:
            balance = await self.exchange.fetch_balance()
            self.account_balance = balance.get('USDT', {}).get('free', 0.0)
        except Exception as e:
            logger.error(f"Failed to update account balance: {e}")
    
    async def _update_positions(self):
        """更新持仓信息"""
        try:
            # 获取当前持仓
            positions = await self.exchange.fetch_positions()
            
            for pos_data in positions:
                if pos_data['contracts'] > 0:  # 有持仓
                    symbol = pos_data['symbol']
                    position = Position(
                        symbol=symbol,
                        side=pos_data['side'],
                        size=pos_data['contracts'],
                        entry_price=pos_data['entryPrice'],
                        current_price=pos_data['markPrice'],
                        unrealized_pnl=pos_data['unrealizedPnl'],
                        entry_time=datetime.fromtimestamp(pos_data['timestamp'] / 1000)
                    )
                    self.positions[symbol] = position
        except Exception as e:
            logger.error(f"Failed to update positions: {e}")
    
    async def _process_strategy(self, strategy: TradingStrategy):
        """处理策略信号"""
        # 这里需要获取市场数据和信号
        # 简化实现，实际应该从数据源获取
        market_data = None  # 需要实现
        signals = []  # 需要实现
        
        # 检查开仓信号
        should_open, signal = strategy.should_open_position(market_data, signals)
        if should_open and signal:
            await self._open_position(signal)
        
        # 检查平仓信号
        for symbol, position in self.positions.items():
            should_close = strategy.should_close_position(position, market_data, signals)
            if should_close:
                await self._close_position(position)
    
    async def _open_position(self, signal: TradingSignal):
        """开仓"""
        try:
            # 计算仓位大小
            position_size = self._calculate_position_size(signal)
            
            # 创建订单
            order = await self._create_order(
                symbol=signal.symbol,
                side=OrderSide.BUY if signal.signal_type == SignalType.BUY else OrderSide.SELL,
                amount=position_size,
                price=signal.price
            )
            
            if order:
                logger.info(f"Opened position: {order.symbol} {order.side} {order.amount}")
                
        except Exception as e:
            logger.error(f"Failed to open position: {e}")
    
    async def _close_position(self, position: Position):
        """平仓"""
        try:
            # 创建平仓订单
            order = await self._create_order(
                symbol=position.symbol,
                side=OrderSide.SELL if position.side == "long" else OrderSide.BUY,
                amount=position.size,
                price=position.current_price
            )
            
            if order:
                logger.info(f"Closed position: {position.symbol}")
                
        except Exception as e:
            logger.error(f"Failed to close position: {e}")
    
    async def _create_order(self, symbol: str, side: OrderSide, amount: float, price: float) -> Optional[Order]:
        """创建订单"""
        try:
            # 调用交易所API创建订单
            order_data = await self.exchange.create_order(
                symbol=symbol,
                type='limit',
                side=side.value,
                amount=amount,
                price=price
            )
            
            # 创建订单对象
            order = Order(
                id=order_data['id'],
                symbol=symbol,
                side=side,
                type=OrderType.LIMIT,
                amount=amount,
                price=price,
                status=OrderStatus.PENDING,
                timestamp=datetime.now()
            )
            
            self.orders[order.id] = order
            return order
            
        except Exception as e:
            logger.error(f"Failed to create order: {e}")
            return None
    
    def _calculate_position_size(self, signal: TradingSignal) -> float:
        """计算仓位大小"""
        # 基于账户余额和风险参数计算
        max_size = self.account_balance * config.trading.max_position_size
        return min(max_size, signal.price * 0.1)  # 简化计算
    
    async def get_performance_metrics(self) -> PerformanceMetrics:
        """获取性能指标"""
        # 这里需要实现性能指标计算
        # 简化实现
        return PerformanceMetrics(
            total_trades=0,
            winning_trades=0,
            losing_trades=0,
            win_rate=0.0,
            total_pnl=0.0,
            max_drawdown=0.0,
            sharpe_ratio=0.0,
            profit_factor=0.0,
            avg_trade_duration=0.0
        )
