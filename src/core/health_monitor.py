#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
健康监控系统
监控系统各个组件的健康状态
"""
import asyncio
import time
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any, Callable
import logging

logger = logging.getLogger(__name__)

class HealthCheck:
    """健康检查项"""
    
    def __init__(self, name: str, check_func: Callable, interval: int = 60, timeout: int = 10):
        self.name = name
        self.check_func = check_func
        self.interval = interval
        self.timeout = timeout
        self.last_check = None
        self.last_result = None
        self.consecutive_failures = 0
        self.total_checks = 0
        self.total_failures = 0
    
    async def run_check(self) -> Dict[str, Any]:
        """执行健康检查"""
        start_time = time.time()
        
        try:
            # 设置超时
            result = await asyncio.wait_for(
                self.check_func(), 
                timeout=self.timeout
            )
            
            duration = time.time() - start_time
            self.last_check = datetime.now()
            self.last_result = result
            self.consecutive_failures = 0
            self.total_checks += 1
            
            return {
                "name": self.name,
                "status": "healthy",
                "result": result,
                "duration": duration,
                "timestamp": self.last_check.isoformat()
            }
            
        except asyncio.TimeoutError:
            duration = time.time() - start_time
            self.consecutive_failures += 1
            self.total_failures += 1
            self.total_checks += 1
            
            return {
                "name": self.name,
                "status": "timeout",
                "error": f"检查超时 ({self.timeout}s)",
                "duration": duration,
                "timestamp": datetime.now().isoformat()
            }
            
        except Exception as e:
            duration = time.time() - start_time
            self.consecutive_failures += 1
            self.total_failures += 1
            self.total_checks += 1
            
            return {
                "name": self.name,
                "status": "unhealthy",
                "error": str(e),
                "duration": duration,
                "timestamp": datetime.now().isoformat()
            }

class HealthMonitor:
    """健康监控器"""
    
    def __init__(self, check_interval: int = 60, alert_threshold: int = 3):
        self.check_interval = check_interval
        self.alert_threshold = alert_threshold
        self.health_checks: List[HealthCheck] = []
        self.alert_callbacks: List[Callable] = []
        self.is_running = False
        self.last_data_time = None
        self.data_timeout = 300  # 5分钟无数据告警
        
        # 监控统计
        self.monitor_stats = {
            "start_time": None,
            "total_checks": 0,
            "healthy_checks": 0,
            "unhealthy_checks": 0,
            "alerts_sent": 0
        }
    
    def add_health_check(self, name: str, check_func: Callable, 
                        interval: int = 60, timeout: int = 10):
        """添加健康检查项"""
        health_check = HealthCheck(name, check_func, interval, timeout)
        self.health_checks.append(health_check)
        logger.info(f"添加健康检查: {name}")
    
    def add_alert_callback(self, callback: Callable):
        """添加告警回调"""
        self.alert_callbacks.append(callback)
        logger.info("添加告警回调")
    
    async def start_monitoring(self):
        """启动健康监控"""
        if self.is_running:
            logger.warning("健康监控已在运行")
            return
        
        self.is_running = True
        self.monitor_stats["start_time"] = datetime.now()
        
        logger.info("启动健康监控")
        
        # 启动各个健康检查任务
        tasks = []
        for health_check in self.health_checks:
            task = asyncio.create_task(self._run_periodic_check(health_check))
            tasks.append(task)
        
        # 启动数据超时检查
        data_task = asyncio.create_task(self._check_data_timeout())
        tasks.append(data_task)
        
        # 等待所有任务
        try:
            await asyncio.gather(*tasks)
        except Exception as e:
            logger.error(f"健康监控异常: {e}")
        finally:
            self.is_running = False
    
    async def stop_monitoring(self):
        """停止健康监控"""
        self.is_running = False
        logger.info("停止健康监控")
    
    async def _run_periodic_check(self, health_check: HealthCheck):
        """运行定期健康检查"""
        while self.is_running:
            try:
                # 执行健康检查
                result = await health_check.run_check()
                
                # 更新统计
                self.monitor_stats["total_checks"] += 1
                if result["status"] == "healthy":
                    self.monitor_stats["healthy_checks"] += 1
                else:
                    self.monitor_stats["unhealthy_checks"] += 1
                
                # 检查是否需要告警
                if (health_check.consecutive_failures >= self.alert_threshold and 
                    health_check.consecutive_failures == self.alert_threshold):
                    await self._send_alert(f"健康检查连续失败: {health_check.name}", result)
                
                # 记录日志
                if result["status"] == "healthy":
                    logger.debug(f"健康检查通过: {health_check.name}")
                else:
                    logger.warning(f"健康检查失败: {health_check.name} - {result.get('error', 'Unknown error')}")
                
                # 等待下次检查
                await asyncio.sleep(health_check.interval)
                
            except Exception as e:
                logger.error(f"健康检查任务异常: {health_check.name} - {e}")
                await asyncio.sleep(health_check.interval)
    
    async def _check_data_timeout(self):
        """检查数据超时"""
        while self.is_running:
            try:
                if self.last_data_time:
                    time_since_update = (datetime.now() - self.last_data_time).total_seconds()
                    if time_since_update > self.data_timeout:
                        await self._send_alert(
                            "数据更新超时", 
                            f"超过{self.data_timeout}秒未收到数据更新"
                        )
                
                await asyncio.sleep(30)  # 每30秒检查一次
                
            except Exception as e:
                logger.error(f"数据超时检查异常: {e}")
                await asyncio.sleep(30)
    
    async def _send_alert(self, title: str, message: Any):
        """发送告警"""
        try:
            alert_data = {
                "title": title,
                "message": message,
                "timestamp": datetime.now().isoformat(),
                "severity": "warning"
            }
            
            # 调用所有告警回调
            for callback in self.alert_callbacks:
                try:
                    await callback(alert_data)
                except Exception as e:
                    logger.error(f"告警回调异常: {e}")
            
            self.monitor_stats["alerts_sent"] += 1
            logger.warning(f"发送告警: {title}")
            
        except Exception as e:
            logger.error(f"发送告警异常: {e}")
    
    def update_data_time(self):
        """更新数据时间"""
        self.last_data_time = datetime.now()
    
    async def get_health_status(self) -> Dict[str, Any]:
        """获取健康状态"""
        try:
            # 执行所有健康检查
            check_results = []
            for health_check in self.health_checks:
                result = await health_check.run_check()
                check_results.append(result)
            
            # 计算整体状态
            healthy_count = sum(1 for r in check_results if r["status"] == "healthy")
            total_count = len(check_results)
            overall_status = "healthy" if healthy_count == total_count else "unhealthy"
            
            return {
                "overall_status": overall_status,
                "healthy_checks": healthy_count,
                "total_checks": total_count,
                "check_results": check_results,
                "monitor_stats": self.monitor_stats.copy(),
                "last_data_time": self.last_data_time.isoformat() if self.last_data_time else None,
                "timestamp": datetime.now().isoformat()
            }
            
        except Exception as e:
            logger.error(f"获取健康状态失败: {e}")
            return {
                "overall_status": "error",
                "error": str(e),
                "timestamp": datetime.now().isoformat()
            }
    
    def get_monitor_stats(self) -> Dict[str, Any]:
        """获取监控统计"""
        return self.monitor_stats.copy()

# 预定义的健康检查函数
async def check_database_connection(storage_manager) -> Dict[str, Any]:
    """检查数据库连接"""
    try:
        health = await storage_manager.health_check()
        return {
            "database_status": health.get("components", {}).get("mysql", {}).get("status", "unknown"),
            "cache_status": health.get("components", {}).get("redis", {}).get("status", "unknown")
        }
    except Exception as e:
        raise Exception(f"数据库连接检查失败: {e}")

async def check_data_feed(data_manager) -> Dict[str, Any]:
    """检查数据源连接"""
    try:
        # 尝试获取最新数据
        latest_data = await data_manager.get_latest_data("BTC/USDT", "1h", limit=1)
        return {
            "data_count": len(latest_data),
            "latest_timestamp": latest_data[0].timestamp.isoformat() if latest_data else None
        }
    except Exception as e:
        raise Exception(f"数据源检查失败: {e}")

async def check_trading_engine(trading_engine) -> Dict[str, Any]:
    """检查交易引擎状态"""
    try:
        status = await trading_engine.get_status()
        return {
            "engine_status": status.get("status", "unknown"),
            "active_strategies": status.get("active_strategies", 0),
            "positions_count": status.get("positions_count", 0)
        }
    except Exception as e:
        raise Exception(f"交易引擎检查失败: {e}")

async def check_memory_usage() -> Dict[str, Any]:
    """检查内存使用情况"""
    try:
        import psutil
        process = psutil.Process()
        memory_info = process.memory_info()
        
        return {
            "memory_usage_mb": memory_info.rss / 1024 / 1024,
            "memory_percent": process.memory_percent(),
            "cpu_percent": process.cpu_percent()
        }
    except Exception as e:
        raise Exception(f"内存使用检查失败: {e}")

# 使用示例
"""
# 创建健康监控器
health_monitor = HealthMonitor(check_interval=60, alert_threshold=3)

# 添加健康检查
health_monitor.add_health_check(
    "database", 
    lambda: check_database_connection(storage_manager),
    interval=60,
    timeout=10
)

# 添加告警回调
async def alert_callback(alert_data):
    print(f"告警: {alert_data['title']} - {alert_data['message']}")

health_monitor.add_alert_callback(alert_callback)

# 启动监控
await health_monitor.start_monitoring()
"""
