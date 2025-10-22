"""
缠论数据模型定义
"""
from dataclasses import dataclass
from typing import List, Optional, Dict, Any
from enum import Enum
import pandas as pd
from datetime import datetime

class TrendDirection(Enum):
    """趋势方向枚举"""
    UP = "up"
    DOWN = "down"
    SIDEWAYS = "sideways"

class SignalType(Enum):
    """信号类型枚举"""
    BUY = "buy"
    SELL = "sell"
    HOLD = "hold"

class ChanLevel(Enum):
    """缠论级别枚举"""
    LEVEL_1M = "1m"
    LEVEL_5M = "5m"
    LEVEL_15M = "15m"
    LEVEL_30M = "30m"
    LEVEL_1H = "1h"
    LEVEL_4H = "4h"
    LEVEL_1D = "1d"

@dataclass
class Kline:
    """K线数据模型"""
    timestamp: datetime
    open: float
    high: float
    low: float
    close: float
    volume: float
    symbol: str
    timeframe: str
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'timestamp': self.timestamp,
            'open': self.open,
            'high': self.high,
            'low': self.low,
            'close': self.close,
            'volume': self.volume,
            'symbol': self.symbol,
            'timeframe': self.timeframe
        }

@dataclass
class StandardKline:
    """标准K线（处理包含关系后）"""
    timestamp: datetime
    open: float
    high: float
    low: float
    close: float
    volume: float
    symbol: str
    timeframe: str
    is_merged: bool = False  # 是否为合并后的K线

@dataclass
class Fractal:
    """分型数据模型"""
    timestamp: datetime
    price: float
    fractal_type: str  # "top" 或 "bottom"
    level: str
    strength: float  # 分型强度
    confirmed: bool = False  # 是否确认

@dataclass
class Stroke:
    """笔数据模型"""
    start_time: datetime
    end_time: datetime
    start_price: float
    end_price: float
    direction: TrendDirection
    level: str
    strength: float  # 笔的强度
    confirmed: bool = False

@dataclass
class Segment:
    """线段数据模型"""
    start_time: datetime
    end_time: datetime
    start_price: float
    end_price: float
    direction: TrendDirection
    level: str
    strokes: List[Stroke]  # 包含的笔
    confirmed: bool = False

@dataclass
class Center:
    """中枢数据模型"""
    start_time: datetime
    end_time: datetime
    high: float
    low: float
    level: str
    direction: TrendDirection
    segments: List[Segment]  # 构成中枢的线段
    strength: float  # 中枢强度
    confirmed: bool = False

@dataclass
class TradingSignal:
    """交易信号模型"""
    timestamp: datetime
    symbol: str
    signal_type: SignalType
    price: float
    level: str
    confidence: float  # 信号置信度
    reason: str  # 信号原因
    stop_loss: Optional[float] = None
    take_profit: Optional[float] = None

@dataclass
class Divergence:
    """背驰数据模型"""
    timestamp: datetime
    price: float
    indicator_value: float
    divergence_type: str  # "bullish" 或 "bearish"
    level: str
    strength: float  # 背驰强度
    confirmed: bool = False

@dataclass
class MarketStructure:
    """市场结构模型"""
    symbol: str
    timeframe: str
    current_trend: TrendDirection
    trend_strength: float
    support_levels: List[float]
    resistance_levels: List[float]
    centers: List[Center]
    segments: List[Segment]
    strokes: List[Stroke]
    fractals: List[Fractal]
    last_update: datetime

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

@dataclass
class Trade:
    """交易记录模型"""
    id: str
    symbol: str
    side: str
    size: float
    price: float
    timestamp: datetime
    fee: float
    pnl: float
    signal_id: Optional[str] = None

@dataclass
class PerformanceMetrics:
    """性能指标模型"""
    total_trades: int
    winning_trades: int
    losing_trades: int
    win_rate: float
    total_pnl: float
    max_drawdown: float
    sharpe_ratio: float
    profit_factor: float
    avg_trade_duration: float

class ChanDataFrame:
    """缠论数据框，扩展pandas DataFrame"""
    
    def __init__(self, data: pd.DataFrame):
        self.data = data
        self._validate_data()
    
    def _validate_data(self):
        """验证数据格式"""
        required_columns = ['timestamp', 'open', 'high', 'low', 'close', 'volume']
        for col in required_columns:
            if col not in self.data.columns:
                raise ValueError(f"Missing required column: {col}")
    
    def get_klines(self) -> List[Kline]:
        """获取K线列表"""
        klines = []
        for _, row in self.data.iterrows():
            kline = Kline(
                timestamp=row['timestamp'],
                open=row['open'],
                high=row['high'],
                low=row['low'],
                close=row['close'],
                volume=row['volume'],
                symbol=getattr(self, 'symbol', ''),
                timeframe=getattr(self, 'timeframe', '')
            )
            klines.append(kline)
        return klines
    
    def add_chan_indicators(self):
        """添加缠论指标"""
        # 这里可以添加各种缠论指标的计算
        pass
    
    def get_fractals(self) -> List[Fractal]:
        """获取分型"""
        # 实现分型识别逻辑
        pass
    
    def get_strokes(self) -> List[Stroke]:
        """获取笔"""
        # 实现笔识别逻辑
        pass
    
    def get_segments(self) -> List[Segment]:
        """获取线段"""
        # 实现线段识别逻辑
        pass
    
    def get_centers(self) -> List[Center]:
        """获取中枢"""
        # 实现中枢识别逻辑
        pass
