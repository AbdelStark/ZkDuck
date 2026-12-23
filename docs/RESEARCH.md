# Research notes

What we know, where each fact comes from, and what is still unknown. Every fact below cites its
source. Anything not cited is listed under [Unknowns](#unknowns), to be measured, not guessed.

Sources were read on 2026-12-19 at these commits (also pinned in [`upstream.lock`](../upstream.lock)):

| Source | Version read |
|---|---|
| [pollen-robotics/microduck](https://github.com/pollen-robotics/microduck) | `73e7e31dc125d616ba00f10799683a1272535f7b` |
| [anthropics/FlashProve](https://github.com/anthropics/FlashProve) | `c0b901329435f3060a9b98720529ef1d5575ae69` (FlashProve 2, `VERSION` 0.20.0) |
| [AbdelStark/flashprove-wasm-verifier](https://github.com/AbdelStark/flashprove-wasm-verifier) | `81879f4cd8a3305d357860e8be0e92b7573affaf` |
| [Microduck tutorials](https://pollen-robotics.com/microduck/tutorials/) | web page |
| [Microduck FAQ](https://pollen-robotics.com/microduck/faq/) | web page |
| [Microduck hardware](https://pollen-robotics.com/microduck/hardware/) and [Getting started](https://pollen-robotics.com/microduck/getting-started/) | web pages |

## 1. The Microduck

### 1.1 What the official tutorials cover

The [tutorials index](https://pollen-robotics.com/microduck/tutorials/) has one topic, *Electronics*,
with three repair guides:

- [Reconnect the head Y-cable](https://pollen-robotics.com/microduck/tutorials/head-y-cable/) (12 steps)
- [Reconnect the leg PCB cables](https://pollen-robotics.com/microduck/tutorials/leg-pcb-cables/) (5 steps)
- [Replace the head yaw motor (32) or its cable](https://pollen-robotics.com/microduck/tutorials/head-yaw-motor/) (14 steps)

**None of them covers software, apps, deployment or compute.** This project needs no hardware
change, so it uses none of these steps. They matter only if a cable comes loose while we work on
the robot. The [FAQ](https://pollen-robotics.com/microduck/faq/), "Most common problems", sends a
blinking-red SYSTEM light (a loose motor cable) and a dark head (a loose neck cable) to those guides.

Software facts therefore come from the [microduck repository](https://github.com/pollen-robotics/microduck),
`README.md` and `docs/`.

### 1.2 Compute hardware

| Fact | Value | Source |
|---|---|---|
| SoC | "Rockchip RK3566, quad-core Arm Cortex-A55, with an AI accelerator (NPU)" | [Hardware page](https://pollen-robotics.com/microduck/hardware/), "The datasheet" |
| Board | Radxa Zero 3 (Zero 3W named in bring-up notes) | `docs/faq.md`, "I want to run a model that is too heavy for the board"; `docs/project/slice-2-bringup.md` |
| **RAM** | **"1 GB LPDDR4X"** | Hardware page, "The datasheet" |
| Storage | "64 GB eMMC" | Hardware page |
| Cooling | "Heatsink and a small fan, in the head" | Hardware page |
| GPU | not mentioned by Pollen | Hardware page |
| NPU | "the NPU takes a small detector and little more" | `docs/faq.md` |
| ISA | aarch64 ("Cortex-A55 → `aarch64`") | `docs/design/updater-design.md` §"Current target" |
| OS (dev image) | Armbian 26.2.x, Debian 13 (Trixie) userland, Rockchip BSP kernel 6.1.115 | `docs/design/updater-design.md` |
| OS (shipping image) | `microduck_yocto`, A/B slots, read-only `/` | `docs/design/architecture.md`, "The shape of it" |
| Wireless | "Wi-Fi and Bluetooth" | Hardware page |
| Size and weight | "25 cm tall", "825 g" | Hardware page, "The datasheet" |
| Battery | NP-F550, 7.2 V, 3200 mAh, "Up to 3 hours, depending on use" | Hardware page, "Power" |

**What this means for us:** the board has no usable GPU, and the 1 GB of RAM is shared with the
50 Hz control loop (`robotd`), the camera pipeline (`mediad`) and the other daemons. Memory is the
constraint that decides the design. Speed matters less.

### 1.3 Sensors and outputs we can use

From the [hardware page](https://pollen-robotics.com/microduck/hardware/), "The datasheet":

- ToF: "ST VL53L8CX time-of-flight sensor, 8 × 8 zones, in the face", served by `tofd` on
  `/run/tofd/tof.sock` (`docs/design/architecture.md`, services table).
- Camera, with "a red REC light that is on while the picture leaves the robot", served by `mediad`.
- Two IMUs, an NFC reader with two antennas, microphones.
- Mono 2 W speaker, RGB flashlight in the face, SYSTEM and RADIO status LEDs.
- 15 Dynamixel XL330-M288-T servos, 50 Hz control loop.

### 1.4 The software interface

From `docs/design/architecture.md`, "The shape of it":

- Daemons talk over **JSON-RPC 2.0 on Unix sockets, one object per line**. Every client, whether the
  app, the console, the gamepad or a script of your own, "sends exactly the same calls."
- **`robotd` is the only thing that touches the robot.** Clients send *intents* ("go this fast",
  "look there", "stand up"), and the safety layer inside `robotd` decides what can run. Socket:
  `/run/robotd.sock`.
- `padd` serves a raw gamepad input tap on `/run/padd/pad.sock` (`pad.input`).
- `autod` is an example of an intent client: "an intent client like `padd`".
- Runtime state that must survive goes under `/var/lib/robot/<name>/`. On the shipping image `/`
  is read-only and the rest of `/var/lib` is in RAM ("The shape of it"; `AGENTS.md`, "State goes
  under `/var/lib/robot`").

Robot methods named in the docs include `robot.do`, `robot.move`, `robot.look`, `robot.head`,
`robot.flashlight`, `robot.sound`, `robot.state` and `robot.subscribe` (grep of `docs/`). Worked
example from `docs/robot/cheatsheet.md`:

```json
{"jsonrpc":"2.0","method":"robot.move","params":{"vx":0.2,"vy":0.0,"vyaw":0.4}}
```

`robot.do <name>` plays an emotion (keyframes plus a wav) or a skill (`docs/design/robotd-design.md`,
`emotion.rs` row). The exact parameters of each method must be read from `duck-ipc-proto` before
we implement. See Unknowns U5.

**Read from the source for the QR demo** (microduck at the commit above): `media.frame` on `/run/mediad/media.sock` answers with a
header line and then raw UYVY bytes; `robot.do {skill}` answers `{accepted, reason}` and is refused while the policy isn't driving;
`robot.move` must be repeated within `deadman_ms` = 500; `robot.flashlight {on, color}`; both sockets are `root:robot` 0660. The
shipped emotions include curious, yes, excited, no and sad (`robotd/emotions/`). **The shipping image has no Python**
(`docs/design/remote-webrtc.md`), so our bundle brings its own.

The FAQ, "Gamepad and moves", says the **Y button "does nothing yet: it is free for a move of your
own."** In the source it ships bound to
the `excited` emotion, so the two disagree. The QR demo doesn't use it.

### 1.5 Getting code onto the duck

- **ssh.** User `microduck` (`docs/robot/dev-push.md`). A **shipping image answers ssh only on the
  head's USB-C link (`microduck@192.168.42.1`)**, never on Wi-Fi. Holding the face button for 5 s
  opens Wi-Fi ssh for 30 minutes, and the RADIO LED blinks blue while it is open. Over USB,
  `sudo touch /run/microduck-ssh-wifi` opens it until reboot. The dev image keeps ssh open on Wi-Fi
  (`docs/robot/duckctl.md`, `duckctl ssh`). **The USB-C data port is inside the head**: "reaching it
  means opening the head, which is for developers" (same page). The outside USB-C is the charger's,
  with no data lines on the V0.1 schematic (`docs/design/factory-provisioning.md`). So we use Wi-Fi.
  The shipping image's login is published in
  [microduck_yocto](https://github.com/pollen-robotics/microduck_yocto/tree/457af13)'s README, and
  that account is in the groups `robot` and `sudo` (`recipes-core/images/microduck-image.bb`). The FAQ, "What the lights mean", confirms the blinking
  blue: "SSH access is open on the Wi-Fi, for developers".
- **`duckctl`** finds the robot over Bluetooth and wraps `ssh`/`scp`. It caches addresses in
  `~/.cache/duckctl/addresses` (`docs/robot/duckctl.md`).
- **`scripts/dev-push.sh`** cross-compiles the robot's own daemons and installs them signed. It
  needs a dev board and the team dev key (`docs/robot/dev-push.md`). **We don't need it**: ZK-Duck
  is a client of the daemons, not a change to them.
- **Simulator.** `scripts/duck-sim` runs the real daemons against a MuJoCo body, and a Space
  reaches it the same way it reaches a robot (`docs/faq.md`, "Can I test without a robot?";
  `docs/robot/simulation.md`).
- **Spaces.** For models too heavy for the board, Pollen's advice is to "run it somewhere else",
  and the robot reaches Hugging Face Spaces through a rendezvous (`docs/faq.md`;
  `spaces/shared/wire.py` does JSON-RPC over the rendezvous with no WebRTC).

## 2. FlashProve 2

### 2.1 What it proves

From `README.md` and `ARCHITECTURE.md`:

- A provider commits to weights and safeguards ahead of time. vLLM writes the replies, and GPUs
  prove a *score* for each reply, in batches: how far its tokens lie from the model's own choices.
- **Only a score of 0 is exact.** "G = 0 says that every token is the function's own choice"
  (`guide/scores.md`, "What the proof shows").
- **One reply can pass on its own only if it is exact.** Fewer than 30 replies end `CONSISTENT` at
  best, "unless all are exact" (`README.md`, "Checking a real reply"; `guide/client.md`, item 5).
- **`--exact` mode:** "With `--exact` the service writes by the proved function itself. Check its
  replies with `check.py --exact`, which passes nothing less." It is slower than vLLM, "on
  Maverick much slower" (`guide/scores.md`, "Exact replies").
- The proof is of "a rounded form of the model" (`README.md`). "No proof names the model": a
  trusted voucher must vouch for the weights. Crafted weights with flat logits pass any greedy
  reply above score 0. `--vouched nobody` closes that hole, because then only exact replies pass
  (`check.py` docstring; `guide/scores.md`, "What a provider can do on purpose").
- The model is **Llama 4 Maverick**. Its public-weights spec is shipped as
  `examples/maverick-public.{model,constraints,par}`. "Built with Llama." (`README.md`).
- Soundness: the Lean 4 verifier is proved sound in the random oracle model, and the Rust verifier
  `fv` is proved to accept only what Lean's accepts, on stated terms (`README.md`, "What is proved";
  `proved/README.md`). The trusted parts and the gaps are listed there and must be quoted, not
  overstated (see PRD, "Claims we make and don't make").

### 2.2 The verifier, and why it fits the duck

From `proved/README.md`, "The verifier", and `README.md`, "Hardware and software":

- `fv` is written in Rust with **no dependencies but Rust's standard library**, "for Linux and for
  the browser". It builds natively on **Linux x86-64 or arm64** and to `fv.wasm`.
- Fast builds include "**arm64 with AES**". `plain` uses none of the fast code.
- `check.py` carries files. `client/src/road` (Rust) decides which proofs count, and `fv` checks
  each one.
- Route 1, "The stored example: the verifier is built, and reads a toy's proofs", needs "Linux on
  x86-64 or arm64, rustup, xz, Python 3.12 to 3.14 with numpy". It takes about 1 minute. Its last
  line is `AS EXPECTED`: a yes, and a no after one byte was flipped.
- "On one real arm64 machine the tests, toys and Chromium ran, nothing at full size."
- The Rust toolchain is pinned: `nightly-2026-02-27` (`rust-toolchain.toml`).

**Cost of one check** (`proved/README.md`, table and notes; measured on a Xeon 6975P-C):

| Build | One reply at 1K, fastest | Peak memory |
|---|---|---|
| x86-64 v4, 1 core | 0.2 to 0.3 s | "v4 takes up to 0.7 GB" |
| x86-64 plain, 1 core | 0.8 to 1.2 s | n/a |
| `fv.wasm` (browser) | 0.3 to 0.5 s, 8 threads | "fv.wasm 0.8" GB |
| `check.py` (whole client) | n/a | "check.py on v4 took 1.5 GB at most" |
| Safari, one thread, 32 greedy replies | 1.4 and 2.6 s | "under 0.5 GB" |

Commit proofs add 0.03 to 0.3 s and are checked once per key, then kept. The verifier key and
programs ("fetched once") are 6.2 MB for fastest at 1K, and a batch proof is about 23 MB
(`README.md`, "Models and speeds").

**Our estimate, to be measured:** the Cortex-A55 is an in-order core, several times slower than a
Xeon core. One check at 1K should take seconds, not minutes, which is fine for a demo. Peak memory
of 0.5 to 1.5 GB against 1 GB of shared RAM is **the main technical risk** (Unknown U1).

### 2.3 What proving costs (the oracle side)

From `README.md`, "Hardware and software":

| Route | Needs | Use for ZK-Duck |
|---|---|---|
| 1. Stored example | Linux x86-64/arm64, Python + numpy | First proof verified on the duck |
| 2. Browser | Route 1 + Node 22.10 | Audience verifies on their phones (P2) |
| 3. Toy on CPU | x86-64 with AVX2, g++ 13, torch, 24 GB RAM | Dev loop and CI fixtures (toy weights prove nothing) |
| 4. Toy on GPUs | 1 to 2 H100, CUDA 13.4 | Faster toy |
| 5. Full size | 8 × H100 80 GB with ECC, 2 TB RAM, no swap, up to 3.5 TB disk, 1 to 3 h after builds | The hero demo with real Llama 4 Maverick |

Other facts: "A request alone takes a whole batch, with filler" (`ARCHITECTURE.md`, exception 12).
The provider erases replies and proofs after a day by default (`guide/client.md`).

### 2.4 The client's trust rules

From `guide/client.md`, "When to accept a reply":

1. The code, commitments and digests (WEIGHTS, SAFEGUARD, VK, TEXT) come from a voucher, **never
   from the provider**.
2. You build the verifier yourself from this code.
3. Prompt, temperature and your share of the seed come from **your own files**.
4. The seed is fixed by both sides before the reply (`run/call.py` does this).
5. Exit code 0 and `PASSED`, without the marks "toys allowed", "not shown sound", "without the
   proved verifier" or "the commit proofs alone".

The client calls (`guide/client.md`, "The calls"):

```
python3 run/call.py HOME open URL TOKEN WEIGHTS SAFEGUARD VK TEXT [--vouched WHO]   # once
python3 run/call.py HOME ask PROMPTS                                                # one text a line
python3 check.py HOME $(python3 run/call.py HOME fetch --wait 600) --show
```

These need Python with numpy and `tokenizers`. HOME holds the client's texts and token: "never
take it from anyone or pass it on".

Exit codes of `check.py` (`README.md`): 0 `PASSED`, 1 `NO`, 2 `NOT PASSED`, 3 `NO VERDICT`,
4 `ALARM`, 5 `PENDING`, 6 `CONSISTENT`.

### 2.5 The existing WASM verifier

[flashprove-wasm-verifier](https://github.com/AbdelStark/flashprove-wasm-verifier) compiles the
C++ `cp_verify` of **FlashProve 0.16.0** (`upstream.lock`: commit `9e2bdd8…`) to `wasm32-wasip1`.
FlashProve 2 "has another protocol … Its keys, commitments and proofs don't verify here"
(`README.md`, "More"), so **that port cannot check FlashProve 2 proofs.** FlashProve 2 now builds
its own `fv.wasm` (route 2). Its design ideas are still useful to us: "It never accepts a proof that
the native verifier rejects", hostile-input limits, and "every way a run can go wrong … ends in
`NOT CHECKED`, never in a pass".

### 2.6 Measured on the Maverick dev proof (2026-12-22)

The dev proof `flashprove2-maverick-slot1-req0` (513 prompt and 512 reply tokens, score 0) in our Debian 13 arm64 VM on an M4 Max:

| What | Result |
|---|---|
| Honest | exit 0, `PASSED (an unlisted verifier key: not shown sound until Lean keeps it, … without the proved verifier, …)` |
| One reply token, the seed or the prompt changed; reply cut; a proof byte flipped; proof empty | each exit 1, `NO` |
| Without `--unkept` | exit 3, `NO VERDICT` |
| Whole check, 1 / 2 / 4 / 8 cores | 1.56 / 0.95 / 0.61 / 0.50 s |
| Peak of the cgroup (all processes, page cache), capped at 400 MB without swap | 253 MB, no OOM |

**These are not duck numbers.** An A55 is much slower than an M4 core: see U1 for the duck. Because the key
is unlisted, `--unkept` makes check.py ask FlashProve's *unproved* tool (`guide/client.md`, item 5), so the time and memory of the
proved verifier `fv` on a full-size proof are still unknown on arm64.

## 3. Options for verifying on the duck

| Option | Memory on the duck | Speed | Trust | Verdict |
|---|---|---|---|---|
| **A. Native `fv` (arm64 + AES, or plain) driven by `check.py`** | 0.7 to 1.5 GB on x86; to be measured on arm64 | best | the full client, as FlashProve intends | **Chosen** ([ADR 0001](adr/0001-verify-natively-on-the-duck.md)) |
| B. Native, one batch: `./fp verify VK COMMITMENTS FOLDER --requests REQUESTS --exact` | lower (no HOME bookkeeping), to be measured | same | same verifier; the duck writes REQUESTS with `./fp request` | Fallback if A doesn't fit |
| C. `fv.wasm` under wasmtime on the duck | "less than 4 GiB", 0.8 GB in browsers | slower, plus a JIT | adds the WASM engine to the trusted base | No gain on the duck. Use it for phones (P2) |
| D. Port to the NPU | n/a | n/a | n/a | Not applicable: the NPU runs neural nets, the verifier is hashing and field arithmetic |
| E. Check on a laptop next to the duck | n/a | n/a | breaks the claim | **Out.** The claim is verification *on the robot* |

## Unknowns

Each unknown becomes a Phase 0 spike in [SPEC.md](SPEC.md#9-phase-0-spikes).

| # | Unknown | Why it matters | How we find out |
|---|---|---|---|
| U1 | **Measured on the duck, 2026-12-23** (`make deploy`): the genuine dev proof took 6.55 s and the forged one 7.21 s, checked one after the other with the camera loop off. The largest process peaked at 151 MB; all processes together were not measured there (253 MB in the VM, §2.6). 713 of 964 MB were available before the check, and there is no swap | 1 GB shared RAM | **With the camera and the emotions running: 6.1 to 6.9 s** (`evidence/2026-12-23-first-run/run.log`). Left: the memory of all processes together |
| U2 | **Answered: yes**, `aes` is in `/proc/cpuinfo` on the duck (2026-12-23) | picks the arm64 fast build or `plain` | `grep -o aes /proc/cpuinfo` |
| U3 | **Answered: none on the shipping image** (§1.4). The bundle has Python 3.13; check.py needs no numpy ([S1](spikes/S1.md)) | `check.py` and `run/call.py` are Python | `python3 --version` on the shipping image |
| U4 | **Answered on the duck, 2026-12-23**: 47 GB free of 49 GB; the folder belongs to root, so the first install needs `sudo` | where ZK-Duck lives | `df -h /var/lib/robot` |
| U5 | **Read from the source** (§1.4); the speeds and times in `ACTIONS` are untuned | the duck's reactions | read `duck-ipc-proto` and `robotd/src` |
| U6 | **Answered on the duck, 2026-12-23**: yes. Both sockets are `srw-rw----` with group `robot`, and `microduck` is in it. The demo then drove the robot through them | the app's only way to act | `ls -l /run/robotd.sock`, `id` |
| U7 | Proof latency for one exact request on Maverick (fastest, 1K) | the demo's wait | route 5 run, timed |
| U8 | Access to 8 × H100 80 GB with 2 TB RAM for route 5 | the hero demo | ask whoever runs the cluster |
| U9 | **Answered: it is enough.** The verifier ran on the duck and gave both answers (2026-12-23) | runtime | run it |
| U10 | Whether a FlashProve "door" (service) can be reached from the duck's LAN, or needs a tunnel | networking | route "all toy" with the duck as client |
| U11 | A local disk with 3.5 TB free on the 8 × H100 machine. A network disk won't do: FlashProve refuses it for PRF keys (`faults.py`) | the full-size run can't start without it | together with U8 |
| U12 | What Maverick answers to `oracle/prompt.txt`. Llama 3.1 8B, greedy, gave `BACK_UP, DANCE, SIT`; two other wordings gave worse plans | the genuine card's order | the full-size run |
| U13 | How far away and in what light the head camera reads a card. It read both printed cards, twice, indoors on the floor (2026-12-23); the distance wasn't measured | the demo's staging | on the duck, with the printed sheet |
