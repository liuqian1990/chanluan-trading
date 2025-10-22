#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
存储配置
Redis + MySQL 存储配置
"""
import os
from typing import Dict, Any

# MySQL配置
MYSQL_CONFIG = {
    "host": os.getenv("MYSQL_HOST", "localhost"),
    "port": int(os.getenv("MYSQL_PORT", "3306")),
    "user": os.getenv("MYSQL_USER", "chanluan"),
    "password": os.getenv("MYSQL_PASSWORD", "chanluan123"),
    "database": os.getenv("MYSQL_DATABASE", "chanluan_trading"),
    "charset": "utf8mb4",
    "pool_size": 20,
    "max_overflow": 30,
    "pool_pre_ping": True
}

# Redis配置
REDIS_CONFIG = {
    "host": os.getenv("REDIS_HOST", "localhost"),
    "port": int(os.getenv("REDIS_PORT", "6379")),
    "db": int(os.getenv("REDIS_DB", "0")),
    "password": os.getenv("REDIS_PASSWORD", None),
    "max_connections": 20,
    "decode_responses": True
}

# 缓存TTL配置（秒）
CACHE_TTL = {
    "kline": 3600,      # K线数据缓存1小时
    "fractal": 3600,    # 分型数据缓存1小时
    "stroke": 3600,     # 笔数据缓存1小时
    "segment": 7200,    # 线段数据缓存2小时
    "center": 7200,     # 中枢数据缓存2小时
    "signal": 1800,     # 交易信号缓存30分钟
    "realtime": 60,     # 实时数据缓存1分钟
    "analysis": 1800,   # 分析结果缓存30分钟
    "system_status": 300  # 系统状态缓存5分钟
}

# 数据保留策略
DATA_RETENTION = {
    "klines": 30,       # K线数据保留30天
    "fractals": 30,     # 分型数据保留30天
    "strokes": 90,      # 笔数据保留90天
    "segments": 180,    # 线段数据保留180天
    "centers": 365,   # 中枢数据保留1年
    "signals": 30,     # 交易信号保留30天
    "backups": 365     # 备份数据保留1年
}

# 性能配置
PERFORMANCE_CONFIG = {
    "batch_size": 1000,        # 批量操作大小
    "cache_warmup": True,      # 启动时预热缓存
    "async_operations": True,   # 异步操作
    "connection_pool": True,   # 连接池
    "compression": True,        # 数据压缩
    "indexing": True           # 自动索引
}

# 监控配置
MONITORING_CONFIG = {
    "health_check_interval": 60,    # 健康检查间隔（秒）
    "stats_collection": True,       # 统计信息收集
    "alert_thresholds": {
        "memory_usage": 0.8,        # 内存使用率阈值
        "connection_count": 100,    # 连接数阈值
        "response_time": 1000       # 响应时间阈值（毫秒）
    }
}

def get_mysql_config() -> Dict[str, Any]:
    """获取MySQL配置"""
    return MYSQL_CONFIG.copy()

def get_redis_config() -> Dict[str, Any]:
    """获取Redis配置"""
    return REDIS_CONFIG.copy()

def get_cache_ttl() -> Dict[str, int]:
    """获取缓存TTL配置"""
    return CACHE_TTL.copy()

def get_data_retention() -> Dict[str, int]:
    """获取数据保留策略"""
    return DATA_RETENTION.copy()

def get_performance_config() -> Dict[str, Any]:
    """获取性能配置"""
    return PERFORMANCE_CONFIG.copy()

def get_monitoring_config() -> Dict[str, Any]:
    """获取监控配置"""
    return MONITORING_CONFIG.copy()
