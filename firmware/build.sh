#!/bin/bash
# Rebuilds the XIAO ESP32S3 Sense camera firmware with the faster SD card driver.
#
# Same sources as the cnadler86/micropython-camera-API v0.6.0 release
# (mpy_cam-v1.27.0-XIAO_ESP32S3), plus two patches:
#   micropython-sdcard.patch  stages SD card reads/writes through internal RAM so each
#                             command moves many sectors instead of one (~0.3 -> ~2 MB/s),
#                             and lets other Python threads run during card I/O
#   camera-capture-gil.patch  lets other Python threads run while capture() waits for a frame
# and the ESP-IDF settings in sdkconfig.xiao_cam (a 32 KB TCP send buffer).
#
# Usage: ./build.sh            (sources and toolchain go in ~/esp; takes a while the first time)
# Output: firmware.bin next to this script. Flash it at 0x0 (see the end of this file).
set -euo pipefail

HERE="$(cd "$(dirname "$0")" && pwd)"
ESP="${ESP:-$HOME/esp}"
IDF_VERSION=v5.5.1
MPY_VERSION=v1.27.0
CAMERA_API_VERSION=v0.6.0
MP_JPEG_COMMIT=560d825          # mp_jpeg as of the v0.6.0 release build (2025-12-10)
mkdir -p "$ESP"
cd "$ESP"

if [ ! -d esp-idf ]; then
    git clone --depth 1 --branch "$IDF_VERSION" https://github.com/espressif/esp-idf.git
    git -C esp-idf submodule update --init --recursive --depth 1
    # ESP-IDF's Python packages may not support the newest Python yet; 3.12 is safe
    mkdir -p py312bin
    ln -sf "$(uv python find 3.12)" py312bin/python3
    ln -sf "$(uv python find 3.12)" py312bin/python
    (cd esp-idf && PATH="$ESP/py312bin:$PATH" ./install.sh esp32s3)
fi
if [ ! -d micropython ]; then
    git clone --depth 1 --branch "$MPY_VERSION" https://github.com/micropython/micropython.git
fi
if [ ! -d micropython-camera-API ]; then
    git clone --depth 1 --branch "$CAMERA_API_VERSION" https://github.com/cnadler86/micropython-camera-API.git
    git -C micropython-camera-API submodule update --init --depth 1
fi
if [ ! -d mp_jpeg ]; then
    git clone https://github.com/cnadler86/mp_jpeg.git
    git -C mp_jpeg -c advice.detachedHead=false checkout "$MP_JPEG_COMMIT"
fi

# apply the patches (each is skipped if it's already in)
if git -C micropython apply --check "$HERE/micropython-sdcard.patch" 2>/dev/null; then
    git -C micropython apply "$HERE/micropython-sdcard.patch"
fi
if git -C micropython-camera-API apply --check "$HERE/camera-capture-gil.patch" 2>/dev/null; then
    git -C micropython-camera-API apply "$HERE/camera-capture-gil.patch"
fi

export PATH="$ESP/py312bin:$PATH"
source "$ESP/esp-idf/export.sh" > /dev/null
cd "$ESP/micropython/ports/esp32"
make BOARD=ESP32_GENERIC_S3 submodules
BUILD=build-XIAO_ESP32S3
IDF_ARGS=(-B "$BUILD"
    -D MICROPY_BOARD=ESP32_GENERIC_S3
    -D MICROPY_BOARD_VARIANT=SPIRAM_OCT
    -D MICROPY_CAMERA_MODEL=XIAO_ESP32S3
    -D USER_C_MODULES="$ESP/micropython-camera-API/micropython.cmake"
    -D EXTRA_COMPONENT_DIRS="$ESP/micropython-camera-API")
idf.py "${IDF_ARGS[@]}" reconfigure
# our ESP-IDF settings on top of MicroPython's (values already in sdkconfig win over
# the board defaults, so they're written straight into it)
grep -E '^CONFIG_[A-Z0-9_]+=' "$HERE/sdkconfig.xiao_cam" | while IFS='=' read -r key value; do
    sed -i -e "/^$key=/d" -e "/^# $key is not set/d" "$BUILD/sdkconfig"
    echo "$key=$value" >> "$BUILD/sdkconfig"
done
idf.py "${IDF_ARGS[@]}" build
grep -E '^CONFIG_[A-Z0-9_]+=' "$HERE/sdkconfig.xiao_cam" | while read -r line; do
    grep -qx "$line" "$BUILD/sdkconfig" || { echo "setting not applied: $line"; exit 1; }
done
cd "$BUILD"
python ../makeimg.py sdkconfig bootloader/bootloader.bin partition_table/partition-table.bin \
    micropython.bin firmware.bin micropython.uf2
cp firmware.bin "$HERE/firmware.bin"
echo "Built $HERE/firmware.bin"

# To flash (what worked on this board):
#   1. Unplug the XIAO, hold its BOOT button, plug it back in, let go. It shows up as
#      303a:1001 "USB JTAG/serial debug unit". (machine.bootloader() didn't get there,
#      and letting esptool try to reset it jammed the USB serial link until a replug.)
#   2. source ~/esp/esp-idf/export.sh
#      python -m esptool --chip esp32s3 --port /dev/ttyACM0 --before no_reset write_flash 0x0 firmware.bin
#   3. python -m esptool --chip esp32s3 --port /dev/ttyACM0 --before no_reset --after watchdog_reset chip_id
#      (the default reset after flashing leaves it in download mode; this boots it)
# The partition table is the same as the stock firmware's, so files on the board
# (main.py) are kept. To go back to stock, flash the mpy_cam-v1.27.0-XIAO_ESP32S3 release from
# cnadler86/micropython-camera-API v0.6.0 the same way.
