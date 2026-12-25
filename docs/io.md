# I2C and UART

The sample app drives both from the pads on the back of the board. The code is
`bg02_io.inc` (added by the patch). See the [pad diagram](img/pads_back.png).

All signals are 3.2 V. Do not connect 5 V signals to them, and never connect a signal pad to a
power pad: shorting MIC+ to MOT+ heated up a board here.

## Status

The same I2C code read an MPU6050 on this board. The same UART transmit method sent data between
two badges at 19200 baud. This version of the code builds, but it has not been run on a badge
yet, and UART receive on the "V" pad has never been tried.

## I2C

| Sensor | Badge |
| --- | --- |
| VCC | MOT + (3.2 V) |
| GND | MOT - |
| SDA | SDA (PA5), in the white circle |
| SCL | SCL (PA6), next to it |

In the diagram SDA is the right pad of the pair and SCL the left one. The bus is bit-banged at
about 100 kHz. The touch controller shares it and answers at `0x6A`.

```bash
python tools/bg02_serial.py i2c
```

This lists the addresses that answer. If something is at `0x68`, it also prints its `WHO_AM_I`
register.

## UART

| USB serial adapter (3.3 V) | Badge |
| --- | --- |
| RX | MIC + (PA4, badge TX) |
| TX | "V" (PB8, badge RX) |
| GND | MIC - |

19200 baud, 8N1. Transmit is bit-banged with interrupts off for one byte (about 0.5 ms) at a time.
Receive uses a hardware UART.

```bash
python tools/bg02_serial.py uart
```

This sends one line on MIC+ and prints what came in on "V" meanwhile. With a single jumper from
MIC+ to "V" it should receive what it sent.

## The debug log

With USB serial on (`BG02_USB_CDC 1`, the default) the SDK's UART debug log is switched off,
because it would use PA4. To have the log instead of the UART, remove the two
`TCFG_DEBUG_UART_ENABLE` lines in `sdk_config.h`.
