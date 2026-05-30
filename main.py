"""
Lewin Music — Social Music Platform
FastAPI main application with WebSocket chat
"""
import os
import json
import logging
from datetime import datetime
from typing import Dict, Set
from pathlib import Path

from fastapi import FastAPI, WebSocket, WebSocketDisconnect, Depends, Query
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session

from config import APP_NAME, DEBUG
from database import get_db, init_db, SessionLocal
from models import User, ChatMessage
from auth import get_user_from_token
from schemas import ChatMessageOut, UserBase

# Import routers
from routers import auth, users, friends, playlists, favorites, music

# Logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("lewin-music")

# Create FastAPI app
app = FastAPI(title=APP_NAME, debug=DEBUG)

# Include routers
app.include_router(auth.router)
app.include_router(users.router)
app.include_router(friends.router)
app.include_router(playlists.router)
app.include_router(favorites.router)
app.include_router(music.router)


# ===== WebSocket Chat Manager =====
class ConnectionManager:
    def __init__(self):
        self.active_connections: Dict[int, WebSocket] = {}  # user_id -> websocket
        self.user_info: Dict[int, dict] = {}  # user_id -> user info

    async def connect(self, websocket: WebSocket, user: User):
        await websocket.accept()
        self.active_connections[user.id] = websocket
        self.user_info[user.id] = {
            "id": user.id,
            "username": user.username,
            "avatar_url": user.avatar_url
        }
        # Broadcast user joined
        await self.broadcast_system(f"{user.username} joined the chat")
        await self.broadcast_user_list()

    def disconnect(self, user_id: int):
        if user_id in self.active_connections:
            username = self.user_info.get(user_id, {}).get("username", "Unknown")
            del self.active_connections[user_id]
            if user_id in self.user_info:
                del self.user_info[user_id]
            return username
        return None

    async def broadcast_message(self, message: dict):
        """Broadcast a chat message to all connected users"""
        data = json.dumps({"type": "message", "data": message})
        disconnected = []
        for user_id, connection in self.active_connections.items():
            try:
                await connection.send_text(data)
            except:
                disconnected.append(user_id)
        for uid in disconnected:
            self.disconnect(uid)

    async def broadcast_system(self, text: str):
        """Broadcast a system message"""
        data = json.dumps({
            "type": "system",
            "data": {"content": text, "timestamp": datetime.utcnow().isoformat()}
        })
        disconnected = []
        for user_id, connection in self.active_connections.items():
            try:
                await connection.send_text(data)
            except:
                disconnected.append(user_id)
        for uid in disconnected:
            self.disconnect(uid)

    async def broadcast_user_list(self):
        """Broadcast updated user list"""
        users = list(self.user_info.values())
        data = json.dumps({"type": "users", "data": users})
        disconnected = []
        for user_id, connection in self.active_connections.items():
            try:
                await connection.send_text(data)
            except:
                disconnected.append(user_id)
        for uid in disconnected:
            self.disconnect(uid)

    def get_online_users(self) -> list:
        return list(self.user_info.values())


manager = ConnectionManager()


@app.websocket("/ws/chat")
async def websocket_chat(
    websocket: WebSocket,
    token: str = Query(...)
):
    """WebSocket endpoint for real-time chat"""
    # Authenticate user
    db = SessionLocal()
    try:
        user = get_user_from_token(token, db)
        if not user:
            await websocket.close(code=4001, reason="Invalid token")
            return

        await manager.connect(websocket, user)

        # Send recent messages
        recent_messages = db.query(ChatMessage).order_by(
            ChatMessage.created_at.desc()
        ).limit(50).all()
        recent_messages.reverse()

        for msg in recent_messages:
            await websocket.send_text(json.dumps({
                "type": "message",
                "data": {
                    "id": msg.id,
                    "content": msg.content,
                    "created_at": msg.created_at.isoformat(),
                    "user": {
                        "id": msg.user.id,
                        "username": msg.user.username,
                        "avatar_url": msg.user.avatar_url
                    }
                }
            }))

        try:
            while True:
                data = await websocket.receive_text()
                message_data = json.loads(data)

                if message_data.get("type") == "message":
                    content = message_data.get("content", "").strip()
                    if content and len(content) <= 1000:
                        # Save to database
                        chat_msg = ChatMessage(
                            user_id=user.id,
                            content=content
                        )
                        db.add(chat_msg)
                        db.commit()
                        db.refresh(chat_msg)

                        # Broadcast
                        await manager.broadcast_message({
                            "id": chat_msg.id,
                            "content": chat_msg.content,
                            "created_at": chat_msg.created_at.isoformat(),
                            "user": {
                                "id": user.id,
                                "username": user.username,
                                "avatar_url": user.avatar_url
                            }
                        })

                elif message_data.get("type") == "typing":
                    # Broadcast typing indicator (optional)
                    pass

        except WebSocketDisconnect:
            username = manager.disconnect(user.id)
            if username:
                await manager.broadcast_system(f"{username} left the chat")
                await manager.broadcast_user_list()
    finally:
        db.close()


@app.get("/api/chat/online")
async def get_online_users():
    """Get list of online users"""
    return {"users": manager.get_online_users(), "count": len(manager.active_connections)}


# ===== Static Files =====
static_dir = Path(__file__).parent / "static"
static_dir.mkdir(exist_ok=True)

app.mount("/static", StaticFiles(directory=str(static_dir)), name="static")


@app.get("/")
async def root():
    return FileResponse(str(static_dir / "index.html"))


# ===== Startup =====
@app.on_event("startup")
async def startup():
    init_db()
    logger.info("Database initialized")
    
    # Pre-warm SoundCloud client_id
    try:
        import soundcloud
        cid = await soundcloud.get_client_id()
        logger.info(f"SoundCloud client_id ready: {cid[:8]}...")
    except Exception as e:
        logger.warning(f"Could not generate SoundCloud client_id: {e}")


if __name__ == "__main__":
    import uvicorn
    port = int(os.environ.get("PORT", 8000))
    uvicorn.run("main:app", host="0.0.0.0", port=port, reload=DEBUG)
