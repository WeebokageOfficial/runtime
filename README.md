# Mario Combat Collection for New Nintendo 3DS

An experimental two-game homebrew collection by **Weebokage**, bringing
**Mario Combat** and **Mario Combat Deluxe** into one Nintendo 3DS application.
It includes an animated two-screen game selector and game-specific 3DS controls.

The collection runs the original Flash games through a modified
[Ruffle 3DS frontend](https://github.com/spidychoipro/ruffle-3ds).
It targets **New Nintendo 3DS, New 3DS XL, and New 2DS XL** with homebrew support.
Both games are bundled inside the app; no separate SD-card SWF copies are needed.

## Vibe-coded disclaimer

**This project is vibe coded.** Weebokage directed the project and performed the
Docker cross-compilation, with substantial code, build setup, documentation, and
troubleshooting assistance from **OpenAI Codex**. The launcher and integration
changes were developed with AI assistance on top of existing open-source work.

A successful build does not prove that the games work correctly. The CIA has
been packaged and its embedded game files checked, but gameplay, performance,
installation, HOME/suspend behavior, and stability on real hardware have not been
verified by this project. Expect bugs, slowdowns, graphical issues, or crashes.
Please report your console model, steps to reproduce, and any logs when filing
an issue.

## Known hardware issue

A real-console test now reports an ARM11 data abort after choosing **Mario
Combat**. The dump identifies an audio-thread logging write. The source now queues
audio diagnostics for the main thread to write, with three passing queue tests.
This mitigation still needs cross-compilation and a hardware retest. **The files
currently in `output/` are the original crashing build; rebuild before testing.**
See [the crash investigation](docs/HARDWARE-CRASH.md).

## Downloads and installation

- [CIA installer](output/Mario-Combat-Collection.cia)
- [Homebrew Launcher build](output/Mario-Combat-Collection.3dsx)
- [Homebrew Launcher icon](output/Mario-Combat-Collection.smdh)

On GitHub, open the linked file and use **Download raw file** to download it.
Copy the CIA to your console's SD card and install it with FBI. Alternatively,
copy the `.3dsx` and matching `.smdh` into a folder under `/3ds/` and launch it
with the Homebrew Launcher.

The CIA title ID is `000400000F3D2700`. The app requires a console already set up
for homebrew; it does not install custom firmware.

## Features

- One app containing both original Flash games.
- Animated game cards, moving stars, and a loading transition.
- D-pad, Circle Pad, and touch selection in the launcher; A starts the game.
- Game-specific keyboard mappings for the 3DS buttons.
- SELECT + START returns to the game selector; START exits the selector.

## Controls

| 3DS input | Mario Combat | Mario Combat Deluxe |
| --- | --- | --- |
| D-pad / Circle Pad | Arrow keys | Arrow keys |
| B | Up (jump) | A (jump) |
| Y | A (attack) | S (attack) |
| X | D (unused in the original) | D (second attack) |
| A | Space (door/action) | Space |
| START | Enter | Enter |
| SELECT + START | Return to game selector | Return to game selector |

For Flash menu buttons, touch the bottom screen to position the pointer, then
press A or R to click. The bottom screen maps onto the top game screen. Press
SELECT afterward to restore Circle Pad movement. These mappings still need
playtesting.

## Building

Clone or download this entire repository. On x86-64 Linux with Docker, run:

```sh
docker build -t mario-combat-builder .
docker run --rm -v "$PWD:/work" mario-combat-builder
```

If Docker requires administrator access on your machine, use `sudo docker` for
both commands. The first build downloads the toolchain and dependencies. Docker
may create build files owned by root.

The image provides devkitPro/devkitARM, Rust nightly with cargo-3ds, Java/LLVM,
and bannertool/makerom compiled from versioned source releases. Building those
two tools inside the container avoids the newer glibc/libstdc++ requirements of
their prebuilt Linux releases. This revised Dockerfile still needs a full rerun.

If the toolchain is installed locally, run:

```sh
sh scripts/build.sh
```

Successful builds produce the CIA, `.3dsx`, and `.smdh` files in `output/`.
The script embeds the two original SWFs from the repository root into RomFS.

## Project layout

| Path | Contents |
| --- | --- |
| `runtime/` | Modified Ruffle runtime and 3DS frontend, with upstream license files |
| `runtime/frontend-3ds/src/collection.rs` | Animated collection selector |
| `runtime/frontend-3ds/src/app.rs` | Game loading, button mappings, and return-to-menu behavior |
| `scripts/` | Game bundling, original HOME Menu artwork generation, and build scripts |
| `Dockerfile` | Container build environment |
| `output/` | Packaged CIA and Homebrew Launcher files |
| `Mario_Combat.swf`, `mario combat deluxe.swf` | Original game files used by this build |

Downloaded tools, compiler output, and local caches are excluded from Git.

## Credits

- **Weebokage** — collection project, direction, game selection, and Docker build.
- **OpenAI Codex** — AI-assisted launcher/integration code, build scripts,
  documentation, and packaging troubleshooting.
- **Daniel Sun / D-SuN / Sun Studios** — original Mario Combat games.
  See [D-SuN's Newgrounds profile](https://d-sun.newgrounds.com/) and
  [Mario Combat Deluxe's game credits](https://flasharch.com/en/archive/play/3184281faba62c3add451e667f21e76e).
- **spidychoipro and Ruffle 3DS contributors** — experimental native 3DS frontend.
- **Ruffle contributors** — Flash emulator, [ruffle-rs/ruffle](https://github.com/ruffle-rs/ruffle).
- **devkitPro, Rust3DS, bannertool, and Project_CTR contributors** — development
  and packaging tools.
- **Nintendo** — Mario characters and associated Nintendo intellectual property.

## Licensing and status

This is an unofficial fan project, unaffiliated with Nintendo or the original
game developers. Credit for the collection does not imply authorship of the
original games or runtime.

Ruffle's MIT/Apache-2.0 licensing and notices are retained in
[runtime/LICENSE.md](runtime/LICENSE.md). Other bundled components retain their
own licenses and credits. Those software licenses do not relicense the original
game SWFs, music, sprites, characters, or other third-party assets.
See [UPSTREAM.md](UPSTREAM.md) for runtime provenance and local changes.

The runtime has incomplete Flash bitmap/mask and other API support, experimental
audio, and no persistent Flash saves. This is a runtime-based adaptation of the
original games; accurate compatibility may require further runtime development.

Validation completed: ARM cross-compilation, SMDH/banner generation, CIA packaging,
CIA header checks, and byte-identical verification of both embedded SWFs.
Hardware launch has been reported, followed by a crash after selecting Mario Combat.
Successful gameplay remains unverified.
