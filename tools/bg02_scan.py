"""List nearby BG02 badges and the MAC each one carries in its manufacturer data.

  python bg02_scan.py [--scan 10]

The stock firmware advertises as "BG02" / "LJ733_V1_BadgeOK", the custom firmware as "EC-BADGE",
the update loader as "BG02" with a reversed "JLOTA" in its manufacturer data. macOS hides real MAC
addresses, but the badges put theirs in the manufacturer data; pass that hex to bg02_ota.py --mac.
"""
import argparse
import asyncio

from bleak import BleakScanner

ap = argparse.ArgumentParser()
ap.add_argument("--scan", type=float, default=10.0)
a = ap.parse_args()


async def main():
    found = await BleakScanner.discover(timeout=a.scan, return_adv=True)
    for dev, adv in sorted(found.values(), key=lambda x: -x[1].rssi):
        name = adv.local_name or dev.name or ""
        mfr = adv.manufacturer_data or {}
        if not (name.startswith(("BG02", "LJ733", "EC-BADGE")) or any(bytes(v[:5])[::-1] == b"JLOTA" for v in mfr.values())):
            continue
        blobs = " ".join(f"{cid:04x}:{bytes(v).hex()}" for cid, v in mfr.items())
        print(f"rssi={adv.rssi:4d}  name={name!r:22}  mfr={blobs}")


asyncio.run(main())
