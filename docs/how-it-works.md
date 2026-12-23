---
description: What happens between showing a card and the duck's dance, step by step.
---
# How it works

Robots are starting to take orders from large models on machines they can't see. The host may run a cheaper model, or someone in between may change the
answer. ZK-Duck is a robot that asks for evidence first.

## Follow a card through the duck

1. **It sees a card.** The head camera takes a picture, and a small Rust program reads the QR code. The code says `zkduck:1:` and 16 characters.
2. **The card names a proof.** Those characters are the start of a hash of the answer and its proof, which are already on the duck. A proof is about 23 MB, and
   a QR code holds less than 3 KB.
3. **The duck adds the question.** The prompt, the seed and the digests it trusts were installed on the duck. A card can't bring its own.
4. **It checks.** The light turns blue, and FlashProve's own client checks the proof on the duck's four Arm cores. It has 180 seconds at most.
5. **It decides.** Exit code 0 and a last line that starts with `PASSED`, with no mark that the duck wasn't told to accept: that is a yes. Anything else is a no.
6. **It reacts.** Yes: green, a nod, its plan. No: red, a shake of the head, and it stays where it is.
7. **It writes it down.** Each card adds one line to a journal, with FlashProve's last line whole.

## Why the forged card fails

Card B is the genuine proof with one word of the answer changed, "great" to "no". Its QR code is well formed and names its files correctly. **Only the proof
gives it away**: the changed answer no longer matches what was proved, and FlashProve finds that by itself.

## When something goes wrong

The answer is no. A crash, a timeout, too little memory, an answer that can't be read, a swapped file and an unknown card each have a test that ends in a
refusal.

The robot also keeps its own safety layer. The duck's moves are ordinary requests to Pollen's software, which isn't modified and has the last word.

## The parts

| Part | Where it runs | What it does |
|---|---|---|
| [`cards/make.py`](../cards/make.py) | Your computer | Makes two cards and the duck's trust anchors from one proof |
| [`qrscan`](../qrscan/src/main.rs) | The duck | Reads QR codes from the camera's picture |
| [`zkduck.py`](../zkduck/zkduck.py) | The duck | Scans, checks, decides, acts and keeps the journal |
| [`oracle/`](../oracle/prove.sh) | A GPU machine | Asks the model and proves its answer. Never run at full size yet |

For every detail, see the [technical spec](SPEC.md), section 0. For the reasons, see the decisions on
[checking on the duck](adr/0001-verify-natively-on-the-duck.md) and on [the cards and the verifier](adr/0002-qr-cards-and-a-dev-proof.md).
