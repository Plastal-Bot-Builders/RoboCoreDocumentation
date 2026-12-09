// A pretend RoboCore V2 board for working on the app without the robot. It behaves like the test program's Wi-Fi link
// (firmware v2_bringup 1.3): a WebSocket at /twin, first message "auth <password>", then the twin protocol, one
// session at a time, everything off when the app goes quiet for 1.5 s. Like the real test program it has NO drive
// commands, so the app shows its "can't balance yet" side.
//
//   node tools/fake_board.mjs [port] [password]        (defaults: 8181 and the DEV_PASSWORD below)
// In the app: Robot > Robot address > 127.0.0.1:8181
import http from 'node:http';
import crypto from 'node:crypto';
import { SimRobot } from '../web/js/simrobot.js';

const DEV_PASSWORD = 'pretend-board-0000';
const port = Number(process.argv[2]) || 8181;
const password = process.argv[3] || DEV_PASSWORD;
const DRIVE_ONLY = new Set(['balance', 'drive', 'push', 'turnwheel']);
const DRIVE_FIELDS = ['mode', 'pitch', 'vel', 'yaw_rate', 'hip', 'duty', 'ref'];
let session = null;

function frame(text) {
  const body = Buffer.from(text);
  const head = body.length < 126 ? Buffer.from([0x81, body.length])
    : Buffer.from([0x81, 126, body.length >> 8, body.length & 255]);
  return Buffer.concat([head, body]);
}

/** Splits the bytes received so far into whole frames; gives back the text messages and what is left over. */
function unframe(buffer) {
  const messages = [];
  let closed = false;
  while (buffer.length >= 2) {
    const opcode = buffer[0] & 15, masked = buffer[1] & 128;
    let length = buffer[1] & 127, at = 2;
    if (length === 126) { if (buffer.length < 4) break; length = buffer.readUInt16BE(2); at = 4; }
    const need = at + (masked ? 4 : 0) + length;
    if (length === 127 || buffer.length < need) break;
    const data = Buffer.from(buffer.subarray(need - length, need));
    if (masked) for (let i = 0; i < length; i++) data[i] ^= buffer[at + (i & 3)];
    if (opcode === 1) messages.push(data.toString());
    if (opcode === 8) closed = true;
    buffer = buffer.subarray(need);
  }
  return { messages, rest: buffer, closed };
}

const server = http.createServer((request, response) => {
  response.writeHead(200, { 'content-type': 'text/plain; charset=utf-8' });
  response.end(`Pretend RoboCore board. The app connects to ws://127.0.0.1:${port}/twin\n`);
});

server.on('upgrade', (request, socket) => {
  const key = request.headers['sec-websocket-key'];
  if (!request.url.startsWith('/twin') || !key) return socket.destroy();
  const accept = crypto.createHash('sha1').update(`${key}258EAFA5-E914-47DA-95CA-C5AB0DC85B11`).digest('base64');
  socket.write(`HTTP/1.1 101 Switching Protocols\r\nUpgrade: websocket\r\nConnection: Upgrade\r\nSec-WebSocket-Accept: ${accept}\r\n\r\n`);
  const send = (text) => { if (!socket.destroyed) socket.write(frame(text)); };
  let pending = Buffer.alloc(0), mine = null;

  const end = (why) => {
    if (mine && session === mine) {
      clearInterval(mine.timer);
      session = null;
      console.log(`session ended: ${why}`);
    }
    socket.destroy();
  };

  const start = () => {
    const robot = new SimRobot();
    robot.onLine = (line) => {
      const msg = JSON.parse(line);
      if (msg.type === 'event') return;
      if (msg.type === 'hello') { msg.fw = 'v2_bringup 1.3'; delete msg.caps; }
      if (msg.type === 'state') for (const field of DRIVE_FIELDS) delete msg[field];
      send(JSON.stringify(msg));
    };
    mine = session = { robot, heard: Date.now(), last: Date.now() };
    mine.timer = setInterval(() => {
      const now = Date.now();
      if (now - mine.heard > 1500) return end('the app went quiet for 1.5 s, outputs off');
      robot.step(Math.min(now - mine.last, 200));
      mine.last = now;
    }, 20);
    console.log('session started');
  };

  socket.on('data', (chunk) => {
    const got = unframe(Buffer.concat([pending, chunk]));
    pending = got.rest;
    for (const text of got.messages) {
      if (!mine) {
        const ok = text === `auth ${password}` && !session;
        send(JSON.stringify(ok ? { type: 'wifi-auth', ok: true }
          : { type: 'wifi-auth', ok: false, msg: session ? 'Another Wi-Fi session is active.' : 'The board rejected the Wi-Fi password.' }));
        if (!ok) return end('refused');
        start();
        continue;
      }
      mine.heard = Date.now();
      const command = text.trim().split(/\s+/)[0];
      if (command === 'ping') continue;
      if (DRIVE_ONLY.has(command)) {
        if (mine.robot.streaming) send(JSON.stringify({ type: 'ack', cmd: command, ok: false, msg: 'unknown command' }));
      } else mine.robot.send(text);
    }
    if (got.closed) end('the app closed the link');
  });
  socket.on('close', () => end('socket closed'));
  socket.on('error', () => end('socket error'));
});

server.listen(port, '127.0.0.1', () => console.log(`Pretend board on ws://127.0.0.1:${port}/twin`));
