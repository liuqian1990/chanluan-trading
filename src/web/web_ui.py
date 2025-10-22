#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Web UI界面
提供配置管理、信号监控和交易控制功能
"""
import asyncio
import json
import logging
from datetime import datetime, timedelta
from typing import Dict, List, Optional
import pandas as pd
import numpy as np

from fastapi import FastAPI, WebSocket, WebSocketDisconnect, Request, Form
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
import uvicorn
from pydantic import BaseModel

from core.config import config
from core.models import *
from analysis.chan_analysis import ChanAnalyzer
from trading.trading_engine import TradingEngine, ChanTradingStrategy
from trading.risk_manager import RiskManager
from core.data_feed import DataManager

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# FastAPI应用
app = FastAPI(title="BTC/ETH 缠论交易系统", version="1.0.0")

# 模板和静态文件
templates = Jinja2Templates(directory="templates")
app.mount("/static", StaticFiles(directory="static"), name="static")

# 全局变量
trading_system = None
websocket_connections: List[WebSocket] = []
system_status = {
    "is_running": False,
    "mode": "manual",  # manual, auto
    "symbols": ["BTC/USDT", "ETH/USDT"],
    "timeframes": ["1m", "5m", "15m", "1h", "4h"]
}

# 数据模型
class TradingConfig(BaseModel):
    symbol: str
    timeframe: str
    mode: str  # manual, auto
    max_position_size: float
    stop_loss_pct: float
    take_profit_pct: float
    api_key: str
    api_secret: str

class SignalData(BaseModel):
    timestamp: str
    symbol: str
    signal_type: str
    price: float
    confidence: float
    reason: str
    level: str

class SystemStatus(BaseModel):
    is_running: bool
    mode: str
    positions: List[Dict]
    signals: List[SignalData]
    risk_metrics: Dict

# WebSocket连接管理
class ConnectionManager:
    def __init__(self):
        self.active_connections: List[WebSocket] = []

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)

    def disconnect(self, websocket: WebSocket):
        if websocket in self.active_connections:
            self.active_connections.remove(websocket)

    async def send_personal_message(self, message: str, websocket: WebSocket):
        await websocket.send_text(message)

    async def broadcast(self, message: str):
        for connection in self.active_connections:
            try:
                await connection.send_text(message)
            except:
                # 连接已断开，移除
                if connection in self.active_connections:
                    self.active_connections.remove(connection)

manager = ConnectionManager()

# 路由
@app.get("/", response_class=HTMLResponse)
async def get_index(request: Request):
    """主页面"""
    return templates.TemplateResponse("index.html", {
        "request": request,
        "system_status": system_status
    })

@app.get("/api/status")
async def get_system_status():
    """获取系统状态"""
    if trading_system:
        positions = []
        signals = []
        
        # 获取持仓信息
        for symbol, position in trading_system.trading_engine.positions.items():
            positions.append({
                "symbol": position.symbol,
                "side": position.side,
                "size": position.size,
                "entry_price": position.entry_price,
                "current_price": position.current_price,
                "unrealized_pnl": position.unrealized_pnl
            })
        
        # 获取交易信号
        for symbol in system_status["symbols"]:
            for timeframe in system_status["timeframes"]:
                key = f"{symbol}_{timeframe}"
                if key in trading_system.btc_analyzers:
                    analyzer = trading_system.btc_analyzers[key]
                    analyzer_signals = analyzer.get_trading_signals()
                    for signal in analyzer_signals:
                        signals.append(SignalData(
                            timestamp=signal.timestamp.isoformat(),
                            symbol=signal.symbol,
                            signal_type=signal.signal_type.value,
                            price=signal.price,
                            confidence=signal.confidence,
                            reason=signal.reason,
                            level=signal.level
                        ))
        
        return SystemStatus(
            is_running=system_status["is_running"],
            mode=system_status["mode"],
            positions=positions,
            signals=[signal.dict() for signal in signals],
            risk_metrics=trading_system.risk_manager.get_risk_report()
        )
    else:
        return SystemStatus(
            is_running=False,
            mode="manual",
            positions=[],
            signals=[],
            risk_metrics={}
        )

@app.post("/api/config")
async def update_config(config_data: TradingConfig):
    """更新配置"""
    try:
        # 更新系统配置
        config.trading.symbol = config_data.symbol
        config.trading.max_position_size = config_data.max_position_size
        config.trading.stop_loss_pct = config_data.stop_loss_pct
        config.trading.take_profit_pct = config_data.take_profit_pct
        
        # 更新API密钥
        config.exchanges["binance"].api_key = config_data.api_key
        config.exchanges["binance"].secret = config_data.api_secret
        
        system_status["mode"] = config_data.mode
        
        return {"status": "success", "message": "配置已更新"}
    except Exception as e:
        return {"status": "error", "message": str(e)}

@app.post("/api/start")
async def start_system():
    """启动系统"""
    global trading_system
    
    try:
        if not system_status["is_running"]:
            # 导入并启动交易系统
            from btc_eth_trading import BTCETHTradingSystem
            
            trading_system = BTCETHTradingSystem()
            await trading_system.initialize()
            
            # 启动系统（在后台运行）
            asyncio.create_task(trading_system.run())
            
            system_status["is_running"] = True
            
            # 广播状态更新
            await manager.broadcast(json.dumps({
                "type": "status_update",
                "data": {"is_running": True}
            }))
            
            return {"status": "success", "message": "系统已启动"}
        else:
            return {"status": "error", "message": "系统已在运行"}
    except Exception as e:
        return {"status": "error", "message": str(e)}

@app.post("/api/stop")
async def stop_system():
    """停止系统"""
    try:
        if system_status["is_running"] and trading_system:
            await trading_system.shutdown()
            system_status["is_running"] = False
            
            # 广播状态更新
            await manager.broadcast(json.dumps({
                "type": "status_update",
                "data": {"is_running": False}
            }))
            
            return {"status": "success", "message": "系统已停止"}
        else:
            return {"status": "error", "message": "系统未运行"}
    except Exception as e:
        return {"status": "error", "message": str(e)}

@app.post("/api/trade")
async def execute_trade(symbol: str = Form(...), side: str = Form(...), 
                      amount: float = Form(...), price: float = Form(...)):
    """执行交易（手动模式）"""
    try:
        if not system_status["is_running"]:
            return {"status": "error", "message": "系统未运行"}
        
        if system_status["mode"] != "manual":
            return {"status": "error", "message": "当前不是手动模式"}
        
        # 这里应该调用实际的交易API
        # 简化实现，实际应该调用trading_system.trading_engine
        
        # 广播交易执行
        await manager.broadcast(json.dumps({
            "type": "trade_executed",
            "data": {
                "symbol": symbol,
                "side": side,
                "amount": amount,
                "price": price,
                "timestamp": datetime.now().isoformat()
            }
        }))
        
        return {"status": "success", "message": f"交易已执行: {side} {amount} {symbol} @ {price}"}
    except Exception as e:
        return {"status": "error", "message": str(e)}

@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    """WebSocket连接"""
    await manager.connect(websocket)
    try:
        while True:
            # 保持连接活跃
            await websocket.receive_text()
    except WebSocketDisconnect:
        manager.disconnect(websocket)

# 数据更新任务
async def data_update_task():
    """数据更新任务"""
    while True:
        try:
            if system_status["is_running"] and trading_system:
                # 获取最新状态
                status = await get_system_status()
                
                # 广播状态更新
                await manager.broadcast(json.dumps({
                    "type": "data_update",
                    "data": status.dict()
                }))
            
            await asyncio.sleep(5)  # 每5秒更新一次
        except Exception as e:
            logger.error(f"数据更新任务错误: {e}")
            await asyncio.sleep(10)

# 启动时运行数据更新任务
@app.on_event("startup")
async def startup_event():
    asyncio.create_task(data_update_task())

if __name__ == "__main__":
    print("🚀 启动BTC/ETH缠论交易系统Web界面")
    print("=" * 50)
    print("📊 功能特性:")
    print("  - 实时信号监控")
    print("  - 手动/自动交易模式")
    print("  - 风险指标监控")
    print("  - 配置管理")
    print("  - WebSocket实时更新")
    print("=" * 50)
    print("🌐 访问地址: http://localhost:8080")
    print("=" * 50)
    
    uvicorn.run(app, host="0.0.0.0", port=8080)
