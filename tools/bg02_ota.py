"""One-command BLE OTA for BG02 (stock firmware or this custom firmware, incl. SAFE MODE).

  bg02_ota.py UFW --mac AABBCCDDEEFF [--scan 20] [--probe-only]

1. scan for the badge's app advertisement (manufacturer data carries its MAC; works for the
   stock app and for the custom EC-BADGE build), 2. pass 1 = `qix rcsp-flash` (loader download,
   E6=0x80; the qix _find_loader crash afterwards is expected on macOS), 3. pass 2 =
   tools/bg02_pass2.py (finds the JLOTA loader and writes the firmware, E6=0x00).
macOS: run it from the app's Terminal panel (TCC blocks Bluetooth for Bash-launched Python).
"""
import argparse
import asyncio
import os
import subprocess
import sys
import time

from bleak import BleakScanner

PY = sys.executable
QIX = os.path.join(os.path.dirname(PY), "qix")
HERE = os.path.dirname(os.path.abspath(__file__))

ap = argparse.ArgumentParser()
ap.add_argument("ufw")
ap.add_argument("--mac", required=True, help="badge MAC (hex, no colons) to match in adverts; only that badge is used")
ap.add_argument("--probe-only", action="store_true")
ap.add_argument("--scan", type=float, default=12.0)
a = ap.parse_args()
mac = a.mac.lower().replace(":", "")


async def find_app():
    found = await BleakScanner.discover(timeout=a.scan, return_adv=True)
    best = None
    for dev, adv in found.values():
        blobs = [v.hex() for v in (adv.manufacturer_data or {}).values()]
        name = adv.local_name or dev.name or ""
        jlota = any(len(v) >= 5 and bytes(v[:5])[::-1] == b"JLOTA" for v in (adv.manufacturer_data or {}).values())
        # several badges may advertise at once -> match the MAC only (never fall back to the name)
        if any(mac in b for b in blobs):
            kind = "loader" if jlota else "app"
            print(f"  {dev.address} rssi={adv.rssi} name={name!r} kind={kind}")
            if kind == "app" and (best is None or adv.rssi > best[1]):
                best = (dev.address, adv.rssi)
            if kind == "loader":
                return ("loader", dev.address)
    return ("app", best[0]) if best else (None, None)


print("scanning for the badge ...", flush=True)
kind, addr = asyncio.run(find_app())
if not kind:
    sys.exit("bg02_ota: badge not found (is it advertising? SAFE MODE: hold the button 3 s and keep holding)")

if kind == "app":
    cmd = [QIX, "rcsp-flash", addr, a.ufw] + (["--probe-only"] if a.probe_only else [])
    print(f"[pass 1] {' '.join(cmd[1:])}", flush=True)
    r = subprocess.run(cmd, capture_output=True, text=True)
    out = r.stdout + r.stderr
    keep = [l for l in out.splitlines() if any(k in l for k in ("E1", "E2", "E6", "accept", "result", "loader", "Error", "error"))]
    print("\n".join(keep[-12:]))
    if a.probe_only:
        sys.exit(r.returncode)
    if "0x80" not in out and "E6=0x80" not in out:
        print("[pass 1] no E6=0x80 seen; trying pass 2 anyway")
    time.sleep(3)
else:
    print("[pass 1] skipped: the loader is already advertising")

print("[pass 2] loader -> firmware", flush=True)
sys.exit(subprocess.call([PY, os.path.join(HERE, "bg02_pass2.py"), a.ufw]))
