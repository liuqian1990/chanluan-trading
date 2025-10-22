#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
MySQL数据库存储模块
存储K线数据、分析结果、交易记录等持久化数据
"""
import asyncio
import json
from datetime import datetime, timedelta
from typing import List, Dict, Optional, Any
import logging
import aiomysql
from sqlalchemy import create_engine, Column, Integer, String, Float, DateTime, Text, Boolean, Index
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, Session
from sqlalchemy.dialects.mysql import LONGTEXT

from core.models import Kline, Fractal, Stroke, Segment, Center, TradingSignal, SignalType, TrendDirection

logger = logging.getLogger(__name__)

# SQLAlchemy基础类
Base = declarative_base()

class KlineRecord(Base):
    """K线数据表"""
    __tablename__ = 'klines'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    symbol = Column(String(20), nullable=False, index=True)
    timeframe = Column(String(10), nullable=False, index=True)
    timestamp = Column(DateTime, nullable=False, index=True)
    open_price = Column(Float, nullable=False)
    high_price = Column(Float, nullable=False)
    low_price = Column(Float, nullable=False)
    close_price = Column(Float, nullable=False)
    volume = Column(Float, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    __table_args__ = (
        Index('idx_symbol_timeframe_timestamp', 'symbol', 'timeframe', 'timestamp'),
    )

class FractalRecord(Base):
    """分型数据表"""
    __tablename__ = 'fractals'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    symbol = Column(String(20), nullable=False, index=True)
    timeframe = Column(String(10), nullable=False, index=True)
    timestamp = Column(DateTime, nullable=False, index=True)
    price = Column(Float, nullable=False)
    fractal_type = Column(String(10), nullable=False)  # 'top' or 'bottom'
    level = Column(String(10), nullable=False)
    strength = Column(Float, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    __table_args__ = (
        Index('idx_symbol_timeframe_timestamp', 'symbol', 'timeframe', 'timestamp'),
    )

class StrokeRecord(Base):
    """笔数据表"""
    __tablename__ = 'strokes'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    symbol = Column(String(20), nullable=False, index=True)
    timeframe = Column(String(10), nullable=False, index=True)
    start_time = Column(DateTime, nullable=False, index=True)
    end_time = Column(DateTime, nullable=False, index=True)
    start_price = Column(Float, nullable=False)
    end_price = Column(Float, nullable=False)
    direction = Column(String(10), nullable=False)  # 'up' or 'down'
    level = Column(Integer, nullable=False, index=True)
    strength = Column(Float, nullable=False)
    confirmed = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    __table_args__ = (
        Index('idx_symbol_timeframe_start_time', 'symbol', 'timeframe', 'start_time'),
    )

class SegmentRecord(Base):
    """线段数据表"""
    __tablename__ = 'segments'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    symbol = Column(String(20), nullable=False, index=True)
    timeframe = Column(String(10), nullable=False, index=True)
    start_time = Column(DateTime, nullable=False, index=True)
    end_time = Column(DateTime, nullable=False, index=True)
    start_price = Column(Float, nullable=False)
    end_price = Column(Float, nullable=False)
    direction = Column(String(10), nullable=False)  # 'up' or 'down'
    level = Column(Integer, nullable=False, index=True)
    strokes_data = Column(LONGTEXT)  # JSON格式的笔数据
    confirmed = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    __table_args__ = (
        Index('idx_symbol_timeframe_start_time', 'symbol', 'timeframe', 'start_time'),
    )

class CenterRecord(Base):
    """中枢数据表"""
    __tablename__ = 'centers'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    symbol = Column(String(20), nullable=False, index=True)
    timeframe = Column(String(10), nullable=False, index=True)
    start_time = Column(DateTime, nullable=False, index=True)
    end_time = Column(DateTime, nullable=False, index=True)
    high_price = Column(Float, nullable=False)
    low_price = Column(Float, nullable=False)
    direction = Column(String(10), nullable=False)  # 'up' or 'down'
    level = Column(Integer, nullable=False, index=True)
    strength = Column(Float, nullable=False)
    segments_data = Column(LONGTEXT)  # JSON格式的线段数据
    confirmed = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    __table_args__ = (
        Index('idx_symbol_timeframe_start_time', 'symbol', 'timeframe', 'start_time'),
    )

class TradingSignalRecord(Base):
    """交易信号表"""
    __tablename__ = 'trading_signals'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    symbol = Column(String(20), nullable=False, index=True)
    timestamp = Column(DateTime, nullable=False, index=True)
    signal_type = Column(String(10), nullable=False)  # 'buy' or 'sell'
    price = Column(Float, nullable=False)
    level = Column(String(20), nullable=False)
    confidence = Column(Float, nullable=False)
    reason = Column(Text)
    executed = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    __table_args__ = (
        Index('idx_symbol_timestamp', 'symbol', 'timestamp'),
    )

class DatabaseManager:
    """数据库管理器"""
    
    def __init__(self, host: str, port: int, user: str, password: str, database: str):
        self.host = host
        self.port = port
        self.user = user
        self.password = password
        self.database = database
        
        # 创建数据库引擎
        self.engine = create_engine(
            f"mysql+pymysql://{user}:{password}@{host}:{port}/{database}?charset=utf8mb4",
            echo=False,
            pool_size=20,
            max_overflow=30,
            pool_pre_ping=True
        )
        
        # 创建会话工厂
        self.SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=self.engine)
        
        # 创建表
        Base.metadata.create_all(bind=self.engine)
    
    def get_session(self) -> Session:
        """获取数据库会话"""
        return self.SessionLocal()
    
    async def save_kline(self, kline: Kline) -> bool:
        """保存K线数据"""
        try:
            session = self.get_session()
            
            # 检查是否已存在
            existing = session.query(KlineRecord).filter(
                KlineRecord.symbol == kline.symbol,
                KlineRecord.timeframe == kline.timeframe,
                KlineRecord.timestamp == kline.timestamp
            ).first()
            
            if existing:
                # 更新现有记录
                existing.open_price = kline.open
                existing.high_price = kline.high
                existing.low_price = kline.low
                existing.close_price = kline.close
                existing.volume = kline.volume
            else:
                # 创建新记录
                record = KlineRecord(
                    symbol=kline.symbol,
                    timeframe=kline.timeframe,
                    timestamp=kline.timestamp,
                    open_price=kline.open,
                    high_price=kline.high,
                    low_price=kline.low,
                    close_price=kline.close,
                    volume=kline.volume
                )
                session.add(record)
            
            session.commit()
            session.close()
            return True
            
        except Exception as e:
            logger.error(f"Failed to save kline: {e}")
            session.rollback()
            session.close()
            return False
    
    async def save_fractal(self, fractal: Fractal, symbol: str, timeframe: str) -> bool:
        """保存分型数据"""
        try:
            session = self.get_session()
            
            record = FractalRecord(
                symbol=symbol,
                timeframe=timeframe,
                timestamp=fractal.timestamp,
                price=fractal.price,
                fractal_type=fractal.fractal_type,
                level=fractal.level,
                strength=fractal.strength
            )
            
            session.add(record)
            session.commit()
            session.close()
            return True
            
        except Exception as e:
            logger.error(f"Failed to save fractal: {e}")
            session.rollback()
            session.close()
            return False
    
    async def save_stroke(self, stroke: Stroke, symbol: str, timeframe: str) -> bool:
        """保存笔数据"""
        try:
            session = self.get_session()
            
            record = StrokeRecord(
                symbol=symbol,
                timeframe=timeframe,
                start_time=stroke.start_time,
                end_time=stroke.end_time,
                start_price=stroke.start_price,
                end_price=stroke.end_price,
                direction=stroke.direction.value,
                level=stroke.level,
                strength=stroke.strength,
                confirmed=stroke.confirmed
            )
            
            session.add(record)
            session.commit()
            session.close()
            return True
            
        except Exception as e:
            logger.error(f"Failed to save stroke: {e}")
            session.rollback()
            session.close()
            return False
    
    async def save_segment(self, segment: Segment, symbol: str, timeframe: str) -> bool:
        """保存线段数据"""
        try:
            session = self.get_session()
            
            # 将笔数据序列化为JSON
            strokes_data = json.dumps([
                {
                    "start_time": stroke.start_time.isoformat(),
                    "end_time": stroke.end_time.isoformat(),
                    "start_price": stroke.start_price,
                    "end_price": stroke.end_price,
                    "direction": stroke.direction.value,
                    "strength": stroke.strength
                } for stroke in segment.strokes
            ])
            
            record = SegmentRecord(
                symbol=symbol,
                timeframe=timeframe,
                start_time=segment.start_time,
                end_time=segment.end_time,
                start_price=segment.start_price,
                end_price=segment.end_price,
                direction=segment.direction.value,
                level=segment.level,
                strokes_data=strokes_data,
                confirmed=segment.confirmed
            )
            
            session.add(record)
            session.commit()
            session.close()
            return True
            
        except Exception as e:
            logger.error(f"Failed to save segment: {e}")
            session.rollback()
            session.close()
            return False
    
    async def save_trading_signal(self, signal: TradingSignal) -> bool:
        """保存交易信号"""
        try:
            session = self.get_session()
            
            record = TradingSignalRecord(
                symbol=signal.symbol,
                timestamp=signal.timestamp,
                signal_type=signal.signal_type.value,
                price=signal.price,
                level=signal.level,
                confidence=signal.confidence,
                reason=signal.reason
            )
            
            session.add(record)
            session.commit()
            session.close()
            return True
            
        except Exception as e:
            logger.error(f"Failed to save trading signal: {e}")
            session.rollback()
            session.close()
            return False
    
    async def get_klines(self, symbol: str, timeframe: str, start_time: datetime, end_time: datetime) -> List[Kline]:
        """获取K线数据"""
        try:
            session = self.get_session()
            
            records = session.query(KlineRecord).filter(
                KlineRecord.symbol == symbol,
                KlineRecord.timeframe == timeframe,
                KlineRecord.timestamp >= start_time,
                KlineRecord.timestamp <= end_time
            ).order_by(KlineRecord.timestamp).all()
            
            klines = []
            for record in records:
                kline = Kline(
                    timestamp=record.timestamp,
                    open=record.open_price,
                    high=record.high_price,
                    low=record.low_price,
                    close=record.close_price,
                    volume=record.volume,
                    symbol=record.symbol,
                    timeframe=record.timeframe
                )
                klines.append(kline)
            
            session.close()
            return klines
            
        except Exception as e:
            logger.error(f"Failed to get klines: {e}")
            session.close()
            return []
    
    async def get_latest_klines(self, symbol: str, timeframe: str, limit: int = 100) -> List[Kline]:
        """获取最新K线数据"""
        try:
            session = self.get_session()
            
            records = session.query(KlineRecord).filter(
                KlineRecord.symbol == symbol,
                KlineRecord.timeframe == timeframe
            ).order_by(KlineRecord.timestamp.desc()).limit(limit).all()
            
            klines = []
            for record in reversed(records):  # 按时间正序
                kline = Kline(
                    timestamp=record.timestamp,
                    open=record.open_price,
                    high=record.high_price,
                    low=record.low_price,
                    close=record.close_price,
                    volume=record.volume,
                    symbol=record.symbol,
                    timeframe=record.timeframe
                )
                klines.append(kline)
            
            session.close()
            return klines
            
        except Exception as e:
            logger.error(f"Failed to get latest klines: {e}")
            session.close()
            return []
    
    async def get_strokes(self, symbol: str, timeframe: str, start_time: datetime, end_time: datetime) -> List[Stroke]:
        """获取笔数据"""
        try:
            session = self.get_session()
            
            records = session.query(StrokeRecord).filter(
                StrokeRecord.symbol == symbol,
                StrokeRecord.timeframe == timeframe,
                StrokeRecord.start_time >= start_time,
                StrokeRecord.start_time <= end_time
            ).order_by(StrokeRecord.start_time).all()
            
            strokes = []
            for record in records:
                stroke = Stroke(
                    start_time=record.start_time,
                    end_time=record.end_time,
                    start_price=record.start_price,
                    end_price=record.end_price,
                    direction=TrendDirection(record.direction),
                    level=record.level,
                    strength=record.strength,
                    confirmed=record.confirmed
                )
                strokes.append(stroke)
            
            session.close()
            return strokes
            
        except Exception as e:
            logger.error(f"Failed to get strokes: {e}")
            session.close()
            return []
    
    async def get_trading_signals(self, symbol: str, start_time: datetime, end_time: datetime) -> List[TradingSignal]:
        """获取交易信号"""
        try:
            session = self.get_session()
            
            records = session.query(TradingSignalRecord).filter(
                TradingSignalRecord.symbol == symbol,
                TradingSignalRecord.timestamp >= start_time,
                TradingSignalRecord.timestamp <= end_time
            ).order_by(TradingSignalRecord.timestamp).all()
            
            signals = []
            for record in records:
                signal = TradingSignal(
                    timestamp=record.timestamp,
                    symbol=record.symbol,
                    signal_type=SignalType(record.signal_type),
                    price=record.price,
                    level=record.level,
                    confidence=record.confidence,
                    reason=record.reason
                )
                signals.append(signal)
            
            session.close()
            return signals
            
        except Exception as e:
            logger.error(f"Failed to get trading signals: {e}")
            session.close()
            return []
    
    async def cleanup_old_data(self, days_to_keep: int = 30):
        """清理旧数据"""
        try:
            session = self.get_session()
            cutoff_date = datetime.utcnow() - timedelta(days=days_to_keep)
            
            # 清理旧K线数据
            deleted_klines = session.query(KlineRecord).filter(
                KlineRecord.timestamp < cutoff_date
            ).delete()
            
            # 清理旧分型数据
            deleted_fractals = session.query(FractalRecord).filter(
                FractalRecord.timestamp < cutoff_date
            ).delete()
            
            session.commit()
            session.close()
            
            logger.info(f"Cleaned up {deleted_klines} old klines and {deleted_fractals} old fractals")
            
        except Exception as e:
            logger.error(f"Failed to cleanup old data: {e}")
            session.rollback()
            session.close()
