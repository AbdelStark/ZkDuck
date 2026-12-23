# Contributing

Contributions that make the demo more correct, easier to check or easier to reproduce are the most useful.

```sh
git clone https://github.com/AbdelStark/ZkDuck.git
cd ZkDuck
make check    # needs uv and rustup; no duck, no proof, no GPU
```

- `make check` passes: it runs what CI runs, in the same order. If you change what runs on the duck and have the proof, run `make cards bundle test` too.
- New behaviour has a test. Every way that a check can fail ends in a refusal, and has a test of its own.
- A fact about the robot or FlashProve names its source, and a number its unit and conditions ([docs/RESEARCH.md](docs/RESEARCH.md)).
- We don't take verifier code: the duck runs FlashProve's, unchanged. A new upstream commit needs a new ADR in `docs/adr/`.
- Open an issue before a large change, so we can agree on the approach.

[AGENTS.md](AGENTS.md) has the full rules and the layout. Report vulnerabilities privately: [SECURITY.md](SECURITY.md).
