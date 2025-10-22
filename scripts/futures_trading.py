#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
合约交易系统
基于缠论理论的合约交易系统
"""
import asyncio
import logging
import signal
import sys
from datetime import datetime, timedelta
from typing import Dict, List, Optional
import pandas as pd
import numpy as np

from leverage_config import futures_config
from models import *
from chan_analysis import ChanAnalyzer
from trading_engine import TradingEngine, ChanTradingStrategy
from risk_manager import RiskManager, PortfolioManager
from data_feed import DataManager

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('logs/futures_trading.log'),
        logging.StreamHandler(sys.stdout)
    ]
)

logger = logging.getLogger(__name__)

class FuturesTradingSystem:
    """合约交易系统"""
    
    def __init__(self):
        self.symbols = ["BTC/USDT", "ETH/USDT"]
        self.timeframes = ["1m", "3m", "5m", "15m", "1h"]
        
        self.data_manager = DataManager()
        self.trading_engine = TradingEngine("binance")
        self.risk_manager = RiskManager()
        self.portfolio_manager = PortfolioManager(self.risk_manager)
        
        # 缠论分析器
        self.btc_analyzers: Dict[str, ChanAnalyzer] = {}
        self.eth_analyzers: Dict[str, ChanAnalyzer] = {}
        
        # 交易策略
        self.btc_strategy = ChanTradingStrategy()
        self.eth_strategy = ChanTradingStrategy()
        
        # 合约交易特有属性
        self.leverage = futures_config.futures.default_leverage
        self.margin_ratio = futures_config.futures.margin_ratio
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
        logger.info("🚀 初始化合约交易系统...")
        
        try:
            # 初始化数据源
            await self._initialize_data_feeds()
            
            # 初始化缠论分析器
            await self._initialize_chan_analyzers()
            
            # 初始化交易策略
            await self._initialize_strategies()
            
            # 启动数据源
            await self._start_data_feeds()
            
            logger.info("✅ 合约交易系统初始化完成")
            
        except Exception as e:
            logger.error(f"❌ 初始化失败: {e}")
            raise
    
    async def _initialize_data_feeds(self):
        """初始化数据源"""
        logger.info("📊 初始化合约数据源...")
        
        for symbol in self.symbols:
            for timeframe in self.timeframes:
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
                
                logger.info(f"  ✓ {symbol} {timeframe} 合约数据源已配置")
    
    async def _initialize_chan_analyzers(self):
        """初始化缠论分析器"""
        logger.info("🔍 初始化合约缠论分析器...")
        
        # BTC分析器
        for timeframe in self.timeframes:
            analyzer = ChanAnalyzer("BTC/USDT", timeframe)
            # 设置合约交易优化参数
            self._configure_analyzer_for_futures(analyzer, timeframe)
            self.btc_analyzers[timeframe] = analyzer
            logger.info(f"  ✓ BTC {timeframe} 合约分析器已创建")
        
        # ETH分析器
        for timeframe in self.timeframes:
            analyzer = ChanAnalyzer("ETH/USDT", timeframe)
            # 设置合约交易优化参数
            self._configure_analyzer_for_futures(analyzer, timeframe)
            self.eth_analyzers[timeframe] = analyzer
            logger.info(f"  ✓ ETH {timeframe} 合约分析器已创建")
    
    def _configure_analyzer_for_futures(self, analyzer: ChanAnalyzer, timeframe: str):
        """为合约交易配置分析器"""
        # 获取合约交易优化参数
        chan_config = futures_config.pairs.chan_levels.get(timeframe, {})
        
        # 设置更敏感的参数用于合约交易
        analyzer.min_swing_pct = chan_config.get('min_swing', 0.0002)
        analyzer.trend_strength_threshold = chan_config.get('trend_threshold', 0.001)
        analyzer.signal_weight = chan_config.get('signal_weight', 0.5)
    
    async def _initialize_strategies(self):
        """初始化交易策略"""
        logger.info("📈 初始化合约交易策略...")
        
        # 设置BTC策略
        self.btc_strategy.name = "BTC Futures Chan Strategy"
        self.btc_strategy.risk_params.update({
            'max_position_size': futures_config.futures.max_position_ratio,
            'stop_loss_pct': futures_config.futures.stop_loss_pct,
            'take_profit_pct': futures_config.futures.take_profit_pct,
            'max_daily_trades': 20  # 合约交易允许更多交易次数
        })
        self.trading_engine.add_strategy(self.btc_strategy)
        
        # 设置ETH策略
        self.eth_strategy.name = "ETH Futures Chan Strategy"
        self.eth_strategy.risk_params.update({
            'max_position_size': futures_config.futures.max_position_ratio,
            'stop_loss_pct': futures_config.futures.stop_loss_pct,
            'take_profit_pct': futures_config.futures.take_profit_pct,
            'max_daily_trades': 20
        })
        self.trading_engine.add_strategy(self.eth_strategy)
        
        logger.info("  ✓ BTC和ETH合约交易策略已配置")
    
    async def _start_data_feeds(self):
        """启动数据源"""
        logger.info("🔄 启动合约数据源...")
        
        # 启动所有数据源
        asyncio.create_task(self.data_manager.start_all_feeds())
        
        # 等待数据源启动
        await asyncio.sleep(3)
        logger.info("  ✓ 合约数据源启动完成")
    
    def _on_data_received(self, symbol: str, timeframe: str, kline: Kline):
        """数据接收回调"""
        try:
            # 更新数据管理器
            self.data_manager._on_data_received(symbol, timeframe, kline)
            
            # 更新对应的缠论分析器
            if symbol == "BTC/USDT" and timeframe in self.btc_analyzers:
                analyzer = self.btc_analyzers[timeframe]
                analyzer.add_kline(kline)
                
                # 设置分析器到BTC策略
                if not self.btc_strategy.chan_analyzer:
                    self.btc_strategy.set_chan_analyzer(analyzer)
            
            elif symbol == "ETH/USDT" and timeframe in self.eth_analyzers:
                analyzer = self.eth_analyzers[timeframe]
                analyzer.add_kline(kline)
                
                # 设置分析器到ETH策略
                if not self.eth_strategy.chan_analyzer:
                    self.eth_strategy.set_chan_analyzer(analyzer)
            
            # 记录数据接收
            logger.debug(f"📈 {symbol} {timeframe} 合约数据已更新: {kline.close}")
            
        except Exception as e:
            logger.error(f"❌ 合约数据处理错误: {e}")
    
    async def run(self):
        """运行合约交易系统"""
        logger.info("🎯 启动合约交易系统...")
        self.is_running = True
        
        try:
            # 启动交易引擎
            trading_task = asyncio.create_task(self.trading_engine.start())
            
            # 启动监控任务
            monitor_task = asyncio.create_task(self._monitor_system())
            
            # 启动分析任务
            analysis_task = asyncio.create_task(self._analysis_loop())
            
            # 启动合约特有任务
            futures_task = asyncio.create_task(self._futures_monitoring_loop())
            
            # 等待任务完成
            await asyncio.gather(trading_task, monitor_task, analysis_task, futures_task)
            
        except Exception as e:
            logger.error(f"❌ 合约交易系统错误: {e}")
        finally:
            await self.shutdown()
    
    async def _monitor_system(self):
        """系统监控任务"""
        while self.is_running:
            try:
                # 检查风险指标
                risk_report = self.risk_manager.get_risk_report()
                if risk_report['risk_level'] == 'critical':
                    logger.warning("⚠️ 检测到严重风险等级!")
                
                # 检查合约特有风险
                await self._check_futures_risks()
                
                # 检查系统状态
                await self._check_system_health()
                
                # 每30秒监控一次
                await asyncio.sleep(30)
                
            except Exception as e:
                logger.error(f"❌ 监控错误: {e}")
                await asyncio.sleep(5)
    
    async def _check_futures_risks(self):
        """检查合约特有风险"""
        try:
            # 检查强平风险
            for symbol, position in self.trading_engine.positions.items():
                if self._check_liquidation_risk(position):
                    logger.warning(f"⚠️ {symbol} 存在强平风险!")
            
            # 检查保证金水平
            margin_ratio = await self._get_margin_ratio()
            if margin_ratio < futures_config.futures.maintenance_margin:
                logger.warning(f"⚠️ 保证金水平过低: {margin_ratio:.2%}")
            
        except Exception as e:
            logger.error(f"❌ 合约风险检查错误: {e}")
    
    def _check_liquidation_risk(self, position: Position) -> bool:
        """检查强平风险"""
        if position.size == 0:
            return False
        
        # 计算价格变化百分比
        price_change_pct = abs(position.current_price - position.entry_price) / position.entry_price
        
        # 强平阈值 = 1 / 合约倍数
        liquidation_threshold = 1.0 / self.leverage
        
        return price_change_pct >= liquidation_threshold * (1 - futures_config.futures.liquidation_buffer)
    
    async def _get_margin_ratio(self) -> float:
        """获取保证金比例"""
        # 这里应该调用交易所API获取实际保证金比例
        # 简化实现，返回模拟值
        return 0.1  # 10%
    
    async def _analysis_loop(self):
        """分析循环任务"""
        while self.is_running:
            try:
                # 分析BTC
                await self._analyze_symbol("BTC/USDT", self.btc_analyzers)
                
                # 分析ETH
                await self._analyze_symbol("ETH/USDT", self.eth_analyzers)
                
                # 每5秒分析一次（合约交易需要更频繁的分析）
                await asyncio.sleep(5)
                
            except Exception as e:
                logger.error(f"❌ 分析错误: {e}")
                await asyncio.sleep(5)
    
    async def _futures_monitoring_loop(self):
        """合约监控循环"""
        while self.is_running:
            try:
                # 监控合约价格
                await self._monitor_futures_prices()
                
                # 监控保证金水平
                await self._monitor_margin_levels()
                
                # 监控强平风险
                await self._monitor_liquidation_risks()
                
                # 每10秒监控一次
                await asyncio.sleep(10)
                
            except Exception as e:
                logger.error(f"❌ 合约监控错误: {e}")
                await asyncio.sleep(5)
    
    async def _monitor_futures_prices(self):
        """监控合约价格"""
        # 实现合约价格监控逻辑
        pass
    
    async def _monitor_margin_levels(self):
        """监控保证金水平"""
        # 实现保证金水平监控逻辑
        pass
    
    async def _monitor_liquidation_risks(self):
        """监控强平风险"""
        # 实现强平风险监控逻辑
        pass
    
    async def _analyze_symbol(self, symbol: str, analyzers: Dict[str, ChanAnalyzer]):
        """分析特定交易对"""
        try:
            # 获取主要时间周期的分析结果
            main_timeframe = "5m"  # 主要分析5分钟周期
            if main_timeframe in analyzers:
                analyzer = analyzers[main_timeframe]
                
                # 获取市场结构
                market_structure = analyzer.get_market_structure()
                
                # 获取交易信号
                signals = analyzer.get_trading_signals()
                
                if signals:
                    logger.info(f"📊 {symbol} 合约信号: {len(signals)} 个")
                    for signal in signals:
                        logger.info(f"  {signal.signal_type.value} @ {signal.price} (置信度: {signal.confidence:.2f})")
                
                # 记录市场结构
                logger.info(f"📈 {symbol} 合约趋势: {market_structure.current_trend.value} "
                          f"(强度: {market_structure.trend_strength:.2f})")
                
        except Exception as e:
            logger.error(f"❌ {symbol} 合约分析错误: {e}")
    
    async def _check_system_health(self):
        """检查系统健康状态"""
        try:
            # 检查数据源状态
            active_feeds = len(self.data_manager.data_feeds)
            logger.info(f"📡 活跃合约数据源: {active_feeds}")
            
            # 检查持仓状态
            positions = self.trading_engine.positions
            logger.info(f"💼 当前合约持仓: {len(positions)}")
            
            # 检查风险状态
            should_stop, reason = self.risk_manager.should_stop_trading()
            if should_stop:
                logger.warning(f"⚠️ 合约交易应停止: {reason}")
            
        except Exception as e:
            logger.error(f"❌ 健康检查错误: {e}")
    
    async def shutdown(self):
        """关闭系统"""
        logger.info("🛑 关闭合约交易系统...")
        
        try:
            # 停止交易引擎
            await self.trading_engine.stop()
            
            # 停止数据源
            await self.data_manager.stop_all_feeds()
            
            logger.info("✅ 合约交易系统关闭完成")
            
        except Exception as e:
            logger.error(f"❌ 关闭错误: {e}")
    
    def get_system_status(self) -> Dict:
        """获取系统状态"""
        return {
            "symbols": self.symbols,
            "timeframes": self.timeframes,
            "leverage": self.leverage,
            "margin_ratio": self.margin_ratio,
            "active_feeds": len(self.data_manager.data_feeds),
            "positions": len(self.trading_engine.positions),
            "risk_level": self.risk_manager.get_risk_report()['risk_level'],
            "is_running": self.is_running
        }

async def main():
    """主函数"""
    print("🚀 BTC/ETH 合约交易系统")
    print("=" * 60)
    print("📊 支持交易对: BTC/USDT, ETH/USDT")
    print("⏰ 支持时间周期: 1m, 3m, 5m, 15m, 1h")
    print("🏦 数据源: 币安合约")
    print("🧠 分析引擎: 缠论理论")
    print("⚡ 交易类型: 合约交易")
    print("=" * 60)
    print("💡 合约交易特点:")
    print("  - 支持杠杆交易")
    print("  - 双向交易（做多/做空）")
    print("  - 更精确的风险控制")
    print("  - 更快的信号响应")
    print("=" * 60)
    
    # 创建合约交易系统
    system = FuturesTradingSystem()
    
    try:
        # 初始化系统
        await system.initialize()
        
        # 显示系统状态
        status = system.get_system_status()
        print(f"✅ 系统状态: {status}")
        
        # 运行系统
        await system.run()
        
    except KeyboardInterrupt:
        logger.info("👋 收到键盘中断信号")
    except Exception as e:
        logger.error(f"❌ 系统错误: {e}")
        sys.exit(1)

if __name__ == "__main__":
    # 创建必要的目录
    import os
    os.makedirs('logs', exist_ok=True)
    os.makedirs('data', exist_ok=True)
    os.makedirs('backup', exist_ok=True)
    
    # 运行系统
    asyncio.run(main())
