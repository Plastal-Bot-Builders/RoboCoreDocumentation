"""Copies the robot's WiFi password to the clipboard without showing it anywhere.

    python3 tools/copy_wifi_password.py

Start it, then plug the board in (or plug it in first): it waits up to a minute for the board to show up on USB,
asks it for its WiFi details over the serial line and puts only the password on the clipboard. Nothing it reads
from the board is printed.
"""
import glob, os, re, subprocess, sys, time

try:
    import serial
except ImportError:
    sys.exit('Needs pyserial: python3 -m pip install pyserial')

WAIT = float(os.environ.get('WAIT', 60))


def board_port():
    ports = sorted(glob.glob('/dev/cu.usbmodem*'))
    return ports[0] if ports else None


port = board_port()
if not port:
    print(f'Waiting up to {WAIT:.0f} s for the board on USB. Plug it in now (use the data cable you flashed it with).')
    end = time.time() + WAIT
    while not port and time.time() < end:
        time.sleep(0.5)
        port = board_port()
    if not port:
        sys.exit('No board found. Check that its light is on and that the cable carries data, not just power.')
    time.sleep(1.5)                      # let it finish starting up after being plugged in

with serial.Serial(port, 115200, timeout=0.2) as p:
    time.sleep(3.5)
    p.read(30000)                        # throw away the start-up messages
    found = None
    for _ in range(3):
        p.write(b'wifi\n')
        time.sleep(1)
        text = p.read(4000).decode(errors='ignore')
        found = re.search(r'Password: (\S+)', text)
        if found:
            break
if not found:
    sys.exit('The board did not answer with its WiFi details. Run this again in a few seconds.')
name = re.search(r'(RoboCore-[0-9A-Za-z]+)', text)
subprocess.run('pbcopy', input=found.group(1).encode(), check=True)
print(f"Password copied (not shown). On your phone, join {name.group(1) if name else 'the RoboCore network'} and paste it.")
