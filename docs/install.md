# Installing over BLE (macOS)

The badge's update path is JieLi's RCSP OTA on service `AE00`. It is a two-pass update:

1. **Pass 1** talks to the running app (stock or custom) and downloads the update loader
   (result `E6=0x80`). The badge reboots into the loader.
2. **Pass 2** finds the loader (advertises as `BG02`, manufacturer data `JLOTA` reversed) and
   writes the firmware (result `E6=0x00`). The badge reboots into the new firmware.

It takes about 5 minutes. The badge refuses OTA when its battery is low (`E2=0x01`): charge it first.

## Setup

```bash
python3 -m venv venv && . venv/bin/activate
pip install bleak pyserial
pip install -e jieli-ble-badge-research/tools/qix-ble     # provides the qix command and qix_ble
```

macOS only lets apps with Bluetooth permission use BLE. Run the tools from Terminal (or another
app you have granted Bluetooth access), not from a sandboxed or background process.

## Find your badge

```bash
python E-Badge-CFW/tools/bg02_scan.py
```

Pick your badge by RSSI (hold it close) and note the MAC inside its manufacturer data
(12 hex digits).

## Flash

```bash
python E-Badge-CFW/tools/bg02_ota.py out/firmware-candidate.ufw --mac AABBCCDDEEFF --scan 20
```

- A `ValueError ... invalid literal for int()` traceback after pass 1 is expected on macOS:
  qix tries to parse a CoreBluetooth UUID as a MAC. Pass 2 takes over.
- If pass 2 cannot find the loader, run the same command again: it skips pass 1 when the
  loader is already advertising.
- With two badges, wait about 20 s after the first one finishes before starting the second;
  both loaders look the same to macOS.
- If a badge stops advertising after an aborted update but its screen still runs, power-cycle it.

## Before the first install: back up the stock firmware

There is no way to read the flash over BLE, and the stock firmware is not published anywhere.
If you want to be able to go back, dump your unit over USB first (see [usb.md](usb.md)).
Without a dump, installing is one-way.

## The badge does not advertise

- **Nearly flat battery while on USB:** the SDK keeps Bluetooth off below about 3.1 V when 5 V is
  present. Let it charge, then unplug and plug again.
- **SAFE MODE** (after three failed boots): BLE and OTA stay available, the sample app does not run.
