# Building

## What you need

| | From |
| --- | --- |
| JieLi SDK `e_badge_707_sdk_200`, commit `d016768` | https://gitlab.zh-jieli.com/e_badge/e_badge_707_sdk_200 |
| bg02_byof | https://github.com/espresso3389/bg02_byof |
| Electronic Cats jieli-ble-badge-research (UFW tools, OEM area table) | https://github.com/ElectronicCats/jieli-ble-badge-research |
| JieLi Linux toolchain + post-build tools | https://pkgman.jieliapp.com/s/linux-toolchain and https://pkgman.jieliapp.com/s/linux-postbuild |
| Docker (x86-64 image; on Apple Silicon use colima or Docker Desktop with Rosetta) | |

## 1. Docker image

Put the two JieLi archives next to `tools/Dockerfile` as `linux-toolchain.tar.xz` and
`linux-postbuild.tar.xz`, then:

```bash
cd tools
curl -L -o linux-toolchain.tar.xz https://pkgman.jieliapp.com/s/linux-toolchain
curl -L -o linux-postbuild.tar.xz https://pkgman.jieliapp.com/s/linux-postbuild
docker build --platform linux/amd64 -t jieli-build .
```

## 2. Source tree

```bash
git clone https://gitlab.zh-jieli.com/e_badge/e_badge_707_sdk_200.git sdk
cd sdk && git checkout d016768
git apply ../bg02_byof/firmware/sdk-changes.patch
cp -R ../bg02_byof/firmware/overlay/SDK/. SDK/
git apply ../E-Badge-CFW/patches/bg02-bridge.patch
```

## 3. Options

| Define | File | Default | Meaning |
| --- | --- | --- | --- |
| `BG02_LCD_ROT` | `cpu/br35/ui_driver/lcd_drive/lcd_spi/lcd_spi_st7789v_240x240.c` | 0 | 0 / 90 / 180 / 270 |
| `BG02_SAMPLE_APP` | `apps/common/ui/lvgl_v8/bg02_bridge.inc` | 1 | 1 = sample screen, 0 = bg02_byof badge menu (needs touch) |
| `BG02_USB_CDC` | `apps/watch/board/br35/sdk_config.h` | 1 | USB CDC serial on D+/D-; the UART debug log is switched off ([io.md](io.md)) |
| `BG02_HW_RESET_S` | `apps/watch/board/adkey_config.c` | 16 | hardware long-press reset on the buttons, seconds (0 = off) |
| `BG02_LOG_ON_USB_DM` | `apps/watch/board/br35/sdk_config.h` | 1 | when USB CDC is off: debug log on the D- pad (1) or on PA4 / MIC+ (0) |

## 4. Build

```bash
E-Badge-CFW/tools/build.sh sdk jieli-ble-badge-research out
# DOCKER="docker --context colima-xxx" E-Badge-CFW/tools/build.sh ...   if you use a docker context
```

The result is `out/firmware-candidate.ufw` (an app-only UFW with the chip key `0xB165` injected
and the DG01 OEM area table). The script prints `DG01 geometry OK` when `app.bin` is exactly
0xF2180 bytes. If it is not, it resizes `bg02_pad[]` in
`apps/common/ui/lvgl_v8/bg02_bridge.inc` and builds once more. If your own code makes `app.bin`
bigger than the limit, it stops and asks you to trim code.

A clean first build takes about 10 minutes under emulation; later builds are faster.

## Writing your own code

Start from `bg02_sample_start()` / `bg02_sample_poll()` in `apps/common/ui/lvgl_v8/bg02_bridge.inc`:
the sample builds one LVGL screen and is polled every ~10 ms from the UI main loop in
`lvgl_main.c`. Buttons are read from `g_badge_adkey_kv` (`KEY_AD_NUM0`, `KEY_AD_NUM1`, `NO_KEY`).
Only the LVGL widgets enabled in `lv_conf.h` are linked (for example no `lv_arc`).

For fast full-screen graphics, see the benchmark in the same file (`bb_push_frame()`): LVGL's
flush waits for the panel TE and full redraws land around 25 fps, while pushing 16-row blocks
straight to the panel DMA from a priority-1 task reaches the SPI limit (~57 fps measured
earlier on this hardware).

- Check `g_bg02_safe` and do nothing heavy when it is set (SAFE MODE).
- Never block the UI task for long: BLE dies, and with it the OTA path. Yield with `os_time_dly()`.
- Physical RAM is about 25 KB. Large buffers fail; borrow LVGL's draw buffers if you need to draw
  directly.
- `bg02_cdc_printf()` / `bg02_cdc_getc()` in `bg02_bridge.inc` talk to the USB serial port.
