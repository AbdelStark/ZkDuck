# ZK-Duck PRD

Status: draft v0.1 · Date: 2026-12-19 · Owner: AbdelStark

Read with: [STORY.md](STORY.md) (the narrative and demo script), [SPEC.md](SPEC.md) (how it works),
[RESEARCH.md](RESEARCH.md) (sources and unknowns).

> **Changed on 2026-12-22 ([ADR 0002](adr/0002-qr-cards-and-a-dev-proof.md)).** The demo is two printed QR cards, one genuine
> and one forged, scanned by the duck's camera. That replaces the Y button (R6), the live oracle call and the fox (R13), and the
> stage view (R14) for the first demo. Where this page and the ADR differ, the ADR counts.

## 1. One line

The goal. Today the duck checks proofs made ahead of time, and no order comes from the model yet (ADR 0002).

A 825 g robot duck asks a large language model what to do, and **refuses to obey until it has
checked, on its own 1 GB board, a zero-knowledge proof that the answer really came from that
model.**

## 2. Problem

Robots are starting to take orders from large models that run far away, on hardware the robot
can't see. Today the robot trusts whatever comes back on the wire: the provider may run a cheaper
model, a proxy may change the answer, a bug may swap a token. The robot has no way to tell.

FlashProve 2 lets a provider prove that a reply is the exact output of a committed model, and lets
a client check that proof on a CPU, with no GPU and no weights. To our knowledge, nobody had shown that
check running on the device that acts on the answer ([what we searched](PRIOR_ART.md)). ZK-Duck does that on a robot people can hold.

## 3. Goals

| # | Goal | Measured by |
|---|---|---|
| G1 | The duck verifies a FlashProve 2 proof **on its own board** before every action | `check.py` runs on the RK3566. The journal shows the build, time and peak memory |
| G2 | The duck acts only on trusted answers and visibly refuses the rest | 100% of fox-tampered and non-exact answers refused, in tests and on stage |
| G3 | A demo anyone can follow in 3 minutes | the [demo script](STORY.md#the-three-minute-demo-later-live-oracle-and-fox) runs end to end, on video, without cuts |
| G4 | Most of it is testable without a duck or a GPU | unit, contract and toy-verifier tests pass in CI and on a laptop |
| G5 | Installing on a stock duck takes one command and changes none of Pollen's software | `make deploy` and uninstall by deleting one folder |
| G6 | Honest claims | every public claim matches [section 8](#8-claims-we-make-and-dont-make) |

## 4. Non-goals

- Proving the robot's own control policy, or anything that runs on the duck.
- Proving vision. The oracle reads a text summary of the sensors, not camera frames.
- Writing our own verifier, prover or WASM port. We use FlashProve 2's, pinned.
- Changing Pollen's daemons or firmware.
- Running the LLM on the duck.
- Production-grade autonomy. The actions are short, bounded moves, and `robotd`'s safety layer
  stays in charge.

## 5. Users

| Who | Wants |
|---|---|
| **Audience** (conference, video, social) | to see the duck refuse a forged order, and understand why in one sentence |
| **Demo operator** (us) | a demo that starts in minutes and works offline if the GPUs or the Wi-Fi fail |
| **Developer with a Microduck** | to clone, install on their duck, and see a proof checked in replay mode with no GPU |
| **ZK / AI-verification researchers** | real numbers: check time and memory on a Cortex-A55, the exact trust assumptions |

## 6. Requirements

Priority: P0 is needed for the first public demo, P1 makes it great, P2 comes later.

### Verification on the robot

- **R1 (P0)** The duck runs the FlashProve 2 client (`check.py` + `fv` built for aarch64) at the
  commit pinned in `upstream.lock`.
- **R2 (P0)** The duck trusts only `PASSED` with exit 0 under `--exact` and `--vouched nobody`,
  without the marks listed in SPEC §3, step 8. Everything else, including crashes, out of memory
  and timeouts, is a refusal.
- **R3 (P0)** Trusted digests, verifier key, tokenizer and programs are installed from the
  voucher at deploy time, and never taken from the oracle.
- **R4 (P0)** The duck writes its own prompts from local files and its own sensors.
- **R5 (P0)** Every decision is journaled with the full last line of `check.py`, its exit code,
  verify time, peak memory and the verifier build.

### Behaviour

- **R6 (P0)** Y on the gamepad starts a decision. The stage can start one too.
- **R7 (P0)** Visible states: thinking (blue pulse), trusted (green and a happy reaction, then the
  action), refused (red, head shake, angry quack, no action).
- **R8 (P0)** Only actions from the allowlist run, as `robotd` intents.
- **R9 (P1)** Autonomous mode: the duck asks again after each action until the mission is done or
  a refusal stops it.

### Oracle and adversary

- **R10 (P0)** Toy oracle on one x86-64 machine (route "all toy"), for development and rehearsal.
- **R11 (P0)** Replay mode: recorded oracle answers, checked live on the duck.
- **R12 (P1)** Maverick oracle: Llama 4 Maverick, exact mode. FlashProve needs 8 × H100 and
  2 TB RAM for it (route 5), so it waits for a one-off rental. Until then, toy proofs from one H100.
- **R13 (P0)** The fox: a proxy that can (a) change the reply text, (b) flip one byte of the proof,
  (c) answer with a reply from another model, each with one key press.

### Showcase

- **R14 (P1)** Stage view: the prompt, the reply, the verdict line, verify time and memory, and a
  counter of "orders checked / refused".
- **R15 (P2)** "Don't trust the duck either": a QR code on the stage that opens FlashProve's
  browser page (`fv.wasm`) so anyone can check the same proof on their phone.
- **R16 (P1)** A 90-second video and a written post, both following STORY.md.

### Engineering

- **R17 (P0)** `make test` runs all laptop tests in under 5 minutes, and CI runs them on each push.
- **R18 (P0)** `make bundle`, `make deploy DUCK=<name>`, `make duck-check` (SPEC §10).
- **R19 (P0)** All state under `/var/lib/robot/zkduck/`. Nothing written elsewhere on the duck.

## 7. Success metrics

| Metric | Target | Notes |
|---|---|---|
| Verify time on the duck, one exact reply at 1K | under 15 s (stretch: 5 s) | to be measured in S1 |
| Peak memory of the check | leaves the control loop healthy: no `robot.health` degradation during checks | measured in S1 |
| Tampered answers acted on | 0 | tests and every rehearsal |
| Honest answers refused | 0 in rehearsals | a refusal of an honest answer is logged and investigated |
| Clone to first replay check on a duck | under 30 minutes | measured with someone outside the project |
| Demo end to end | under 3 minutes | STORY.md script |

## 8. Claims we make and don't make

What we say, word for word if possible:

- "The duck checked, on its own 1 GB ARM board, a FlashProve 2 proof that this reply is the exact
  greedy output of the committed Llama 4 Maverick (in FlashProve's rounded form)." (maverick mode)
- "Toy mode uses made-up weights. It shows the machinery, not a model." (toy mode)
- "Replay mode checks, live on the duck, an answer recorded earlier." (replay mode)

- "The duck checked a full-size Llama 4 Maverick proof with FlashProve's own client. This proof's key isn't on FlashProve's list, so
  the check used its unproved tool and says 'not shown sound'." (every proof under `--unkept`, ADR 0002)

What we don't say:

- With the dev proof: that the duck follows the model's order. That proof's text is a continuation of a novel. The duck's plan is its
  own, and the journal says so. Only a proof of our own prompt gives the full story.

- That the proof names the model. A voucher ties the commitment to Llama 4 Maverick's public
  weights (FlashProve `README.md`: "No proof names the model").
- That the answer is good or safe. The proof says *who* answered, not *whether the answer is
  wise*. The allowlist and `robotd`'s safety layer handle that.
- "First ever" as a fact, unless we've checked prior work. Write "to our knowledge, the first…" and
  list what we searched.
- That the weights are hidden in our demo. With public Maverick weights, the value is
  verifiability. FlashProve's hiding specs are a later step.

## 9. Milestones

| M | Name | Contents | Exit |
|---|---|---|---|
| M0 | **Can it check?** | S0, S1, S2, S5 | `AS EXPECTED` on the duck, numbers recorded, duck reacts from Python |
| M1 | **Two cards** ([done on a duck, 2026-12-23](../evidence/2026-12-23-first-run/README.md)) | QR scan, live check of the installed proof, yes or no, journal, tests, `make deploy` | card A: yes and a plan; card B: no and no move |
| M1b | Replay duck, by button | `zkduck` loop, trust anchors, journal, replay fixtures, robot contract tests, `make deploy` | Y button → live check of a replayed answer → action or refusal |
| M2 | **Toy oracle and the fox** | S3, toy service, fox modes, stage view | the three acts of STORY.md in toy mode, live over Wi-Fi |
| M3 | **Proofs from our own GPU** | toy on one H100 (route 4), recorded and replayed; later, one rented 8 × H100 run for a real Maverick proof | the duck checks proofs we made; Maverick when the 8-GPU run happens |
| M4 | **Show** | video, post, README polish, phone verification (P2) | public release |

## 10. Risks

| Risk | Likelihood | Impact | Mitigation |
|---|---|---|---|
| The check needs more memory than the duck can spare (U1) | medium | fatal for the claim | S1 first; fallback B; pause `mediad`; zram; stop if none fits (ADR 0001) |
| Python, numpy or tokenizers missing on the shipping image (U3) | medium | medium | standalone aarch64 Python in the bundle |
| No 8 × H100 + 2 TB node for route 5 (U8) | medium | M3 slips | toy and replay modes carry M1 to M2; record Maverick once and replay it |
| Exact mode on Maverick is slow ("much slower" than vLLM) (U7) | high | long waits on stage | the thinking animation; replay for the live show; timing shown, not hidden |
| FlashProve is research and "not maintained" | certain | low | pin the commit; no reliance on upstream changes |
| Wi-Fi at venues | high | medium | replay mode needs no network; a travel router |
| A cable comes loose during rehearsal | low | medium | Pollen's [repair tutorials](https://pollen-robotics.com/microduck/tutorials/) and FAQ |

## 11. Decisions (2026-12-19)

1. **Proving hardware: one H100.** Slower is fine. Proofs are not made on the fly during
   development: until the full flow works end to end, the duck checks a proof generated ahead of
   time (replay mode). See the note on route 5 in RESEARCH §2.3.
2. **Shipping image** on the demo duck: ssh over Wi-Fi after the 5 s face-button hold (the USB-C
   data port is inside the head); `/etc` is read-only, so everything lives under `/var/lib/robot/zkduck/`.
3. **Licence: Apache-2.0.**
4. **"First ever" goes in the title**, written "to our knowledge, the first…", with the [prior-work
   search](PRIOR_ART.md) linked.
5. **Public name: ZK-Duck.**
