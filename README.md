# Unified Media Player Gateway

> **Adapter Pattern Gateway** — Unifying Native and External SDK Media Players with Centralized Analytics

---

## 🚀 Problem Statement

Media applications face challenges when integrating multiple player backends:

- **SDK Fragmentation**: Native players, ExoPlayer, AVPlayer, web players with different APIs
- **Inconsistent Events**: Different event models make analytics difficult
- **Feature Disparity**: Some players support DRM, others don't; varying codec support
- **Analytics Silos**: Playback metrics scattered across different SDK implementations
- **Switching Cost**: High effort to swap or add new player backends

---

## 💡 Solution Overview

Unified Media Player Gateway implements the **Adapter Pattern** to provide a single, consistent interface across all player backends:

```
┌─────────────────────────────────────────┐
│    Unified Player Interface             │
│  ┌─────────────────────────────────┐    │
│  │ Common API: load(), play(),     │    │
│  │ pause(), seek(), getPosition()  │    │
│  └─────────────────────────────────┘    │
└─────────────────────────────────────────┘
           │              │              │
    ┌──────▼──────┐ ┌────▼─────┐ ┌──────▼──────┐
    │   Native    │ │ ExoPlayer│ │  Web Player  │
    │   Adapter   │ │ Adapter  │ │   Adapter    │
    └─────────────┘ └──────────┘ └──────────────┘
```

**Key Features:**
- Unified event normalization
- Centralized analytics tracking layer
- Automatic fallback chain
- Feature capability detection

---

## 🏗️ Architecture

```mermaid
flowchart TB
    subgraph App["Application"]
        PlayerUI["Player UI"]
        Analytics["Analytics Consumer"]
    end

    subgraph Gateway["Player Gateway"]
        Interface["Unified Player Interface"]
        EventBus["Event Bus<br/>Normalized Events"]
        AnalyticsLayer["Analytics Layer"]
    end

    subgraph Adapters["Player Adapters"]
        NativeAdapter["Native Adapter<br/>AVFoundation/ExoPlayer"]
        WebAdapter["Web Adapter<br/>HTML5 Video"]
        ExternalSDK["External SDK Adapter<br/>Custom Players"]
    end

    subgraph Backends["Player Backends"]
        Native["Native Player"]
        Web["Web Player"]
        SDK["Third-party SDK"]
    end

    PlayerUI --> Interface
    Interface --> NativeAdapter
    Interface --> WebAdapter
    Interface --> ExternalSDK
    
    NativeAdapter --> Native
    WebAdapter --> Web
    ExternalSDK --> SDK
    
    Native --> EventBus
    Web --> EventBus
    SDK --> EventBus
    
    EventBus --> AnalyticsLayer
    AnalyticsLayer --> Analytics
```

---

## ⚙️ Tech Stack

- **Framework**: FastAPI (backend gateway) + TypeScript interfaces
- **Player SDKs**: Native (AVFoundation/ExoPlayer), Web (HTML5), Custom
- **Event System**: Async message bus
- **Analytics**: Unified event schema

---

## 🔑 Key Features

### 🎮 Unified Player Interface
```python
class UnifiedPlayer:
    def load(self, media_url: str, config: MediaConfig) -> bool
    def play(self) -> bool
    def pause(self) -> bool
    def seek(self, position_ms: int) -> bool
    def get_position(self) -> int
    def get_duration(self) -> int
    def get_state(self) -> PlayerState
    def get_capabilities(self) -> PlayerCapabilities
```

### 📊 Normalized Events
- `playback_started`, `playback_paused`, `playback_ended`
- `buffering_started`, `buffering_ended`
- `seek`, `error`, `quality_changed`
- `timeupdate` (normalized intervals)

### 🔄 Automatic Fallback
If primary player fails, automatically cascade to backup players.

---

## 📡 API Examples

### Initialize Player
```bash
curl -X POST http://localhost:8000/api/v1/player/init \
  -d '{
    "backend": "native",
    "media_url": "https://example.com/video.mp4",
    "config": {"autoplay": true, "muted": false}
  }'
```

### Control Playback
```bash
curl -X POST http://localhost:8000/api/v1/player/play
curl -X POST http://localhost:8000/api/v1/player/pause
curl -X POST http://localhost:8000/api/v1/player/seek \
  -d '{"position_ms": 60000}'
```

### Get Analytics
```bash
curl http://localhost:8000/api/v1/analytics/session/{session_id}
```

---

## 🧠 Why This Matters

Demonstrates:
- **Adapter pattern**: Clean abstraction over disparate systems
- **Event normalization**: Consistent data model from heterogeneous sources
- **Analytics pipeline**: Centralized telemetry collection
- **Capability detection**: Graceful degradation based on platform features

---

## Disclaimer

> Generalized implementation inspired by production media gateway systems.

## License

MIT License
