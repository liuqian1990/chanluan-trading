#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
缠论交易系统主启动文件
统一管理系统启动、配置和运行
"""
import asyncio
import yaml
import signal
import sys
from pathlib import Path
from datetime import datetime
from typing import Dict, Any, Optional
import logging

# 设置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('logs/chanluan.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

# 添加项目路径
sys.path.insert(0, str(Path(__file__).parent / "src"))

from storage.storage_manager import StorageManager
from config.storage_config import get_mysql_config, get_redis_config
from core.data_feed import DataManager
from trading.risk_manager import RiskManager
from trading.trading_engine import TradingEngine
from trading.state_manager import TradingStateManager
from analysis.chan_analysis import ChanAnalyzer
from core.health_monitor import HealthMonitor, check_database_connection, check_data_feed, check_trading_engine
from core.retry_manager import NetworkRetryManager, DatabaseRetryManager, TradingRetryManager

class ChanluanTradingSystem:
    """缠论交易系统主类"""
    
    def __init__(self, config_path: str = "config/trading_config.yml"):
        self.config_path = config_path
        self.config = self._load_config()
        
        # 系统组件
        self.storage_manager: Optional[StorageManager] = None
        self.data_manager: Optional[DataManager] = None
        self.risk_manager: Optional[RiskManager] = None
        self.trading_engine: Optional[TradingEngine] = None
        self.state_manager: Optional[TradingStateManager] = None
        self.health_monitor: Optional[HealthMonitor] = None
        
        # 重试管理器
        self.network_retry_manager = NetworkRetryManager()
        self.database_retry_manager = DatabaseRetryManager()
        self.trading_retry_manager = TradingRetryManager()
        
        # 系统状态
        self.is_running = False
        self.start_time = None
        
        # 信号处理
        self._setup_signal_handlers()
    
    def _load_config(self) -> Dict[str, Any]:
        """加载配置文件"""
        config_file = Path(self.config_path)
        if not config_file.exists():
            logger.error(f"配置文件不存在: {self.config_path}")
            sys.exit(1)
        
        try:
            with open(config_file, 'r', encoding='utf-8') as f:
                config = yaml.safe_load(f)
            
            logger.info(f"配置文件加载成功: {self.config_path}")
            return config
            
        except Exception as e:
            logger.error(f"配置文件加载失败: {e}")
            sys.exit(1)
    
    def _setup_signal_handlers(self):
        """设置信号处理器"""
        def signal_handler(signum, frame):
            logger.info(f"收到信号 {signum}，正在停止系统...")
            asyncio.create_task(self.stop())
        
        signal.signal(signal.SIGINT, signal_handler)
        signal.signal(signal.SIGTERM, signal_handler)
    
    async def initialize(self):
        """初始化系统组件"""
        try:
            logger.info("开始初始化系统组件...")
            
            # 1. 初始化存储管理器
            mysql_config = get_mysql_config()
            redis_config = get_redis_config()
            self.storage_manager = StorageManager(mysql_config, redis_config)
            
            # 测试存储连接
            health = await self.storage_manager.health_check()
            if health['status'] != 'healthy':
                raise Exception(f"存储系统不健康: {health}")
            
            logger.info("✅ 存储管理器初始化完成")
            
            # 2. 初始化数据管理器
            self.data_manager = DataManager()
            await self.data_manager.initialize()
            logger.info("✅ 数据管理器初始化完成")
            
            # 3. 初始化风险管理器
            risk_config = self.config.get('trading', {}).get('risk', {})
            self.risk_manager = RiskManager(risk_config)
            logger.info("✅ 风险管理器初始化完成")
            
            # 4. 初始化交易引擎
            trading_config = self.config.get('trading', {})
            self.trading_engine = TradingEngine(trading_config)
            logger.info("✅ 交易引擎初始化完成")
            
            # 5. 初始化状态管理器
            self.state_manager = TradingStateManager(self.storage_manager)
            logger.info("✅ 状态管理器初始化完成")
            
            # 6. 初始化健康监控器
            self.health_monitor = HealthMonitor(
                check_interval=self.config.get('monitoring', {}).get('health_check_interval', 60),
                alert_threshold=3
            )
            
            # 添加健康检查
            self._setup_health_checks()
            
            # 添加告警回调
            self.health_monitor.add_alert_callback(self._alert_callback)
            
            logger.info("✅ 健康监控器初始化完成")
            
            logger.info("🎉 系统组件初始化完成")
            
        except Exception as e:
            logger.error(f"系统初始化失败: {e}")
            raise
    
    def _setup_health_checks(self):
        """设置健康检查"""
        # 数据库连接检查
        self.health_monitor.add_health_check(
            "database",
            lambda: check_database_connection(self.storage_manager),
            interval=60,
            timeout=10
        )
        
        # 数据源检查
        self.health_monitor.add_health_check(
            "data_feed",
            lambda: check_data_feed(self.data_manager),
            interval=120,
            timeout=15
        )
        
        # 交易引擎检查
        self.health_monitor.add_health_check(
            "trading_engine",
            lambda: check_trading_engine(self.trading_engine),
            interval=60,
            timeout=10
        )
    
    async def _alert_callback(self, alert_data: Dict[str, Any]):
        """告警回调函数"""
        logger.warning(f"🚨 系统告警: {alert_data['title']} - {alert_data['message']}")
        
        # 这里可以添加更多的告警处理逻辑
        # 比如发送邮件、短信、钉钉通知等
    
    async def start(self):
        """启动系统"""
        try:
            logger.info("🚀 启动缠论交易系统...")
            
            # 初始化系统
            await self.initialize()
            
            # 恢复交易状态
            await self._recover_trading_state()
            
            # 启动交易引擎
            await self.trading_engine.start()
            
            # 启动健康监控
            health_task = asyncio.create_task(self.health_monitor.start_monitoring())
            
            # 启动状态定期保存
            state_task = asyncio.create_task(self.state_manager.start_periodic_save(60))
            
            # 启动数据更新监控
            data_task = asyncio.create_task(self._monitor_data_updates())
            
            self.is_running = True
            self.start_time = datetime.now()
            
            logger.info("✅ 系统启动成功")
            logger.info(f"📊 系统状态: {await self.get_system_status()}")
            
            # 保持运行
            await asyncio.gather(health_task, state_task, data_task)
            
        except Exception as e:
            logger.error(f"系统启动失败: {e}")
            await self._emergency_shutdown()
            raise
    
    async def stop(self):
        """停止系统"""
        if not self.is_running:
            logger.info("系统未运行")
            return
        
        try:
            logger.info("🛑 正在停止系统...")
            
            self.is_running = False
            
            # 停止交易引擎
            if self.trading_engine:
                await self.trading_engine.stop()
                logger.info("✅ 交易引擎已停止")
            
            # 保存当前状态
            if self.state_manager:
                await self.state_manager.save_current_state()
                logger.info("✅ 交易状态已保存")
            
            # 停止健康监控
            if self.health_monitor:
                await self.health_monitor.stop_monitoring()
                logger.info("✅ 健康监控已停止")
            
            # 关闭存储连接
            if self.storage_manager:
                await self.storage_manager.close()
                logger.info("✅ 存储连接已关闭")
            
            logger.info("🎉 系统已安全停止")
            
        except Exception as e:
            logger.error(f"系统停止异常: {e}")
    
    async def _recover_trading_state(self):
        """恢复交易状态"""
        try:
            logger.info("🔄 恢复交易状态...")
            
            success = await self.state_manager.recover_state()
            if success:
                logger.info("✅ 交易状态恢复成功")
            else:
                logger.warning("⚠️ 交易状态恢复失败，将以空状态启动")
            
        except Exception as e:
            logger.error(f"交易状态恢复异常: {e}")
    
    async def _monitor_data_updates(self):
        """监控数据更新"""
        while self.is_running:
            try:
                # 更新数据时间
                self.state_manager.update_data_time()
                
                # 等待下次检查
                await asyncio.sleep(30)
                
            except Exception as e:
                logger.error(f"数据更新监控异常: {e}")
                await asyncio.sleep(30)
    
    async def _emergency_shutdown(self):
        """紧急关闭"""
        try:
            logger.critical("🚨 执行紧急关闭...")
            
            # 停止所有新交易
            if self.trading_engine:
                await self.trading_engine.emergency_stop()
            
            # 保存当前状态
            if self.state_manager:
                await self.state_manager.save_current_state()
            
            logger.critical("紧急关闭完成")
            
        except Exception as e:
            logger.critical(f"紧急关闭异常: {e}")
    
    async def get_system_status(self) -> Dict[str, Any]:
        """获取系统状态"""
        try:
            status = {
                "system_status": "running" if self.is_running else "stopped",
                "start_time": self.start_time.isoformat() if self.start_time else None,
                "uptime": (datetime.now() - self.start_time).total_seconds() if self.start_time else 0,
                "components": {}
            }
            
            # 获取各组件状态
            if self.storage_manager:
                storage_health = await self.storage_manager.health_check()
                status["components"]["storage"] = storage_health
            
            if self.state_manager:
                state_status = await self.state_manager.get_system_status()
                status["components"]["state"] = state_status
            
            if self.health_monitor:
                health_status = await self.health_monitor.get_health_status()
                status["components"]["health"] = health_status
            
            return status
            
        except Exception as e:
            logger.error(f"获取系统状态失败: {e}")
            return {"system_status": "error", "error": str(e)}
    
    async def restart(self):
        """重启系统"""
        logger.info("🔄 重启系统...")
        await self.stop()
        await asyncio.sleep(5)  # 等待5秒
        await self.start()

async def main():
    """主函数"""
    # 创建系统实例
    system = ChanluanTradingSystem()
    
    try:
        # 启动系统
        await system.start()
        
    except KeyboardInterrupt:
        logger.info("收到停止信号")
    except Exception as e:
        logger.error(f"系统运行异常: {e}")
    finally:
        # 停止系统
        await system.stop()

if __name__ == "__main__":
    # 创建日志目录
    Path("logs").mkdir(exist_ok=True)
    
    # 运行系统
    asyncio.run(main())
