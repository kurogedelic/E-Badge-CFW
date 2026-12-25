"""Talk to the BG02 sample firmware over USB CDC serial.

  python bg02_serial.py              # status line
  python bg02_serial.py bench        # run the drawing benchmark (~12 s), print the results
  python bg02_serial.py reset        # why the chip last reset
  python bg02_serial.py i2c          # scan the I2C pads
  python bg02_serial.py uart         # send a line on the UART pads, show what came back
  python bg02_serial.py monitor      # print everything the badge sends, Ctrl-C to quit
  python bg02_serial.py --port /dev/cu.usbmodemXXXX status

Needs pyserial. The port is found automatically (macOS /dev/cu.usbmodem*, Linux /dev/ttyACM*).
"""
import argparse
import glob
import sys
import time

import serial

ap = argparse.ArgumentParser()
ap.add_argument("cmd", nargs="?", default="status", choices=["status", "bench", "reset", "i2c", "uart", "help", "monitor"])
ap.add_argument("--port")
a = ap.parse_args()

port = a.port
if not port:
    ports = sorted(glob.glob("/dev/cu.usbmodem*") + glob.glob("/dev/ttyACM*"))
    if not ports:
        sys.exit("bg02_serial: no USB serial port found (USB cable on D+/D-, CDC firmware running?)")
    port = ports[0]

s = serial.Serial(port, 115200, timeout=0.5)
s.dtr = True          # the badge only sends while a terminal has the port open
time.sleep(0.3)
s.reset_input_buffer()

if a.cmd == "monitor":
    try:
        while True:
            sys.stdout.write(s.read(256).decode(errors="replace"))
            sys.stdout.flush()
    except KeyboardInterrupt:
        pass
    sys.exit(0)

key, want, limit = {"status": (b"s", 1, 3), "help": (b"h", 1, 3), "bench": (b"b", 7, 30), "reset": (b"r", 1, 3), "i2c": (b"i", 2, 3), "uart": (b"u", 1, 4)}[a.cmd]
s.write(key)
out, t0 = b"", time.time()
while time.time() - t0 < limit and out.count(b"\n") < want:
    out += s.read(512)
print(out.decode(errors="replace").rstrip() or "bg02_serial: no answer (is the sample app running?)")
