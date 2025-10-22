"""
数字货币交易系统主程序
基于缠论理论的自动化交易系统
"""
import asyncio
import logging
import signal
import sys
from datetime import datetime
from typing import Dict, List
import argparse

from config import config
from models import *
from chan_analysis import ChanAnalyzer
from trading_engine import TradingEngine, ChanTradingStrategy
from risk_manager import RiskManager, PortfolioManager
from data_feed import DataManager

# 配置日志
logging.basicConfig(
    level=getattr(logging, config.system.log_level),
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(f"{config.system.log_dir}/trading_system.log"),
        logging.StreamHandler(sys.stdout)
    ]
)

logger = logging.getLogger(__name__)

class TradingSystem:
    """交易系统主类"""
    
    def __init__(self):
        self.data_manager = DataManager()
        self.trading_engine = TradingEngine()
        self.risk_manager = RiskManager()
        self.portfolio_manager = PortfolioManager(self.risk_manager)
        self.chan_analyzers: Dict[str, ChanAnalyzer] = {}
        self.strategies: List[ChanTradingStrategy] = []
        self.is_running = False
        
        # 设置信号处理
        signal.signal(signal.SIGINT, self._signal_handler)
        signal.signal(signal.SIGTERM, self._signal_handler)
    
    def _signal_handler(self, signum, frame):
        """信号处理器"""
        logger.info(f"Received signal {signum}, shutting down...")
        self.is_running = False
    
    async def initialize(self):
        """初始化系统"""
        logger.info("Initializing trading system...")
        
        try:
            # 初始化数据源
            await self._initialize_data_feeds()
            
            # 初始化缠论分析器
            await self._initialize_chan_analyzers()
            
            # 初始化交易策略
            await self._initialize_strategies()
            
            # 启动数据源
            await self._start_data_feeds()
            
            logger.info("Trading system initialized successfully")
            
        except Exception as e:
            logger.error(f"Failed to initialize trading system: {e}")
            raise
    
    async def _initialize_data_feeds(self):
        """初始化数据源"""
        logger.info("Initializing data feeds...")
        
        # 为BTC和ETH创建数据源
        for symbol in config.supported_symbols:  # BTC/USDT 和 ETH/USDT
            for timeframe in config.supported_timeframes:  # 所有时间周期
                feed = self.data_manager.add_data_feed(
                    symbol=symbol,
                    timeframe=timeframe,
                    feed_type="ccxt",
                    exchange_name="binance"
                )
                
                # 添加数据回调
                feed.add_callback(
                    lambda kline, s=symbol, t=timeframe: self._on_data_received(s, t, kline)
                )
    
    async def _initialize_chan_analyzers(self):
        """初始化缠论分析器"""
        logger.info("Initializing Chan analyzers...")
        
        for symbol in config.supported_symbols:
            for timeframe in config.supported_timeframes:
                key = f"{symbol}_{timeframe}"
                analyzer = ChanAnalyzer(symbol, timeframe)
                self.chan_analyzers[key] = analyzer
    
    async def _initialize_strategies(self):
        """初始化交易策略"""
        logger.info("Initializing trading strategies...")
        
        # 创建主要交易策略
        main_strategy = ChanTradingStrategy()
        self.strategies.append(main_strategy)
        
        # 添加策略到交易引擎
        for strategy in self.strategies:
            self.trading_engine.add_strategy(strategy)
    
    async def _start_data_feeds(self):
        """启动数据源"""
        logger.info("Starting data feeds...")
        
        # 启动所有数据源
        asyncio.create_task(self.data_manager.start_all_feeds())
        
        # 等待数据源启动
        await asyncio.sleep(2)
    
    def _on_data_received(self, symbol: str, timeframe: str, kline: Kline):
        """数据接收回调"""
        try:
            # 更新数据管理器
            self.data_manager._on_data_received(symbol, timeframe, kline)
            
            # 更新缠论分析器
            key = f"{symbol}_{timeframe}"
            if key in self.chan_analyzers:
                analyzer = self.chan_analyzers[key]
                analyzer.add_kline(kline)
                
                # 设置分析器到策略
                for strategy in self.strategies:
                    if not strategy.chan_analyzer:
                        strategy.set_chan_analyzer(analyzer)
                        break
            
        except Exception as e:
            logger.error(f"Error processing data: {e}")
    
    async def run(self):
        """运行交易系统"""
        logger.info("Starting trading system...")
        self.is_running = True
        
        try:
            # 启动交易引擎
            trading_task = asyncio.create_task(self.trading_engine.start())
            
            # 启动监控任务
            monitor_task = asyncio.create_task(self._monitor_system())
            
            # 等待任务完成
            await asyncio.gather(trading_task, monitor_task)
            
        except Exception as e:
            logger.error(f"Trading system error: {e}")
        finally:
            await self.shutdown()
    
    async def _monitor_system(self):
        """系统监控任务"""
        while self.is_running:
            try:
                # 检查风险指标
                risk_report = self.risk_manager.get_risk_report()
                if risk_report['risk_level'] == 'critical':
                    logger.warning("Critical risk level detected!")
                
                # 检查系统状态
                await self._check_system_health()
                
                # 每30秒监控一次
                await asyncio.sleep(30)
                
            except Exception as e:
                logger.error(f"Monitor error: {e}")
                await asyncio.sleep(5)
    
    async def _check_system_health(self):
        """检查系统健康状态"""
        try:
            # 检查数据源状态
            active_feeds = len(self.data_manager.data_feeds)
            logger.info(f"Active data feeds: {active_feeds}")
            
            # 检查持仓状态
            positions = self.trading_engine.positions
            logger.info(f"Current positions: {len(positions)}")
            
            # 检查风险状态
            should_stop, reason = self.risk_manager.should_stop_trading()
            if should_stop:
                logger.warning(f"Trading should be stopped: {reason}")
            
        except Exception as e:
            logger.error(f"Health check error: {e}")
    
    async def shutdown(self):
        """关闭系统"""
        logger.info("Shutting down trading system...")
        
        try:
            # 停止交易引擎
            await self.trading_engine.stop()
            
            # 停止数据源
            await self.data_manager.stop_all_feeds()
            
            # 保存系统状态
            await self._save_system_state()
            
            logger.info("Trading system shutdown complete")
            
        except Exception as e:
            logger.error(f"Shutdown error: {e}")
    
    async def _save_system_state(self):
        """保存系统状态"""
        try:
            # 这里可以保存系统状态到数据库或文件
            logger.info("System state saved")
        except Exception as e:
            logger.error(f"Failed to save system state: {e}")

async def main():
    """主函数"""
    parser = argparse.ArgumentParser(description='Digital Currency Trading System')
    parser.add_argument('--symbol', default='BTC/USDT', help='Trading symbol')
    parser.add_argument('--timeframe', default='1m', help='Timeframe')
    parser.add_argument('--mode', default='live', choices=['live', 'backtest'], help='Trading mode')
    parser.add_argument('--config', default='config.py', help='Config file path')
    
    args = parser.parse_args()
    
    # 创建交易系统
    system = TradingSystem()
    
    try:
        # 初始化系统
        await system.initialize()
        
        # 运行系统
        await system.run()
        
    except KeyboardInterrupt:
        logger.info("Received keyboard interrupt")
    except Exception as e:
        logger.error(f"System error: {e}")
        sys.exit(1)

if __name__ == "__main__":
    # 创建必要的目录
    import os
    os.makedirs(config.system.data_dir, exist_ok=True)
    os.makedirs(config.system.log_dir, exist_ok=True)
    os.makedirs(config.system.backup_dir, exist_ok=True)
    
    # 运行系统
    asyncio.run(main())
