"""
WebSocket 端点
"""
from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from app.services.ws_manager import ws_manager
from app.core.config import settings
import redis as sync_redis
import asyncio
import json

router = APIRouter()


@router.websocket("/ws/alerts")
async def alert_websocket(websocket: WebSocket):
    """
    WebSocket 端点：实时推送告警分析结果
    
    客户端连接后，当 AI 分析完成时会自动收到推送
    """
    await ws_manager.connect(websocket)
    
    # 订阅 Redis 频道
    r = sync_redis.Redis.from_url(settings.redis_url, decode_responses=True)
    pubsub = r.pubsub()
    pubsub.subscribe("ai_analysis_channel")
    
    try:
        # 发送连接成功消息
        await websocket.send_json({"type": "connected", "message": "已连接到告警推送服务"})
        
        # 持续监听 Redis 消息
        while True:
            # 检查 Redis 消息
            message = pubsub.get_message(ignore_subscribe_messages=True, timeout=0.1)
            if message:
                data = json.loads(message['data'])
                await ws_manager.broadcast(data)
            
            # 释放 CPU
            await asyncio.sleep(0.1)
            
    except WebSocketDisconnect:
        ws_manager.disconnect(websocket)
    except Exception as e:
        print(f"WebSocket 异常: {e}")
    finally:
        pubsub.close()
        r.close()