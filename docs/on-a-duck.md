---
description: Install ZK-Duck on a Microduck over Wi-Fi, check both cards, then run the demo.
---
# On a real duck

This installs the program on a Microduck, checks both cards there without moving, and then runs the demo.

!!! warning "You need a proof"
    The proof from [the first run](first-run.md) isn't published yet, because its archive holds Llama's tokenizer. The steps below work if you have that
    archive in `fixtures/`, with the checksum in `fixtures/SHA256SUMS`.

## What you need

- A Microduck on the same Wi-Fi as your computer. Pollen's phone app connects it.
- An Apple silicon Mac with [Lima](https://lima-vm.io), Google Chrome, [uv](https://docs.astral.sh/uv/) and [rustup](https://rustup.rs)
- A printer, and a metre of free floor around the duck

## 1. Build and print

```sh
make fixtures/flashprove2-maverick-slot1-req0  # unpack the proof
make fetch vm cards bundle test
open out/duck/print/cards.pdf
```

Print both cards in black and white. **A is genuine, B is forged.** `make test` runs the duck's bundle in the virtual machine with the real proof, under
400 MB of memory.

## 2. Open the duck's door

Face the duck. In the small hole at the bottom left of its face is the RESET button. Hold it with a pin for 5 seconds, until the duck honks. The network
light blinks blue, and ssh is open on Wi-Fi for 30 minutes.

You don't need a USB cable: the data port is inside the head.

## 3. Install and check, without moving

```sh
make deploy DUCK=microduck@<duck-ip>
```

The login of the shipping image is in the README of [Pollen's image](https://github.com/pollen-robotics/microduck_yocto/tree/457af13). About 130 MB go to
the duck, which then checks both cards. Look for one `"verdict": "trusted"` and one `"verdict": "refused"`.

## 4. Show it a card

1. Stand the duck up with its gamepad: **+** wakes it, and **+** again lets it walk.
2. Start the program and wait for `show me a card`:

    ```sh
    make run DUCK=microduck@<duck-ip>
    ```

3. Hold card A flat, about 30 cm from its face. Blue light, then green, yes, a left turn and a dance.
4. Take it away for more than 5 seconds. Then show card B: blue, red, no, and no step.
5. Press Ctrl-C to end.

!!! danger "To stop the duck"
    Hold **−** on the gamepad for 2 seconds. It sits down and its motors turn off. Keep it on the floor, away from stairs and table edges: the speeds of
    its moves aren't tuned.

## Before you film

**Cover the sticker on the duck's head.** It is the robot's setup code: whoever copies it can talk to the robot, and you can't change it. A QR reader got ours
from single frames of a video.

Something else happened? See [Troubleshooting](troubleshooting.md).
