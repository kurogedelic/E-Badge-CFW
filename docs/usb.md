# USB (mask-ROM UBOOT): backup and recovery

The BR35 mask ROM has a USB download mode ("BR35UBOOT1.00", USB ID `4C4A:2942`). It can read and
write the whole 2 MB flash: the way to back up a unit and to recover one whose firmware no longer
advertises over BLE.

## Wiring

A USB cable soldered straight to the badge, no adapter:

| USB cable | Badge |
| --- | --- |
| D+ (green) | D+ pad (front, round pad next to the crystal, see [pads.md](pads.md)) |
| D- (white) | D- pad |
| GND (black) | GND |
| 5 V (red) | VBUS + (back) |

## Entering UBOOT

| Firmware on the badge | How |
| --- | --- |
| **This custom firmware** | Hold a button **8 s** (5 s in SAFE MODE). The screen goes dark; the badge shows up as `BR35UBOOT1.00` and stays there until you send `reset`. No adapter needed. |
| Stock firmware, or a firmware that crashes before the button works | The ROM has to be keyed on D+/D- right after power-up. A normal PC USB port cannot send that sequence: you need a small adapter (an RP2040 board, e.g. Electronic Cats' `tools/pi-pico-jl-dongle`). |

So: back up the stock firmware with an adapter if you want to be able to go back. After the custom
firmware is installed, a plain USB cable is enough.

## Tool: jl-uboot-tool

[jl-uboot-tool](https://github.com/HeikkiRadu/jl-uboot-tool) (kagaimiq's tool with BR35 support,
MIT) runs on Linux and Windows. For macOS apply `patches/jl-uboot-tool-macos.patch` from this
repository (tested on commit `ef77f9c`): it adds a USB mass-storage (bulk-only) transport on pyusb.

```bash
git clone https://github.com/HeikkiRadu/jl-uboot-tool && cd jl-uboot-tool
git apply ../E-Badge-CFW/patches/jl-uboot-tool-macos.patch      # macOS only
pip install -r requirements.txt pyusb                       # macOS: brew install libusb
```

macOS's mass-storage driver claims the device, and only root can detach it, so run the tool with
`sudo` on macOS. Start the tool first, then hold the button: it waits for the device.

```bash
# full backup (2 MB), then reboot the badge
sudo python3 jluboottool.py --chip br35 "read 0x0 0x200000 backup.bin" "reset"

# write a backup back (same unit only: the flash carries the unit's MAC and keys)
sudo python3 jluboottool.py --chip br35 "write 0x0 backup.bin" "reset"
```

The `[Errno None] Other error` after `reset` is expected: the badge reboots and leaves USB.

Tested 2026-12-14 on macOS: entered with the 8 s button hold, chip key `0xB165`, flash ID
`0x856015`, the read-back matched a dump taken earlier through an RP2040 adapter.

## Notes

- Dump at least twice and compare before writing anything.
- Never write one unit's dump to another unit: it carries the MAC and the per-unit keys.
- The flash header (sector 0) differs between lots: the 2026-12 lot is laid out for 2 MB
  (VM 0xFA000 / MODE 0x105000).

## USB serial (CDC) while the firmware runs

With the same cable, the running custom firmware shows up as a USB serial port
(`BG02_USB_CDC 1`, the default): `/dev/cu.usbmodem*` on macOS, `/dev/ttyACM*` on Linux. No driver
and no `sudo` are needed.

```bash
python E-Badge-CFW/tools/bg02_serial.py            # status: uptime, battery mV, button ADC, counters
python E-Badge-CFW/tools/bg02_serial.py bench      # drawing benchmark, results printed here
python E-Badge-CFW/tools/bg02_serial.py monitor    # everything the badge sends
```

Any terminal works too (`screen /dev/cu.usbmodem* 115200`): the sample answers single characters
`s`, `b`, `r` (why the chip last reset: power-on, watchdog, button-long-press, usb-5v-plug, wake-from-soft-off …) and `h`. The badge only sends while a terminal has the port open (DTR set).

In this mode the UART debug log is switched off, because D+/D- carry USB and PA4 is used for the UART (see [io.md](io.md)).

| Same cable, what you get | How |
| --- | --- |
| USB serial (status, commands) | just plug in, firmware running |
| Mask-ROM UBOOT (read/write flash) | hold a button 8 s |
| Charging | always |
