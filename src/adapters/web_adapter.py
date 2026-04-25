"""
Web Player Adapter - HTML5 Video element adapter.
"""

import time

from src.core.player_interface import (
    UnifiedPlayer,
    MediaConfig,
    PlayerCapabilities,
    PlayerState,
    PlayerEvent,
    PlaybackState,
)


class WebPlayerAdapter(UnifiedPlayer):
    """
    Adapter for HTML5 video element.
    
    Simulates browser-based video playback.
    """
    
    def __init__(self):
        super().__init__()
        self._ready_state = 0
        self._network_state = 0
    
    def load(self, media_url: str, config: MediaConfig) -> bool:
        """Load media resource."""
        self._media_url = media_url
        self._current_state.state = PlayerState.LOADING
        
        # Simulate HTML5 video loading
        time.sleep(0.05)
        
        self._ready_state = 4  # HAVE_ENOUGH_DATA
        self._current_state.duration_ms = 300000  # 5 minutes for web demo
        self._current_state.state = PlayerState.READY
        
        if config.autoplay:
            self.play()
        
        return True
    
    def play(self) -> bool:
        """Start playback."""
        if self._ready_state >= 3:
            self._current_state.state = PlayerState.PLAYING
            self._emit(PlayerEvent.PLAYBACK_STARTED, {})
            return True
        return False
    
    def pause(self) -> bool:
        """Pause playback."""
        if self._current_state.state == PlayerState.PLAYING:
            self._current_state.state = PlayerState.PAUSED
            self._emit(PlayerEvent.PLAYBACK_PAUSED, {})
            return True
        return False
    
    def seek(self, position_ms: int) -> bool:
        """Seek to position."""
        if 0 <= position_ms <= self._current_state.duration_ms:
            self._current_state.position_ms = position_ms
            self._emit(PlayerEvent.SEEK_COMPLETED, {"position_ms": position_ms})
            return True
        return False
    
    def stop(self) -> bool:
        """Stop playback."""
        self._current_state = PlaybackState(state=PlayerState.IDLE)
        self._ready_state = 0
        return True
    
    def get_position(self) -> int:
        """Get current position."""
        if self._current_state.state == PlayerState.PLAYING:
            self._current_state.position_ms += 50
        return self._current_state.position_ms
    
    def get_duration(self) -> int:
        """Get duration."""
        return self._current_state.duration_ms
    
    def get_playback_state(self) -> PlaybackState:
        """Get playback state."""
        return self._current_state
    
    def get_capabilities(self) -> PlayerCapabilities:
        """Get web player capabilities."""
        return PlayerCapabilities(
            supports_drm=True,  # EME API
            supports_4k=False,
            supports_pip=True,  # Picture-in-Picture API
            supports_airplay=False,
            max_bitrate_mbps=8.0,
            supported_codecs=["h264", "vp8", "aac", "opus"]
        )
