#!/bin/bash
# Build a BG02 custom firmware from a patched JieLi SDK tree and package it as an app-only UFW.
#
#   tools/build.sh SDK_REPO EC_REPO OUT_DIR
#   EXAMPLE=colortest tools/build.sh ...   build one of examples/ instead of the sample app
#
#   SDK_REPO  JieLi e_badge_707_sdk_200 checkout with bg02_byof + this repo's patch applied
#   EC_REPO   Electronic Cats jieli-ble-badge-research checkout (UFW repack / chipkey / area table tools)
#   OUT_DIR   where firmware-candidate.ufw is written
#
# Needs the docker image "jieli-build" (tools/Dockerfile). Set DOCKER="docker --context xxx" if needed.
# The OEM area table fixes the code area, so app.bin must be exactly 0xF2180 bytes: if the
# geometry check fails, bg02_pad[] in bg02_bridge.inc is resized and the build runs once more.
set -u
HERE=$(cd "$(dirname "$0")" && pwd)
SDK=$(cd "${1:?SDK_REPO}" && pwd); EC=$(cd "${2:?EC_REPO}" && pwd); OUT=${3:?OUT_DIR}
mkdir -p "$OUT"; OUT=$(cd "$OUT" && pwd)
DOCKER=${DOCKER:-docker}
CHIPKEY=${CHIPKEY:-0xB165}
INC=$SDK/SDK/apps/common/ui/lvgl_v8/bg02_bridge.inc
TARGET_LEN=$((0xF2180))

EX=$SDK/SDK/apps/common/ui/lvgl_v8/bg02_example.inc
if [ -n "${EXAMPLE:-}" ]; then
    SRC=$HERE/../examples/$EXAMPLE.inc
    [ -f "$SRC" ] || { echo "no such example: $EXAMPLE"; ls "$HERE/../examples" | sed -n 's/\.inc$//p'; exit 1; }
    { echo '#define BG02_HAVE_EXAMPLE 1'; cat "$SRC"; } > "$EX"
else
    echo '#define BG02_HAVE_EXAMPLE 0' > "$EX"
fi

build() {
$DOCKER run --rm --platform linux/amd64 --ulimit nofile=65536:65536 \
  -v "$SDK":/sdk -v "$EC":/ec:ro -v "$OUT":/out jieli-build bash -c "
cd /sdk/SDK; rm -f output/update.ufw
export BADGE_BOARD=dg01 QT_QPA_PLATFORM=offscreen
make BOARD=dg01 MENU=1 TOOL_DIR=/opt/jieli/pi32v2/bin POST_TOOL_DIR=/opt/jieli-post > /out/build.log 2>&1
echo MAKE=\$?
[ -f output/update.ufw ] || { grep -n -m5 ' error' /out/build.log; exit 1; }
set -e; cd /out
python3 /ec/tools/ufw-repack/make_app_only_ufw.py /sdk/SDK/output/update.ufw firmware-keyless.ufw >/dev/null
python3 /ec/scripts/inject_chipkey.py --ufw firmware-keyless.ufw --output firmware-candidate.ufw --chipkey $CHIPKEY >/dev/null
python3 /ec/scripts/fix_area_table.py firmware-candidate.ufw --chipkey $CHIPKEY --oem /ec/firmware/oem_DG01.bin 2>&1 | tail -1
python3 /ec/scripts/check_dg01_geometry.py firmware-candidate.ufw $CHIPKEY | grep -E 'app.bin|geometry|reject'
"
}

OUTP=$(build); echo "$OUTP"
echo "$OUTP" | grep -q "geometry OK" && exit 0
LEN=$(echo "$OUTP" | sed -n 's/.*app.bin.*len=0x\([0-9a-f]*\).*/\1/p')
[ -n "$LEN" ] || exit 1
PAD=$(sed -n 's/.*const u8 bg02_pad\[\([0-9]*\)\].*/\1/p' "$INC")
NEW=$((PAD - (0x$LEN - TARGET_LEN)))
[ "$NEW" -ge 4 ] || { echo "app.bin is too big by $((0x$LEN - TARGET_LEN - PAD + 4)) bytes: trim code"; exit 1; }
echo "geometry: app.bin 0x$LEN -> resizing bg02_pad $PAD -> $NEW and rebuilding"
sed -i.bak "s/const u8 bg02_pad\[$PAD\]/const u8 bg02_pad[$NEW]/" "$INC" && rm -f "$INC.bak"
OUTP=$(build); echo "$OUTP"
echo "$OUTP" | grep -q "geometry OK"
