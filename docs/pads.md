# BG02 board pads (LJ733_MB_V1.5)

Board silkscreen: `LJ733_MB_V1.5`, lot print `20251203`. Three units checked (one from the
2026-11 lot, two from the 2026-12 lot); all carry the same print and the same pad layout.

SoC: JieLi AC707N / BR35 class, 24 MHz crystal, 2 MB SPI flash (ID `856015`), chip key `0xB165`.
I/O supply (VDDIOM) is 3.2 V, so every logic pad below is 3.2 V logic.

## Front side (display side, under the panel)

| Pad | Signal | Notes |
| --- | --- | --- |
| 2 round pads left of the SoC, next to the crystal | **USB D+ / D-** | Mask-ROM USB download (UBOOT) and, while the firmware runs, USB serial. A diode check reads about 0.45 V. One of the round pads at the left edge is GND (connected to the crystal can). |
| 5 bare round pads in the middle | factory test pads | Not mapped. |

## Back side

| Pad | Signal | Use | Notes |
| --- | --- | --- | --- |
| VBUS + / - | 5 V in, GND | charging, bench power | About 1 V when no USB is plugged in, so it is **not** a supply rail on battery. |
| VCHG | charger | | |
| MOT + | **3.2 V** | power for small add-ons (sensors) | Unpopulated vibration motor output. Same rail as the I/O supply. |
| SPK | speaker | | Driven directly by the SoC's APA output, no amplifier. |
| MIC + / MIC - | **PA4** / GND | spare GPIO, UART TX/RX | Unpopulated electret mic. MIC+ is wired straight to PA4 (no capacitor). The SDK calls PA4 the exposed debug pin. |
| two pads in an "8" shape inside the white circle | **PA5 = SDA** (left), **PA6 = SCL** (right) | I2C | The touch controller's bus. Seen on the bus: 0x6A (touch controller in its bootloader mode). Free for add-ons such as an MPU-6050 (0x68). |
| "V" | **PB8** | spare GPIO / interrupt in | Touch INT line, input with a 10 kΩ pull-up, so it reads 3.2 V at idle. **It is not a power pad.** |

## On-board signals (not on pads)

| Function | Pin |
| --- | --- |
| LCD SPI (4-wire DBI, 57.6 MHz) | DC = PA2, RESET = PC3 (shared with the touch controller), TE = PC0, backlight = `IO_LCD_PG` |
| Buttons (2) | Both on PB7 (ADC, internal pull-up, idle ~4090). One button shorts PB7 to GND (ADC 0, digital low); the other sits on a divider: ~370 on the 2026-11 lot, ~250 on the 2026-12 lot. Both pressed also reads 0. |
| Touch controller | CST816D-class (Hynitron) on PA5/PA6, reset on PC3, INT on PB8. Not working with this firmware yet. |

## Display

JD9853-family controller (`xl9853` in the stock firmware), not GC9A01 and not ST7789 (the SDK
file is still called `lcd_spi_st7789v_240x240.c`). 240 × 240 visible out of a 240 × 320 RAM,
rows 40..279. RGB565. TE runs at about 59 Hz.

## Measured current (5 V input, backlight only varies)

| Backlight | Current |
| --- | --- |
| 100 % | 103 mA |
| 70 % | 76 mA |
| 40 % | 54 mA |
| 20 % | 36 mA |
| 0 % | 23 mA |

![Back side](img/pads_back.png)
