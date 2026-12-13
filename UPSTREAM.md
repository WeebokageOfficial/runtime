# Upstream provenance

The `runtime/` directory vendors the source of
[spidychoipro/ruffle-3ds](https://github.com/spidychoipro/ruffle-3ds), a fork of
[ruffle-rs/ruffle](https://github.com/ruffle-rs/ruffle), at commit
`2afc4689756824b61c73734a6e1f42f7ee1f758b`.

The source is included directly so cloning this collection does not require
initializing a Git submodule or retrieving unpublished integration changes.
Existing upstream notices, licenses, and contributor information are preserved.

Collection-specific changes include:

- Native animated two-game selector (`collection.rs`).
- Mounting RomFS and loading the two bundled games.
- Per-game 3DS button mappings and return-to-selector integration.
- Collection title identity and original geometric HOME Menu artwork.
- Linux/Docker build and packaging scripts at the repository root.

The original SWFs are copied byte-for-byte during configuration:

| Game file | SHA-256 |
| --- | --- |
| `Mario_Combat.swf` | `c84f6d2ded7e4481253dbf199c0de5428055e4554be6362fc9774c0294a04647` |
| `mario combat deluxe.swf` | `4c8b036e033bf74c1023d43a77a099b18903b3672371be948155899c99b75e41` |

The archived Git metadata for the original local runtime checkout is kept locally
under `.tools/runtime-upstream.git`, excluded from publication. Upstream history
is available from the source repository linked above.
