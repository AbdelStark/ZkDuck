# The first run on a real duck, 2026-12-23

To our knowledge, the first zero-knowledge proof of an AI model's inference checked on a robot, by the robot, which then acted on the
result. A Microduck read printed QR cards with its head camera, checked the stored proofs on its own ARM chip, and did
what the result allowed. Twice in a row.

| Card | FlashProve's answer | Check, run 1 | Check, run 2 | What the duck did |
|---|---|---|---|---|
| A, genuine (`af702d590565ffae`) | `PASSED (…)` | 6.89 s | 6.82 s | green light, yes, happy, then its plan: `TURN_LEFT, DANCE` |
| B, forged (`08dda10942082806`), "great" became "no" | `NO: …` | 6.34 s | 6.1 s | red light, no, sad, no plan |

## What is here

| File | What it is |
|---|---|
| [run.log](run.log) | The terminal output of `make run`, as pasted, but for the duck's address. Times are UTC |
| [selftest.txt](selftest.txt) | `make deploy` on the same duck, four minutes earlier: memory, disk, permissions, both verdicts |
| [cards.pdf](cards.pdf) | The two cards, as printed |
| [stills/](stills/) | Six frames of the video, with the duck's setup code covered |
| `ZkDuck-covered.mov` | The whole video, 69 s, 1080 × 1920, HDR (HLG), with the setup code blurred and no location. **Use this one for edits.** 81 MB, so not in git; SHA-256 `66032182ddf99622af1bcd2100c08226e6864cb4c61492847c5321720a511ca5` |
| `ZkDuck-raw.mov` | The video, 69 s, **not in git** (below). Its picture and sound are as filmed; the location and phone details are removed |
| [SHA256SUMS](SHA256SUMS) | Checksums of the files in git |

The video shows the second run. It starts at 14:49:39 UTC, so the log's 14:50:07 (card A read) is 28 s in and 14:50:34 (card B) is
55 s in: the blue light comes on at both.

**Never publish the raw video.** The sticker on the duck's head is its setup code, a credential: "whoever copies it can talk to the
robot" (microduck, `docs/robot/duckctl.md`). A QR reader gets it from single frames of this video. Cut from
`ZkDuck-covered.mov` instead: a QR reader (zxing-cpp, each of the 2,069 frames at 1x and 2x) finds the setup code in 56 frames of the raw
video and in none of the covered one, and every third frame that shows the sticker was also checked by eye.

## What it shows, and what it doesn't

- **The proof is real**: FlashProve 2 (commit in [`upstream.lock`](../../upstream.lock)) on Llama 4 Maverick's inference. It was made
  ahead of time and installed on the duck; the card names it (mode `replay`).
- **The check was the native verifier, not the formally verified one.** FlashProve's line says so: "not shown sound",
  "without the proved verifier" ([ADR 0002](../../docs/adr/0002-qr-cards-and-a-dev-proof.md)). Don't call it formally verified.
- **The order was the duck's own.** The proved text is a passage from a novel, not an instruction.
- On the duck: the code of commit `38b5208`; bundle SHA-256 `82066808b4d0382be977c3b15a726582949198a8b9b4de2a99a762f497973b2f`.
