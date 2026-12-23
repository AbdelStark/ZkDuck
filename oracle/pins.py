"""Prints check.py's COMMITMENTS of a site: python3 pins.py SITE, from FlashProve's folder."""

import json
import sys
from pathlib import Path

sys.path.insert(0, ".")
from run.ask import text_sum
from run.rooms import kit_sum

site = Path(sys.argv[1]).resolve()
ids = json.loads((site / "public/ids.json").read_text())
print(json.dumps({"model": ids["weights"], "safeguards": ids["safeguard"], "vk": kit_sum(site / "private/kit"), "text": text_sum(site / "text")}))
