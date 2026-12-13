#!/bin/sh
set -eu
ROOT_DIR=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)
: "${DEVKITPRO:=/opt/devkitpro}"
: "${DEVKITARM:=$DEVKITPRO/devkitARM}"
export DEVKITPRO DEVKITARM
PATH="$DEVKITARM/bin:$DEVKITPRO/tools/bin:$PATH"
export PATH
missing=0
for tool in cargo arm-none-eabi-gcc picasso bannertool makerom java clang; do
    if ! command -v "$tool" >/dev/null 2>&1; then
        printf 'Missing build tool: %s\n' "$tool" >&2
        missing=1
    fi
done
if [ "$missing" = 1 ]; then
    printf 'See README.md for the container build or local toolchain requirements.\n' >&2
    exit 1
fi
python3 "$ROOT_DIR/scripts/configure.py"
python3 "$ROOT_DIR/scripts/artwork.py"
cd "$ROOT_DIR/runtime"
cargo +nightly 3ds build --release -p ruffle_3ds
RELEASE_DIR="$ROOT_DIR/runtime/target/armv6k-nintendo-3ds/release"
DIST_DIR="$ROOT_DIR/runtime/frontend-3ds/dist"
bannertool makesmdh -s 'Mario Combat' -l 'Mario Combat Collection' -p 'Homebrew collection' -i "$DIST_DIR/icon.png" -o "$RELEASE_DIR/collection.smdh"
bannertool makebanner -i "$DIST_DIR/banner.png" -a "$DIST_DIR/silence.wav" -o "$RELEASE_DIR/collection.bnr"
python3 - "$DIST_DIR/ruffle_3ds.rsf" "$RELEASE_DIR/collection.rsf" "$ROOT_DIR/runtime/frontend-3ds/romfs" <<'PY'
import sys
from pathlib import Path
source, target, romfs = sys.argv[1:]
Path(target).write_text(Path(source).read_text() + '\nRomFs:\n  RootPath: "' + romfs + '"\n')
PY
makerom -f cia -o "$RELEASE_DIR/collection.building.cia" -elf "$RELEASE_DIR/ruffle_3ds.elf" -rsf "$RELEASE_DIR/collection.rsf" -icon "$RELEASE_DIR/collection.smdh" -banner "$RELEASE_DIR/collection.bnr" -desc app:2
mkdir -p "$ROOT_DIR/output"
mv "$RELEASE_DIR/collection.building.cia" "$ROOT_DIR/output/Mario-Combat-Collection.cia"
cp "$RELEASE_DIR/ruffle_3ds.3dsx" "$ROOT_DIR/output/Mario-Combat-Collection.3dsx"
cp "$RELEASE_DIR/collection.smdh" "$ROOT_DIR/output/Mario-Combat-Collection.smdh"
sha256sum "$ROOT_DIR/output/"*
