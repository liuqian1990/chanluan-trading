#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
存储管理器
统一管理Redis缓存和MySQL数据库
"""
import asyncio
import json
from datetime import datetime, timedelta
from typing import List, Dict, Optional, Any, Tuple
import logging

from .database import DatabaseManager
from .cache import RedisCache
from core.models import Kline, Fractal, Stroke, Segment, TradingSignal

logger = logging.getLogger(__name__)

class StorageManager:
    """存储管理器 - 统一管理Redis和MySQL"""
    
    def __init__(self, 
                 mysql_config: Dict[str, Any],
                 redis_config: Dict[str, Any]):
        """
        初始化存储管理器
        
        Args:
            mysql_config: MySQL配置
            redis_config: Redis配置
        """
        # 初始化数据库管理器
        self.db_manager = DatabaseManager(
            host=mysql_config["host"],
            port=mysql_config["port"],
            user=mysql_config["user"],
            password=mysql_config["password"],
            database=mysql_config["database"]
        )
        
        # 初始化Redis缓存
        self.cache_manager = RedisCache(
            host=redis_config["host"],
            port=redis_config["port"],
            db=redis_config["db"],
            password=redis_config.get("password")
        )
        
        # 缓存策略配置
        self.cache_ttl = {
            "kline": 3600,      # K线数据缓存1小时
            "fractal": 3600,    # 分型数据缓存1小时
            "stroke": 3600,     # 笔数据缓存1小时
            "segment": 7200,    # 线段数据缓存2小时
            "center": 7200,     # 中枢数据缓存2小时
            "signal": 1800,     # 交易信号缓存30分钟
            "realtime": 60,     # 实时数据缓存1分钟
            "analysis": 1800,   # 分析结果缓存30分钟
        }
    
    # K线数据存储
    async def save_kline(self, kline: Kline) -> bool:
        """保存K线数据（缓存+数据库）"""
        try:
            # 先保存到数据库
            db_success = await self.db_manager.save_kline(kline)
            
            # 再缓存到Redis
            cache_success = await self.cache_manager.cache_kline(
                kline, self.cache_ttl["kline"]
            )
            
            return db_success and cache_success
            
        except Exception as e:
            logger.error(f"Failed to save kline: {e}")
            return False
    
    async def get_klines(self, symbol: str, timeframe: str, 
                        start_time: datetime, end_time: datetime) -> List[Kline]:
        """获取K线数据（优先从缓存）"""
        try:
            # 先尝试从缓存获取
            cached_klines = await self.cache_manager.get_cached_klines(
                symbol, timeframe, limit=1000
            )
            
            # 过滤时间范围
            filtered_klines = [
                kline for kline in cached_klines
                if start_time <= kline.timestamp <= end_time
            ]
            
            if filtered_klines:
                logger.info(f"Retrieved {len(filtered_klines)} klines from cache")
                return filtered_klines
            
            # 缓存未命中，从数据库获取
            db_klines = await self.db_manager.get_klines(
                symbol, timeframe, start_time, end_time
            )
            
            # 缓存到Redis
            for kline in db_klines:
                await self.cache_manager.cache_kline(
                    kline, self.cache_ttl["kline"]
                )
            
            logger.info(f"Retrieved {len(db_klines)} klines from database")
            return db_klines
            
        except Exception as e:
            logger.error(f"Failed to get klines: {e}")
            return []
    
    async def get_latest_klines(self, symbol: str, timeframe: str, limit: int = 100) -> List[Kline]:
        """获取最新K线数据"""
        try:
            # 优先从缓存获取
            cached_klines = await self.cache_manager.get_cached_klines(
                symbol, timeframe, limit
            )
            
            if cached_klines:
                return cached_klines
            
            # 从数据库获取
            return await self.db_manager.get_latest_klines(symbol, timeframe, limit)
            
        except Exception as e:
            logger.error(f"Failed to get latest klines: {e}")
            return []
    
    # 分型数据存储
    async def save_fractal(self, fractal: Fractal, symbol: str, timeframe: str) -> bool:
        """保存分型数据"""
        try:
            # 保存到数据库
            db_success = await self.db_manager.save_fractal(fractal, symbol, timeframe)
            
            # 缓存到Redis
            cache_success = await self.cache_manager.cache_fractal(
                fractal, symbol, timeframe, self.cache_ttl["fractal"]
            )
            
            return db_success and cache_success
            
        except Exception as e:
            logger.error(f"Failed to save fractal: {e}")
            return False
    
    async def get_fractals(self, symbol: str, timeframe: str, limit: int = 50) -> List[Fractal]:
        """获取分型数据"""
        try:
            # 优先从缓存获取
            cached_fractals = await self.cache_manager.get_cached_fractals(
                symbol, timeframe, limit
            )
            
            if cached_fractals:
                return cached_fractals
            
            # 从数据库获取（需要实现数据库查询方法）
            # TODO: 实现数据库分型查询
            return []
            
        except Exception as e:
            logger.error(f"Failed to get fractals: {e}")
            return []
    
    # 笔数据存储
    async def save_stroke(self, stroke: Stroke, symbol: str, timeframe: str) -> bool:
        """保存笔数据"""
        try:
            # 保存到数据库
            db_success = await self.db_manager.save_stroke(stroke, symbol, timeframe)
            
            # 缓存到Redis
            cache_success = await self.cache_manager.cache_stroke(
                stroke, symbol, timeframe, self.cache_ttl["stroke"]
            )
            
            return db_success and cache_success
            
        except Exception as e:
            logger.error(f"Failed to save stroke: {e}")
            return False
    
    async def get_strokes(self, symbol: str, timeframe: str, 
                         start_time: datetime, end_time: datetime) -> List[Stroke]:
        """获取笔数据"""
        try:
            # 优先从缓存获取
            cached_strokes = await self.cache_manager.get_cached_strokes(
                symbol, timeframe, limit=1000
            )
            
            # 过滤时间范围
            filtered_strokes = [
                stroke for stroke in cached_strokes
                if start_time <= stroke.start_time <= end_time
            ]
            
            if filtered_strokes:
                return filtered_strokes
            
            # 从数据库获取
            return await self.db_manager.get_strokes(
                symbol, timeframe, start_time, end_time
            )
            
        except Exception as e:
            logger.error(f"Failed to get strokes: {e}")
            return []
    
    # 交易信号存储
    async def save_trading_signal(self, signal: TradingSignal) -> bool:
        """保存交易信号"""
        try:
            # 保存到数据库
            db_success = await self.db_manager.save_trading_signal(signal)
            
            # 缓存到Redis
            cache_success = await self.cache_manager.cache_trading_signal(
                signal, self.cache_ttl["signal"]
            )
            
            return db_success and cache_success
            
        except Exception as e:
            logger.error(f"Failed to save trading signal: {e}")
            return False
    
    async def get_trading_signals(self, symbol: str, 
                                 start_time: datetime, end_time: datetime) -> List[TradingSignal]:
        """获取交易信号"""
        try:
            # 优先从缓存获取
            cached_signals = await self.cache_manager.get_cached_signals(symbol, limit=100)
            
            # 过滤时间范围
            filtered_signals = [
                signal for signal in cached_signals
                if start_time <= signal.timestamp <= end_time
            ]
            
            if filtered_signals:
                return filtered_signals
            
            # 从数据库获取
            return await self.db_manager.get_trading_signals(
                symbol, start_time, end_time
            )
            
        except Exception as e:
            logger.error(f"Failed to get trading signals: {e}")
            return []
    
    # 实时数据管理
    async def update_realtime_data(self, symbol: str, data: Dict[str, Any]) -> bool:
        """更新实时数据"""
        try:
            return await self.cache_manager.cache_realtime_data(
                symbol, data, self.cache_ttl["realtime"]
            )
        except Exception as e:
            logger.error(f"Failed to update realtime data: {e}")
            return False
    
    async def get_realtime_data(self, symbol: str) -> Optional[Dict[str, Any]]:
        """获取实时数据"""
        try:
            return await self.cache_manager.get_realtime_data(symbol)
        except Exception as e:
            logger.error(f"Failed to get realtime data: {e}")
            return None
    
    # 分析结果管理
    async def save_analysis_result(self, symbol: str, timeframe: str, 
                                   result: Dict[str, Any]) -> bool:
        """保存分析结果"""
        try:
            return await self.cache_manager.cache_analysis_result(
                symbol, timeframe, result, self.cache_ttl["analysis"]
            )
        except Exception as e:
            logger.error(f"Failed to save analysis result: {e}")
            return False
    
    async def get_analysis_result(self, symbol: str, timeframe: str) -> Optional[Dict[str, Any]]:
        """获取分析结果"""
        try:
            return await self.cache_manager.get_analysis_result(symbol, timeframe)
        except Exception as e:
            logger.error(f"Failed to get analysis result: {e}")
            return None
    
    # 系统状态管理
    async def update_system_status(self, status: Dict[str, Any]) -> bool:
        """更新系统状态"""
        try:
            return await self.cache_manager.cache_system_status(
                status, self.cache_ttl["realtime"]
            )
        except Exception as e:
            logger.error(f"Failed to update system status: {e}")
            return False
    
    async def get_system_status(self) -> Optional[Dict[str, Any]]:
        """获取系统状态"""
        try:
            return await self.cache_manager.get_system_status()
        except Exception as e:
            logger.error(f"Failed to get system status: {e}")
            return None
    
    # 批量操作
    async def batch_save_klines(self, klines: List[Kline]) -> Tuple[int, int]:
        """批量保存K线数据"""
        success_count = 0
        error_count = 0
        
        for kline in klines:
            try:
                success = await self.save_kline(kline)
                if success:
                    success_count += 1
                else:
                    error_count += 1
            except Exception as e:
                logger.error(f"Failed to save kline {kline.timestamp}: {e}")
                error_count += 1
        
        return success_count, error_count
    
    async def batch_save_strokes(self, strokes: List[Stroke], symbol: str, timeframe: str) -> Tuple[int, int]:
        """批量保存笔数据"""
        success_count = 0
        error_count = 0
        
        for stroke in strokes:
            try:
                success = await self.save_stroke(stroke, symbol, timeframe)
                if success:
                    success_count += 1
                else:
                    error_count += 1
            except Exception as e:
                logger.error(f"Failed to save stroke {stroke.start_time}: {e}")
                error_count += 1
        
        return success_count, error_count
    
    # 数据清理
    async def cleanup_old_data(self, days_to_keep: int = 30):
        """清理旧数据"""
        try:
            # 清理数据库旧数据
            await self.db_manager.cleanup_old_data(days_to_keep)
            
            # 清理Redis过期数据
            await self.cache_manager.cleanup_expired_data()
            
            logger.info(f"Cleaned up data older than {days_to_keep} days")
            
        except Exception as e:
            logger.error(f"Failed to cleanup old data: {e}")
    
    # 系统监控
    async def get_storage_stats(self) -> Dict[str, Any]:
        """获取存储统计信息"""
        try:
            # 获取Redis统计信息
            cache_stats = await self.cache_manager.get_cache_stats()
            
            # 获取数据库统计信息（需要实现）
            db_stats = {
                "status": "connected",
                "pool_size": 20,
                "active_connections": 5
            }
            
            return {
                "cache": cache_stats,
                "database": db_stats,
                "timestamp": datetime.utcnow().isoformat()
            }
            
        except Exception as e:
            logger.error(f"Failed to get storage stats: {e}")
            return {}
    
    # 健康检查
    async def health_check(self) -> Dict[str, Any]:
        """健康检查"""
        try:
            health_status = {
                "status": "healthy",
                "timestamp": datetime.utcnow().isoformat(),
                "components": {}
            }
            
            # 检查Redis连接
            try:
                redis = await self.cache_manager.get_redis()
                await redis.ping()
                health_status["components"]["redis"] = {"status": "healthy"}
            except Exception as e:
                health_status["components"]["redis"] = {"status": "unhealthy", "error": str(e)}
            
            # 检查MySQL连接
            try:
                session = self.db_manager.get_session()
                session.execute("SELECT 1")
                session.close()
                health_status["components"]["mysql"] = {"status": "healthy"}
            except Exception as e:
                health_status["components"]["mysql"] = {"status": "unhealthy", "error": str(e)}
            
            # 整体状态
            all_healthy = all(
                comp["status"] == "healthy" 
                for comp in health_status["components"].values()
            )
            health_status["status"] = "healthy" if all_healthy else "unhealthy"
            
            return health_status
            
        except Exception as e:
            logger.error(f"Health check failed: {e}")
            return {
                "status": "unhealthy",
                "error": str(e),
                "timestamp": datetime.utcnow().isoformat()
            }
    
    async def close(self):
        """关闭存储连接"""
        try:
            await self.cache_manager.close()
            logger.info("Storage manager closed")
        except Exception as e:
            logger.error(f"Failed to close storage manager: {e}")
