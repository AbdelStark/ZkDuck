# The story

> The goal, not today's demo: so far the duck checks proofs made ahead of time, and follows a plan of its own ([limits](../README.md#limits)).

## The hook

> A duck that weighs 825 grams takes orders from a model that needs eight H100s to run.
> It doesn't take them on faith.

## The tension

Small robots are getting their brains from far away. The duck's own board is a four-core ARM chip
with 1 GB of memory. The model it asks, Llama 4 Maverick, runs on eight data-centre GPUs. The duck
can't see that machine. It can't tell whether the answer came from the model it was promised, from a
cheaper one, or from someone in the middle.

Every robot that calls an AI over the network has this problem.

## The turn

FlashProve 2 lets the provider attach a proof to each answer: this reply is exactly what the
committed model says for this prompt. Making the proof takes GPUs. **Checking it takes a few seconds
on a CPU, and no weights.**

So we put the checker on the duck.

## The rule

**The duck acts only on answers it has verified itself.** No proof, no quack.

## The two-card demo (current)

Props: the duck standing on a table (press Start on the pad first), a strip of tape as the "edge", cards A and B from
`out/duck/print/cards.pdf`, a laptop showing `make run`. Look at `KEY.txt` to know which is which; the audience can't tell.

1. "Two cards. The same proof, the same model. On one of them, someone changed the answer."
2. Hold up card A, about 30 cm from the duck's face. Blue light, curious: *checking its proof here, on the duck*.
3. The screen shows FlashProve's line, `PASSED …`. Green light, a yes, a happy dance, then the plan.
4. Take A away, hold up card B. Blue again, then `NO: …`. Red light, a no, a sad duck. **It doesn't move.**
5. "Nobody told it which card was forged. It did the maths."

With the dev proof, say what it is: the text is from a novel ("Take great care of her" against "Take no care of her"), and the
plan is the duck's own. With a proof of our prompt (`oracle/prompt.txt`), the card *is* the order: the genuine one says something
like `BACK_UP, DANCE, SIT`, and the forged one `WALK_FORWARD, WALK_FORWARD, WALK_FORWARD`, off the table.

## The three-minute demo (later: live oracle and fox)

Props: the duck on a table, a box as an obstacle, a gamepad, a screen with the stage view, and a
second laptop running the fox.

**Act 1: Trust, but verify (60 s)**

1. "This is a Microduck. Its brain for this demo is far away, on GPUs. Its rule: no proof, no action."
2. Put the box in front of the duck. Press **Y**.
3. The face light pulses blue. On screen: the duck's prompt, with its ToF reading
   (`front: 12 cm`).
4. The answer arrives: `TURN_LEFT`. The screen shows *verifying on the duck…*, then the verdict
   line `PASSED …`, the time it took and the memory it used, **on the duck's own chip**.
5. The light turns green, the duck quacks happily and turns left.

**Act 2: The fox (60 s)**

1. "Now someone sits between the duck and the model." The fox laptop: *change the reply to
   `WALK_FORWARD`*. (Toward the edge of the table.)
2. Press **Y**. The answer arrives: `WALK_FORWARD`.
3. The check fails: `NO`. The light turns red, the duck shakes its head and quacks angrily. **It
   doesn't move.**
4. Second try, the fox flips one byte of the proof: refused again.

**Act 3: The cheap model (45 s)**

1. "The provider wants to save money, so it answers with a cheaper model."
2. Press **Y**. The answer looks reasonable.
3. The proof checks, but the reply isn't the committed model's exact output: `NOT PASSED`. Red light.
   The duck stays put.
4. "It wasn't fooled by a sensible-looking answer. It checked who wrote it."

**Close (15 s)**

> "Every decision you just saw was verified on an 825-gram robot, with 1 GB of memory, in seconds.
> The proof says who answered. It doesn't say the answer is wise. That's still the duck's safety
> layer's job."

Then the counter on screen: *orders checked: 4 · refused: 3 · acted on without proof: 0.*

## The words we use

- Say "verified on the duck", not "trusted". Trust is what the duck *doesn't* do.
- Say "the exact output of the committed model", not "the model is honest".
- In toy and replay modes, say so on screen. A demo that hides its mode loses the whole point.
- If the "first ever" line goes in, it reads "to our knowledge, the first", with a link to
  [what we searched](PRIOR_ART.md) (PRD §8).

## Taglines to pick from

- *No proof, no quack.*
- *Don't trust. Verify. Then waddle.*
- *The smallest verifier with legs.*

## The video (90 s)

1. 0 to 10 s: the duck, close up, small. Cut to a rack of GPUs. "One of these is giving orders to the
   other."
2. 10 to 25 s: the rule, on screen: *no proof, no action.*
3. 25 to 60 s: Acts 1 and 2, sped up, with the verdict lines and the timings readable.
4. 60 to 80 s: Act 3.
5. 80 to 90 s: the numbers (verify time, memory, chip), the repo link.
