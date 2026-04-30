# web2touch.py — DAT Execute script for TouchDesigner
#
# WIRING:
#   1. Create a WebSocket DAT
#      - Network Address: ws://localhost:3000
#      - Protocol: Text
#      - Mode: Client
#   2. Create a DAT Execute DAT, set Script DAT = the WebSocket DAT above
#      - Enable "On Receive Text" callback
#      - Paste this script into the DAT Execute
#   3. Create a Table DAT named "touchData" as a sibling of the DAT Execute
#      - It will be managed automatically (columns added on first run)
#   4. Wire: touchData → DAT to CHOP → Null CHOP
#      - DAT to CHOP outputs channels: t0_x, t0_y, t0_pressure, t1_x, t1_y, ...
#   5. For canvas texture:
#      - Movie File In TOP: URL = http://localhost:3000/frame.jpg
#      - Timer CHOP (0.1s loop) → CHOP Execute → pulse moviefilein.par.reloadpulse

import json

TOUCH_TABLE = 'touchData'
COLUMNS = ['id', 'x', 'y', 'pressure', 'state']


def _get_or_init_table(dat):
    """Return sibling touchData Table DAT, initializing columns if needed."""
    table = dat.parent().op(TOUCH_TABLE)
    if table is None:
        debug(f'web2touch: Table DAT "{TOUCH_TABLE}" not found as sibling of {dat.path}')
        return None
    if table.numRows == 0 or table.numCols == 0:
        table.clear()
        table.appendRow(COLUMNS)
    return table


def _find_row(table, touch_id):
    """Return row index for a given touch id, or -1 if not found."""
    id_str = str(touch_id)
    for i in range(1, table.numRows):  # row 0 is header
        if table[i, 'id'].val == id_str:
            return i
    return -1


def onReceiveText(dat, rowIndex, message, bytes, val):
    try:
        data = json.loads(message)
    except Exception:
        return  # ignore malformed JSON

    if data.get('type') != 'touchmove':
        return

    touches = data.get('touches', [])
    if not touches:
        return

    table = _get_or_init_table(dat)
    if table is None:
        return

    for touch in touches:
        touch_id = touch.get('id', 0)
        x = round(float(touch.get('x', 0)), 6)
        y = round(float(touch.get('y', 0)), 6)
        pressure = round(float(touch.get('pressure', 0)), 6)
        state = touch.get('state', 'move')

        row_idx = _find_row(table, touch_id)

        if state in ('end', 'cancel'):
            if row_idx >= 0:
                table.deleteRow(row_idx)
        else:
            # start or move — upsert
            if row_idx >= 0:
                table[row_idx, 'x'] = x
                table[row_idx, 'y'] = y
                table[row_idx, 'pressure'] = pressure
                table[row_idx, 'state'] = state
            else:
                table.appendRow([touch_id, x, y, pressure, state])


# ── Unused required callbacks ─────────────────────────────────────────────────

def onConnect(dat):
    debug('web2touch: WebSocket connected')


def onDisconnect(dat):
    debug('web2touch: WebSocket disconnected')
