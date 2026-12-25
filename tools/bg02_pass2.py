"""BG02 RCSP OTA pass 2 (macOS): find the update loader by its name / JLOTA advert and send the firmware.
Uses parts of qix_ble (Electronic Cats). macOS exposes CoreBluetooth UUIDs instead of MACs, so the
loader is found here by its advert instead of by address.
usage: bg02_pass2.py UFW [--scan-only] [--name BG02]
"""
import argparse
import asyncio
import sys
import time

from bleak import BleakScanner

from qix_ble.auth import AuthSession
from qix_ble.rcsp_ota import RcspOtaUpdater, E6_RESULT
from qix_ble.transport import QixTransport

ap = argparse.ArgumentParser()
ap.add_argument("ufw")
ap.add_argument("--scan-only", action="store_true")
ap.add_argument("--name", default="BG02")
ap.add_argument("--timeout", type=float, default=8.0)
args = ap.parse_args()


async def scan(sec=15.0):
    found = await BleakScanner.discover(timeout=sec, return_adv=True)
    cands = []
    for dev, adv in found.values():
        name = adv.local_name or dev.name or ""
        mfr = {k: v.hex() for k, v in (adv.manufacturer_data or {}).items()}
        jl = any(len(v) >= 7 and v[2:7][::-1] == b"JLOTA" for v in (adv.manufacturer_data or {}).values())
        # 2026-12-04: the new BG02 units' loader advertises as BR35_BLE_UPDATE (mfr "JLBTSDK", no JLOTA)
        if args.name.lower() in name.lower() or name == "BR35_BLE_UPDATE" or jl:
            print(f"  cand {dev.address} rssi={adv.rssi} name={name!r} mfr={mfr} svc={adv.service_uuids} jlota={jl}")
            cands.append((dev.address, name, mfr, jl, adv.rssi))
    return cands


print("scanning for loader...", flush=True)
cands = asyncio.run(scan())
if not cands:
    print("no candidate found")
    sys.exit(2)
if args.scan_only:
    sys.exit(0)

ufw = open(args.ufw, "rb").read()
# prefer the JLOTA advert, then adverts without manufacturer data (the loader sends flags + name only), then RSSI
cands.sort(key=lambda c: (not c[3], bool(c[2]), -c[4]))
for addr, name, mfr, jl, rssi in cands:
    print(f"trying {addr} ({name})", flush=True)
    try:
        with QixTransport(addr) as t:
            AuthSession(t, step_timeout=args.timeout).do_handshake()
            print("[pass 2] auth OK", flush=True)
            up = RcspOtaUpdater(t)
            if not up.looks_like_loader(timeout=args.timeout):
                print("  attr9: NOT the loader (this is the app) — skip", flush=True)
                continue
            last = [-1]

            def prog(p):
                pct = int(p * 100)
                if pct != last[0]:
                    print(f"\r  [pass 2] flashing… {pct}%", end="", flush=True)
                    last[0] = pct

            result = up.flash_pass2(ufw, on_progress=prog, timeout=args.timeout)
        print()
        print(f"[pass 2] result: E6=0x{result:02x} ({E6_RESULT.get(result, 'unknown')})", flush=True)
        sys.exit(0 if result == 0 else 3)
    except Exception as e:  # noqa: BLE001
        print(f"  {addr}: {type(e).__name__}: {e}", flush=True)
        time.sleep(2)
print("pass 2 not completed")
sys.exit(4)
