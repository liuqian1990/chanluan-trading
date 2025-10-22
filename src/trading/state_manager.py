#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
交易状态管理器
负责交易状态的持久化和恢复
"""
import asyncio
import json
from datetime import datetime, timedelta
from typing import List, Dict, Optional, Any, Tuple
import logging

from core.models import Position, Order, TradingSignal
from storage.storage_manager import StorageManager

logger = logging.getLogger(__name__)

class TradingStateManager:
    """交易状态管理器"""
    
    def __init__(self, storage_manager: StorageManager):
        self.storage_manager = storage_manager
        self.positions: Dict[str, Position] = {}
        self.orders: Dict[str, Order] = {}
        self.last_update = datetime.now()
        
        # 状态恢复标志
        self.state_recovered = False
    
    async def save_position(self, position: Position) -> bool:
        """保存持仓状态"""
        try:
            # 保存到数据库
            success = await self.storage_manager.save_position(position)
            
            if success:
                # 更新内存状态
                self.positions[position.symbol] = position
                
                # 更新最后更新时间
                self.last_update = datetime.now()
                
                # 保存到Redis缓存
                await self._cache_position(position)
                
                logger.info(f"持仓状态已保存: {position.symbol}")
                return True
            else:
                logger.error(f"持仓状态保存失败: {position.symbol}")
                return False
                
        except Exception as e:
            logger.error(f"保存持仓状态异常: {e}")
            return False
    
    async def save_order(self, order: Order) -> bool:
        """保存订单状态"""
        try:
            # 保存到数据库
            success = await self.storage_manager.save_order(order)
            
            if success:
                # 更新内存状态
                self.orders[order.order_id] = order
                
                # 更新最后更新时间
                self.last_update = datetime.now()
                
                # 保存到Redis缓存
                await self._cache_order(order)
                
                logger.info(f"订单状态已保存: {order.order_id}")
                return True
            else:
                logger.error(f"订单状态保存失败: {order.order_id}")
                return False
                
        except Exception as e:
            logger.error(f"保存订单状态异常: {e}")
            return False
    
    async def update_position(self, symbol: str, updates: Dict[str, Any]) -> bool:
        """更新持仓状态"""
        try:
            if symbol not in self.positions:
                logger.warning(f"持仓不存在: {symbol}")
                return False
            
            # 更新内存状态
            position = self.positions[symbol]
            for key, value in updates.items():
                if hasattr(position, key):
                    setattr(position, key, value)
            
            # 保存到数据库
            success = await self.storage_manager.update_position(symbol, updates)
            
            if success:
                # 更新缓存
                await self._cache_position(position)
                self.last_update = datetime.now()
                
                logger.info(f"持仓状态已更新: {symbol}")
                return True
            else:
                logger.error(f"持仓状态更新失败: {symbol}")
                return False
                
        except Exception as e:
            logger.error(f"更新持仓状态异常: {e}")
            return False
    
    async def close_position(self, symbol: str, close_price: float, close_time: datetime) -> bool:
        """平仓"""
        try:
            if symbol not in self.positions:
                logger.warning(f"持仓不存在: {symbol}")
                return False
            
            position = self.positions[symbol]
            
            # 计算盈亏
            if position.position_type == "long":
                pnl = (close_price - position.entry_price) * position.size
            else:
                pnl = (position.entry_price - close_price) * position.size
            
            # 更新持仓状态
            updates = {
                "status": "closed",
                "close_price": close_price,
                "close_time": close_time,
                "realized_pnl": pnl
            }
            
            success = await self.update_position(symbol, updates)
            
            if success:
                # 从内存中移除
                del self.positions[symbol]
                
                # 从缓存中移除
                await self._remove_cached_position(symbol)
                
                logger.info(f"持仓已平仓: {symbol}, 盈亏: {pnl:.2f}")
                return True
            else:
                logger.error(f"平仓失败: {symbol}")
                return False
                
        except Exception as e:
            logger.error(f"平仓异常: {e}")
            return False
    
    async def get_positions(self) -> Dict[str, Position]:
        """获取所有持仓"""
        return self.positions.copy()
    
    async def get_position(self, symbol: str) -> Optional[Position]:
        """获取指定持仓"""
        return self.positions.get(symbol)
    
    async def get_orders(self) -> Dict[str, Order]:
        """获取所有订单"""
        return self.orders.copy()
    
    async def get_order(self, order_id: str) -> Optional[Order]:
        """获取指定订单"""
        return self.orders.get(order_id)
    
    async def recover_state(self) -> bool:
        """恢复交易状态"""
        try:
            logger.info("开始恢复交易状态...")
            
            # 从数据库恢复持仓
            positions = await self.storage_manager.get_open_positions()
            for position in positions:
                self.positions[position.symbol] = position
                await self._cache_position(position)
            
            # 从数据库恢复订单
            orders = await self.storage_manager.get_pending_orders()
            for order in orders:
                self.orders[order.order_id] = order
                await self._cache_order(order)
            
            # 从Redis恢复实时状态
            realtime_state = await self.storage_manager.get_realtime_state()
            if realtime_state:
                self.last_update = datetime.fromisoformat(realtime_state.get("last_update", datetime.now().isoformat()))
            
            self.state_recovered = True
            
            logger.info(f"交易状态恢复完成: {len(self.positions)} 个持仓, {len(self.orders)} 个订单")
            return True
            
        except Exception as e:
            logger.error(f"恢复交易状态失败: {e}")
            return False
    
    async def save_current_state(self) -> bool:
        """保存当前状态"""
        try:
            # 准备状态数据
            state_data = {
                "positions": [self._position_to_dict(pos) for pos in self.positions.values()],
                "orders": [self._order_to_dict(order) for order in self.orders.values()],
                "last_update": self.last_update.isoformat(),
                "timestamp": datetime.now().isoformat()
            }
            
            # 保存到Redis
            success = await self.storage_manager.save_realtime_state(state_data)
            
            if success:
                logger.info("当前状态已保存")
                return True
            else:
                logger.error("保存当前状态失败")
                return False
                
        except Exception as e:
            logger.error(f"保存当前状态异常: {e}")
            return False
    
    async def get_system_status(self) -> Dict[str, Any]:
        """获取系统状态"""
        try:
            return {
                "positions_count": len(self.positions),
                "orders_count": len(self.orders),
                "last_update": self.last_update.isoformat(),
                "state_recovered": self.state_recovered,
                "positions": [self._position_to_dict(pos) for pos in self.positions.values()],
                "orders": [self._order_to_dict(order) for order in self.orders.values()]
            }
        except Exception as e:
            logger.error(f"获取系统状态失败: {e}")
            return {}
    
    async def _cache_position(self, position: Position):
        """缓存持仓到Redis"""
        try:
            position_data = self._position_to_dict(position)
            await self.storage_manager.cache_realtime_data(
                f"position:{position.symbol}", 
                position_data, 
                ttl=3600
            )
        except Exception as e:
            logger.error(f"缓存持仓失败: {e}")
    
    async def _cache_order(self, order: Order):
        """缓存订单到Redis"""
        try:
            order_data = self._order_to_dict(order)
            await self.storage_manager.cache_realtime_data(
                f"order:{order.order_id}", 
                order_data, 
                ttl=3600
            )
        except Exception as e:
            logger.error(f"缓存订单失败: {e}")
    
    async def _remove_cached_position(self, symbol: str):
        """从Redis移除持仓缓存"""
        try:
            await self.storage_manager.remove_cached_data(f"position:{symbol}")
        except Exception as e:
            logger.error(f"移除持仓缓存失败: {e}")
    
    def _position_to_dict(self, position: Position) -> Dict[str, Any]:
        """持仓对象转字典"""
        return {
            "symbol": position.symbol,
            "position_type": position.position_type,
            "size": position.size,
            "entry_price": position.entry_price,
            "entry_time": position.entry_time.isoformat(),
            "current_price": position.current_price,
            "unrealized_pnl": position.unrealized_pnl,
            "status": position.status,
            "stop_loss": position.stop_loss,
            "take_profit": position.take_profit
        }
    
    def _order_to_dict(self, order: Order) -> Dict[str, Any]:
        """订单对象转字典"""
        return {
            "order_id": order.order_id,
            "symbol": order.symbol,
            "order_type": order.order_type,
            "side": order.side,
            "amount": order.amount,
            "price": order.price,
            "status": order.status,
            "filled_amount": order.filled_amount,
            "filled_price": order.filled_price,
            "created_at": order.created_at.isoformat()
        }
    
    async def cleanup_old_data(self, days_to_keep: int = 30):
        """清理旧数据"""
        try:
            # 清理旧的持仓记录
            cutoff_date = datetime.now() - timedelta(days=days_to_keep)
            await self.storage_manager.cleanup_old_positions(cutoff_date)
            
            # 清理旧的订单记录
            await self.storage_manager.cleanup_old_orders(cutoff_date)
            
            logger.info(f"旧数据清理完成: 保留{days_to_keep}天")
            
        except Exception as e:
            logger.error(f"清理旧数据失败: {e}")
    
    async def start_periodic_save(self, interval: int = 60):
        """启动定期保存"""
        while True:
            try:
                await self.save_current_state()
                await asyncio.sleep(interval)
            except Exception as e:
                logger.error(f"定期保存失败: {e}")
                await asyncio.sleep(interval)
