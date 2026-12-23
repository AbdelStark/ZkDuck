# ZK-Duck

[![A cartoon robot duck looks at a card with a QR code. The headline says: No proof, no dance.](docs/assets/social-card.png)](https://abdelstark.github.io/ZkDuck/)

**A robot duck that checks a proof of an AI's answer on its own 1 GB board, and refuses to act without one.**
To our knowledge, the first zero-knowledge proof of an LLM inference checked on a robot, by the robot ([what we searched](docs/PRIOR_ART.md)).

[![CI](https://img.shields.io/github/actions/workflow/status/AbdelStark/ZkDuck/ci.yml?branch=main&style=for-the-badge&label=CI&logo=githubactions&logoColor=white)](https://github.com/AbdelStark/ZkDuck/actions/workflows/ci.yml)
[![Proof system: FlashProve 2](https://img.shields.io/badge/proofs-FlashProve%202-0B0B0B?style=for-the-badge)](https://github.com/anthropics/FlashProve)
[![Robot: Microduck](https://img.shields.io/badge/robot-Microduck-F2B705?style=for-the-badge)](https://pollen-robotics.com/microduck)
[![Python 3.12+](https://img.shields.io/badge/python-3.12%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)](pyproject.toml)
[![Rust 1.99.1](https://img.shields.io/badge/rust-1.99.1-000000?style=for-the-badge&logo=rust&logoColor=white)](qrscan/rust-toolchain.toml)
[![Licence: Apache-2.0](https://img.shields.io/badge/licence-Apache--2.0-D22128?style=for-the-badge&logo=apache&logoColor=white)](LICENSE)

[**Website**](https://abdelstark.github.io/ZkDuck/) · [**Quickstart**](#quickstart) · [**The first run**](docs/first-run.md) · [**How it works**](docs/how-it-works.md) · [**On a real duck**](docs/on-a-duck.md) · [**What a yes means**](docs/what-a-yes-means.md)

Robots are starting to take orders from large models that run on machines they can't see. The provider may run a cheaper model, or someone in between
may change the answer. [FlashProve 2](https://github.com/anthropics/FlashProve) lets a provider prove that a reply is a committed model's exact
output, and lets the client check that without a GPU or the weights. ZK-Duck puts that check on a robot: two printed cards, one genuine and one
forged, and a duck that has to tell which is which. It is a research prototype.

> [!IMPORTANT]
> The proof is a real one of Llama 4 Maverick, but it was made ahead of time, its text is a passage of a novel, and the dance is the duck's own idea.
> The check uses FlashProve's native verifier, **not the formally verified one**. See [Limits](#limits).

## It really happened

![Six frames of the first run. Card A, then the duck's face light blue while it checks, then green. Card B, on which "great" became "no", then blue again, then red. The sticker on the duck's head is blurred.](docs/assets/first-run.jpg)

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

- **The card names a proof.** A proof is 23 MB, so it's already on the duck, and the QR code says which one to check.
- **The duck holds the question** and the digests it trusts. A card brings only the reply and the proof.
- **The check is FlashProve's own client, unchanged**, and its last line is shown whole.
- **Every failure is a no.** Crash, timeout, too little memory, an answer that can't be read: each has a test that ends in a refusal.

[Follow a card through the duck](docs/how-it-works.md), or read the [spec](docs/SPEC.md) and the decisions on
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

It lints everything, takes two made-up cards from printing to the duck's yes or no with a stand-in for FlashProve, and builds the website. Look for
`YES`, `NO` and `OK`.

To see FlashProve's real verifier say yes to its stored example and no to a changed copy, on an Apple silicon Mac with
[Lima](https://lima-vm.io), run `make fetch vm s1-bundle`. The check ends with `AS EXPECTED`. The model in that example is a toy.

## On a real duck

You need a Microduck, an Apple silicon Mac with Lima and Chrome, and a proof. **Ours isn't published yet**, because its archive holds Llama's tokenizer.
With it in `fixtures/`:

```sh
make fixtures/flashprove2-maverick-slot1-req0 fetch vm cards bundle test
make deploy DUCK=microduck@<ip>   # install, and check both cards there; moves nothing
make run DUCK=microduck@<ip>      # the demo: the duck moves
```

[The full guide](docs/on-a-duck.md) covers opening ssh, standing the duck up, and stopping it. Cover the sticker on its head before you film: it's the
robot's setup code.

## Repository layout

| Path | What |
|---|---|
| [`zkduck/`](zkduck/zkduck.py) | The program on the duck: scan, check, decide, act, journal |
| [`qrscan/`](qrscan/src/main.rs), [`cards/`](cards/make.py) | The QR reader, and the maker of the cards |
| [`deploy/`](deploy/deploy.sh), [`tests/`](tests/test_cards.py) | The duck's bundle and its installation, and the tests |
| [`oracle/`](oracle/prove.sh) | The provider's side: asking a question and proving the answer |
| [`evidence/`](evidence/2026-12-23-first-run/README.md) | Records of real runs |
| [`site/`](site/theme/home.html) | The website's theme. Its pages are `docs/` |
| [`docs/`](docs/) | [Requirements](docs/PRD.md), [spec](docs/SPEC.md), [sourced facts and unknowns](docs/RESEARCH.md), [the story](docs/STORY.md), decisions |

## Contributing, citing, security

`make check` runs everything CI runs. See [CONTRIBUTING.md](CONTRIBUTING.md) and, for coding agents, [AGENTS.md](AGENTS.md). To cite, use
[CITATION.cff](CITATION.cff). Report vulnerabilities privately, as [SECURITY.md](SECURITY.md) describes.

## Licence

[Apache-2.0](LICENSE). FlashProve and microduck keep their own terms. Built with Llama.
