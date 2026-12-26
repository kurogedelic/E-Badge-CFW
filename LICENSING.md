# Licensing and sources

## This repository

The files written for this repository (`patches/`, `tools/`, `docs/`) are released
under the MIT licence (see `LICENSE`).

The patch modifies files of the JieLi SDK and of bg02_byof. Context lines in the patch come from
those files; their own terms apply to them.

## Not included, get them from their sources

| | Source | Terms |
| --- | --- | --- |
| JieLi SDK `e_badge_707_sdk_200` (commit `d016768`) | gitlab.zh-jieli.com | not stated |
| JieLi toolchain and post-build tools | pkgman.jieliapp.com | not stated |
| bg02_byof (`sdk-changes.patch`, overlay) | github.com/espresso3389/bg02_byof | own parts: not stated; contains Electronic Cats work |
| jl-uboot-tool (BR35 fork; `patches/jl-uboot-tool-macos.patch` applies to it) | github.com/HeikkiRadu/jl-uboot-tool | MIT |
| jieli-ble-badge-research (UFW tools, qix_ble, OEM area table) | github.com/ElectronicCats/jieli-ble-badge-research | MIT |
| LCD power and gamma values in the patch, from the JD9853 driver in Waveshare's ESP32 examples (`esp_lcd_jd9853.c`, (c) Espressif Systems) | Apache-2.0 | included, with the notice in the source comment |
| Stock BG02 firmware, device dumps | none | not redistributed |
| Data taken from the stock firmware (LCD init table, touch controller firmware) | none | not redistributed |

## Note on the LCD init table

The panel init sequence in `lcd_spi_st7789v_240x240.c` (register values for the JD9853-family
controller) was read from the stock firmware of the author's own unit. It is configuration data
for the panel; no stock code is included.

## Credits

- Electronic Cats: jieli-ble-badge-research: badge menu firmware, RCSP / qix OTA, UFW and chip
  key tools.
- espresso3389: bg02_byof: the first BG02 port of that firmware.
- kagaimiq, HeikkiRadu: jl-uboot-tool and its BR35 support.
