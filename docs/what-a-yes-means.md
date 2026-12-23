---
description: What the duck's yes shows, what it doesn't, and how to read FlashProve's last line.
---
# What a yes means

When the duck says yes, FlashProve's native verifier accepted a proof that **this answer is what a committed model computes for this question**, in
FlashProve's rounded form of the model. It's good evidence that nobody changed the answer. It isn't everything you might hope for.

## What it doesn't show

- **That the check is formally verified.** FlashProve has a verifier that is, but the duck uses the native one, and our proof's key isn't on FlashProve's list.
- **That the model was Maverick.** The proof is about committed weights. That they are Maverick's rests on the word of whoever made the commitment.
- **That the answer is wise.** A proved answer can still be wrong, or a bad idea.
- **That the duck obeys a model.** The proved text is a passage of a novel, so the dance is a fixed plan of the duck's own. A proof of
  [our own prompt](../oracle/prompt.txt) would carry the order itself.
- **That anything stayed secret.** FlashProve is a zero-knowledge proof system, but we only tested whether answers are correct, not what a proof hides.
- **That it always works.** This is one duck, one proof and one forgery, not a benchmark.

## Reading the last line

FlashProve ends with one line, and its brackets matter. The duck shows it whole. This is card A's:

<div class="wrap" markdown="1">

```text
PASSED (an unlisted verifier key: not shown sound until Lean keeps it, the safeguard on trust, without Lean, without the proved verifier, tokens, seed and limit as given, one by one)
```

</div>

| It says | It means |
|---|---|
| `PASSED` | The verifier accepted the proof |
| `an unlisted verifier key: not shown sound until Lean keeps it` | No formal proof backs this key yet |
| `without the proved verifier` | The native verifier did the check, not the formally verified one |
| `tokens, seed and limit as given` | The question and its settings came from the duck, not from the proof |

By default the duck refuses a yes that carries the second or third mark. We told it to accept them for this demo, and
[wrote down why](adr/0002-qr-cards-and-a-dev-proof.md).

## Questions people ask

### Does the duck run the AI?

No. It only checks. Running Llama 4 Maverick takes far more than a duck: FlashProve asks for eight H100 GPUs to prove it at full size.

### Is it live?

The check is live. The answer and its proof were made earlier and installed, so the journal says `replay`.

### Is it really the first?

To our knowledge, yes. We ran a [short search](PRIOR_ART.md) and found no earlier robot doing this. If you know one, please
[tell us](https://github.com/AbdelStark/ZkDuck/issues).

### Could someone fool the duck?

Someone who can log in to it can replace the program, its trust anchors and its cards. The check protects against a changed answer, not against that. The code
hasn't been audited. [Report a hole privately](../SECURITY.md).
