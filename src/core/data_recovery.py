#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
数据恢复和备份系统
处理服务异常后的数据恢复和持久化
"""
import json
import os
import shutil
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, List, Optional, Tuple
import logging
import asyncio
import ccxt

from core.models import Kline
from analysis.multi_level_analyzer import MultiLevelAnalyzer

logger = logging.getLogger(__name__)

class DataRecoverySystem:
    """数据恢复系统"""
    
    def __init__(self, data_dir: str = "data", backup_dir: str = "backup"):
        self.data_dir = Path(data_dir)
        self.backup_dir = Path(backup_dir)
        self.data_dir.mkdir(exist_ok=True)
        self.backup_dir.mkdir(exist_ok=True)
        
        # 创建子目录
        (self.data_dir / "analysis").mkdir(exist_ok=True)
        (self.data_dir / "klines").mkdir(exist_ok=True)
        (self.backup_dir / "daily").mkdir(exist_ok=True)
        (self.backup_dir / "weekly").mkdir(exist_ok=True)
        
        # 币安交易所实例
        self.exchange = ccxt.binance({
            'apiKey': '',
            'secret': '',
            'sandbox': False,
            'rateLimit': 1200,
        })
    
    async def backup_analysis_data(self, symbol: str, analyzer: MultiLevelAnalyzer):
        """备份分析数据"""
        try:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            
            # 创建备份文件
            backup_file = self.backup_dir / "daily" / f"{symbol.replace('/', '_')}_analysis_{timestamp}.json"
            
            # 保存分析数据
            analyzer.save_analysis_data()
            
            # 复制到备份目录
            source_file = analyzer.data_file
            if source_file.exists():
                shutil.copy2(source_file, backup_file)
                logger.info(f"Analysis data backed up: {backup_file}")
            
            return True
            
        except Exception as e:
            logger.error(f"Failed to backup analysis data: {e}")
            return False
    
    async def recover_analysis_data(self, symbol: str, target_time: Optional[datetime] = None) -> Optional[MultiLevelAnalyzer]:
        """恢复分析数据"""
        try:
            symbol_clean = symbol.replace('/', '_')
            
            # 查找最近的备份文件
            backup_files = list((self.backup_dir / "daily").glob(f"{symbol_clean}_analysis_*.json"))
            
            if not backup_files:
                logger.warning(f"No backup files found for {symbol}")
                return None
            
            # 按时间排序
            backup_files.sort(key=lambda x: x.name, reverse=True)
            
            # 选择目标文件
            if target_time:
                # 查找指定时间前后的备份
                target_str = target_time.strftime("%Y%m%d_%H%M%S")
                selected_file = None
                for backup_file in backup_files:
                    if backup_file.name <= f"{symbol_clean}_analysis_{target_str}.json":
                        selected_file = backup_file
                        break
                
                if not selected_file:
                    selected_file = backup_files[-1]  # 使用最早的备份
            else:
                selected_file = backup_files[0]  # 使用最新的备份
            
            logger.info(f"Recovering analysis data from: {selected_file}")
            
            # 创建新的分析器
            analyzer = MultiLevelAnalyzer(symbol, str(self.data_dir / "analysis"))
            
            # 恢复数据
            with open(selected_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            # 恢复分析器数据
            for timeframe, analyzer_data in data.get("analyzers", {}).items():
                if timeframe in analyzer.analyzers:
                    chan_analyzer = analyzer.analyzers[timeframe]
                    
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
                        chan_analyzer.klines.append(kline)
                    
                    # 重新分析
                    if chan_analyzer.klines:
                        chan_analyzer._process_kline()
            
            logger.info(f"Analysis data recovered for {symbol}")
            return analyzer
            
        except Exception as e:
            logger.error(f"Failed to recover analysis data: {e}")
            return None
    
    async def fetch_missing_data(self, symbol: str, timeframe: str, start_time: datetime, end_time: datetime) -> List[Kline]:
        """获取缺失的数据"""
        try:
            klines = []
            
            # 计算需要获取的数据量
            time_diff = end_time - start_time
            if timeframe == "1m":
                limit = int(time_diff.total_seconds() / 60)
            elif timeframe == "5m":
                limit = int(time_diff.total_seconds() / 300)
            elif timeframe == "15m":
                limit = int(time_diff.total_seconds() / 900)
            elif timeframe == "1h":
                limit = int(time_diff.total_seconds() / 3600)
            elif timeframe == "4h":
                limit = int(time_diff.total_seconds() / 14400)
            else:
                limit = 1000
            
            limit = min(limit, 1000)  # 限制最大数量
            
            # 获取数据
            ohlcv = self.exchange.fetch_ohlcv(symbol, timeframe, limit=limit)
            
            for data in ohlcv:
                kline = Kline(
                    timestamp=datetime.fromtimestamp(data[0] / 1000),
                    open=data[1],
                    high=data[2],
                    low=data[3],
                    close=data[4],
                    volume=data[5],
                    symbol=symbol,
                    timeframe=timeframe
                )
                
                # 只添加时间范围内的数据
                if start_time <= kline.timestamp <= end_time:
                    klines.append(kline)
            
            logger.info(f"Fetched {len(klines)} missing K-lines for {symbol} {timeframe}")
            return klines
            
        except Exception as e:
            logger.error(f"Failed to fetch missing data: {e}")
            return []
    
    async def auto_recovery(self, symbol: str) -> MultiLevelAnalyzer:
        """自动恢复数据"""
        try:
            logger.info(f"Starting auto recovery for {symbol}")
            
            # 尝试恢复分析数据
            analyzer = await self.recover_analysis_data(symbol)
            
            if not analyzer:
                # 如果恢复失败，创建新的分析器
                logger.info(f"Creating new analyzer for {symbol}")
                analyzer = MultiLevelAnalyzer(symbol, str(self.data_dir / "analysis"))
            
            # 检查数据完整性
            for timeframe, chan_analyzer in analyzer.analyzers.items():
                if chan_analyzer.klines:
                    # 检查是否有数据缺失
                    last_kline_time = chan_analyzer.klines[-1].timestamp
                    current_time = datetime.now()
                    
                    # 如果最后一条数据超过1小时，尝试获取新数据
                    if (current_time - last_kline_time).total_seconds() > 3600:
                        logger.info(f"Fetching missing data for {symbol} {timeframe}")
                        
                        missing_data = await self.fetch_missing_data(
                            symbol, timeframe, last_kline_time, current_time
                        )
                        
                        for kline in missing_data:
                            analyzer.add_kline(kline)
            
            # 备份恢复后的数据
            await self.backup_analysis_data(symbol, analyzer)
            
            logger.info(f"Auto recovery completed for {symbol}")
            return analyzer
            
        except Exception as e:
            logger.error(f"Auto recovery failed: {e}")
            return None
    
    def get_backup_info(self, symbol: str) -> Dict:
        """获取备份信息"""
        symbol_clean = symbol.replace('/', '_')
        
        daily_backups = list((self.backup_dir / "daily").glob(f"{symbol_clean}_analysis_*.json"))
        weekly_backups = list((self.backup_dir / "weekly").glob(f"{symbol_clean}_analysis_*.json"))
        
        return {
            "symbol": symbol,
            "daily_backups": len(daily_backups),
            "weekly_backups": len(weekly_backups),
            "latest_backup": daily_backups[0].name if daily_backups else None,
            "backup_size": sum(f.stat().st_size for f in daily_backups + weekly_backups)
        }
    
    def cleanup_old_backups(self, days_to_keep: int = 30):
        """清理旧备份"""
        try:
            cutoff_date = datetime.now() - timedelta(days=days_to_keep)
            
            # 清理日备份
            daily_backups = list((self.backup_dir / "daily").glob("*_analysis_*.json"))
            for backup_file in daily_backups:
                file_time = datetime.fromtimestamp(backup_file.stat().st_mtime)
                if file_time < cutoff_date:
                    backup_file.unlink()
                    logger.info(f"Deleted old backup: {backup_file}")
            
            # 清理周备份（保留更长时间）
            weekly_cutoff = datetime.now() - timedelta(days=365)
            weekly_backups = list((self.backup_dir / "weekly").glob("*_analysis_*.json"))
            for backup_file in weekly_backups:
                file_time = datetime.fromtimestamp(backup_file.stat().st_mtime)
                if file_time < weekly_cutoff:
                    backup_file.unlink()
                    logger.info(f"Deleted old weekly backup: {backup_file}")
            
            logger.info("Backup cleanup completed")
            
        except Exception as e:
            logger.error(f"Backup cleanup failed: {e}")
    
    def get_system_health(self) -> Dict:
        """获取系统健康状态"""
        try:
            health_status = {
                "status": "healthy",
                "timestamp": datetime.now().isoformat(),
                "data_dir": str(self.data_dir),
                "backup_dir": str(self.backup_dir),
                "disk_usage": {
                    "data_dir_size": sum(f.stat().st_size for f in self.data_dir.rglob('*') if f.is_file()),
                    "backup_dir_size": sum(f.stat().st_size for f in self.backup_dir.rglob('*') if f.is_file())
                },
                "backup_counts": {
                    "daily": len(list((self.backup_dir / "daily").glob("*.json"))),
                    "weekly": len(list((self.backup_dir / "weekly").glob("*.json")))
                }
            }
            
            return health_status
            
        except Exception as e:
            logger.error(f"Failed to get system health: {e}")
            return {"status": "error", "error": str(e)}
