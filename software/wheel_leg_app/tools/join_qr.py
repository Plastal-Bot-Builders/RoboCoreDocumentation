"""Shows a page with two QR codes for a phone: join the robot's Wi-Fi, then open the app on it.

    python3 tools/join_qr.py

Plug the board in by USB first. The robot's Wi-Fi password goes only onto that page on this computer's screen (hidden until you
click it): it is not printed here, and the page's file is deleted again after a few seconds.
"""
import glob, html, os, re, subprocess, sys, tempfile, time

import segno, serial

ports = sorted(glob.glob('/dev/cu.usbmodem*'))
if not ports:
    sys.exit('No board on USB. Plug it in and run this again.')
found = None
with serial.Serial() as p:
    p.port, p.baudrate, p.timeout, p.dtr, p.rts = ports[0], 115200, 0.2, True, False
    p.open()
    time.sleep(0.5)
    for _ in range(4):
        p.reset_input_buffer()
        p.write(b'wifi\n')
        time.sleep(0.8)
        text = p.read(4000).decode(errors='ignore')
        name, key = re.search(r'(RoboCore-[0-9A-Za-z]+)', text), re.search(r'Password: (\S+)', text)
        if name and key:
            found = name.group(1), key.group(1)
            break
if not found:
    sys.exit('The board did not answer with its Wi-Fi details. Run this again in a few seconds.')
name, key = found
code = lambda data: segno.make(data, error='m').svg_inline(scale=7, border=2, dark='#1B2A41', light='#fff')
page = f"""<!doctype html><meta charset="utf-8"><title>Join the robot</title>
<style>body{{font:18px/1.5 system-ui;background:#1B2A41;color:#fff;margin:0;padding:32px;text-align:center}}
main{{display:flex;gap:56px;justify-content:center;flex-wrap:wrap}}section{{max-width:330px}}svg{{border-radius:12px}}
code{{font-size:20px;user-select:all}}summary{{cursor:pointer;color:#F2B01E}}</style>
<h1>Join the robot with your phone</h1><main>
<section><h2>1. Join its Wi-Fi</h2>{code(f'WIFI:T:WPA;S:{name};P:{key};;')}<p>Point the camera at it and join <b>{html.escape(name)}</b>.
If the phone says there is no internet, stay connected.</p></section>
<section><h2>2. Open the app</h2>{code('http://192.168.4.1/')}<p>Then scan this, or type <b>192.168.4.1</b> in the browser.</p></section>
<section><h2>3. Password</h2><p>The app asks for the robot's Wi-Fi password once. Tick Remember it on this phone.</p>
<details><summary>Show the password</summary><p><code>{html.escape(key)}</code></p></details></section></main>"""
fd, path = tempfile.mkstemp(suffix='.html')           # readable by this user only
with os.fdopen(fd, 'w') as f:
    f.write(page)
subprocess.run(['open', path], check=True)
time.sleep(8)
os.remove(path)
print(f'The page for {name} is open on this screen. Its file is deleted, so do not reload the page.')
