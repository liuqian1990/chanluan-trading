#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Redis缓存模块
提供高性能的实时数据缓存和快速查询
"""
import json
import asyncio
from datetime import datetime, timedelta
from typing import List, Dict, Optional, Any, Union
import logging
import redis.asyncio as redis
from redis.asyncio import Redis

from core.models import Kline, Fractal, Stroke, Segment, TradingSignal, SignalType, TrendDirection

logger = logging.getLogger(__name__)

class RedisCache:
    """Redis缓存管理器"""
    
    def __init__(self, host: str = "localhost", port: int = 6379, db: int = 0, password: Optional[str] = None):
        self.host = host
        self.port = port
        self.db = db
        self.password = password
        
        # 创建Redis连接池
        self.redis_pool = redis.ConnectionPool(
            host=host,
            port=port,
            db=db,
            password=password,
            max_connections=20,
            decode_responses=True
        )
        
        self.redis = Redis(connection_pool=self.redis_pool)
    
    async def get_redis(self) -> Redis:
        """获取Redis连接"""
        return self.redis
    
    # K线数据缓存
    async def cache_kline(self, kline: Kline, ttl: int = 3600) -> bool:
        """缓存K线数据"""
        try:
            redis = await self.get_redis()
            
            key = f"kline:{kline.symbol}:{kline.timeframe}:{kline.timestamp.isoformat()}"
            data = {
                "timestamp": kline.timestamp.isoformat(),
                "open": kline.open,
                "high": kline.high,
                "low": kline.low,
                "close": kline.close,
                "volume": kline.volume,
                "symbol": kline.symbol,
                "timeframe": kline.timeframe
            }
            
            await redis.setex(key, ttl, json.dumps(data))
            
            # 添加到时间序列
            await redis.zadd(f"klines:{kline.symbol}:{kline.timeframe}", {
                key: kline.timestamp.timestamp()
            })
            
            return True
            
        except Exception as e:
            logger.error(f"Failed to cache kline: {e}")
            return False
    
    async def get_cached_klines(self, symbol: str, timeframe: str, limit: int = 100) -> List[Kline]:
        """获取缓存的K线数据"""
        try:
            redis = await self.get_redis()
            
            # 获取最新的K线键
            keys = await redis.zrevrange(
                f"klines:{symbol}:{timeframe}", 
                0, limit - 1
            )
            
            klines = []
            for key in keys:
                data_str = await redis.get(key)
                if data_str:
                    data = json.loads(data_str)
                    kline = Kline(
                        timestamp=datetime.fromisoformat(data["timestamp"]),
                        open=data["open"],
                        high=data["high"],
                        low=data["low"],
                        close=data["close"],
                        volume=data["volume"],
                        symbol=data["symbol"],
                        timeframe=data["timeframe"]
                    )
                    klines.append(kline)
            
            return klines
            
        except Exception as e:
            logger.error(f"Failed to get cached klines: {e}")
            return []
    
    # 分型数据缓存
    async def cache_fractal(self, fractal: Fractal, symbol: str, timeframe: str, ttl: int = 3600) -> bool:
        """缓存分型数据"""
        try:
            redis = await self.get_redis()
            
            key = f"fractal:{symbol}:{timeframe}:{fractal.timestamp.isoformat()}"
            data = {
                "timestamp": fractal.timestamp.isoformat(),
                "price": fractal.price,
                "fractal_type": fractal.fractal_type,
                "level": fractal.level,
                "strength": fractal.strength
            }
            
            await redis.setex(key, ttl, json.dumps(data))
            
            # 添加到分型集合
            await redis.zadd(f"fractals:{symbol}:{timeframe}", {
                key: fractal.timestamp.timestamp()
            })
            
            return True
            
        except Exception as e:
            logger.error(f"Failed to cache fractal: {e}")
            return False
    
    async def get_cached_fractals(self, symbol: str, timeframe: str, limit: int = 50) -> List[Fractal]:
        """获取缓存的分型数据"""
        try:
            redis = await self.get_redis()
            
            keys = await redis.zrevrange(
                f"fractals:{symbol}:{timeframe}", 
                0, limit - 1
            )
            
            fractals = []
            for key in keys:
                data_str = await redis.get(key)
                if data_str:
                    data = json.loads(data_str)
                    fractal = Fractal(
                        timestamp=datetime.fromisoformat(data["timestamp"]),
                        price=data["price"],
                        fractal_type=data["fractal_type"],
                        level=data["level"],
                        strength=data["strength"]
                    )
                    fractals.append(fractal)
            
            return fractals
            
        except Exception as e:
            logger.error(f"Failed to get cached fractals: {e}")
            return []
    
    # 笔数据缓存
    async def cache_stroke(self, stroke: Stroke, symbol: str, timeframe: str, ttl: int = 3600) -> bool:
        """缓存笔数据"""
        try:
            redis = await self.get_redis()
            
            key = f"stroke:{symbol}:{timeframe}:{stroke.start_time.isoformat()}"
            data = {
                "start_time": stroke.start_time.isoformat(),
                "end_time": stroke.end_time.isoformat(),
                "start_price": stroke.start_price,
                "end_price": stroke.end_price,
                "direction": stroke.direction.value,
                "level": stroke.level,
                "strength": stroke.strength,
                "confirmed": stroke.confirmed
            }
            
            await redis.setex(key, ttl, json.dumps(data))
            
            # 添加到笔集合
            await redis.zadd(f"strokes:{symbol}:{timeframe}", {
                key: stroke.start_time.timestamp()
            })
            
            return True
            
        except Exception as e:
            logger.error(f"Failed to cache stroke: {e}")
            return False
    
    async def get_cached_strokes(self, symbol: str, timeframe: str, limit: int = 50) -> List[Stroke]:
        """获取缓存的笔数据"""
        try:
            redis = await self.get_redis()
            
            keys = await redis.zrevrange(
                f"strokes:{symbol}:{timeframe}", 
                0, limit - 1
            )
            
            strokes = []
            for key in keys:
                data_str = await redis.get(key)
                if data_str:
                    data = json.loads(data_str)
                    stroke = Stroke(
                        start_time=datetime.fromisoformat(data["start_time"]),
                        end_time=datetime.fromisoformat(data["end_time"]),
                        start_price=data["start_price"],
                        end_price=data["end_price"],
                        direction=TrendDirection(data["direction"]),
                        level=data["level"],
                        strength=data["strength"],
                        confirmed=data["confirmed"]
                    )
                    strokes.append(stroke)
            
            return strokes
            
        except Exception as e:
            logger.error(f"Failed to get cached strokes: {e}")
            return []
    
    # 交易信号缓存
    async def cache_trading_signal(self, signal: TradingSignal, ttl: int = 3600) -> bool:
        """缓存交易信号"""
        try:
            redis = await self.get_redis()
            
            key = f"signal:{signal.symbol}:{signal.timestamp.isoformat()}"
            data = {
                "timestamp": signal.timestamp.isoformat(),
                "symbol": signal.symbol,
                "signal_type": signal.signal_type.value,
                "price": signal.price,
                "level": signal.level,
                "confidence": signal.confidence,
                "reason": signal.reason
            }
            
            await redis.setex(key, ttl, json.dumps(data))
            
            # 添加到信号集合
            await redis.zadd(f"signals:{signal.symbol}", {
                key: signal.timestamp.timestamp()
            })
            
            return True
            
        except Exception as e:
            logger.error(f"Failed to cache trading signal: {e}")
            return False
    
    async def get_cached_signals(self, symbol: str, limit: int = 20) -> List[TradingSignal]:
        """获取缓存的交易信号"""
        try:
            redis = await self.get_redis()
            
            keys = await redis.zrevrange(f"signals:{symbol}", 0, limit - 1)
            
            signals = []
            for key in keys:
                data_str = await redis.get(key)
                if data_str:
                    data = json.loads(data_str)
                    signal = TradingSignal(
                        timestamp=datetime.fromisoformat(data["timestamp"]),
                        symbol=data["symbol"],
                        signal_type=SignalType(data["signal_type"]),
                        price=data["price"],
                        level=data["level"],
                        confidence=data["confidence"],
                        reason=data["reason"]
                    )
                    signals.append(signal)
            
            return signals
            
        except Exception as e:
            logger.error(f"Failed to get cached signals: {e}")
            return []
    
    # 实时数据缓存
    async def cache_realtime_data(self, symbol: str, data: Dict[str, Any], ttl: int = 60) -> bool:
        """缓存实时数据"""
        try:
            redis = await self.get_redis()
            
            key = f"realtime:{symbol}"
            data["timestamp"] = datetime.utcnow().isoformat()
            
            await redis.setex(key, ttl, json.dumps(data))
            return True
            
        except Exception as e:
            logger.error(f"Failed to cache realtime data: {e}")
            return False
    
    async def get_realtime_data(self, symbol: str) -> Optional[Dict[str, Any]]:
        """获取实时数据"""
        try:
            redis = await self.get_redis()
            
            key = f"realtime:{symbol}"
            data_str = await redis.get(key)
            
            if data_str:
                return json.loads(data_str)
            return None
            
        except Exception as e:
            logger.error(f"Failed to get realtime data: {e}")
            return None
    
    # 分析结果缓存
    async def cache_analysis_result(self, symbol: str, timeframe: str, result: Dict[str, Any], ttl: int = 1800) -> bool:
        """缓存分析结果"""
        try:
            redis = await self.get_redis()
            
            key = f"analysis:{symbol}:{timeframe}"
            result["timestamp"] = datetime.utcnow().isoformat()
            
            await redis.setex(key, ttl, json.dumps(result))
            return True
            
        except Exception as e:
            logger.error(f"Failed to cache analysis result: {e}")
            return False
    
    async def get_analysis_result(self, symbol: str, timeframe: str) -> Optional[Dict[str, Any]]:
        """获取分析结果"""
        try:
            redis = await self.get_redis()
            
            key = f"analysis:{symbol}:{timeframe}"
            data_str = await redis.get(key)
            
            if data_str:
                return json.loads(data_str)
            return None
            
        except Exception as e:
            logger.error(f"Failed to get analysis result: {e}")
            return None
    
    # 系统状态缓存
    async def cache_system_status(self, status: Dict[str, Any], ttl: int = 300) -> bool:
        """缓存系统状态"""
        try:
            redis = await self.get_redis()
            
            key = "system:status"
            status["timestamp"] = datetime.utcnow().isoformat()
            
            await redis.setex(key, ttl, json.dumps(status))
            return True
            
        except Exception as e:
            logger.error(f"Failed to cache system status: {e}")
            return False
    
    async def get_system_status(self) -> Optional[Dict[str, Any]]:
        """获取系统状态"""
        try:
            redis = await self.get_redis()
            
            key = "system:status"
            data_str = await redis.get(key)
            
            if data_str:
                return json.loads(data_str)
            return None
            
        except Exception as e:
            logger.error(f"Failed to get system status: {e}")
            return None
    
    # 清理过期数据
    async def cleanup_expired_data(self):
        """清理过期数据"""
        try:
            redis = await self.get_redis()
            
            # 获取所有键
            keys = await redis.keys("*")
            
            # 检查TTL并删除过期键
            for key in keys:
                ttl = await redis.ttl(key)
                if ttl == -1:  # 没有设置TTL的键
                    await redis.delete(key)
                elif ttl == -2:  # 已过期的键
                    await redis.delete(key)
            
            logger.info("Cleaned up expired cache data")
            
        except Exception as e:
            logger.error(f"Failed to cleanup expired data: {e}")
    
    # 获取缓存统计信息
    async def get_cache_stats(self) -> Dict[str, Any]:
        """获取缓存统计信息"""
        try:
            redis = await self.get_redis()
            
            info = await redis.info()
            
            return {
                "connected_clients": info.get("connected_clients", 0),
                "used_memory": info.get("used_memory", 0),
                "used_memory_human": info.get("used_memory_human", "0B"),
                "keyspace_hits": info.get("keyspace_hits", 0),
                "keyspace_misses": info.get("keyspace_misses", 0),
                "total_commands_processed": info.get("total_commands_processed", 0),
                "uptime_in_seconds": info.get("uptime_in_seconds", 0)
            }
            
        except Exception as e:
            logger.error(f"Failed to get cache stats: {e}")
            return {}
    
    async def close(self):
        """关闭Redis连接"""
        try:
            await self.redis.close()
        except Exception as e:
            logger.error(f"Failed to close Redis connection: {e}")
