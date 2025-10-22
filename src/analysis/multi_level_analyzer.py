#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
多级别缠论分析器
支持不同时间周期的笔级别分析和数据持久化
"""
import json
import os
import pickle
from datetime import datetime, timedelta
from typing import List, Dict, Optional, Tuple
from pathlib import Path
import logging

from core.models import Kline, Fractal, Stroke, Segment, Center, TradingSignal, SignalType, TrendDirection
from .chan_analysis import ChanAnalyzer

logger = logging.getLogger(__name__)

class MultiLevelAnalyzer:
    """多级别缠论分析器"""
    
    def __init__(self, symbol: str, data_dir: str = "data"):
        self.symbol = symbol
        self.data_dir = Path(data_dir)
        self.data_dir.mkdir(exist_ok=True)
        
        # 多级别分析器
        self.analyzers = {
            "1m": ChanAnalyzer(symbol, "1m"),
            "5m": ChanAnalyzer(symbol, "5m"),
            "15m": ChanAnalyzer(symbol, "15m"),
            "1h": ChanAnalyzer(symbol, "1h"),
            "4h": ChanAnalyzer(symbol, "4h"),
        }
        
        # 笔级别定义
        self.stroke_levels = {
            "1m": 1,    # 1分钟级别笔
            "5m": 2,    # 5分钟级别笔
            "15m": 3,   # 15分钟级别笔
            "1h": 4,    # 1小时级别笔
            "4h": 5,    # 4小时级别笔
        }
        
        # 数据持久化
        self.data_file = self.data_dir / f"{symbol.replace('/', '_')}_analysis.json"
        self.backup_dir = self.data_dir / "backup"
        self.backup_dir.mkdir(exist_ok=True)
        
        # 加载历史数据
        self.load_analysis_data()
    
    def add_kline(self, kline: Kline):
        """添加K线数据到对应级别的分析器"""
        timeframe = kline.timeframe
        if timeframe in self.analyzers:
            self.analyzers[timeframe].add_kline(kline)
            
            # 自动保存数据
            self.save_analysis_data()
    
    def get_stroke_level(self, timeframe: str) -> int:
        """获取笔级别"""
        return self.stroke_levels.get(timeframe, 1)
    
    def get_all_strokes(self) -> List[Dict]:
        """获取所有级别的笔"""
        all_strokes = []
        
        for timeframe, analyzer in self.analyzers.items():
            level = self.get_stroke_level(timeframe)
            for stroke in analyzer.strokes:
                stroke_data = {
                    "symbol": self.symbol,
                    "timeframe": timeframe,
                    "level": level,
                    "start_time": stroke.start_time.isoformat(),
                    "end_time": stroke.end_time.isoformat(),
                    "start_price": stroke.start_price,
                    "end_price": stroke.end_price,
                    "direction": stroke.direction.value,
                    "strength": stroke.strength,
                    "confirmed": stroke.confirmed
                }
                all_strokes.append(stroke_data)
        
        # 按级别和时间排序
        all_strokes.sort(key=lambda x: (x["level"], x["start_time"]))
        return all_strokes
    
    def get_level_strokes(self, level: int) -> List[Stroke]:
        """获取指定级别的笔"""
        strokes = []
        for timeframe, analyzer in self.analyzers.items():
            if self.get_stroke_level(timeframe) == level:
                strokes.extend(analyzer.strokes)
        return strokes
    
    def get_higher_level_strokes(self, current_level: int) -> List[Stroke]:
        """获取更高级别的笔"""
        higher_strokes = []
        for timeframe, analyzer in self.analyzers.items():
            level = self.get_stroke_level(timeframe)
            if level > current_level:
                higher_strokes.extend(analyzer.strokes)
        return higher_strokes
    
    def analyze_multi_level_structure(self) -> Dict:
        """多级别结构分析"""
        analysis_result = {
            "symbol": self.symbol,
            "analysis_time": datetime.now().isoformat(),
            "levels": {}
        }
        
        for timeframe, analyzer in self.analyzers.items():
            level = self.get_stroke_level(timeframe)
            
            analysis_result["levels"][timeframe] = {
                "level": level,
                "klines_count": len(analyzer.klines),
                "standard_klines_count": len(analyzer.standard_klines),
                "fractals_count": len(analyzer.fractals),
                "strokes_count": len(analyzer.strokes),
                "segments_count": len(analyzer.segments),
                "centers_count": len(analyzer.centers),
                "latest_price": analyzer.klines[-1].close if analyzer.klines else 0
            }
        
        return analysis_result
    
    def save_analysis_data(self):
        """保存分析数据"""
        try:
            # 创建备份
            if self.data_file.exists():
                backup_file = self.backup_dir / f"{self.symbol.replace('/', '_')}_backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
                self.data_file.rename(backup_file)
            
            # 保存当前数据
            data = {
                "symbol": self.symbol,
                "last_update": datetime.now().isoformat(),
                "analyzers": {}
            }
            
            for timeframe, analyzer in self.analyzers.items():
                # 保存关键数据
                data["analyzers"][timeframe] = {
                    "klines": [
                        {
                            "timestamp": kline.timestamp.isoformat(),
                            "open": kline.open,
                            "high": kline.high,
                            "low": kline.low,
                            "close": kline.close,
                            "volume": kline.volume,
                            "symbol": kline.symbol,
                            "timeframe": kline.timeframe
                        } for kline in analyzer.klines[-100:]  # 只保存最近100条K线
                    ],
                    "fractals": [
                        {
                            "timestamp": fractal.timestamp.isoformat(),
                            "price": fractal.price,
                            "fractal_type": fractal.fractal_type,
                            "level": fractal.level,
                            "strength": fractal.strength
                        } for fractal in analyzer.fractals
                    ],
                    "strokes": [
                        {
                            "start_time": stroke.start_time.isoformat(),
                            "end_time": stroke.end_time.isoformat(),
                            "start_price": stroke.start_price,
                            "end_price": stroke.end_price,
                            "direction": stroke.direction.value,
                            "level": stroke.level,
                            "strength": stroke.strength,
                            "confirmed": stroke.confirmed
                        } for stroke in analyzer.strokes
                    ]
                }
            
            with open(self.data_file, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            
            logger.info(f"Analysis data saved for {self.symbol}")
            
        except Exception as e:
            logger.error(f"Failed to save analysis data: {e}")
    
    def load_analysis_data(self):
        """加载历史分析数据"""
        try:
            if not self.data_file.exists():
                logger.info(f"No existing analysis data found for {self.symbol}")
                return
            
            with open(self.data_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            # 恢复分析器数据
            for timeframe, analyzer_data in data.get("analyzers", {}).items():
                if timeframe in self.analyzers:
                    analyzer = self.analyzers[timeframe]
                    
                    # 恢复K线数据
                    for kline_data in analyzer_data.get("klines", []):
                        kline = Kline(
                            timestamp=datetime.fromisoformat(kline_data["timestamp"]),
                            open=kline_data["open"],
                            high=kline_data["high"],
                            low=kline_data["low"],
                            close=kline_data["close"],
                            volume=kline_data["volume"],
                            symbol=kline_data["symbol"],
                            timeframe=kline_data["timeframe"]
                        )
                        analyzer.klines.append(kline)
                    
                    # 重新分析
                    if analyzer.klines:
                        analyzer._process_kline()
            
            logger.info(f"Analysis data loaded for {self.symbol}")
            
        except Exception as e:
            logger.error(f"Failed to load analysis data: {e}")
    
    def get_trading_signals(self) -> List[TradingSignal]:
        """获取交易信号（基于多级别分析）"""
        signals = []
        
        for timeframe, analyzer in self.analyzers.items():
            level = self.get_stroke_level(timeframe)
            
            # 基于笔的买卖点识别
            for i, stroke in enumerate(analyzer.strokes[:-1]):
                next_stroke = analyzer.strokes[i + 1]
                
                # 一类买卖点：笔的转折点
                if stroke.direction != next_stroke.direction:
                    signal_type = SignalType.BUY if next_stroke.direction == TrendDirection.UP else SignalType.SELL
                    
                    signal = TradingSignal(
                        timestamp=next_stroke.start_time,
                        symbol=self.symbol,
                        signal_type=signal_type,
                        price=next_stroke.start_price,
                        level=f"{timeframe}_L{level}",
                        confidence=min(stroke.strength + next_stroke.strength, 1.0),
                        reason=f"笔转折点 (级别{level})"
                    )
                    signals.append(signal)
        
        return signals
    
    def get_system_status(self) -> Dict:
        """获取系统状态"""
        return {
            "symbol": self.symbol,
            "status": "running",
            "last_update": datetime.now().isoformat(),
            "data_file": str(self.data_file),
            "backup_count": len(list(self.backup_dir.glob("*.json"))),
            "levels": {
                timeframe: {
                    "klines": len(analyzer.klines),
                    "strokes": len(analyzer.strokes),
                    "level": self.get_stroke_level(timeframe)
                } for timeframe, analyzer in self.analyzers.items()
            }
        }
