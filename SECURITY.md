# Security

Report privately through [GitHub's private vulnerability reporting](https://github.com/AbdelStark/ZkDuck/security/advisories/new), not in a public issue.

## What counts

- The duck says yes to, or moves for, a forged, changed or mismatched reply or proof.
- A check that crashed, hung, ran out of memory or never ran counts as a yes.
- A card can run code on the duck, or reach files outside its own folder.
- A secret or personal data in this repository.

Faults in the proof system or its verifier belong to [FlashProve](https://github.com/anthropics/FlashProve), and faults in the robot's software to
[microduck](https://github.com/pollen-robotics/microduck). Tell us too if they make the duck obey a forgery.

## What to know

This is a research prototype, and it hasn't been audited. The duck uses FlashProve's native verifier, which isn't the formally verified one, so a yes
carries "not shown sound" ([ADR 0002](docs/adr/0002-qr-cards-and-a-dev-proof.md)). Whoever can log in to the duck can replace the program, its trust
anchors and its cards. Never publish a picture of the sticker on a duck's head: it is the robot's setup code.
