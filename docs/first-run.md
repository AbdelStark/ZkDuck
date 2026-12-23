---
description: The log, the photos and the numbers of the first run on a real Microduck, on 23 December 2026.
---
# The first run

On 23 December 2026, a Microduck read two printed cards with its head camera, checked their proofs on its own board, and did what each result allowed. Then it
did it again.

<div class="strips" markdown="1">
<div class="strip yes" markdown="1">
### Card A, genuine
<div class="photos" markdown="1">
![Card A, held up by hand](assets/first-run/1-card-A.jpg)
![Blue light while the duck checks](assets/first-run/3-A-checking.jpg)
![Green light](assets/first-run/4-A-yes.jpg)
</div>
</div>
<div class="strip no" markdown="1">
### Card B, forged
<div class="photos" markdown="1">
![Card B, held up by hand](assets/first-run/2-card-B.jpg)
![Blue light while the duck checks](assets/first-run/5-B-checking.jpg)
![Red light](assets/first-run/6-B-no.jpg)
</div>
</div>
</div>

The grey patch in the photos covers the robot's setup code.

## The numbers

Measured on the duck: a Rockchip RK3566 with four Cortex-A55 cores and 1 GB of memory.

| | Card A | Card B |
|---|---|---|
| FlashProve's answer | `PASSED (…)` | `NO: …` |
| Self-test, camera off | 6.55 s | 7.21 s |
| Demo, first round | 6.89 s | 6.34 s |
| Demo, second round | 6.82 s | 6.1 s |
| Largest process, in the self-test | 151 MB | 151 MB |

These are single runs, not a benchmark.

## The log

The first round, as the duck printed it. Times are UTC.

<div class="wrap" markdown="1">

```text
14:48:18 show me a card
14:48:31 card af702d590565ffae: checking its proof here, on the duck
14:48:41 [replay] PASSED (an unlisted verifier key: not shown sound until Lean keeps it, the safeguard on trust, without Lean, without the proved verifier, tokens, seed and limit as given, one by one)
14:48:41 YES in 6.89 s. Plan: TURN_LEFT, DANCE (the duck's own, since this proof's text holds no order)
14:49:03 card 08dda10942082806: checking its proof here, on the duck
14:49:09 [replay] NO: of proof the verifier says NO: line 17074 (input, ), request 8: request 8 does not lead to the batch's root (an unlisted verifier key: not shown sound until Lean keeps it) (without the proved verifier)
14:49:09 NO in 6.34 s: the proof isn't valid
```

</div>

## Look for yourself

The [evidence folder](../evidence/2026-12-23-first-run/README.md) has the [whole log](../evidence/2026-12-23-first-run/run.log), the
[self-test](../evidence/2026-12-23-first-run/selftest.txt), the [printed cards](../evidence/2026-12-23-first-run/cards.pdf) and checksums. What the result
does and doesn't show is in [What a yes means](what-a-yes-means.md).
