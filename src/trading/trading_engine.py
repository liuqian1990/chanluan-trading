"""
交易引擎模块
实现基于缠论的交易策略和订单管理 (已集成)
"""
import asyncio
import logging
from typing import List, Dict, Optional, Tuple
from datetime import datetime, timedelta
from dataclasses import dataclass
from enum import Enum
import ccxt.async_support as ccxt # 使用ccxt的异步支持
import pandas as pd
import numpy as np

from core.models import *
from analysis.chan_analysis import ChanAnalyzer
from core.config import config
from core.data_feed import DataManager
from trading.risk_manager import RiskManager

logger = logging.getLogger(__name__)

# ... (Order Enums and Dataclasses remain the same) ...
class OrderStatus(Enum):
    OPEN = "open"
    CLOSED = "closed"
    CANCELED = "canceled"

class OrderType(Enum):
    MARKET = "market"
    LIMIT = "limit"

class OrderSide(Enum):
    BUY = "buy"
    SELL = "sell"

@dataclass
class Order:
    id: str
    symbol: str
    side: OrderSide
    type: OrderType
    amount: float
    price: Optional[float]
    status: OrderStatus
    timestamp: datetime

@dataclass
class Position:
    symbol: str
    side: str  # "long" or "short"
    size: float
    entry_price: float
    current_price: float = 0.0
    unrealized_pnl: float = 0.0
    stop_loss: Optional[float] = None
    take_profit: Optional[float] = None
    entry_time: Optional[datetime] = None

class TradingStrategy:
    """交易策略基类"""
    def __init__(self, name: str):
        self.name = name
    
    def should_open_position(self, market_data: MarketStructure, signals: List[TradingSignal], current_position: Optional[Position]) -> Tuple[bool, Optional[TradingSignal]]:
        raise NotImplementedError
    
    def should_close_position(self, position: Position, market_data: MarketStructure, signals: List[TradingSignal]) -> bool:
        raise NotImplementedError

class ChanTradingStrategy(TradingStrategy):
    """基于缠论的交易策略"""
    def __init__(self):
        super().__init__("Chan Trading Strategy")

    def should_open_position(self, market_data: MarketStructure, signals: List[TradingSignal], current_position: Optional[Position]) -> Tuple[bool, Optional[TradingSignal]]:
        """基于缠论信号判断是否开仓"""
        if current_position: # 如果已有仓位，不开新仓
            return False, None
        if not signals:
            return False, None

        best_signal = signals[-1] # 使用最新的信号
        
        # 检查信号强度
        if best_signal.confidence < 0.5:
            return False, None
        
        # 检查趋势一致性
        if best_signal.signal_type == SignalType.BUY and market_data.current_trend == TrendDirection.DOWN:
            return False, None
        if best_signal.signal_type == SignalType.SELL and market_data.current_trend == TrendDirection.UP:
            return False, None
            
        logger.info(f"Open signal detected: {best_signal.signal_type} for {market_data.symbol} at {best_signal.price}")
        return True, best_signal

    def should_close_position(self, position: Position, market_data: MarketStructure, signals: List[TradingSignal]) -> bool:
        """基于缠論信号判断是否平仓"""
        # 检查止损
        if position.side == "long" and position.current_price <= position.stop_loss:
            logger.info(f"Stop loss triggered for {position.symbol} at {position.current_price}")
            return True
        if position.side == "short" and position.current_price >= position.stop_loss:
            logger.info(f"Stop loss triggered for {position.symbol} at {position.current_price}")
            return True

        # 检查止盈
        if position.side == "long" and position.current_price >= position.take_profit:
            logger.info(f"Take profit triggered for {position.symbol} at {position.current_price}")
            return True
        if position.side == "short" and position.current_price <= position.take_profit:
            logger.info(f"Take profit triggered for {position.symbol} at {position.current_price}")
            return True

        # 检查反向信号
        if signals:
            last_signal = signals[-1]
            if position.side == "long" and last_signal.signal_type == SignalType.SELL:
                logger.info(f"Reverse signal detected for {position.symbol}. Closing long position.")
                return True
            if position.side == "short" and last_signal.signal_type == SignalType.BUY:
                logger.info(f"Reverse signal detected for {position.symbol}. Closing short position.")
                return True
        
        return False

class TradingEngine:
    """交易引擎 (已集成)"""
    
    def __init__(self, exchange_name: str, data_manager: DataManager, risk_manager: RiskManager, symbols: List[str], timeframe: str):
        self.exchange_name = exchange_name
        self.exchange = None
        self.data_manager = data_manager
        self.risk_manager = risk_manager
        self.symbols = symbols
        self.timeframe = timeframe
        
        self.strategies: Dict[str, TradingStrategy] = {}
        self.analyzers: Dict[str, ChanAnalyzer] = {}
        self.positions: Dict[str, Position] = {}
        self.orders: Dict[str, Order] = {}
        self.account_balance = 0.0
        self.is_running = False
        
        self._init_exchange()

    def _init_exchange(self):
        """初始化交易所连接"""
        try:
            exchange_config = config.exchanges.get(self.exchange_name)
            if not exchange_config:
                raise ValueError(f"Exchange {self.exchange_name} not configured")
            
            exchange_class = getattr(ccxt, exchange_config.name)
            self.exchange = exchange_class({
                'apiKey': exchange_config.api_key,
                'secret': exchange_config.secret,
                'options': {'defaultType': 'swap'},
                'enableRateLimit': True,
            })
            if exchange_config.sandbox:
                self.exchange.set_sandbox_mode(True)
            logger.info(f"Initialized {self.exchange_name} exchange in {'sandbox' if exchange_config.sandbox else 'production'} mode.")
        except Exception as e:
            logger.error(f"Failed to initialize exchange: {e}", exc_info=True)
            raise

    def add_strategy(self, symbol: str, strategy: TradingStrategy):
        """为指定交易对添加策略"""
        self.strategies[symbol] = strategy
        self.analyzers[symbol] = ChanAnalyzer(symbol, self.timeframe)
        logger.info(f"Added strategy '{strategy.name}' for {symbol}")

    async def _initialize_analyzers(self):
        """使用历史数据初始化分析器"""
        logger.info("Initializing analyzers with historical data...")
        for symbol in self.symbols:
            data_feed = self.data_manager.get_data_feed(symbol, self.timeframe)
            if data_feed:
                # 获取500根K线来初始化
                hist_klines = await data_feed.get_historical_data(limit=500)
                if hist_klines:
                    self.analyzers[symbol].add_klines(hist_klines)
                else:
                    logger.warning(f"Could not fetch historical data for {symbol} to initialize analyzer.")
            # 为数据源设置回调，连接到引擎
            data_feed.add_callback(self.on_kline)

    async def start(self):
        """启动交易引擎"""
        await self._initialize_analyzers()
        self.is_running = True
        logger.info("Trading engine started")
        # 主循环现在由数据回调驱动，这里可以执行定期任务
        asyncio.create_task(self._periodic_tasks())

    async def stop(self):
        """停止交易引擎"""
        self.is_running = False
        await self.exchange.close()
        logger.info("Trading engine stopped")

    async def on_kline(self, kline: Kline):
        """数据回调函数，交易循环的入口"""
        if not self.is_running:
            return
        
        symbol = kline.symbol
        analyzer = self.analyzers.get(symbol)
        strategy = self.strategies.get(symbol)

        if not analyzer or not strategy:
            return

        # 1. 更新分析器
        analyzer.add_kline(kline)
        
        # 2. 获取最新市场状态和信号
        market_data = analyzer.get_market_structure()
        signals = analyzer.get_trading_signals()
        
        # 3. 更新持仓价格
        await self._update_single_position(symbol)
        
        # 4. 策略决策
        position = self.positions.get(symbol)
        
        # 决策平仓
        if position:
            if strategy.should_close_position(position, market_data, signals):
                await self._close_position(position)
        # 决策开仓
        else:
            should_open, signal = strategy.should_open_position(market_data, signals, position)
            if should_open and signal:
                await self._open_position(signal)

    async def _open_position(self, signal: TradingSignal):
        """开仓"""
        await self._update_account_balance()
        
        # 仓位大小计算
        size = self.risk_manager.calculate_position_size(signal, self.account_balance, self.positions)
        side = "long" if signal.signal_type == SignalType.BUY else "short"
        
        # 止损止盈计算
        sl_price = self.risk_manager.calculate_stop_loss(signal.price, side)
        tp_price = self.risk_manager.calculate_take_profit(signal.price, side)

        try:
            logger.info(f"Attempting to open {side} position for {signal.symbol} of size {size} at price {signal.price}")
            # 使用市价单开仓以确保成交
            order_data = await self.exchange.create_order(signal.symbol, 'market', side, size)
            
            # 更新本地持仓记录
            self.positions[signal.symbol] = Position(
                symbol=signal.symbol, side=side, size=order_data['amount'],
                entry_price=order_data['price'], stop_loss=sl_price, take_profit=tp_price,
                entry_time=datetime.now()
            )
            logger.info(f"Successfully opened position: {self.positions[signal.symbol]}")
        except Exception as e:
            logger.error(f"Failed to open position for {signal.symbol}: {e}", exc_info=True)

    async def _close_position(self, position: Position):
        """平仓"""
        side = "sell" if position.side == "long" else "buy"
        try:
            logger.info(f"Attempting to close {position.side} position for {position.symbol} of size {position.size}")
            # 使用市价单平仓
            await self.exchange.create_order(position.symbol, 'market', side, position.size)
            del self.positions[position.symbol]
            logger.info(f"Successfully closed position for {position.symbol}")
        except Exception as e:
            logger.error(f"Failed to close position for {position.symbol}: {e}", exc_info=True)

    async def _update_account_balance(self):
        """更新账户余额"""
        try:
            balance = await self.exchange.fetch_balance()
            self.account_balance = balance.get('USDT', {}).get('total', 0.0)
        except Exception as e:
            logger.error(f"Failed to update account balance: {e}")

    async def _update_single_position(self, symbol: str):
        """更新单个持仓的当前价格和盈亏"""
        if symbol in self.positions:
            try:
                ticker = await self.exchange.fetch_ticker(symbol)
                position = self.positions[symbol]
                position.current_price = ticker['last']
                pnl_multiplier = 1 if position.side == 'long' else -1
                position.unrealized_pnl = (position.current_price - position.entry_price) * position.size * pnl_multiplier
            except Exception as e:
                logger.error(f"Failed to update position price for {symbol}: {e}")

    async def _periodic_tasks(self):
        """运行定期任务，如更新所有持仓信息"""
        while self.is_running:
            await asyncio.sleep(30) # 每30秒执行一次
            try:
                await self._update_account_balance()
                logger.info(f"Account Balance: {self.account_balance:.2f} USDT")
                logger.info(f"Current Positions: {self.positions}")
            except Exception as e:
                logger.error(f"Error in periodic tasks: {e}")
