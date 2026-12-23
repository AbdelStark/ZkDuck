# Working in this repository

ZK-Duck makes a Microduck robot check a FlashProve 2 proof of a language model's inference on its own board, and act only on a yes.
It doesn't show a sound (formally verified) check, nor, so far, a robot that follows a model's order: see the README's limits.

Read `docs/PRD.md` and `docs/SPEC.md` before changing anything. `docs/RESEARCH.md` holds the facts and
their sources. Where they differ, the newest ADR in `docs/adr/` counts, then SPEC section 0.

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
- **No secrets, private hosts or proofs in git.** The sticker on a duck's head is its setup code, a credential: cover it in every
  picture and run a QR reader over the result.
- **Claims follow the mechanism.** Never call the duck's check formally verified or proved sound (ADR 0002). Every number carries
  its unit, conditions and source.

## Commands

```sh
make check                          # everything CI runs, on any machine; needs uv and rustup
uv run python tests/test_cards.py   # the tests alone; they need qrscan's debug build, which make check makes
make site-serve                     # the docs site, live at http://127.0.0.1:8000/ZkDuck/
make fetch vm                       # the pinned sources, and an arm64 VM (Lima, on an Apple silicon Mac)
make cards bundle test              # the duck's bundle and its 14 tests with the real proof; needs the proof in fixtures/
make deploy DUCK=microduck@<ip>     # installs on a duck and checks both cards there; moves nothing
```

`make run` moves a real robot, and `oracle/full.sbatch` takes eight GPUs for hours: only on a person's word.

## Layout

| Path | What |
|---|---|
| `zkduck/` | The program on the duck: scan, check, decide, act, journal |
| `qrscan/` | The QR reader on the duck, in Rust |
| `cards/` | Makes the two cards and the duck's trust anchors from one proof |
| `deploy/` | Builds the duck's bundle and installs it |
| `oracle/` | The provider's side: asking, proving, and the cluster jobs |
| `tests/` | `test_cards.py` anywhere, `test_zkduck.py` with the real proof |
| `scripts/` | Pinned sources, and spike S1 |
| `fixtures/` | The dev proof's checksum; the proof itself isn't in git |
| `evidence/` | Records of real runs |
| `docs/` | The website's pages: guides, requirements, spec, sourced facts, decisions. A new page goes in `mkdocs.yml` too |
| `site/` | The website's theme (HTML, CSS, one script, the drawn duck) and its hooks. The hero replays `evidence/`'s log word for word, and a test checks that |

## Style

Plain, short sentences, British spelling, no em or en dashes. A change ships with its test and its line in the docs.
