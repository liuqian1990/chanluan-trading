#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
重试管理器
提供带指数退避的重试机制
"""
import asyncio
import random
import time
from typing import Callable, Any, Optional, List
import logging

logger = logging.getLogger(__name__)

class RetryManager:
    """重试管理器"""
    
    def __init__(self, 
                 max_retries: int = 3, 
                 base_delay: float = 1.0,
                 max_delay: float = 60.0,
                 jitter: bool = True):
        """
        初始化重试管理器
        
        Args:
            max_retries: 最大重试次数
            base_delay: 基础延迟时间（秒）
            max_delay: 最大延迟时间（秒）
            jitter: 是否添加随机抖动
        """
        self.max_retries = max_retries
        self.base_delay = base_delay
        self.max_delay = max_delay
        self.jitter = jitter
        
        # 重试统计
        self.retry_stats = {
            "total_attempts": 0,
            "successful_retries": 0,
            "failed_retries": 0,
            "total_delay": 0.0
        }
    
    async def execute_with_retry(self, 
                                func: Callable, 
                                *args, 
                                **kwargs) -> Any:
        """
        带重试的执行
        
        Args:
            func: 要执行的函数
            *args: 函数参数
            **kwargs: 函数关键字参数
            
        Returns:
            函数执行结果
            
        Raises:
            最后一次重试的异常
        """
        last_exception = None
        
        for attempt in range(self.max_retries + 1):
            try:
                start_time = time.time()
                result = await func(*args, **kwargs)
                
                # 记录成功统计
                if attempt > 0:
                    self.retry_stats["successful_retries"] += 1
                
                self.retry_stats["total_attempts"] += 1
                return result
                
            except Exception as e:
                last_exception = e
                
                if attempt == self.max_retries:
                    # 最后一次重试失败
                    self.retry_stats["failed_retries"] += 1
                    logger.error(f"重试失败，已达到最大重试次数 {self.max_retries}: {e}")
                    raise e
                
                # 计算延迟时间
                delay = self._calculate_delay(attempt)
                self.retry_stats["total_delay"] += delay
                
                logger.warning(f"重试 {attempt + 1}/{self.max_retries}: {e}, 延迟 {delay:.2f}秒")
                await asyncio.sleep(delay)
        
        # 理论上不会到达这里
        raise last_exception
    
    def _calculate_delay(self, attempt: int) -> float:
        """计算延迟时间"""
        # 指数退避
        delay = self.base_delay * (2 ** attempt)
        
        # 限制最大延迟
        delay = min(delay, self.max_delay)
        
        # 添加随机抖动
        if self.jitter:
            jitter_range = delay * 0.1  # 10%的抖动范围
            delay += random.uniform(-jitter_range, jitter_range)
        
        return max(0, delay)
    
    def get_stats(self) -> dict:
        """获取重试统计"""
        return self.retry_stats.copy()
    
    def reset_stats(self):
        """重置统计"""
        self.retry_stats = {
            "total_attempts": 0,
            "successful_retries": 0,
            "failed_retries": 0,
            "total_delay": 0.0
        }

class NetworkRetryManager(RetryManager):
    """网络请求重试管理器"""
    
    def __init__(self, max_retries: int = 5, base_delay: float = 0.5):
        super().__init__(max_retries, base_delay, max_delay=30.0, jitter=True)
    
    async def execute_network_request(self, func: Callable, *args, **kwargs) -> Any:
        """执行网络请求（带重试）"""
        return await self.execute_with_retry(func, *args, **kwargs)

class DatabaseRetryManager(RetryManager):
    """数据库操作重试管理器"""
    
    def __init__(self, max_retries: int = 3, base_delay: float = 1.0):
        super().__init__(max_retries, base_delay, max_delay=10.0, jitter=False)
    
    async def execute_database_operation(self, func: Callable, *args, **kwargs) -> Any:
        """执行数据库操作（带重试）"""
        return await self.execute_with_retry(func, *args, **kwargs)

class TradingRetryManager(RetryManager):
    """交易操作重试管理器"""
    
    def __init__(self, max_retries: int = 5, base_delay: float = 1.0):
        super().__init__(max_retries, base_delay, max_delay=30.0, jitter=True)
    
    async def execute_trading_operation(self, func: Callable, *args, **kwargs) -> Any:
        """执行交易操作（带重试）"""
        return await self.execute_with_retry(func, *args, **kwargs)

class RetryDecorator:
    """重试装饰器"""
    
    def __init__(self, 
                 max_retries: int = 3, 
                 base_delay: float = 1.0,
                 exceptions: tuple = (Exception,)):
        self.max_retries = max_retries
        self.base_delay = base_delay
        self.exceptions = exceptions
    
    def __call__(self, func: Callable) -> Callable:
        """装饰器实现"""
        async def wrapper(*args, **kwargs):
            retry_manager = RetryManager(
                max_retries=self.max_retries,
                base_delay=self.base_delay
            )
            
            return await retry_manager.execute_with_retry(func, *args, **kwargs)
        
        return wrapper

# 预定义的重试装饰器
def retry_network(max_retries: int = 5, base_delay: float = 0.5):
    """网络请求重试装饰器"""
    return RetryDecorator(max_retries, base_delay, (ConnectionError, TimeoutError))

def retry_database(max_retries: int = 3, base_delay: float = 1.0):
    """数据库操作重试装饰器"""
    return RetryDecorator(max_retries, base_delay, (Exception,))

def retry_trading(max_retries: int = 5, base_delay: float = 1.0):
    """交易操作重试装饰器"""
    return RetryDecorator(max_retries, base_delay, (Exception,))

# 使用示例
"""
# 装饰器使用
@retry_network(max_retries=3, base_delay=1.0)
async def fetch_data():
    # 网络请求代码
    pass

# 管理器使用
retry_manager = NetworkRetryManager()
result = await retry_manager.execute_network_request(fetch_data)
"""
