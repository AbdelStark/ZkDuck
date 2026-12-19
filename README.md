# ZK-Duck

**No proof, no quack.** A [Microduck](https://pollen-robotics.com/microduck) asks Llama 4 Maverick
what to do, and acts only after it has checked, on its own 1 GB ARM board, a
[FlashProve 2](https://github.com/anthropics/FlashProve) proof that the answer is the model's exact
output.

> Status: **spec stage.** No code yet. The documents below set out what we will build and why.

## How it works

```text
 duck senses ─► duck writes the prompt ─► GPU host answers with Llama 4 Maverick and proves it
                                                         │
 duck acts  ◄─ PASSED ◄─ duck verifies the proof itself ◄┘     (anything else: red light, no move)
```

- The duck is the FlashProve client. It writes its own prompts, holds its own trusted digests, and
  runs FlashProve's proved Rust verifier (`fv`), built for aarch64.
- Actions go to the duck's own daemon (`robotd`) as ordinary intents, over its JSON-RPC socket.
  Pollen's software is not modified.
- A "fox" proxy tampers with answers on command, so the audience can watch the duck refuse.

## Read

| | |
|---|---|
| [docs/PRD.md](docs/PRD.md) | What we build, for whom, how we measure it, what we claim and don't |
| [docs/STORY.md](docs/STORY.md) | The narrative and the three-minute demo script |
| [docs/SPEC.md](docs/SPEC.md) | Architecture, the decision loop, trust anchors, tests, deployment, Phase 0 spikes |
| [docs/RESEARCH.md](docs/RESEARCH.md) | Duck hardware and software, FlashProve 2 facts, verifier options, unknowns, all cited |
| [docs/adr/0001](docs/adr/0001-verify-natively-on-the-duck.md) | Why we verify natively with FlashProve's own verifier |

## Get the sources

```sh
make fetch     # FlashProve 2 and microduck at the commits in upstream.lock, into third_party/
```

## License

Apache-2.0. FlashProve and microduck keep their own terms. Built with Llama.
