"""
Native Player Adapter - Simulates native platform players (AVPlayer/ExoPlayer).
"""

import time
from typing import Dict, Any

from src.core.player_interface import (
    UnifiedPlayer,
    MediaConfig,
    PlayerCapabilities,
    PlayerState,
    PlayerEvent,
    PlaybackState,
)


class NativePlayerAdapter(UnifiedPlayer):
    """
    Adapter for native platform players.
    
    Simulates iOS AVPlayer or Android ExoPlayer behavior.
    """
    
    def __init__(self):
        super().__init__()
        self._playback_timer = None
        self._buffered_position = 0
        self._is_muted = False
        self._volume = 1.0
    
    def load(self, media_url: str, config: MediaConfig) -> bool:
        """Load media resource."""
        self._media_url = media_url
        self._is_muted = config.muted
        
        # Simulate loading
        self._current_state.state = PlayerState.LOADING
        self._emit(PlayerEvent.BUFFERING_STARTED, {"reason": "initial_load"})
        
        # Simulate async load completion
        time.sleep(0.1)
        
        # Mock duration based on URL
        self._current_state.duration_ms = 600000  # 10 minutes
        self._current_state.state = PlayerState.READY
        
        self._emit(PlayerEvent.BUFFERING_ENDED, {})
        
        if config.autoplay:
            self.play()
        
        return True
    
    def play(self) -> bool:
        """Start or resume playback."""
        if self._current_state.state in [PlayerState.READY, PlayerState.PAUSED]:
            self._current_state.state = PlayerState.PLAYING
            self._emit(PlayerEvent.PLAYBACK_STARTED, {
                "position_ms": self._current_state.position_ms,
                "timestamp": time.time()
            })
            return True
        return False
    
    def pause(self) -> bool:
        """Pause playback."""
        if self._current_state.state == PlayerState.PLAYING:
            self._current_state.state = PlayerState.PAUSED
            self._emit(PlayerEvent.PLAYBACK_PAUSED, {
                "position_ms": self._current_state.position_ms
            })
            return True
        return False
    
    def seek(self, position_ms: int) -> bool:
        """Seek to position."""
        if position_ms < 0 or position_ms > self._current_state.duration_ms:
            return False
        
        self._current_state.position_ms = position_ms
        self._emit(PlayerEvent.SEEK_COMPLETED, {"position_ms": position_ms})
        return True
    
    def stop(self) -> bool:
        """Stop playback."""
        self._current_state.state = PlayerState.IDLE
        self._current_state.position_ms = 0
        return True
    
    def get_position(self) -> int:
        """Get current position."""
        # Simulate playback progress
        if self._current_state.state == PlayerState.PLAYING:
            self._current_state.position_ms += 100  # Increment for demo
        return self._current_state.position_ms
    
    def get_duration(self) -> int:
        """Get media duration."""
        return self._current_state.duration_ms
    
    def get_playback_state(self) -> PlaybackState:
        """Get complete playback state."""
        return self._current_state
    
    def get_capabilities(self) -> PlayerCapabilities:
        """Get native player capabilities."""
        return PlayerCapabilities(
            supports_drm=True,
            supports_4k=True,
            supports_pip=True,
            supports_airplay=True,
            max_bitrate_mbps=25.0,
            supported_codecs=["h264", "hevc", "aac", "dolby_digital"]
        )
