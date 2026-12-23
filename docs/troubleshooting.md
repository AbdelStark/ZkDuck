---
description: What to do when the duck doesn't answer, doesn't see a card or doesn't move.
---
# Troubleshooting

## Connecting and installing

| You see | Why | Do this |
|---|---|---|
| ssh is refused or times out | It's open for 30 minutes only | Hold the RESET button for 5 seconds again |
| `duckctl scan` finds no duck | A duck can vanish from the scan while the phone app is connected | Close the app and scan again, or find its address in your router |
| No USB-C data port | It's inside the head. The one on the back only charges | Use Wi-Fi |
| `make deploy` seems stuck after the count | The duck is unpacking and hashing every file | Wait. If the count itself stops for a minute, press Ctrl-C and start again |

## Showing a card

| You see | Why | Do this |
|---|---|---|
| Nothing happens | The camera can't read the code | Move the card between 20 and 50 cm, add light, avoid glare |
| Nothing, with both cards in view | It ignores a picture with two different cards | Show one at a time |
| Nothing the second time | It reads a card again once it has been out of view for 5 seconds | Take it away, wait, show it again |
| `the robot won't do …` | It isn't standing and ready to walk | Press **+** on the gamepad again |
| `refused` for a card you made | Only cards installed by `make deploy` can pass | Run `make cards bundle deploy` with your proof |

Still stuck? [Open an issue](https://github.com/AbdelStark/ZkDuck/issues) with the duck's output. Leave out its address, and any photo that shows the sticker
on its head.
