"""
WebSocket Server Implementation for KarmaScout
Real-time bidirectional communication for notifications, presence, and messaging
"""

from fastapi import FastAPI
from fastapi_websocket_rpc import WebSocketRPCManager
from fastapi_websocket_rpc.rpc_methods import RPCMethodsBase
from fastapi_websocket_rpc.exceptions import InvalidMessageException
from fastapi_websocket_rpc.types import WebSocketState
from typing import Dict, List, Optional, Set
from datetime import datetime, timedelta
import asyncio
import uuid
import json
from fastapi import Request, WebSocket
from fastapi.middleware.cors import CORSMiddleware
from fastapi_websocket import WebSocketApp, WebSocketRoute
from fastapi.staticfiles import StaticFiles


class WebSocketManager:
    """Manages WebSocket connections and real-time communication"""
    
    def __init__(self):
        self.active_connections: Dict[str, WebSocket] = {}
        self.online_users: Dict[str, Set[str]] = {}
        self.presence: Dict[str, datetime] = {}
        self.chat_messages: List[dict] = []
        self.notification_queue: asyncio.Queue = asyncio.Queue()
        
    async def connect(self, websocket: WebSocket, user_id: str):
        """Handle new WebSocket connection"""
        await websocket.accept()
        self.active_connections[user_id] = websocket
        self.online_users[user_id] = set()
        
        # Send connection confirmation
        await self.send_personal_message(user_id, {
            "type": "connection",
            "status": "connected",
            "timestamp": datetime.now().isoformat()
        })
        
        # Update presence
        await self.update_presence(user_id)
        
    async def disconnect(self, user_id: str):
        """Handle WebSocket disconnection"""
        if user_id in self.active_connections:
            del self.active_connections[user_id]
        if user_id in self.online_users:
            del self.online_users[user_id]
        if user_id in self.presence:
            del self.presence[user_id]
            
        # Broadcast presence update
        await self.broadcast_presence_update()
        
    async def send_personal_message(self, user_id: str, message: dict):
        """Send message to specific user"""
        if user_id in self.active_connections:
            websocket = self.active_connections[user_id]
            await websocket.send_json(message)
            return True
        return False
        
    async def broadcast_message(self, message: dict, exclude: Optional[List[str]] = None):
        """Broadcast message to all connected users"""
        exclude = exclude or []
        for user_id, websocket in self.active_connections.items():
            if user_id not in exclude:
                await websocket.send_json(message)
                
    async def broadcast_presence_update(self):
        """Broadcast presence status to all users"""
        users = list(self.online_users.keys())
        await self.broadcast_message({
            "type": "presence_update",
            "users": users,
            "timestamp": datetime.now().isoformat()
        })
        
    async def update_presence(self, user_id: str):
        """Update user presence status"""
        self.presence[user_id] = datetime.now()
        await self.broadcast_presence_update()
        
    async def cleanup_inactive_users(self):
        """Remove inactive users after timeout"""
        now = datetime.now()
        timeout = timedelta(minutes=5)
        
        for user_id, last_seen in list(self.presence.items()):
            if now - last_seen > timeout:
                await self.disconnect(user_id)
                
    async def get_online_users(self) -> List[str]:
        """Get list of online users"""
        return list(self.online_users.keys())


class WebSocketRoutes:
    """WebSocket route handlers"""
    
    def __init__(self, websocket_manager: WebSocketManager):
        self.manager = websocket_manager
        
    async def websocket_endpoint(self, websocket: WebSocket, request: Request):
        """Main WebSocket endpoint"""
        # Get user ID from authentication
        user_id = request.state.user_id
        
        if not user_id:
            await websocket.accept()
            await websocket.send_json({
                "type": "error",
                "message": "Authentication required"
            })
            await websocket.close()
            return
            
        # Establish connection
        await self.manager.connect(websocket, user_id)
        
        try:
            while True:
                # Keep connection alive and update presence
                await self.manager.update_presence(user_id)
                await asyncio.sleep(30)  # Update presence every 30 seconds
                
        except Exception as e:
            print(f"WebSocket error: {e}")
            
        finally:
            await self.manager.disconnect(user_id)
            
    async def chat_endpoint(self, websocket: WebSocket, request: Request):
        """Chat WebSocket endpoint"""
        user_id = request.state.user_id
        
        if not user_id:
            await websocket.accept()
            await websocket.send_json({
                "type": "error",
                "message": "Authentication required"
            })
            await websocket.close()
            return
            
        await websocket.accept()
        
        try:
            while True:
                data = await websocket.receive_json()
                
                if data.get("type") == "chat_message":
                    await self.handle_chat_message(user_id, data)
                    
        except Exception as e:
            print(f"Chat WebSocket error: {e}")
            
    async def handle_chat_message(self, user_id: str, data: dict):
        """Handle incoming chat message"""
        message = {
            "type": "chat_message",
            "user_id": user_id,
            "content": data.get("content", ""),
            "timestamp": datetime.now().isoformat(),
            "id": str(uuid.uuid4())
        }
        
        # Store message (in-memory for now)
        self.manager.chat_messages.append(message)
        
        # Broadcast to all users
        await self.manager.broadcast_message(message)
        
    async def notification_endpoint(self, websocket: WebSocket, request: Request):
        """Notification WebSocket endpoint"""
        user_id = request.state.user_id
        
        if not user_id:
            await websocket.accept()
            await websocket.send_json({
                "type": "error",
                "message": "Authentication required"
            })
            await websocket.close()
            return
            
        await websocket.accept()
        
        try:
            while True:
                # Process notifications from queue
                notification = await self.manager.notification_queue.get()
                await websocket.send_json(notification)
                
        except Exception as e:
            print(f"Notification WebSocket error: {e}")
            


async def create_websocket_app() -> FastAPI:
    """Create WebSocket FastAPI application"""
    app = FastAPI(title="KarmaScout WebSocket API")
    
    # CORS middleware
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["http://localhost:3000", "https://yourdomain.com"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    
    # WebSocket manager
    websocket_manager = WebSocketManager()
    websocket_routes = WebSocketRoutes(websocket_manager)
    
    # WebSocket endpoints
    @app.websocket("/ws")
    async def websocket_endpoint(websocket: WebSocket, request: Request):
        await websocket_routes.websocket_endpoint(websocket, request)
        
    @app.websocket("/ws/chat")
    async def chat_endpoint(websocket: WebSocket, request: Request):
        await websocket_routes.chat_endpoint(websocket, request)
        
    @app.websocket("/ws/notifications")
    async def notification_endpoint(websocket: WebSocket, request: Request):
        await websocket_routes.notification_endpoint(websocket, request)
        
    # API endpoints for WebSocket management
    @app.get("/api/ws/online")
    async def get_online_users():
        """Get list of online users"""
        return {
            "online_users": await websocket_manager.get_online_users(),
            "timestamp": datetime.now().isoformat()
        }
        
    @app.post("/api/ws/send_notification")
    async def send_notification(notification: dict):
        """Send notification to specific user"""
        notification["timestamp"] = datetime.now().isoformat()
        await websocket_manager.notification_queue.put(notification)
        return {"status": "queued"}
        
    @app.post("/api/ws/send_message")
    async def send_message(message: dict):
        """Send chat message"""
        user_id = message.get("user_id")
        if user_id:
            await websocket_routes.handle_chat_message(user_id, message)
            return {"status": "sent"}
        return {"status": "error", "message": "user_id required"}
        
    # Background task for cleanup
    @app.on_event("startup")
    async def startup_event():
        """Startup event handler"""
        asyncio.create_task(websocket_manager.cleanup_inactive_users())
        
    return app