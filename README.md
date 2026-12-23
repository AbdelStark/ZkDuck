# ZK-Duck

**A robot duck that checks a proof of an AI's answer on its own 1 GB board, and refuses to act without one.**
To our knowledge, the first zero-knowledge proof of an LLM inference checked on a robot, by the robot ([what we searched](docs/PRIOR_ART.md)).

[![CI](https://img.shields.io/github/actions/workflow/status/AbdelStark/ZkDuck/ci.yml?branch=main&style=for-the-badge&label=CI&logo=githubactions&logoColor=white)](https://github.com/AbdelStark/ZkDuck/actions/workflows/ci.yml)
[![Proof system: FlashProve 2](https://img.shields.io/badge/proofs-FlashProve%202-0B0B0B?style=for-the-badge)](https://github.com/anthropics/FlashProve)
[![Robot: Microduck](https://img.shields.io/badge/robot-Microduck-F2B705?style=for-the-badge)](https://pollen-robotics.com/microduck)
[![Python 3.12+](https://img.shields.io/badge/python-3.12%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)](pyproject.toml)
[![Rust 1.99.1](https://img.shields.io/badge/rust-1.99.1-000000?style=for-the-badge&logo=rust&logoColor=white)](qrscan/rust-toolchain.toml)
[![Licence: Apache-2.0](https://img.shields.io/badge/licence-Apache--2.0-D22128?style=for-the-badge&logo=apache&logoColor=white)](LICENSE)

[**The first run**](evidence/2026-12-23-first-run/README.md) · [**How it works**](#how-it-works) · [**Limits**](#limits) · [**Quickstart**](#quickstart) · [**On a duck**](#on-a-real-duck) · [**Research notes**](docs/RESEARCH.md)

![Six frames of the first run. Card A, then the duck's face light blue while it checks, then green. Card B, on which "great" became "no", then blue again, then red. The sticker on the duck's head is blurred.](docs/assets/first-run.jpg)

Robots are starting to take orders from large models that run on machines they can't see. The provider may run a cheaper model, or someone in between
may change the answer. [FlashProve 2](https://github.com/anthropics/FlashProve) lets a provider prove that a reply is a committed model's exact
output, and lets the client check that without a GPU or the weights. ZK-Duck puts that check on a robot: two printed cards, one genuine and one
forged, and a duck that has to tell which is which. It is a research prototype.

> [!IMPORTANT]
> The proof is a real one of Llama 4 Maverick, but it was made ahead of time, its text is a passage of a novel, and the dance is the duck's own idea.
> The check uses FlashProve's native verifier, **not the formally verified one**. See [Limits](#limits).

## At a glance

Measured on the duck (Rockchip RK3566, four Cortex-A55 cores, 1 GB of RAM) on 2026-12-23. [Log and self-test](evidence/2026-12-23-first-run/README.md).

| | Card A, genuine | Card B, one word changed |
|---|---|---|
| FlashProve's answer | `PASSED (…)` | `NO: …` |
| What the duck did | green light, yes, happy, a turn and a dance | red light, no, sad, no plan |
| Time to check, in the demo (two runs each) | 6.89 s and 6.82 s | 6.34 s and 6.1 s |
| Largest process, in the self-test | 151 MB | 151 MB |

## How it works

```text
 card A (genuine) ─┐                                                         ┌─ PASSED ─► green, yes, happy, the plan
                   ├─► camera ─► QR names a proof ─► FlashProve, on the duck ┤
 card B (forged) ──┘                (stored on the duck)                     └─ anything else ─► red, no, sad, no move
```

- **The card names a proof.** A proof is 23 MB, so the QR code holds the start of a hash of the answer and its proof, which were put on the duck
  beforehand. The hash only finds the files. Whether they are true is for the check to say.
- **The duck holds the question**, the seed and the trusted digests. A card brings only the reply and the proof.
- **The check is FlashProve's own client, unchanged.** Its last line goes to the journal and the screen whole.
- **Every failure is a no.** A crash, a timeout, too little memory or an answer that can't be read each have a test that ends in a refusal.
- **The robot's own safety layer keeps the last word.** The duck's actions are ordinary requests to its daemon, and Pollen's software isn't modified.

The design is in [docs/SPEC.md](docs/SPEC.md), section 0, and the reasons are in the decision records on
[checking on the duck](docs/adr/0001-verify-natively-on-the-duck.md) and on [the cards and the verifier](docs/adr/0002-qr-cards-and-a-dev-proof.md).

## Limits

- **Not a formally verified check.** The proof's verifier key isn't on FlashProve's list, so a yes carries "not shown sound" and "without the proved
  verifier". We show that line as it is.
- **Not yet a robot that obeys a model.** The proved text holds no order, so the duck does a fixed plan of its own, and says so. A proof of
  [our own prompt](oracle/prompt.txt) would carry the order itself. The job that makes one is written, but has never run at full size.
- **Not live.** The proofs were made ahead of time and installed. Only the check runs in front of you.
- **The proof doesn't name the model.** It is about committed weights, in FlashProve's rounded form. That they are Maverick's rests on the word of
  whoever made the commitment.
- **We check correctness, not secrecy.** Maverick's weights are public, and we tested nothing about what the proof hides.
- **A proved answer can still be a bad one.** The proof says where an answer came from, not that it is wise.
- **One duck, one proof, one forgery.** The measurements are single runs, not a benchmark.

## Quickstart

On Linux or a Mac, with [uv](https://docs.astral.sh/uv/) and [rustup](https://rustup.rs). No duck, no GPU, no proof:

```sh
git clone https://github.com/AbdelStark/ZkDuck.git
cd ZkDuck
make check
```

It lints everything, then takes two made-up cards from printing to the duck's yes or no, with a stand-in for FlashProve. It ends with:

```text
Ran 6 tests in 3.398s

OK
```

To see FlashProve's real verifier say yes to its stored example and no to a changed copy, on an Apple silicon Mac with
[Lima](https://lima-vm.io), run `make fetch vm s1-bundle`. The check ends with `AS EXPECTED`. The model in that example is a toy.

## On a real duck

You need a Microduck, an Apple silicon Mac with Lima and Chrome, and a proof. **Ours isn't published yet**, so the first line below works only if you have its
archive in `fixtures/` ([checksum](fixtures/SHA256SUMS)).

```sh
make fixtures/flashprove2-maverick-slot1-req0  # unpack the proof
make fetch vm cards bundle test                # the cards to print (out/duck/print/cards.pdf), the duck's bundle, and its tests
make deploy DUCK=microduck@<ip>                # install, and check both cards there; moves nothing
make run DUCK=microduck@<ip>                   # the demo: the duck moves
```

Before `make deploy`, hold the button in the RESET pinhole of the duck's face for 5 s: it opens ssh on Wi-Fi for 30 minutes. Before `make run`, stand the
duck up with its gamepad, on the floor, with a metre free around it. Holding **−** on the gamepad for 2 s makes it rest.

The sticker on the duck's head is its setup code. Cover it before you film.

## Repository layout

| Path | What |
|---|---|
| [`zkduck/`](zkduck/zkduck.py) | The program on the duck: scan, check, decide, act, journal |
| [`qrscan/`](qrscan/src/main.rs), [`cards/`](cards/make.py) | The QR reader, and the maker of the cards |
| [`deploy/`](deploy/deploy.sh), [`tests/`](tests/test_cards.py) | The duck's bundle and its installation, and the tests |
| [`oracle/`](oracle/prove.sh) | The provider's side: asking a question and proving the answer |
| [`evidence/`](evidence/2026-12-23-first-run/README.md) | Records of real runs |
| [`docs/`](docs/) | [Requirements](docs/PRD.md), [spec](docs/SPEC.md), [sourced facts and unknowns](docs/RESEARCH.md), [the story](docs/STORY.md), decisions |

## Contributing, citing, security

`make check` runs everything CI runs. See [CONTRIBUTING.md](CONTRIBUTING.md) and, for coding agents, [AGENTS.md](AGENTS.md). To cite, use
[CITATION.cff](CITATION.cff). Report vulnerabilities privately, as [SECURITY.md](SECURITY.md) describes.

## Licence

[Apache-2.0](LICENSE). FlashProve and microduck keep their own terms. Built with Llama.
