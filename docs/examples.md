# Examples

Small programs that replace the sample app. Pick one when you build:

```bash
EXAMPLE=colortest E-Badge-CFW/tools/build.sh sdk jieli-ble-badge-research out
```

Flash `out/firmware-candidate.ufw` as described in [install.md](install.md). Building without
`EXAMPLE` gives the sample app again.

| Name | What it does | Button 1 | Button 2 |
| --- | --- | --- | --- |
| `colortest` | colour bars, gradients, then red, green, blue, white and black | next | back |
| `bounce` | a ball bouncing inside the round screen | speed | colour |
| `hello` | text, button counts, uptime, battery voltage | count | count |

The gamma of the current LCD init table is wrong, so `colortest` does not look even. That is
expected for now.

Screen sleep and the benchmark belong to the sample app and are not available in an example.
Holding a button to reboot, safe mode and the USB serial commands `s`, `r`, `i` and `u` still work.

## Writing your own

Copy `examples/hello.inc` to a new name. It needs three functions:

```c
static void example_start(lv_obj_t *scr);   /* build the screen (LVGL 8) */
static void example_button(int n);          /* button 1 or 2 was pressed */
static void example_tick(u32 ms);           /* about every 10 ms */
```

They run in the UI task. Return quickly and never block: if that task stalls, Bluetooth stops too,
and you can no longer update the badge over the air.
