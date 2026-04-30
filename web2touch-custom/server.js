const express = require('express');
const http = require('http');
const { WebSocketServer } = require('ws');
const path = require('path');

const app = express();
const server = http.createServer(app);
const wss = new WebSocketServer({ server });

// Latest JPEG frame from browser canvas
let latestFrame = null;

app.use(express.static(path.join(__dirname, 'public')));
app.use(express.raw({ type: 'image/jpeg', limit: '5mb' }));

// Browser posts canvas as JPEG blob
app.post('/frame', (req, res) => {
  if (req.body && req.body.length > 0) {
    latestFrame = req.body;
  }
  res.sendStatus(204);
});

// TD Movie File In TOP polls this
app.get('/frame.jpg', (req, res) => {
  if (!latestFrame) {
    return res.status(503).send('No frame yet');
  }
  res.set('Content-Type', 'image/jpeg');
  res.set('Cache-Control', 'no-store');
  res.send(latestFrame);
});

// Tag each WebSocket connection as browser or TD client
// Browser sends {"type":"touchmove",...}; TD connects but only receives
wss.on('connection', (ws, req) => {
  ws.isBrowser = false; // identified on first message

  console.log(`Client connected — total: ${wss.clients.size}`);

  ws.on('message', (data) => {
    let msg;
    try {
      msg = JSON.parse(data.toString());
    } catch {
      return; // ignore malformed messages
    }

    // First message from a browser will have a "type" field
    if (!ws.isBrowser && msg.type !== undefined) {
      ws.isBrowser = true;
    }

    if (ws.isBrowser) {
      // Relay to all non-browser clients (TouchDesigner)
      for (const client of wss.clients) {
        if (!client.isBrowser && client.readyState === client.OPEN) {
          client.send(data.toString());
        }
      }
    }
  });

  ws.on('close', () => {
    console.log(`Client disconnected — total: ${wss.clients.size}`);
  });

  ws.on('error', (err) => {
    console.error('WebSocket error:', err.message);
  });
});

const PORT = 3000;
server.listen(PORT, () => {
  console.log(`web2touch server running at http://localhost:${PORT}`);
  console.log(`  Canvas texture: GET  http://localhost:${PORT}/frame.jpg`);
  console.log(`  WebSocket:      ws://localhost:${PORT}`);
});
