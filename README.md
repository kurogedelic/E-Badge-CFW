# E-Badge-CFW

Custom firmware for the BG02, a round LCD badge (240 x 240, JieLi AC707N, board
`LJ733_MB_V1.5`). You build it with JieLi's SDK and install it from a Mac over Bluetooth.
Installing does not need any soldering.

This repo only holds the parts specific to the BG02. It goes on top of two other projects:

```
JieLi e_badge_707_sdk_200 (commit d016768)
  + bg02_byof   firmware/sdk-changes.patch and firmware/overlay   (espresso3389)
  + this repo   patches/bg02-bridge.patch
```

bg02_byof builds on [Electronic Cats' jieli-ble-badge-research](https://github.com/ElectronicCats/jieli-ble-badge-research),
which is where the Bluetooth update path comes from.

![Pads on the back of the board](docs/img/pads_back.png)

## What you get

* A small sample app. It shows uptime, battery voltage and the button readings. Button 1 turns the
  screen off and on, button 2 runs a drawing benchmark. Set `BG02_SAMPLE_APP 0` to get the
  bg02_byof badge menu instead (that one needs touch).
* Examples: a colour test, a bouncing ball and a hello screen, see [docs/examples.md](docs/examples.md).
* LCD setup: the 40-row offset, display inversion off, rotation. The panel is a JD9853-family part,
  but the init table is still the ST7789 candidate from bg02_byof, so the gamma is wrong.
* Both buttons working on the two board batches tested.
* I2C and UART on the back pads, see [docs/io.md](docs/io.md).
* USB serial. With a cable on D+ and D-, the badge shows up as a serial port while it runs.
* Recovery: hold a button to reboot, safe mode, and the chip's ROM USB loader.
* `tools/build.sh`, which also takes care of one requirement of the build: `app.bin` has to be exactly
  0xF2180 bytes.
* `tools/bg02_ota.py` to flash over Bluetooth, and a macOS patch for jl-uboot-tool.

## What has been tested

The results below come from a development build whose LCD init table is not published
(it was taken from the stock firmware). The patch in this repo builds, but has not been run on a badge.

| | |
| --- | --- |
| Building from a clean SDK | works |
| First install over Bluetooth from stock firmware V35922 | done once, on a unit from the 2026-11 batch. Not tried on the 2026-12 batch |
| Updating over Bluetooth after that | done many times |
| USB serial | works on macOS |
| I2C and UART | build only in this form, see [docs/io.md](docs/io.md) |
| Safe mode, then update over Bluetooth | works |
| 16 s hardware reset | built, not tested |
| Touch | does not work. The touch chip stays in its bootloader |
| Going back to stock | only if you dumped your own unit over USB first |

Benchmark on a 2026-11 unit: LVGL full-screen redraw 25 fps. Writing straight to the panel by DMA
59 fps, or 57 fps synced to the panel with only the round window drawn (no tearing).

## Quick start

Details are in [docs/build.md](docs/build.md) and [docs/install.md](docs/install.md).

```bash
git clone https://gitlab.zh-jieli.com/e_badge/e_badge_707_sdk_200.git sdk && cd sdk
git checkout d016768
git apply ../bg02_byof/firmware/sdk-changes.patch
cp -R ../bg02_byof/firmware/overlay/SDK/. SDK/
git apply ../E-Badge-CFW/patches/bg02-bridge.patch
cd ..

E-Badge-CFW/tools/build.sh sdk jieli-ble-badge-research out

python E-Badge-CFW/tools/bg02_ota.py out/firmware-candidate.ufw --mac AABBCCDDEEFF --scan 20

python E-Badge-CFW/tools/bg02_serial.py status
```

## First install and recovery with FM-1 Transporter

[FM-1 Transporter](https://github.com/kurogedelic/FM-1-transporter) is an RP2040 adapter for the
JieLi ROM USB loader. We plan to use it for the first install (it can back up the stock firmware
first) and for recovery. Its published version does not support the BG02 (BR35) yet. Until it
does, install over Bluetooth as above.

## Not in this repo

The JieLi SDK and toolchain, the stock firmware, dumps, built firmware files and the bg02_byof
sources. Get those from where they come from. See [LICENSING.md](LICENSING.md).

## Warning

Use it on hardware you own. A bad flash can leave the badge dead until you wire up D+ and D- and
recover it over USB. No warranty.
