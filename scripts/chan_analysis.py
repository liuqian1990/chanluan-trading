"""
缠论分析核心模块
实现缠论的各种分析算法
"""
import numpy as np
import pandas as pd
from typing import List, Tuple, Optional, Dict, Any
from datetime import datetime, timedelta
from models import *
from config import config
import logging

logger = logging.getLogger(__name__)

class ChanAnalyzer:
    """缠论分析器"""
    
    def __init__(self, symbol: str, timeframe: str):
        self.symbol = symbol
        self.timeframe = timeframe
        self.klines: List[Kline] = []
        self.standard_klines: List[StandardKline] = []
        self.fractals: List[Fractal] = []
        self.strokes: List[Stroke] = []
        self.segments: List[Segment] = []
        self.centers: List[Center] = []
        self.divergences: List[Divergence] = []
        
    def add_kline(self, kline: Kline):
        """添加K线数据"""
        self.klines.append(kline)
        self._process_kline()
    
    def _process_kline(self):
        """处理K线数据"""
        if len(self.klines) < 3:
            return
            
        # 处理包含关系
        self._handle_inclusion()
        
        # 识别分型
        self._identify_fractals()
        
        # 识别笔
        self._identify_strokes()
        
        # 识别线段
        self._identify_segments()
        
        # 识别中枢
        self._identify_centers()
        
        # 检测背驰
        self._detect_divergence()
    
    def _handle_inclusion(self):
        """处理K线包含关系"""
        if len(self.klines) < 2:
            return
            
        # 获取标准K线配置
        level_config = config.chan_levels.get(self.timeframe, {})
        min_swing = level_config.get('min_swing', 0.001)
        
        # 处理包含关系
        merged_klines = []
        i = 0
        
        while i < len(self.klines):
            current_kline = self.klines[i]
            
            # 检查是否需要合并
            if i + 1 < len(self.klines):
                next_kline = self.klines[i + 1]
                
                # 判断包含关系
                if self._is_inclusion(current_kline, next_kline):
                    # 合并K线
                    merged_kline = self._merge_klines(current_kline, next_kline)
                    merged_klines.append(merged_kline)
                    i += 2  # 跳过下一个K线
                else:
                    merged_klines.append(StandardKline(
                        timestamp=current_kline.timestamp,
                        open=current_kline.open,
                        high=current_kline.high,
                        low=current_kline.low,
                        close=current_kline.close,
                        volume=current_kline.volume,
                        symbol=current_kline.symbol,
                        timeframe=current_kline.timeframe,
                        is_merged=False
                    ))
                    i += 1
            else:
                merged_klines.append(StandardKline(
                    timestamp=current_kline.timestamp,
                    open=current_kline.open,
                    high=current_kline.high,
                    low=current_kline.low,
                    close=current_kline.close,
                    volume=current_kline.volume,
                    symbol=current_kline.symbol,
                    timeframe=current_kline.timeframe,
                    is_merged=False
                ))
                i += 1
        
        self.standard_klines = merged_klines
    
    def _is_inclusion(self, kline1: Kline, kline2: Kline) -> bool:
        """判断两个K线是否存在包含关系"""
        # 向上包含：kline2的高点 >= kline1的高点 且 kline2的低点 <= kline1的低点
        up_inclusion = (kline2.high >= kline1.high and kline2.low <= kline1.low)
        
        # 向下包含：kline2的高点 <= kline1的高点 且 kline2的低点 >= kline1的低点
        down_inclusion = (kline2.high <= kline1.high and kline2.low >= kline1.low)
        
        return up_inclusion or down_inclusion
    
    def _merge_klines(self, kline1: Kline, kline2: Kline) -> StandardKline:
        """合并两个K线"""
        # 向上包含：取最高点和最高点
        if kline2.high >= kline1.high and kline2.low <= kline1.low:
            high = max(kline1.high, kline2.high)
            low = max(kline1.low, kline2.low)
        # 向下包含：取最低点和最低点
        else:
            high = min(kline1.high, kline2.high)
            low = min(kline1.low, kline2.low)
        
        return StandardKline(
            timestamp=kline2.timestamp,  # 使用较新的时间戳
            open=kline1.open,
            high=high,
            low=low,
            close=kline2.close,
            volume=kline1.volume + kline2.volume,
            symbol=kline1.symbol,
            timeframe=kline1.timeframe,
            is_merged=True
        )
    
    def _identify_fractals(self):
        """识别分型"""
        if len(self.standard_klines) < 3:
            return
            
        self.fractals = []
        
        for i in range(1, len(self.standard_klines) - 1):
            prev_kline = self.standard_klines[i - 1]
            curr_kline = self.standard_klines[i]
            next_kline = self.standard_klines[i + 1]
            
            # 顶分型：中间K线的高点是三根K线中最高的
            if (curr_kline.high > prev_kline.high and 
                curr_kline.high > next_kline.high and
                curr_kline.low > prev_kline.low and 
                curr_kline.low > next_kline.low):
                
                fractal = Fractal(
                    timestamp=curr_kline.timestamp,
                    price=curr_kline.high,
                    fractal_type="top",
                    level=self.timeframe,
                    strength=self._calculate_fractal_strength(curr_kline, "top"),
                    confirmed=False
                )
                self.fractals.append(fractal)
            
            # 底分型：中间K线的低点是三根K线中最低的
            elif (curr_kline.low < prev_kline.low and 
                  curr_kline.low < next_kline.low and
                  curr_kline.high < prev_kline.high and 
                  curr_kline.high < next_kline.high):
                
                fractal = Fractal(
                    timestamp=curr_kline.timestamp,
                    price=curr_kline.low,
                    fractal_type="bottom",
                    level=self.timeframe,
                    strength=self._calculate_fractal_strength(curr_kline, "bottom"),
                    confirmed=False
                )
                self.fractals.append(fractal)
    
    def _calculate_fractal_strength(self, kline: StandardKline, fractal_type: str) -> float:
        """计算分型强度"""
        # 基于价格幅度和成交量计算强度
        price_range = kline.high - kline.low
        avg_price = (kline.high + kline.low) / 2
        price_ratio = price_range / avg_price if avg_price > 0 else 0
        
        # 强度计算（0-1之间）
        strength = min(price_ratio * 100, 1.0)  # 简化计算
        return strength
    
    def _identify_strokes(self):
        """识别笔"""
        if len(self.fractals) < 2:
            return
            
        self.strokes = []
        
        # 按时间排序分型
        sorted_fractals = sorted(self.fractals, key=lambda x: x.timestamp)
        
        for i in range(len(sorted_fractals) - 1):
            current_fractal = sorted_fractals[i]
            next_fractal = sorted_fractals[i + 1]
            
            # 确保分型类型不同
            if current_fractal.fractal_type != next_fractal.fractal_type:
                direction = TrendDirection.UP if next_fractal.price > current_fractal.price else TrendDirection.DOWN
                
                stroke = Stroke(
                    start_time=current_fractal.timestamp,
                    end_time=next_fractal.timestamp,
                    start_price=current_fractal.price,
                    end_price=next_fractal.price,
                    direction=direction,
                    level=self.timeframe,
                    strength=self._calculate_stroke_strength(current_fractal, next_fractal),
                    confirmed=False
                )
                self.strokes.append(stroke)
    
    def _calculate_stroke_strength(self, start_fractal: Fractal, end_fractal: Fractal) -> float:
        """计算笔的强度"""
        price_change = abs(end_fractal.price - start_fractal.price)
        avg_price = (start_fractal.price + end_fractal.price) / 2
        price_ratio = price_change / avg_price if avg_price > 0 else 0
        
        # 结合分型强度
        combined_strength = (start_fractal.strength + end_fractal.strength) / 2
        
        return min(price_ratio * combined_strength * 10, 1.0)
    
    def _identify_segments(self):
        """识别线段"""
        if len(self.strokes) < 3:
            return
            
        self.segments = []
        
        # 简化的线段识别算法
        i = 0
        while i < len(self.strokes) - 2:
            # 检查是否有重叠的笔
            stroke_slice = self.strokes[i:i+3]
            if len(stroke_slice) >= 3 and self._has_overlapping_strokes(stroke_slice):
                # 创建线段
                segment = Segment(
                    start_time=stroke_slice[0].start_time,
                    end_time=stroke_slice[-1].end_time,
                    start_price=stroke_slice[0].start_price,
                    end_price=stroke_slice[-1].end_price,
                    direction=self._determine_segment_direction(stroke_slice),
                    level=self.timeframe,
                    strokes=stroke_slice,
                    confirmed=False
                )
                self.segments.append(segment)
                i += 3
            else:
                i += 1
    
    def _has_overlapping_strokes(self, strokes: List[Stroke]) -> bool:
        """检查笔是否有重叠"""
        if len(strokes) < 3:
            return False
            
        # 简化的重叠检查
        min_price = min(stroke.start_price for stroke in strokes)
        max_price = max(stroke.end_price for stroke in strokes)
        
        # 检查价格范围是否有重叠
        price_range = max_price - min_price
        avg_price = (min_price + max_price) / 2
        
        return price_range / avg_price < 0.1  # 简化的重叠判断
    
    def _determine_segment_direction(self, strokes: List[Stroke]) -> TrendDirection:
        """确定线段方向"""
        if not strokes:
            return TrendDirection.SIDEWAYS
            
        start_price = strokes[0].start_price
        end_price = strokes[-1].end_price
        
        if end_price > start_price:
            return TrendDirection.UP
        elif end_price < start_price:
            return TrendDirection.DOWN
        else:
            return TrendDirection.SIDEWAYS
    
    def _identify_centers(self):
        """识别中枢"""
        if len(self.segments) < 3:
            return
            
        self.centers = []
        
        # 简化的中枢识别
        for i in range(len(self.segments) - 2):
            segment1 = self.segments[i]
            segment2 = self.segments[i + 1]
            segment3 = self.segments[i + 2]
            
            # 检查是否有重叠
            if self._segments_overlap(segment1, segment2, segment3):
                center = Center(
                    start_time=segment1.start_time,
                    end_time=segment3.end_time,
                    high=max(segment1.end_price, segment2.end_price, segment3.end_price),
                    low=min(segment1.start_price, segment2.start_price, segment3.start_price),
                    level=self.timeframe,
                    direction=self._determine_center_direction(segment1, segment2, segment3),
                    segments=[segment1, segment2, segment3],
                    strength=self._calculate_center_strength(segment1, segment2, segment3),
                    confirmed=False
                )
                self.centers.append(center)
    
    def _segments_overlap(self, seg1: Segment, seg2: Segment, seg3: Segment) -> bool:
        """检查三个线段是否有重叠"""
        # 简化的重叠检查
        max_low = max(seg1.start_price, seg2.start_price, seg3.start_price)
        min_high = min(seg1.end_price, seg2.end_price, seg3.end_price)
        
        return max_low < min_high
    
    def _determine_center_direction(self, seg1: Segment, seg2: Segment, seg3: Segment) -> TrendDirection:
        """确定中枢方向"""
        # 简化的方向判断
        avg_direction = (seg1.direction.value + seg2.direction.value + seg3.direction.value) / 3
        
        if avg_direction > 0.5:
            return TrendDirection.UP
        elif avg_direction < -0.5:
            return TrendDirection.DOWN
        else:
            return TrendDirection.SIDEWAYS
    
    def _calculate_center_strength(self, seg1: Segment, seg2: Segment, seg3: Segment) -> float:
        """计算中枢强度"""
        # 基于线段强度计算中枢强度
        avg_strength = (seg1.strokes[0].strength + seg2.strokes[0].strength + seg3.strokes[0].strength) / 3
        return min(avg_strength, 1.0)
    
    def _detect_divergence(self):
        """检测背驰"""
        if len(self.standard_klines) < 20:  # 需要足够的数据
            return
            
        self.divergences = []
        
        # 计算MACD指标
        macd_data = self._calculate_macd()
        
        if len(macd_data) < 10:
            return
            
        # 检测价格和MACD的背离
        for i in range(10, len(macd_data)):
            # 检测顶背离
            if self._is_bullish_divergence(macd_data, i):
                divergence = Divergence(
                    timestamp=self.standard_klines[i].timestamp,
                    price=self.standard_klines[i].close,
                    indicator_value=macd_data[i],
                    divergence_type="bullish",
                    level=self.timeframe,
                    strength=self._calculate_divergence_strength(macd_data, i),
                    confirmed=False
                )
                self.divergences.append(divergence)
            
            # 检测底背离
            elif self._is_bearish_divergence(macd_data, i):
                divergence = Divergence(
                    timestamp=self.standard_klines[i].timestamp,
                    price=self.standard_klines[i].close,
                    indicator_value=macd_data[i],
                    divergence_type="bearish",
                    level=self.timeframe,
                    strength=self._calculate_divergence_strength(macd_data, i),
                    confirmed=False
                )
                self.divergences.append(divergence)
    
    def _calculate_macd(self) -> List[float]:
        """计算MACD指标"""
        if len(self.standard_klines) < 26:
            return []
            
        closes = [kline.close for kline in self.standard_klines]
        
        # 计算EMA
        ema12 = self._calculate_ema(closes, 12)
        ema26 = self._calculate_ema(closes, 26)
        
        # 计算MACD线
        macd_line = [ema12[i] - ema26[i] for i in range(len(ema12))]
        
        return macd_line
    
    def _calculate_ema(self, prices: List[float], period: int) -> List[float]:
        """计算指数移动平均线"""
        if len(prices) < period:
            return []
            
        ema = []
        multiplier = 2 / (period + 1)
        
        # 第一个EMA值
        ema.append(sum(prices[:period]) / period)
        
        # 计算后续EMA值
        for i in range(period, len(prices)):
            ema_value = (prices[i] * multiplier) + (ema[-1] * (1 - multiplier))
            ema.append(ema_value)
        
        return ema
    
    def _is_bullish_divergence(self, macd_data: List[float], index: int) -> bool:
        """检测看涨背离"""
        if index < 5:
            return False
            
        # 简化的背离检测
        current_price = self.standard_klines[index].close
        prev_price = self.standard_klines[index - 5].close
        
        current_macd = macd_data[index]
        prev_macd = macd_data[index - 5]
        
        # 价格创新低但MACD没有创新低
        return (current_price < prev_price and current_macd > prev_macd)
    
    def _is_bearish_divergence(self, macd_data: List[float], index: int) -> bool:
        """检测看跌背离"""
        if index < 5:
            return False
            
        # 简化的背离检测
        current_price = self.standard_klines[index].close
        prev_price = self.standard_klines[index - 5].close
        
        current_macd = macd_data[index]
        prev_macd = macd_data[index - 5]
        
        # 价格创新高但MACD没有创新高
        return (current_price > prev_price and current_macd < prev_macd)
    
    def _calculate_divergence_strength(self, macd_data: List[float], index: int) -> float:
        """计算背离强度"""
        if index < 5:
            return 0.0
            
        current_macd = macd_data[index]
        prev_macd = macd_data[index - 5]
        
        # 基于MACD差值计算强度
        macd_diff = abs(current_macd - prev_macd)
        avg_macd = (abs(current_macd) + abs(prev_macd)) / 2
        
        if avg_macd == 0:
            return 0.0
            
        strength = min(macd_diff / avg_macd, 1.0)
        return strength
    
    def get_trading_signals(self) -> List[TradingSignal]:
        """获取交易信号"""
        signals = []
        
        # 基于分型生成信号
        for fractal in self.fractals[-3:]:  # 只看最近3个分型
            if fractal.confirmed:
                if fractal.fractal_type == "bottom":
                    signal = TradingSignal(
                        timestamp=fractal.timestamp,
                        symbol=self.symbol,
                        signal_type=SignalType.BUY,
                        price=fractal.price,
                        level=self.timeframe,
                        confidence=fractal.strength,
                        reason="底分型确认"
                    )
                    signals.append(signal)
                elif fractal.fractal_type == "top":
                    signal = TradingSignal(
                        timestamp=fractal.timestamp,
                        symbol=self.symbol,
                        signal_type=SignalType.SELL,
                        price=fractal.price,
                        level=self.timeframe,
                        confidence=fractal.strength,
                        reason="顶分型确认"
                    )
                    signals.append(signal)
        
        # 基于背离生成信号
        for divergence in self.divergences[-2:]:  # 只看最近2个背离
            if divergence.confirmed:
                if divergence.divergence_type == "bullish":
                    signal = TradingSignal(
                        timestamp=divergence.timestamp,
                        symbol=self.symbol,
                        signal_type=SignalType.BUY,
                        price=divergence.price,
                        level=self.timeframe,
                        confidence=divergence.strength,
                        reason="看涨背离"
                    )
                    signals.append(signal)
                elif divergence.divergence_type == "bearish":
                    signal = TradingSignal(
                        timestamp=divergence.timestamp,
                        symbol=self.symbol,
                        signal_type=SignalType.SELL,
                        price=divergence.price,
                        level=self.timeframe,
                        confidence=divergence.strength,
                        reason="看跌背离"
                    )
                    signals.append(signal)
        
        return signals
    
    def get_market_structure(self) -> MarketStructure:
        """获取市场结构"""
        # 计算当前趋势
        current_trend = self._determine_current_trend()
        trend_strength = self._calculate_trend_strength()
        
        # 计算支撑阻力位
        support_levels = self._calculate_support_levels()
        resistance_levels = self._calculate_resistance_levels()
        
        return MarketStructure(
            symbol=self.symbol,
            timeframe=self.timeframe,
            current_trend=current_trend,
            trend_strength=trend_strength,
            support_levels=support_levels,
            resistance_levels=resistance_levels,
            centers=self.centers,
            segments=self.segments,
            strokes=self.strokes,
            fractals=self.fractals,
            last_update=datetime.now()
        )
    
    def _determine_current_trend(self) -> TrendDirection:
        """确定当前趋势"""
        if not self.strokes:
            return TrendDirection.SIDEWAYS
            
        recent_strokes = self.strokes[-3:]  # 最近3笔
        up_count = sum(1 for stroke in recent_strokes if stroke.direction == TrendDirection.UP)
        down_count = sum(1 for stroke in recent_strokes if stroke.direction == TrendDirection.DOWN)
        
        if up_count > down_count:
            return TrendDirection.UP
        elif down_count > up_count:
            return TrendDirection.DOWN
        else:
            return TrendDirection.SIDEWAYS
    
    def _calculate_trend_strength(self) -> float:
        """计算趋势强度"""
        if not self.strokes:
            return 0.0
            
        recent_strokes = self.strokes[-5:]  # 最近5笔
        avg_strength = sum(stroke.strength for stroke in recent_strokes) / len(recent_strokes)
        return min(avg_strength, 1.0)
    
    def _calculate_support_levels(self) -> List[float]:
        """计算支撑位"""
        if not self.fractals:
            return []
            
        # 找出底分型作为支撑位
        bottom_fractals = [f for f in self.fractals if f.fractal_type == "bottom"]
        support_levels = [f.price for f in bottom_fractals[-5:]]  # 最近5个底分型
        
        return sorted(support_levels)
    
    def _calculate_resistance_levels(self) -> List[float]:
        """计算阻力位"""
        if not self.fractals:
            return []
            
        # 找出顶分型作为阻力位
        top_fractals = [f for f in self.fractals if f.fractal_type == "top"]
        resistance_levels = [f.price for f in top_fractals[-5:]]  # 最近5个顶分型
        
        return sorted(resistance_levels, reverse=True)
