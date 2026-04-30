# TouchDesigner Reference — web2touch-custom

> Always verify TD parameter names before setting — prior knowledge may be unreliable.
> Use `op()` with relative paths within the same component.

## WebSocket DAT Setup

| Parameter | Value |
|-----------|-------|
| Active | On |
| Network Address | `ws://localhost:3000` |
| Protocol | Text |
| Mode | Client |

The DAT connects as a client to the Node.js server. TD is the receiver; the browser drives touch events.

## DAT Execute — onReceiveText

```python
def onReceiveText(dat, rowIndex, message):
    # Parse JSON from browser relay
    # Update touchData Table DAT
    # See td/web2touch.py for full implementation
```

Callback fires each time the WebSocket DAT receives a text message. `message` is the raw JSON string.

## Table DAT Schema — touchData

| Column | Type | Description |
|--------|------|-------------|
| `id` | int | Pointer ID (0-based, matches browser pointerId) |
| `x` | float 0–1 | Normalized horizontal position (0=left, 1=right) |
| `y` | float 0–1 | Normalized vertical position (0=top, 1=bottom) |
| `pressure` | float 0–1 | Pen/touch pressure (mouse = 0.5 default) |
| `state` | string | `start` \| `move` \| `end` \| `cancel` |

One row per active touch. Rows are added on `start`/`move`, removed on `end`/`cancel`.

## DAT to CHOP

Converts `touchData` Table DAT into CHOP channels. Configure:
- First Row is Names: Off (use column headers)
- Output: Channel per Column per Row

Resulting channels (for 2 simultaneous touches):
```
t0_x    t0_y    t0_pressure
t1_x    t1_y    t1_pressure
```

Channel naming pattern: `t{id}_{axis}`

Wire: `Table DAT (touchData)` → `DAT to CHOP` → `Null CHOP`

## Movie File In TOP — Canvas Texture

| Parameter | Value |
|-----------|-------|
| Movie File / URL | `http://localhost:3000/frame.jpg` |
| Reload Pulse | Triggered externally |

To poll at ~10fps, use a Timer CHOP + CHOP Execute:

```python
# CHOP Execute — onOffToOn (or onValueChange)
def onOffToOn(channel, sampleIndex, val, prev):
    op('moviefilein1').par.reloadpulse.pulse()
```

Timer CHOP: set to 0.1s cycle, Loop On.

## Wiring Summary

```
WebSocket DAT
    └── DAT Execute (web2touch.py)
            └── Table DAT (touchData)
                    └── DAT to CHOP
                            └── Null CHOP  ← consume touch channels here

Movie File In TOP (http://localhost:3000/frame.jpg)
    └── Timer CHOP → CHOP Execute (pulse reload)
```

## Common Pitfalls

- If WebSocket DAT shows "Disconnected": confirm server is running (`node server.js`)
- If `touchData` is empty: check DAT Execute is pointing to the correct WebSocket DAT
- If Movie File In TOP shows black: POST `/frame` may not be firing — check browser console
- DAT to CHOP channel count changes with active touch count — downstream CHOPs should handle variable channels
