"""
数据源模块
实现实时数据获取和历史数据管理
"""
import asyncio
import logging
from typing import List, Dict, Optional, Callable
from datetime import datetime, timedelta
import ccxt
import pandas as pd
import numpy as np
import websockets
import json

from .models import *
from .config import config

logger = logging.getLogger(__name__)

class DataFeed:
    """数据源基类"""
    
    def __init__(self, symbol: str, timeframe: str):
        self.symbol = symbol
        self.timeframe = timeframe
        self.callbacks: List[Callable] = []
        self.is_running = False
    
    def add_callback(self, callback: Callable):
        """添加数据回调函数"""
        self.callbacks.append(callback)
    
    def remove_callback(self, callback: Callable):
        """移除数据回调函数"""
        if callback in self.callbacks:
            self.callbacks.remove(callback)
    
    def _notify_callbacks(self, data):
        """通知所有回调函数"""
        # 使用asyncio.create_task来异步执行回调，避免阻塞
        for callback in self.callbacks:
            try:
                asyncio.create_task(callback(data))
            except Exception as e:
                logger.error(f"Callback error: {e}")
    
    async def start(self):
        """启动数据源"""
        raise NotImplementedError
    
    async def stop(self):
        """停止数据源"""
        raise NotImplementedError

class CCXTDataFeed(DataFeed):
    """基于CCXT的数据源"""
    
    def __init__(self, symbol: str, timeframe: str, exchange_name: str = "binance"):
        super().__init__(symbol, timeframe)
        self.exchange_name = exchange_name
        self.exchange = None
        self.last_kline_time = None
        self._init_exchange()
    
    def _init_exchange(self):
        """初始化交易所"""
        try:
            exchange_config = config.exchanges.get(self.exchange_name)
            if not exchange_config:
                raise ValueError(f"Exchange {self.exchange_name} not configured")
            
            exchange_class = getattr(ccxt, exchange_config.name)
            self.exchange = exchange_class({
                'apiKey': exchange_config.api_key,
                'secret': exchange_config.secret,
                'options': {
                    'defaultType': 'swap', # for futures
                },
                'enableRateLimit': True,
            })
            if exchange_config.sandbox:
                self.exchange.set_sandbox_mode(True)

            logger.info(f"Initialized {self.exchange_name} data feed in {'sandbox' if exchange_config.sandbox else 'production'} mode.")
            
        except Exception as e:
            logger.error(f"Failed to initialize exchange: {e}")
            raise
    
    async def start(self):
        """启动数据源"""
        self.is_running = True
        logger.info(f"Started data feed for {self.symbol} {self.timeframe}")
        
        # 启动数据获取循环
        while self.is_running:
            try:
                await self._fetch_latest_data()
                # CCXT的fetch_ohlcv会自动处理频率，这里可以适当延长轮询间隔
                await asyncio.sleep(5)
            except Exception as e:
                logger.error(f"Data feed error: {e}")
                await asyncio.sleep(10) # 错误时等待更长时间
    
    async def stop(self):
        """停止数据源"""
        self.is_running = False
        if self.exchange:
            await self.exchange.close()
        logger.info(f"Stopped data feed for {self.symbol} {self.timeframe}")
    
    async def _fetch_latest_data(self):
        """获取最新数据"""
        try:
            # 获取最新K线数据
            ohlcv = await self.exchange.fetch_ohlcv(
                self.symbol, 
                self.timeframe, 
                limit=2 # 获取最近的两根，以防数据延迟
            )
            
            if ohlcv:
                kline_data = ohlcv[-1] # 取最新的一根
                kline_time = datetime.fromtimestamp(kline_data[0] / 1000)

                # 检查是否是新K线
                if self.last_kline_time is None or kline_time > self.last_kline_time:
                    self.last_kline_time = kline_time
                    kline = Kline(
                        timestamp=kline_time,
                        open=kline_data[1],
                        high=kline_data[2],
                        low=kline_data[3],
                        close=kline_data[4],
                        volume=kline_data[5],
                        symbol=self.symbol,
                        timeframe=self.timeframe
                    )
                    self._notify_callbacks(kline)
                    
        except Exception as e:
            logger.error(f"Failed to fetch data: {e}")
    
    async def get_historical_data(self, limit: int = 1000, since: Optional[int] = None) -> List[Kline]:
        """获取历史数据"""
        try:
            ohlcv = await self.exchange.fetch_ohlcv(
                self.symbol,
                self.timeframe,
                limit=limit,
                since=since
            )
            
            klines = []
            for data in ohlcv:
                kline = Kline(
                    timestamp=datetime.fromtimestamp(data[0] / 1000),
                    open=data[1],
                    high=data[2],
                    low=data[3],
                    close=data[4],
                    volume=data[5],
                    symbol=self.symbol,
                    timeframe=self.timeframe
                )
                klines.append(kline)
            
            return klines
            
        except Exception as e:
            logger.error(f"Failed to fetch historical data: {e}")
            return []

class WebSocketDataFeed(DataFeed):
    """基于WebSocket的实时数据源 (纯异步)"""
    
    def __init__(self, symbol: str, timeframe: str, exchange_name: str = "binance"):
        super().__init__(symbol, timeframe)
        self.exchange_name = exchange_name
        self.ws_url = self._get_ws_url()
        self._task = None

    def _get_ws_url(self) -> str:
        """动态获取WebSocket URL"""
        # 将 BTC/USDT 转换为 btcusdt
        ws_symbol = self.symbol.replace('/', '').lower()
        if self.exchange_name == "binance":
            # e.g. wss://stream.binance.com:9443/ws/btcusdt@kline_1m
            return f"wss://stream.binance.com:9443/ws/{ws_symbol}@kline_{self.timeframe}"
        elif self.exchange_name == "okx":
            # OKX需要发送订阅消息，URL是固定的
            return "wss://ws.okx.com:8443/ws/v5/public"
        else:
            raise ValueError(f"Unsupported exchange for WebSocket: {self.exchange_name}")

    async def start(self):
        """启动WebSocket数据源"""
        if self.is_running:
            logger.warning("WebSocketDataFeed is already running.")
            return
        self.is_running = True
        self._task = asyncio.create_task(self._run_websocket())
        logger.info(f"Started WebSocket data feed for {self.symbol} {self.timeframe}")

    async def stop(self):
        """停止WebSocket数据源"""
        self.is_running = False
        if self._task:
            self._task.cancel()
            try:
                await self._task
            except asyncio.CancelledError:
                pass
        logger.info(f"Stopped WebSocket data feed for {self.symbol} {self.timeframe}")

    async def _run_websocket(self):
        """运行WebSocket连接和数据处理"""
        while self.is_running:
            try:
                async with websockets.connect(self.ws_url) as ws:
                    logger.info(f"WebSocket connected to {self.ws_url}")
                    
                    # 如果是OKX，需要发送订阅消息
                    if self.exchange_name == "okx":
                        # OKX symbol format is 'BTC-USDT'
                        okx_symbol = self.symbol.replace('/', '-')
                        sub_msg = {
                            "op": "subscribe",
                            "args": [{
                                "channel": f"candle{self.timeframe}",
                                "instId": okx_symbol
                            }]
                        }
                        await ws.send(json.dumps(sub_msg))

                    async for message in ws:
                        try:
                            data = json.loads(message)
                            self._process_websocket_data(data)
                        except json.JSONDecodeError:
                            logger.warning(f"Received non-JSON message: {message}")
            except websockets.exceptions.ConnectionClosed as e:
                logger.error(f"WebSocket connection closed: {e}. Reconnecting in 5 seconds...")
            except Exception as e:
                logger.error(f"WebSocket error: {e}. Reconnecting in 5 seconds...")
            
            if self.is_running:
                await asyncio.sleep(5)

    def _process_websocket_data(self, data: Dict):
        """处理WebSocket数据"""
        try:
            if self.exchange_name == "binance":
                self._process_binance_data(data)
            elif self.exchange_name == "okx":
                self._process_okx_data(data)
        except Exception as e:
            logger.error(f"Failed to process WebSocket data: {data}, Error: {e}")
    
    def _process_binance_data(self, data: Dict):
        """处理币安数据"""
        if data.get('e') == 'kline':
            kline_data = data['k']
            # 只有当K线结束时才处理
            if kline_data['x']:
                kline = Kline(
                    timestamp=datetime.fromtimestamp(kline_data['t'] / 1000),
                    open=float(kline_data['o']),
                    high=float(kline_data['h']),
                    low=float(kline_data['l']),
                    close=float(kline_data['c']),
                    volume=float(kline_data['v']),
                    symbol=self.symbol,
                    timeframe=self.timeframe
                )
                self._notify_callbacks(kline)
    
    def _process_okx_data(self, data: Dict):
        """处理OKX数据"""
        if 'data' in data and 'arg' in data and data['arg']['channel'].startswith('candle'):
            for item in data['data']:
                kline = Kline(
                    timestamp=datetime.fromtimestamp(int(item[0]) / 1000),
                    open=float(item[1]),
                    high=float(item[2]),
                    low=float(item[3]),
                    close=float(item[4]),
                    volume=float(item[5]),
                    symbol=self.symbol,
                    timeframe=self.timeframe
                )
                self._notify_callbacks(kline)

class DataManager:
    """数据管理器"""
    
    def __init__(self):
        self.data_feeds: Dict[str, DataFeed] = {}
        self.historical_data: Dict[str, List[Kline]] = {}
        self.real_time_data: Dict[str, Kline] = {}
    
    def add_data_feed(self, symbol: str, timeframe: str, feed_type: str = "ccxt", 
                      exchange_name: str = "binance") -> DataFeed:
        """添加数据源"""
        key = f"{symbol}_{timeframe}"
        
        if feed_type == "ccxt":
            feed = CCXTDataFeed(symbol, timeframe, exchange_name)
        elif feed_type == "websocket":
            feed = WebSocketDataFeed(symbol, timeframe, exchange_name)
        else:
            raise ValueError(f"Unsupported feed type: {feed_type}")
        
        self.data_feeds[key] = feed
        return feed
    
    def get_data_feed(self, symbol: str, timeframe: str) -> Optional[DataFeed]:
        """获取数据源"""
        key = f"{symbol}_{timeframe}"
        return self.data_feeds.get(key)
    
    async def start_all_feeds(self):
        """启动所有数据源"""
        tasks = []
        for feed in self.data_feeds.values():
            task = asyncio.create_task(feed.start())
            tasks.append(task)
        
        await asyncio.gather(*tasks)
    
    async def stop_all_feeds(self):
        """停止所有数据源"""
        for feed in self.data_feeds.values():
            await feed.stop()
    
    def get_historical_data(self, symbol: str, timeframe: str, limit: int = 1000) -> List[Kline]:
        """获取历史数据"""
        key = f"{symbol}_{timeframe}"
        return self.historical_data.get(key, [])
    
    def get_real_time_data(self, symbol: str, timeframe: str) -> Optional[Kline]:
        """获取实时数据"""
        key = f"{symbol}_{timeframe}"
        return self.real_time_data.get(key)
    
    def _on_data_received(self, symbol: str, timeframe: str, kline: Kline):
        """数据接收回调"""
        key = f"{symbol}_{timeframe}"
        
        # 更新实时数据
        self.real_time_data[key] = kline
        
        # 更新历史数据
        if key not in self.historical_data:
            self.historical_data[key] = []
        
        self.historical_data[key].append(kline)
        
        # 保持历史数据长度
        if len(self.historical_data[key]) > 10000:  # 最多保存10000条
            self.historical_data[key] = self.historical_data[key][-10000:]
    
    def get_dataframe(self, symbol: str, timeframe: str, limit: int = 1000) -> pd.DataFrame:
        """获取DataFrame格式的数据"""
        data = self.get_historical_data(symbol, timeframe, limit)
        
        if not data:
            return pd.DataFrame()
        
        df_data = []
        for kline in data:
            df_data.append({
                'timestamp': kline.timestamp,
                'open': kline.open,
                'high': kline.high,
                'low': kline.low,
                'close': kline.close,
                'volume': kline.volume,
                'symbol': kline.symbol,
                'timeframe': kline.timeframe
            })
        
        return pd.DataFrame(df_data)
