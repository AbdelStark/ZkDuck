# ZK-Duck technical spec

Status: draft v0.1 · Date: 2026-12-19 · Companion to [PRD.md](PRD.md). Facts cite
[RESEARCH.md](RESEARCH.md), and the verification choice is [ADR 0001](adr/0001-verify-natively-on-the-duck.md).

> **Built so far (2026-12-22): section 0.** Sections 1 to 7 describe the later live-oracle version. Where they differ from section 0,
> section 0 and [ADR 0002](adr/0002-qr-cards-and-a-dev-proof.md) count.

## 0. As built: two cards

| Part | What it does |
|---|---|
| `cards/make.py` (laptop) | From one proof: `trust/`, one folder a card, the printed sheet, and `KEY.txt` |
| `qrscan/` (duck, Rust, `rqrr`) | Brightness on stdin, QR texts on stdout |
| `zkduck/zkduck.py` (duck, stdlib) | Scan, check, decide, act, journal |
| `deploy/` | `bundle.sh` builds in the arm64 VM, with a pinned standalone Python; `deploy.sh` installs and runs `selftest` |
| `oracle/` | `ask.sh` (our question), `prove.sh` (the provider's side), `build.sbatch`, `toy.sbatch`, `full.sbatch` (never run) |
| `fixtures/` | The dev proof, by its SHA-256; not in git |

One card, step by step:

1. `media.frame` → `qrscan`. A frame with two different cards is ignored. A card is read again once it was out of view for 5 s.
2. Blue light and the curious emotion while the check runs.
3. `reply.json` and `folder/proof` must hash to the card's name, and the reply must be a list of tokens.
4. The request is the duck's own `trust/question.json` plus those tokens. FlashProve's `check.py --exact` runs on it, at nice 10, first in
   line for the OOM killer, for 180 s at most.
5. Trusted: exit 0, a last line that starts with `PASSED`, and none of the marks of section 3, step 8 (two are let through under
   `"unkept": true`, ADR 0002). Anything else, exceptions included, is refused.
6. The plan: up to 3 actions, separated by commas, all on the allowlist, from the proved reply; or `fixed_plan` (ADR 0002).
7. Trusted: green, yes, excited, the plan. Refused: red, no, sad, and no move. robotd's safety layer still has the last word, and the
   duck never stands up by itself: Start on the pad does that.
8. One line in `journal.jsonl`: `t, card, verdict, plan, mode, unkept, exit, last_line, plan_from, reason, verify_s, peak_mb`.

On the duck: `/var/lib/robot/zkduck/{zkduck.py,qrscan,python,fp,trust,cards,MANIFEST,journal.jsonl}`. `MANIFEST` has every file's
SHA-256 and is checked at install, not at each start.

`make test` unpacks that bundle in the VM and runs it with its own Python in 400 MB without swap, against fake `robotd` and `mediad`
sockets and drawn camera frames, with the real proof. Crash, OOM, timeout, unparsable output, every other exit code, wrong digests,
another question and broken cards each have a test that ends in a refusal.

## 1. System at a glance

```text
                         ┌──────────────────── GPU host (oracle) ────────────────────┐
                         │  FlashProve 2 service ("door")                            │
                         │  Llama 4 Maverick (or toy), --exact, greedy               │
                         │  replies + batch proofs                                   │
                         └───────────────▲───────────────────────────┬───────────────┘
                     ask (prompt, seed)  │                           │ reply, score, proof
                                         │       ┌─────── fox ───────┤  (optional MITM, Act 2)
                                         │       └───────────────────┘
┌───────────────────────────── Microduck (RK3566, 1 GB) ─────────────────────────────────┐
│  zkduck (Python, one process)                                                          │
│   sense ──► prompt ──► ask ──► fetch ──► VERIFY ──► decide ──► act ──► journal          │
│   tofd, pad.input      run/call.py         check.py --exact     allowlist   robotd.sock  │
│                                            fv (aarch64, native)                          │
│  /var/lib/robot/zkduck/{trust,home,journal,bin}                                          │
└──────────────────────────────────────────────────────────────────────────────────────────┘
          │ read-only journal (ssh tail / http)                                    
          ▼
   stage view (laptop/projector): prompt, reply, verdict line, timing, memory
```

The duck is the **FlashProve client**. It writes its own prompts, fixes the seed together with the
provider, holds its own trusted digests, and runs the proved verifier itself. Nothing the provider
sends is trusted until `check.py` exits with 0 and `PASSED`.

## 2. Components

| Component | Where | Language | Responsibility |
|---|---|---|---|
| `zkduck` | duck | Python 3, stdlib only | The loop: sense, prompt, ask, verify, act, journal |
| FlashProve client | duck | upstream, pinned | `run/call.py`, `check.py`, `fv`, `road` (aarch64 build) |
| `oracle` | GPU host | shell + upstream | Run the FlashProve service for Maverick (route 5) or the toy (route "all toy") |
| `fox` | laptop | Python, stdlib | A proxy between duck and oracle that changes a reply or flips a proof byte on command |
| `stage` | laptop | static HTML + small server | Shows the journal live. Read-only |
| `fixtures` | repo | files | Recorded oracle answers (toy and, once we have them, Maverick) for offline tests and replay demos |

Planned layout (created as each part is built, not before):

```text
zkduck/          the on-robot package (loop, robot client, prompt, verdict parsing, journal)
oracle/          scripts to start and stop the FlashProve service; prompt-template docs
fox/             the tampering proxy
stage/           the audience view
fixtures/        recorded answers, with SHA-256 sums
deploy/          build of the aarch64 bundle, install and uninstall over ssh
tests/           unit, contract and end-to-end tests (section 8)
third_party/     upstream checkouts, fetched by `make fetch`, not committed
```

## 3. One decision, step by step

1. **Trigger.** The Y button (`pad.input` on `/run/padd/pad.sock`), a scenario from the stage, or a
   timer in autonomous mode. The FAQ says Y "is free for a move of your own".
2. **Sense.** Read the ToF 8 × 8 frame (`/run/tofd/tof.sock`) and `robot.state` (pose, battery).
   Reduce them to a short text: `front: 14 cm, left: clear, right: 6 cm, battery: 62%`.
3. **Prompt.** Fill a fixed template (section 5) with the scenario and the sensor text. The
   template, the action list and the scenario are files on the duck, so the prompt is the duck's
   own (FlashProve trust rule 3).
4. **Feedback.** The face flashlight pulses blue and the duck plays a "thinking" emotion.
5. **Ask.** `run/call.py HOME ask PROMPTS`, with the service opened once beforehand under
   `--vouched nobody` and in exact mode. The seed is fixed by both sides (`run/call.py` does it).
6. **Fetch.** `run/call.py HOME fetch --wait N`. Exit 5 (`PENDING`) keeps the duck thinking.
7. **Verify.** `check.py HOME FOLDER --exact --show`. Record the exit code, the **whole last line
   unchanged** (FlashProve's rule: "the brackets of a last line matter"), wall time and peak RSS.
8. **Decide.**
   - Exit 0, `PASSED`, and none of the marks "toys allowed", "not shown sound", "without the
     proved verifier", "the commit proofs alone" → **trusted**. In toy mode the "toys allowed"
     mark is expected, and the stage labels the run as a toy.
   - Anything else → **refused**. Exit 1 `NO` is a forged or broken proof. Exit 2 `NOT PASSED` is
     a valid proof whose reply isn't exact. Exit 3 is `NO VERDICT`, 4 `ALARM`, 5 `PENDING` after
     the timeout, 6 `CONSISTENT` (never enough here).
9. **Parse.** Only a trusted reply is parsed. It must be exactly one action from the allowlist
   (section 5). A reply that is proved but not on the list is refused with its own reason: "proved,
   but not something I can do".
10. **Act.** Send the action to `robotd` as an intent. `robotd`'s safety layer still decides what
    runs.
11. **React.** Trusted: green flashlight and a happy emotion, then the action. Refused: red
    flashlight, head shake, an angry quack, and no action.
12. **Journal.** Append one JSON line to `/var/lib/robot/zkduck/journal.jsonl` (section 6).

The duck never acts on a reply before step 8. Steps 9 and 10 run only after a trusted verdict.

## 4. Trust anchors on the duck

Installed at deploy time from the voucher, never fetched from the oracle:

```text
/var/lib/robot/zkduck/trust/
  commitments.json   {"model": …, "safeguards": …, "vk": …, "text": …, "vouched": "nobody"}
  vk/                verifier key (or its digest, checked against the listed kits)
  text/              tokenizer and chat form, whose digest is commitments.text
  programs/          the verifier's listed programs, checked against proved/programs.sums
  SOURCES            where each file came from, with its SHA-256
```

For Maverick with public weights, the commitments come from FlashProve's listed kits
(`client/kits.txt`, "the commitments to public weights under the published PRF key"). For the toy,
from the toy run that also wrote the fixtures. Toy mode is visible everywhere it shows.

`zkduck` refuses to start if `SOURCES` doesn't match the files.

## 5. Prompt and action contract

Action allowlist, v0. Each maps to `robotd` intents, whose exact params come from spike S5:

| Action | Robot intent |
|---|---|
| `WALK_FORWARD` | `robot.move` with `vx > 0` for a fixed time, then stop |
| `TURN_LEFT` / `TURN_RIGHT` | `robot.move` with `vyaw` for a fixed time |
| `BACK_UP` | `robot.move` with `vx < 0` |
| `SIT` | `robot.do sit_toggle` |
| `QUACK` | the quack sound |
| `DANCE` | a shipped emotion (name from S5) |
| `STAY` | nothing |

Template (greedy, short reply, one word):

```text
You are the brain of a small walking robot duck. Choose exactly one action.
Actions: WALK_FORWARD, TURN_LEFT, TURN_RIGHT, BACK_UP, SIT, QUACK, DANCE, STAY.
Mission: {scenario}
Sensors: {sensor_text}
Answer with the action name only.
```

The reply is accepted only if, after trimming, it equals one action name. The duck caps the reply
length in the request so that the proof stays at the 1K key.

## 6. Journal record

One JSON object per line, append-only, under `/var/lib/robot/zkduck/`:

```json
{"t":"2026-12-19T14:03:11Z","mode":"maverick|toy|replay","trigger":"pad.y",
 "prompt_sha256":"…","reply":"TURN_LEFT","exit":0,"last_line":"PASSED …",
 "verdict":"trusted|refused","reason":null,"action":"TURN_LEFT",
 "verify_s":4.2,"verify_peak_mb":612,"build":"arm64-aes","flashprove":"c0b9013"}
```

The stage reads only this file. Prompts and replies stay in HOME, and the stage shows them only in
demo mode.

## 7. Modes

| Mode | Oracle | What the proof means | Use |
|---|---|---|---|
| `maverick` | route 5 service, Llama 4 Maverick, `--exact` | real: the reply is the exact output of the committed (rounded) model | hero demo, video |
| `toy` | FlashProve's toy, on one H100 (route 4) or an x86-64 box (route 3) | nothing about any real model ("toys allowed") | development, rehearsal |
| `replay` | none: recorded answers from `fixtures/` | the same proof check, run live on the duck, of an answer recorded earlier | offline demos, tests, stages without GPUs |

In replay mode the **verification is live**. Only the oracle call is replaced. The stage says
"replayed answer" so nobody mistakes it for a live inference.

## 8. Testing

Most of it runs on a laptop with no duck and no GPU:

| Layer | What | Runs on |
|---|---|---|
| Unit | prompt building, ToF text reduction, allowlist parsing, verdict-line parsing (every exit code and mark), journal format | any machine, `pytest` |
| Robot contract | `zkduck`'s robot client against a fake `robotd` that speaks newline JSON-RPC on a Unix socket and records calls; fixtures recorded from a real duck | any machine |
| Verifier, toy | the stored FlashProve example and our toy fixtures through `check.py`: honest passes, every flipped byte refuses, a non-exact reply gives 2 | Linux arm64 container (the Mac's native Docker) and x86-64 CI |
| Trust | a wrong `commitments.json`, a key from the oracle, missing programs: each must refuse | same |
| Fox | each fox mode gives the expected refusal end to end, in replay | same |
| Simulator | the whole loop against `scripts/duck-sim` (the real daemons on MuJoCo) | Linux with MuJoCo |
| On robot | `make duck-check`: install, run the stored example, run one replay, report time and peak RSS | the duck |

Rule taken from the WASM verifier: **any failure of the check (crash, out of memory, timeout,
bad output) is a refusal, never a pass.** A test covers each of these cases.

## 9. Phase 0 spikes

Each answers an unknown from [RESEARCH.md](RESEARCH.md#unknowns). They come first, because they can
change the design.

| Spike | Question | Done when |
|---|---|---|
| S0 | What is on the duck: `uname -m`, `free -m`, `aes` in cpuinfo, Python, `df /var/lib/robot`, image type | a filled table in `docs/duck-inventory.md` |
| **S1** | Does FlashProve's verifier run on the duck, and at what cost? ([results](spikes/S1.md)) | `python3 start.py example` ends `AS EXPECTED` on the duck. Time and peak RSS recorded. **This is the first proof checked on a Microduck.** |
| S2 | Can `zkduck` drive the robot? | flashlight green/red, one emotion, one `robot.move`, from Python over `/run/robotd.sock` |
| S3 | Toy end to end | a toy service on an x86 box, the duck as client: ask, fetch, check, `PASSED` with "toys allowed" |
| S4 | Maverick end to end | one exact request at full size, the time from ask to proof recorded |
| S5 | Intent params | the params of `robot.do`, `robot.flashlight`, `robot.sound` and the emotion names, copied from source into `docs/robot-api.md` with file references |

If S1 shows peak memory above what the duck can spare even with fallback B and memory relief,
we stop and revise the PRD (ADR 0001, "No check off the robot").

## 10. Deployment

```text
make bundle        # linux/arm64 container: build fv + road at the pinned commit, pack zkduck + trust + fixtures
make deploy DUCK=duck-c51b   # duckctl scp the bundle, install under /var/lib/robot/zkduck, run `zkduck selftest`
make duck-check    # S1 again, on the installed bundle
```

- Everything lives under `/var/lib/robot/zkduck/`, the only tree that survives reboots and updates
  on the shipping image ([RESEARCH §1.4](RESEARCH.md#14-the-software-interface)).
- No change to Pollen's daemons, no dev signing key, no `dev-push.sh`.
- On a shipping image, ssh goes over Wi-Fi after the 5 s face-button hold; the USB-C data port is
  inside the head ([RESEARCH §1.5](RESEARCH.md#15-getting-code-onto-the-duck)).
- v0 runs `zkduck` from an ssh session. A systemd unit is a later step, and only on the dev image,
  because `/etc` is read-only on the shipping image.
- Uninstall: delete `/var/lib/robot/zkduck/`.

## 11. Security notes

- The oracle, the network and the fox are untrusted. The trust anchors, the duck's code and the
  pinned FlashProve build are trusted. FlashProve's own trusted base is listed in its
  `proved/README.md` ("Trusted", "Not covered") and is inherited, not reduced.
- HOME holds the duck's token and texts: mode 0700, never copied off the robot except into
  fixtures we made on purpose with a toy.
- The fox runs only on the demo network and only changes traffic for our own duck.
- `robotd`'s safety layer stays the last word on motion. A proved reply is never a reason to bypass
  it.
