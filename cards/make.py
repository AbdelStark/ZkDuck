# /// script
# requires-python = ">=3.12"
# dependencies = ["segno==1.6.6"]
# ///
"""Makes the two cards from one proof: what the duck installs, and the sheet to print. Runs on a laptop.

    uv run cards/make.py BUNDLE OUT --forge OLD NEW [--near TEXT] [--plan A,B,C] [--unkept] [--mode replay]
    uv run cards/make.py BUNDLE OUT --forge-order "WALK_FORWARD, WALK_FORWARD" [--unkept] [--mode replay]

BUNDLE has kit (public/kit.txz), commitments.json, text/, requests.jsonl (one request with its reply) and folder/ (the proof).
OUT/trust gets the duck's own side, OUT/cards one folder a card, and OUT/print the sheet.
The forged card is the genuine proof under a reply in which the words OLD were changed to NEW (the first OLD behind TEXT),
or, with --forge-order, under another reply altogether.
--plan is for a proof whose reply holds no order: the duck then does its own plan, and says so.
"""

import argparse
import html
import json
import re
import shutil
import sys
from hashlib import sha256
from pathlib import Path

import segno

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "zkduck"))
from zkduck import ACTIONS, MOST

PAGE = """<!doctype html><meta charset="utf-8"><title>ZK-Duck cards</title><style>
@page { size: A5 portrait; margin: 0 } * { box-sizing: border-box } body { margin: 0; font: 13pt/1.45 Georgia, serif; color: #000; background: #fff }
section { width: 148mm; height: 209mm; padding: 11mm; page-break-after: always; display: flex; flex-direction: column; align-items: center }
h1 { font: 600 13pt/1.3 Helvetica, Arial, sans-serif; margin: 0 0 5mm } svg { width: 112mm; height: 112mm; flex: none }
blockquote { margin: 5mm 0 0; width: 112mm; white-space: pre-wrap } footer { margin-top: auto; width: 112mm; display: flex; justify-content: space-between; font: 9pt Menlo, monospace }
</style>"""
CARD = "<section><h1>Llama 4 Maverick wrote this</h1>{qr}<blockquote>{text}</blockquote><footer><span>{code}</span><span>{letter}</span></footer></section>"


def words_of(tokenizer):
    """The bytes of each token of a byte-level tokenizer (GPT-2's table from bytes to signs)."""
    plain = [*range(33, 127), *range(161, 173), *range(174, 256)]
    signs = {chr(x): x for x in plain} | {chr(256 + i): x for i, x in enumerate(x for x in range(256) if x not in plain)}
    return {i: bytes(signs[c] for c in word) for word, i in tokenizer["model"]["vocab"].items()}


def main():
    parser = argparse.ArgumentParser(usage=__doc__)
    parser.add_argument("bundle", type=Path), parser.add_argument("out", type=Path)
    (how := parser.add_mutually_exclusive_group(required=True)).add_argument("--forge", nargs=2), how.add_argument("--forge-order")
    parser.add_argument("--near", default="")
    parser.add_argument("--plan", type=lambda x: x.split(",")), parser.add_argument("--unkept", action="store_true")
    parser.add_argument("--mode", choices=["replay", "maverick"], default="replay")
    o = parser.parse_args()
    if o.plan and not (len(o.plan) <= MOST and {*o.plan} <= ACTIONS.keys()):
        parser.error(f"--plan takes up to {MOST} of {', '.join(ACTIONS)}")
    (request,) = map(json.loads, (o.bundle / "requests.jsonl").read_text().splitlines())
    reply = request.pop("reply")
    words = words_of(json.loads((o.bundle / "text/tokenizer.json").read_text()))

    def shown(tokens):
        return b"".join(words.get(x, b"") for x in tokens).decode("utf-8", "replace")

    if o.forge_order:
        known, rest, at, forged = {x: i for i, x in words.items()}, o.forge_order.encode(), 0, []
        while rest:  # The longest word first. The tokens may differ from the model's own for this text, which reads the same.
            piece = next(rest[:n] for n in range(len(rest), 0, -1) if rest[:n] in known)
            forged.append(known[piece])
            rest = rest[len(piece) :]
        forged, change = [*forged, reply[-1]], f"forged: the reply became {o.forge_order!r}"
    else:
        old, new = ([i for i, x in words.items() if x == word.encode()] for word in o.forge)
        ahead = next((i for i in range(len(reply)) if o.near in shown(reply[: i + 1])), len(reply))
        found = next((i for i in range(ahead, len(reply)) if old and reply[i] == old[0]), None)
        if found is None or not new:
            parser.error("--forge wants two words that are one token each, the first of them in the reply (behind --near). Mind the blank ahead")
        at = found
        forged, change = [*reply[:at], new[0], *reply[at + 1 :]], f"forged: {o.forge[0]!r} became {o.forge[1]!r}"

    shutil.rmtree(o.out, ignore_errors=True)
    (trust := o.out / "trust").mkdir(parents=True), (sheet := o.out / "print").mkdir()
    shutil.copy(next(x for x in (o.bundle / "public/kit.txz", o.bundle / "kit.txz") if x.exists()), trust / "kit.txz")
    shutil.copytree(o.bundle / "text", trust / "text")
    pins = json.loads((o.bundle / "commitments.json").read_text()) | {"vouched": "nobody"}
    (trust / "commitments.json").write_text(json.dumps(pins))
    question = {"mode": o.mode, "unkept": o.unkept, "request": request, "fixed_plan": o.plan}
    # The only words that an order can be made of. A reply with any other token is no order.
    question["words"] = {str(i): x.decode() for i, x in words.items() if re.fullmatch(rb"[A-Z_, ]+", x)}
    (trust / "question.json").write_text(json.dumps(question))

    pages, key = [PAGE], []
    for letter, tokens, truth in ("A", reply, "genuine"), ("B", forged, change):
        said = json.dumps(tokens).encode()
        name = sha256(sha256(said).digest() + sha256((o.bundle / "folder/proof").read_bytes()).digest()).hexdigest()[:16]
        shutil.copytree(o.bundle / "folder", (card := o.out / "cards" / name) / "folder")
        (card / "reply.json").write_bytes(said)
        text = shown(tokens[max(0, at - 28) : at + 28])
        text = re.sub(r"\s*\n\s*", " ", text).strip()
        text = text if len(tokens) < 28 else f"… {text} …"
        qr = segno.make(code := f"zkduck:1:{name}", error="q", micro=False)
        qr.save(str(sheet / f"{letter}.txt"), border=4)  # for the tests: a line of 0 and 1 a row
        pages.append(CARD.format(qr=qr.svg_inline(border=4, scale=10, omitsize=True), text=html.escape(text), code=code, letter=letter))
        key.append(f"{letter}  {code}  {truth}\n   {text}")
    (sheet / "cards.html").write_text("".join(pages))
    (sheet / "KEY.txt").write_text("\n".join(key) + "\n")
    print("\n".join(key))


if __name__ == "__main__":
    main()
