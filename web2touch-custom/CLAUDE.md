# web2touch-custom

Project: web2touch-custom — Browser canvas → WebSocket → Node.js server → TouchDesigner multitouch bridge

## Stack
- Node.js, vanilla JS (PointerEvents API)
- WebSocket (`ws` library)
- TouchDesigner WebSocket DAT

## Architecture

```
Browser (index.html)
  └── PointerEvents → WebSocket → server.js:3000
                                       ├── relay JSON → TouchDesigner (WebSocket DAT client)
                                       └── POST /frame → GET /frame.jpg → TD Movie File In TOP
```

## Key Decisions
- Normalized 0–1 coordinates for resolution-independence
- JSON message protocol for touch events
- `/frame.jpg` endpoint for canvas texture polling (~10fps)
- Multitouch via `pointerId` — each pointer tracked independently
- `canvas.setPointerCapture(pointerId)` keeps strokes intact when pointer leaves canvas

## JSON Protocol
```json
{
  "type": "touchmove",
  "touches": [
    { "id": 0, "x": 0.45, "y": 0.72, "pressure": 0.8, "state": "move" }
  ]
}
```
State values: `start` | `move` | `end` | `cancel`

## TD Integration
- WebSocket DAT: client mode → `ws://localhost:3000`, protocol Text
- DAT Execute `onReceiveText(dat, rowIndex, message)` — parses JSON, updates Table DAT
- Table DAT named `touchData` — columns: `id`, `x`, `y`, `pressure`, `state`
- DAT to CHOP: one channel per touch per axis — `t0_x`, `t0_y`, `t0_pressure`, `t1_x`, `t1_y`, `t1_pressure`
- Movie File In TOP: URL = `http://localhost:3000/frame.jpg`, pulse reload via Timer CHOP + CHOP Execute at ~10fps

## Files
- `server.js` — Express + WebSocket server
- `public/index.html` — Drawing canvas UI
- `td/web2touch.py` — DAT Execute script for TouchDesigner
- `package.json` — Node dependencies

## Parent Folder
The parent folder (`claude-touchdesigner`) provides the TD MCP plugin — do not modify it.
