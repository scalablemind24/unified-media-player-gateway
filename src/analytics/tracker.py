"""
Centralized Analytics Tracking Layer.
"""

import time
from dataclasses import dataclass, field
from datetime import datetime
from typing import Dict, List, Optional
from collections import defaultdict

from src.core.player_interface import PlayerEvent


@dataclass
class PlaybackSession:
    """Playback session metrics."""
    session_id: str
    user_id: Optional[str]
    media_url: str
    player_backend: str
    start_time: datetime = field(default_factory=datetime.utcnow)
    end_time: Optional[datetime] = None
    
    # Playback metrics
    total_playback_ms: int = 0
    total_buffering_ms: int = 0
    seek_count: int = 0
    pause_count: int = 0
    quality_switches: int = 0
    error_count: int = 0
    
    # QoS metrics
    buffer_events: List[Dict] = field(default_factory=list)
    bitrate_profile: List[Dict] = field(default_factory=list)


class AnalyticsTracker:
    """
    Centralized analytics tracking for all player backends.
    
    Normalizes events from different player SDKs into unified schema.
    """
    
    def __init__(self):
        self._sessions: Dict[str, PlaybackSession] = {}
        self._event_buffer: List[Dict] = []
        self._buffer_start_times: Dict[str, float] = {}
    
    def start_session(
        self,
        session_id: str,
        user_id: Optional[str],
        media_url: str,
        player_backend: str
    ) -> PlaybackSession:
        """Start a new playback session."""
        session = PlaybackSession(
            session_id=session_id,
            user_id=user_id,
            media_url=media_url,
            player_backend=player_backend
        )
        self._sessions[session_id] = session
        return session
    
    def end_session(self, session_id: str):
        """End a playback session."""
        if session_id in self._sessions:
            self._sessions[session_id].end_time = datetime.utcnow()
    
    def track_event(
        self,
        session_id: str,
        event: PlayerEvent,
        data: Dict = None
    ):
        """Track a normalized player event."""
        if session_id not in self._sessions:
            return
        
        session = self._sessions[session_id]
        timestamp = time.time()
        
        event_data = {
            "session_id": session_id,
            "event_type": event.value,
            "timestamp": timestamp,
            "data": data or {}
        }
        
        # Update session metrics
        if event == PlayerEvent.PLAYBACK_PAUSED:
            session.pause_count += 1
        
        elif event == PlayerEvent.SEEK_COMPLETED:
            session.seek_count += 1
        
        elif event == PlayerEvent.BUFFERING_STARTED:
            self._buffer_start_times[session_id] = timestamp
        
        elif event == PlayerEvent.BUFFERING_ENDED:
            if session_id in self._buffer_start_times:
                buffer_duration = (timestamp - self._buffer_start_times[session_id]) * 1000
                session.total_buffering_ms += int(buffer_duration)
                session.buffer_events.append({
                    "start": self._buffer_start_times[session_id],
                    "duration_ms": buffer_duration
                })
                del self._buffer_start_times[session_id]
        
        elif event == PlayerEvent.QUALITY_CHANGED:
            session.quality_switches += 1
            session.bitrate_profile.append({
                "timestamp": timestamp,
                "quality": data.get("quality") if data else None
            })
        
        elif event == PlayerEvent.ERROR:
            session.error_count += 1
        
        self._event_buffer.append(event_data)
    
    def update_playback_time(self, session_id: str, position_ms: int):
        """Update current playback position."""
        if session_id in self._sessions:
            # Track playback time (simplified)
            pass
    
    def get_session_summary(self, session_id: str) -> Optional[Dict]:
        """Get session analytics summary."""
        if session_id not in self._sessions:
            return None
        
        session = self._sessions[session_id]
        
        return {
            "session_id": session.session_id,
            "user_id": session.user_id,
            "media_url": session.media_url,
            "player_backend": session.player_backend,
            "duration_seconds": self._calculate_duration(session),
            "metrics": {
                "total_playback_ms": session.total_playback_ms,
                "total_buffering_ms": session.total_buffering_ms,
                "seek_count": session.seek_count,
                "pause_count": session.pause_count,
                "quality_switches": session.quality_switches,
                "error_count": session.error_count,
                "buffer_event_count": len(session.buffer_events)
            }
        }
    
    def _calculate_duration(self, session: PlaybackSession) -> int:
        """Calculate session duration in seconds."""
        end = session.end_time or datetime.utcnow()
        return int((end - session.start_time).total_seconds())
    
    def get_all_sessions(self) -> List[PlaybackSession]:
        """Get all tracked sessions."""
        return list(self._sessions.values())
