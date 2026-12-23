# ADR 0002: Two QR cards, proofs stored on the duck, and the native verifier without Lean

Status: accepted · Date: 2026-12-22 · `upstream.lock` is unchanged

## Context

The demo is two printed cards: one with a valid proof, one with an invalid one. The duck scans them, checks, and says yes and acts, or
says no. A proof is about 23 MB and a QR code holds under 3 KB. For the dev phase we have one full-size Maverick proof, made elsewhere.

## Decision

1. **The QR names a proof, it doesn't carry one.** It says `zkduck:1:` and the first 16 hex digits of
   `sha256(sha256(reply.json) || sha256(proof))`. Answers and proofs lie on the duck, put there by `make deploy`. No network on stage.
   The name isn't a safeguard: a forger can name a forgery correctly, and card B does. Only the check decides.
2. **The duck owns the question.** Prompt, seed, limits and digests are in `trust/`. From a card come the reply tokens and the proof.
3. **The forged card is the genuine proof under a changed reply.** So the QR is well formed and the proof bytes are real, and FlashProve
   itself has to find the lie.
4. **The check is `check.py KIT COMMITMENTS FOLDER --requests … --text … --exact`**, ADR 0001's fallback B. It needs no HOME,
   service, numpy or tokenizers on the duck.
5. **`--unkept`: FlashProve's native verifier, not the formally verified one.** The owner's decision, for the dev proof and for our own.
   It needs no build of Lean and none of the proved verifier's programs, and gives a verdict on keys that aren't listed. The yes then
   carries "not shown sound" and "without the proved verifier", because FlashProve's unproved tool did the check. SPEC §3 refuses these
   marks, and still does unless `trust/question.json` has `"unkept": true`. The journal records it, and the last line is shown whole.
6. **`fixed_plan`, for the dev proof only.** Its text is a passage of a novel, not an order. The duck does a plan of its own, and the
   journal and the screen say so. For a proof of `oracle/prompt.txt` the plan is parsed from the proved reply, and nothing else.

## Consequences

- The dev setup shows that the duck's software tells a true Maverick answer from a forged one. It doesn't show a sound check, nor a robot
  that follows a model. The second needs a proof of our own prompt (`oracle/full.sbatch`).
- The first we give up on purpose: we never say "formally verified" or "proved sound" of the duck's check, and the marks stay in the
  line that we show. Going back takes a listed key, Lean's programs (hours to build), and a new measurement on the duck.
- Our own site has its own commitments, not the published ones for Maverick. That they are Maverick's rests on our own run.
- The duck can only judge cards that were deployed. An unknown QR is a refusal.
