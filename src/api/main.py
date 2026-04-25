"""
FastAPI application for media player gateway.
"""

import uuid
from typing import Optional

from fastapi import FastAPI
from pydantic import BaseModel

from src.adapters.native_adapter import NativePlayerAdapter
from src.adapters.web_adapter import WebPlayerAdapter
from src.analytics.tracker import AnalyticsTracker
from src.core.player_interface import MediaConfig, PlayerEvent

app = FastAPI(title="Unified Media Player Gateway", version="1.0.0")

# Initialize components
analytics = AnalyticsTracker()
players = {}  # session_id -> player adapter


class InitRequest(BaseModel):
    backend: str  # "native", "web", "external"
    media_url: str
    user_id: Optional[str] = None
    config: Optional[dict] = {}


class ControlRequest(BaseModel):
    session_id: str
    position_ms: Optional[int] = None


@app.get("/health")
async def health():
    return {"status": "healthy", "active_sessions": len(players)}


@app.post("/api/v1/player/init")
async def init_player(request: InitRequest):
    """Initialize a player session."""
    session_id = str(uuid.uuid4())
    
    # Create appropriate adapter
    if request.backend == "native":
        player = NativePlayerAdapter()
    elif request.backend == "web":
        player = WebPlayerAdapter()
    else:
        player = NativePlayerAdapter()  # Default
    
    # Configure event tracking
    for event in PlayerEvent:
        player.on(event, lambda data, e=event: 
            analytics.track_event(session_id, e, data))
    
    # Load media
    config = MediaConfig(**request.config)
    success = player.load(request.media_url, config)
    
    if success:
        players[session_id] = player
        analytics.start_session(
            session_id,
            request.user_id,
            request.media_url,
            request.backend
        )
        
        return {
            "session_id": session_id,
            "status": "initialized",
            "capabilities": player.get_capabilities().__dict__
        }
    
    return {"error": "Failed to initialize player"}


@app.post("/api/v1/player/play")
async def play(request: ControlRequest):
    """Start playback."""
    if request.session_id not in players:
        return {"error": "Session not found"}
    
    player = players[request.session_id]
    success = player.play()
    
    return {"session_id": request.session_id, "playing": success}


@app.post("/api/v1/player/pause")
async def pause(request: ControlRequest):
    """Pause playback."""
    if request.session_id not in players:
        return {"error": "Session not found"}
    
    player = players[request.session_id]
    success = player.pause()
    
    return {"session_id": request.session_id, "paused": success}


@app.post("/api/v1/player/seek")
async def seek(request: ControlRequest):
    """Seek to position."""
    if request.session_id not in players:
        return {"error": "Session not found"}
    
    player = players[request.session_id]
    success = player.seek(request.position_ms)
    
    return {
        "session_id": request.session_id,
        "seeked": success,
        "position_ms": request.position_ms
    }


@app.get("/api/v1/player/state/{session_id}")
async def get_state(session_id: str):
    """Get current playback state."""
    if session_id not in players:
        return {"error": "Session not found"}
    
    player = players[session_id]
    state = player.get_playback_state()
    
    return {
        "session_id": session_id,
        "state": state.state.value,
        "position_ms": state.position_ms,
        "duration_ms": state.duration_ms,
        "is_playing": player.is_playing()
    }


@app.get("/api/v1/analytics/session/{session_id}")
async def get_analytics(session_id: str):
    """Get session analytics."""
    summary = analytics.get_session_summary(session_id)
    
    if summary:
        return summary
    
    return {"error": "Session not found"}
