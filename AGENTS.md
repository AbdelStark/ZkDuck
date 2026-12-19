# Working in this repository

Read `docs/PRD.md` and `docs/SPEC.md` before changing anything. `docs/RESEARCH.md` holds the facts and
their sources.

## Rules

- **Never invent hardware or API facts.** Robot facts come from Pollen's pages and the `microduck`
  repository. FlashProve facts come from its repository at the commit in `upstream.lock`. Cite the
  page or the file. If a fact is missing, add it to the Unknowns table in `docs/RESEARCH.md` and
  measure it.
- **No verifier code of our own.** The duck runs FlashProve's client and verifier unchanged.
- **Any failure of a check is a refusal.** Crash, out of memory, timeout and unparsable output never
  lead to an action. Each case has a test.
- **Pass FlashProve's last line on unchanged.** Its brackets carry meaning.
- **Trust anchors come from the voucher at deploy time**, never from the oracle.
- **Label the mode** (maverick, toy, replay) everywhere it shows: journal, stage, video.
- **On the duck, write only under `/var/lib/robot/zkduck/`.** Don't modify Pollen's daemons or
  config.
- **`upstream.lock` changes only with a new ADR** in `docs/adr/`.
- Python on the duck uses the standard library only (FlashProve's own needs aside).
