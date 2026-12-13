#!/usr/bin/env python3
"""Copy the two original SWFs into the application's read-only filesystem."""
from pathlib import Path
import hashlib

ROOT = Path(__file__).resolve().parents[1]
GAMES = [("Mario_Combat.swf", "mario-combat.swf"),
         ("mario combat deluxe.swf", "mario-combat-deluxe.swf")]

def main():
    destination = ROOT / "runtime/frontend-3ds/romfs/games"
    destination.mkdir(parents=True, exist_ok=True)
    for original, bundled in GAMES:
        data = (ROOT / original).read_bytes()
        if data[:3] not in (b"FWS", b"CWS", b"ZWS"):
            raise SystemExit(f"Not a Flash file: {original}")
        (destination / bundled).write_bytes(data)
        print(f"{bundled}: {len(data)} bytes; SHA256 {hashlib.sha256(data).hexdigest()}")

if __name__ == "__main__":
    main()
