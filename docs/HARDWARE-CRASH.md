# First reported hardware crash

Status: source mitigation implemented; pending cross-compilation and hardware retest. Reported after selecting **Mario Combat** from the collection
selector on a New Nintendo 3DS-family console. A photo of the Luma exception
screen and binary dump `crash_dump_00000004.dmp` have been inspected, along
with the SD-card `run.log`.

Observed exception:

- Process: `Mario Co`, title `000400000F3D2700`.
- Processor: ARM11 core 0.
- Exception: data abort; Translation - Section; read access.
- PC: `0x00738c0c`.
- FAR: `0x00000010`.

The packaged ELF resolves PC to newlib `_write_r`. Disassembly at the fault is
`ldr r5, [lr, #0x10]`; the photographed LR is zero. The preceding instructions
look up a device operation table using a file handle. Thus a null device table
entry was dereferenced while writing. The stack also contains Rust
`std::fs::File::write_all`/format-write adapter addresses, and the buffer points
to the newline used by logging.

This identifies the immediate failure location, not the underlying cause.
Possibilities such as a file-handle lifecycle error, concurrent logging, or
prior memory corruption require evidence. Do not mark the app hardware-compatible
or claim a confirmed fix on the strength of the photo alone.

Needed for further diagnosis:

- Save the Luma crash dump using A on the exception screen. Dumps are normally
  under `/luma/dumps/arm11/` on the SD card.
- Retrieve `/3ds/ruffle/run.log` before launching again (startup overwrites it).
- Retrieve `/3ds/ruffle/fatal.txt` if it exists.
- Retain the matching ELF and CIA. The original CIA SHA-256 is
  `b187423ccf36744e27ad8e97a3128df493f0cfeb5c3eb570f128a147482fec8c`.

## Dump and log findings

The binary dump confirms the photographed registers. Stack addresses resolve to
Rust file write/format functions, followed by `ruffle_3ds::audio::log` at the
return address `0x001277dc` and `ruffle_3ds::audio::audio_thread` at `0x0012714c`.
The worker was writing the newline terminating its startup log message.

The SD log ends during successful CSND setup (`rc_l=0`, `rc_r=0`, `rc_u=0`), before
the main thread's “Parsed …” message. Main/worker records are visibly interleaved.
This localizes the observed abort to mixer-thread diagnostic file I/O. It does
not yet establish why newlib's device table entry became null.

## Source mitigation

- Audio diagnostics now enter a bounded mutex-protected queue in `worker_logs.rs`.
- The main thread drains the queue and owns all diagnostic file writes.
- Worker panic diagnostics also enter the queue instead of writing SD files.
- No mixer-thread filesystem open/write/close operation remains.
- Sound playback remains enabled.

Three host-side Rust tests pass: ordered complete records/reset, bounded queue
with overflow accounting, and concurrent producers. Rust syntax/format checking
also passes. These checks do not replace 3DS cross-compilation or hardware testing.

The existing files in `output/` still contain the original crashing build. Rebuild
with the updated source before retrying. Docker on this machine requires sudo;
this agent session cannot supply the interactive administrator authentication.
