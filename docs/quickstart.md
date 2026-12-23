---
description: Run ZK-Duck's whole path on a laptop, without a duck, a GPU or a proof.
---
# Quickstart

You don't need a duck. In about a minute, once the tools are downloaded, your laptop takes two made-up cards from printing to the duck's yes or no.

## What you need

- Linux or a Mac
- [uv](https://docs.astral.sh/uv/), which fetches the right Python
- [rustup](https://rustup.rs), which fetches the right Rust

## Run it

```sh
git clone https://github.com/AbdelStark/ZkDuck.git
cd ZkDuck
make check
```

It lints the code, builds this site, and then runs the tests. They print two cards, read their QR codes back with the duck's own reader, decide, and move
a pretend duck. The last lines look like this:

```text
[replay] PASSED (one by one)
YES in 0.02 s. Plan: TURN_LEFT, DANCE (the duck's own, since this proof's text holds no order)

OK
```

!!! note "What this doesn't check"
    These tests put a small stand-in where FlashProve goes, so they say nothing about a real proof. They check everything around it, above all that every
    way a check can go wrong ends in a refusal.

## Check a real, small proof

On an Apple silicon Mac with [Lima](https://lima-vm.io), you can run FlashProve's real verifier in an arm64 virtual machine:

```sh
make fetch vm s1-bundle
```

It says yes to FlashProve's stored example and no to a changed copy, and ends with `AS EXPECTED`. The model in that example is a toy: a yes about it says
nothing about a real one.

## Next

- Have a duck? [Put it on a real one](on-a-duck.md).
- Curious what just happened? [Follow a card through the duck](how-it-works.md).
