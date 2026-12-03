// A real board over Web Serial (Chrome and Edge). Same shape as the demo board in mock.js:
//   open(), send(line), close(); it calls onLine(text) for every line and onClose(error) if the link dies.

export const VID = 0x303a;   // Espressif
export const PID = 0x1001;   // ESP32-S3 native USB (USB Serial/JTAG)
const SOFT_ERRORS = new Set(['BufferOverrunError', 'BreakError', 'FramingError', 'ParityError']);

export class SerialLink {
  constructor(port) {
    this.port = port;
    this.onLine = () => {};
    this.onClose = () => {};
    this.chain = Promise.resolve();
    this.closing = false;
    this.encoder = new TextEncoder();
  }

  static supported() {
    return typeof navigator !== 'undefined' && 'serial' in navigator;
  }

  /** The port chooser, showing only RoboCore boards. Rejects if the user cancels. */
  static request() {
    return navigator.serial.requestPort({ filters: [{ usbVendorId: VID, usbProductId: PID }] });
  }

  /** Boards this site was allowed to use before. The macOS port name changes; the USB ids don't. */
  static async granted() {
    const ports = await navigator.serial.getPorts();
    return ports.filter((p) => {
      const i = p.getInfo();
      return i.usbVendorId === VID && i.usbProductId === PID;
    });
  }

  get kind() {
    return 'usb';
  }

  async open() {
    await this.port.open({ baudRate: 115200, bufferSize: 16384 });
    // DTR and RTS low = the chip runs normally (on the ESP32-S3 USB Serial/JTAG these lines drive reset and BOOT),
    // as in the RoboCore IDE's serial monitor.
    try {
      await this.port.setSignals({ dataTerminalReady: false, requestToSend: false });
    } catch (e) {
      /* not every adapter supports it */
    }
    this.writer = this.port.writable.getWriter();
    this.reading = this.readLoop();
  }

  async readLoop() {
    const decoder = new TextDecoder();
    let buf = '';
    while (this.port.readable && !this.closing) {
      this.reader = this.port.readable.getReader();
      try {
        for (;;) {
          const { value, done } = await this.reader.read();
          if (done) break;
          buf += decoder.decode(value, { stream: true });
          let i;
          while ((i = buf.indexOf('\n')) >= 0) {
            const line = buf.slice(0, i).replace(/\r$/, '');
            buf = buf.slice(i + 1);
            if (line) this.onLine(line);
          }
          if (buf.length > 65536) buf = '';      // no newline for that long: not our stream
        }
      } catch (e) {
        if (this.closing) break;
        if (!SOFT_ERRORS.has(e?.name)) {
          this.fail(e);
          return;
        }
      } finally {
        try {
          this.reader.releaseLock();
        } catch (e) {
          /* already released */
        }
        this.reader = null;
      }
    }
    if (!this.closing) this.fail(new Error('The board stopped answering.'));
  }

  send(line) {
    if (!this.writer || this.closing) return Promise.resolve();
    this.chain = this.chain
      .then(() => this.writer.write(this.encoder.encode(`${line}\n`)))
      .catch((e) => this.fail(e));
    return this.chain;
  }

  fail(e) {
    if (this.closing) return;
    this.closing = true;
    this.release().finally(() => this.onClose(e));
  }

  async release() {
    try {
      await this.reader?.cancel();
    } catch (e) {
      /* gone */
    }
    try {
      await this.reading;
    } catch (e) {
      /* gone */
    }
    try {
      this.writer?.releaseLock();
    } catch (e) {
      /* gone */
    }
    try {
      await this.port.close();
    } catch (e) {
      /* gone */
    }
  }

  async close() {
    if (this.closing) return;
    try {
      await Promise.race([this.chain, new Promise((r) => setTimeout(r, 300))]);
    } catch (e) {
      /* closing anyway */
    }
    this.closing = true;
    await this.release();
  }
}

export class WifiLink {
  kind = 'wifi';
  onLine = () => {};
  onClose = () => {};

  constructor(key) {
    this.key = key;
  }

  async open() {
    const key = this.key;
    this.key = '';
    const socket = this.socket = new WebSocket('ws://192.168.4.1:81/twin');
    await new Promise((resolve, reject) => {
      const timer = setTimeout(() => {
        this.close();
        reject(new Error('The board did not confirm the connection.'));
      }, 4000);
      socket.onopen = () => socket.send(`auth ${key}`);
      socket.onmessage = ({ data }) => {
        let reply;
        try { reply = JSON.parse(data); } catch { return; }
        if (reply?.type !== 'wifi-auth') return;
        clearTimeout(timer);
        if (reply.ok) resolve();
        else {
          this.close();
          reject(new Error(reply.msg || 'The board refused the connection.'));
        }
      };
      socket.onclose = () => {
        clearTimeout(timer);
        reject(new Error('The board closed the connection before confirming it. Check that the latest test sketch is installed.'));
      };
    });
    socket.onmessage = ({ data }) => {
      if (typeof data !== 'string') return;
      this.onLine(data);
    };
    socket.onclose = () => {
      this.close();
      this.onClose(new Error('The Wi-Fi link closed.'));
    };
    this.heartbeat = setInterval(() => this.send('ping'), 350);
  }

  send(line) {
    if (this.socket?.readyState === WebSocket.OPEN) this.socket.send(line);
  }

  close() {
    clearInterval(this.heartbeat);
    if (this.socket) {
      this.socket.onclose = null;
      this.socket.onmessage = null;
      this.socket.close();
    }
  }
}
