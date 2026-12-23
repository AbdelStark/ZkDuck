# ADR 0001: Verify natively on the duck with FlashProve 2's own verifier

Status: accepted; [S1](../spikes/S1.md) ran on the duck on 2026-12-23. Its fallback B is what runs, with FlashProve's unproved verifier ([ADR 0002](0002-qr-cards-and-a-dev-proof.md)) · Date: 2026-12-19

## Context

The duck must check a FlashProve 2 proof on its own hardware before it acts. The hardware is a
Rockchip RK3566 (4 × Cortex-A55, aarch64) with **1 GB LPDDR4X** shared with the robot's daemons
and no usable GPU ([RESEARCH §1.2](../RESEARCH.md#12-compute-hardware)).

FlashProve 2 ships its client verifier `fv` in Rust, with no dependency beyond the standard
library, for Linux x86-64 and arm64 and as `fv.wasm`. `check.py` and the Rust `road` drive it
([RESEARCH §2.2](../RESEARCH.md#22-the-verifier-and-why-it-fits-the-duck)). Our earlier WASM port
targets FlashProve 0.16.0, whose proofs FlashProve 2 doesn't accept.

## Decision

1. Build FlashProve 2's `fv` and `road` for `aarch64-unknown-linux-gnu` with its pinned toolchain,
   in a `linux/arm64` container. The dev Mac is arm64, so the build runs natively, with no
   emulation.
2. Run the **unmodified FlashProve client** (`run/call.py`, `check.py`) on the duck with
   `--exact` and `--vouched nobody`. We write no verifier code of our own. ZK-Duck only drives
   FlashProve's tools.
3. Pick the build after the CPU check: arm64 with AES if `/proc/cpuinfo` shows `aes`, else `plain`.
   The verdict line names the build, and we show it on stage.
4. Pin the FlashProve commit in `upstream.lock`. Changing it takes a new ADR.

## Fallbacks, in order

- **B.** If `check.py` with a HOME doesn't fit in memory: the one-batch form
  `./fp verify VK COMMITMENTS FOLDER --requests REQUESTS --text TEXT --exact`, with REQUESTS
  written on the duck by `./fp request`. Same verifier, less bookkeeping.
- **B + memory relief.** During the check, pause `mediad`, add zram or a swap file under
  `/var/lib/robot`, and run one check at a time (`--abreast 1`).
- **No check off the robot.** If neither fits, we stop and rethink the scope. We don't move the
  check to a laptop and keep calling it "on the robot".

## Consequences

- The client keeps FlashProve's guarantees and their stated limits. We inherit, and must repeat,
  its trusted base: the listed programs (`programs.sums`), the build, `road`, and the voucher's
  digests.
- Python 3.12 to 3.14 with numpy and `tokenizers` must run on the duck (Unknown U3). If the image
  lacks them, we ship a standalone aarch64 Python under `/var/lib/robot/zkduck/`.
- `fv.wasm` stays useful off the robot: the audience can check the same proof on their phones.
