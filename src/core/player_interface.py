"""
Unified Player Interface - Abstract base for all player adapters.
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass
from enum import Enum
from typing import Callable, Optional, Dict, Any


class PlayerState(Enum):
    IDLE = "idle"
    LOADING = "loading"
    READY = "ready"
    PLAYING = "playing"
    PAUSED = "paused"
    BUFFERING = "buffering"
    ENDED = "ended"
    ERROR = "error"


class PlayerEvent(Enum):
    PLAYBACK_STARTED = "playback_started"
    PLAYBACK_PAUSED = "playback_paused"
    PLAYBACK_ENDED = "playback_ended"
    BUFFERING_STARTED = "buffering_started"
    BUFFERING_ENDED = "buffering_ended"
    SEEK_COMPLETED = "seek_completed"
    TIME_UPDATE = "time_update"
    ERROR = "error"
    QUALITY_CHANGED = "quality_changed"


@dataclass
class MediaConfig:
    """Media configuration."""
    autoplay: bool = False
    muted: bool = False
    loop: bool = False
    preload: bool = True
    drm_protected: bool = False
    preferred_quality: str = "auto"


@dataclass
class PlayerCapabilities:
    """Player feature capabilities."""
    supports_drm: bool = False
    supports_4k: bool = False
    supports_pip: bool = False
    supports_airplay: bool = False
    max_bitrate_mbps: float = 8.0
    supported_codecs: list = None
    
    def __post_init__(self):
        if self.supported_codecs is None:
            self.supported_codecs = ["h264", "aac"]


@dataclass
class PlaybackState:
    """Current playback state."""
    state: PlayerState
    position_ms: int = 0
    duration_ms: int = 0
    buffered_ranges: list = None
    volume: float = 1.0
    playback_rate: float = 1.0
    quality: str = "auto"
    
    def __post_init__(self):
        if self.buffered_ranges is None:
            self.buffered_ranges = []


class UnifiedPlayer(ABC):
    """
    Abstract base class for all player adapters.
    
    Provides unified interface regardless of underlying player SDK.
    """
    
    def __init__(self):
        self._event_handlers: Dict[PlayerEvent, list] = {}
        self._current_state = PlaybackState(state=PlayerState.IDLE)
        self._capabilities: Optional[PlayerCapabilities] = None
        self._media_url: Optional[str] = None
    
    # Core playback controls (abstract)
    
    @abstractmethod
    def load(self, media_url: str, config: MediaConfig) -> bool:
        """Load media resource."""
        pass
    
    @abstractmethod
    def play(self) -> bool:
        """Start or resume playback."""
        pass
    
    @abstractmethod
    def pause(self) -> bool:
        """Pause playback."""
        pass
    
    @abstractmethod
    def seek(self, position_ms: int) -> bool:
        """Seek to position in milliseconds."""
        pass
    
    @abstractmethod
    def stop(self) -> bool:
        """Stop playback and unload."""
        pass
    
    # State queries (abstract)
    
    @abstractmethod
    def get_position(self) -> int:
        """Get current position in milliseconds."""
        pass
    
    @abstractmethod
    def get_duration(self) -> int:
        """Get media duration in milliseconds."""
        pass
    
    @abstractmethod
    def get_playback_state(self) -> PlaybackState:
        """Get complete playback state."""
        pass
    
    @abstractmethod
    def get_capabilities(self) -> PlayerCapabilities:
        """Get player capabilities."""
        pass
    
    # Event handling
    
    def on(self, event: PlayerEvent, handler: Callable):
        """Register event handler."""
        if event not in self._event_handlers:
            self._event_handlers[event] = []
        self._event_handlers[event].append(handler)
    
    def off(self, event: PlayerEvent, handler: Callable):
        """Unregister event handler."""
        if event in self._event_handlers:
            self._event_handlers[event] = [
                h for h in self._event_handlers[event] if h != handler
            ]
    
    def _emit(self, event: PlayerEvent, data: Dict[str, Any] = None):
        """Emit event to all registered handlers."""
        if event in self._event_handlers:
            for handler in self._event_handlers[event]:
                try:
                    handler(data or {})
                except Exception as e:
                    print(f"Error in event handler: {e}")
    
    # Utility methods
    
    def is_playing(self) -> bool:
        """Check if currently playing."""
        return self._current_state.state == PlayerState.PLAYING
    
    def get_current_time(self) -> float:
        """Get current time in seconds."""
        return self.get_position() / 1000.0
    
    def get_duration_seconds(self) -> float:
        """Get duration in seconds."""
        duration = self.get_duration()
        return duration / 1000.0 if duration > 0 else 0.0
