.PHONY: check site site-serve card fetch vm cards question order-cards bundle test deploy run s1-bundle s1-duck
PROOF ?= fixtures/flashprove2-maverick-slot1-req0
# The dev proof's text holds no order, so the duck gets a plan of its own, and we check with FlashProve's native verifier, without Lean (--unkept).
CARDS ?= --forge ' great' ' no' --near 'patient: “Take' --plan TURN_LEFT,DANCE --unkept
CHROME ?= /Applications/Google Chrome.app/Contents/MacOS/Google Chrome
IN_VM = limactl shell --workdir $(CURDIR) zkduck --

check:  # everything CI runs, in the same order, on any machine: no duck, no proof, no VM. Needs uv and rustup
	uv sync --locked
	uv run ruff check .
	uv run ruff format --check .
	uv run mypy
	uv run shellcheck -x -S warning deploy/*.sh scripts/*.sh scripts/s1/*.sh oracle/*.sh oracle/*.sbatch tests/run.sh
	cd qrscan && cargo fmt --check && cargo clippy --locked --all-targets -- -D warnings && cargo build --locked
	uv run python tests/test_cards.py
	$(MAKE) site

site:  # the docs site, in out/site; broken links stop it
	uv run mkdocs build --strict --quiet
	uv run python tests/test_site.py

site-serve:  # the same at http://127.0.0.1:8000/ZkDuck/, rebuilt at each change
	uv run mkdocs serve --watch site

card: site  # docs/assets/social-card.png, from site/card.html
	python3 -c "from pathlib import Path as P; P('site/card.tmp.html').write_text(P('site/card.html').read_text().replace('<!--duck-->', P('site/theme/duck.svg').read_text()))"
	"$(CHROME)" --headless --disable-gpu --hide-scrollbars --allow-file-access-from-files --window-size=1280,640 --screenshot=docs/assets/social-card.png file://$(CURDIR)/site/card.tmp.html
	rm site/card.tmp.html

fetch:
	scripts/fetch-upstream.sh

vm:  # Debian 13 arm64 VM for building the duck's verifier (Lima, native on Apple silicon)
	limactl list -q | grep -qx zkduck || limactl start --name zkduck --cpus 8 --memory 16 --disk 60 \
	  --vm-type vz --mount-only $(CURDIR):w --tty=false template:debian-13
	$(IN_VM) sh -c 'sudo apt-get update -qq && sudo DEBIAN_FRONTEND=noninteractive \
	  apt-get install -y -qq --no-install-recommends rustup xz-utils python3 python3-venv python3-numpy git ca-certificates build-essential curl \
	  && python3 -m venv ~/venv && ~/venv/bin/pip install -q numpy tokenizers==0.22.2 jinja2'

fixtures/%: fixtures/%.tar.gz
	cd fixtures && shasum -a 256 -c SHA256SUMS && tar xzmf $*.tar.gz

cards: $(PROOF)  # out/duck: trust anchors, two cards, and out/duck/print/cards.pdf
	uv run cards/make.py $(PROOF) out/duck $(CARDS)
	"$(CHROME)" --headless --disable-gpu --no-pdf-header-footer --print-to-pdf=out/duck/print/cards.pdf file://$(CURDIR)/out/duck/print/cards.html

question:  # out/order/asked.jsonl: our order prompt, bound to PROOF's site. Its owner answers with oracle/prove.sh
	$(IN_VM) sh -c '. ~/venv/bin/activate && FLASHPROVE=~/zkduck-build/src oracle/ask.sh $(PROOF) oracle/prompt.txt out/order'

order-cards:  # the real demo: PROOF=<what prove.sh made>; the genuine order against a walk off the table
	$(MAKE) cards PROOF=$(PROOF) CARDS='--forge-order "WALK_FORWARD, WALK_FORWARD, WALK_FORWARD" --unkept'

bundle:  # needs make fetch, vm and cards
	$(IN_VM) deploy/bundle.sh

test:  # the installed bundle against fake daemons, on Linux arm64, under the duck's memory; needs make bundle
	$(IN_VM) tests/run.sh

deploy:  # DUCK=microduck@<ip> over Wi-Fi; installs, then checks both cards there without moving
	deploy/deploy.sh $(DUCK)

run:  # DUCK=microduck@<ip>; the demo; Ctrl-C ends it
	ssh -t $(or $(DUCK),$(error usage: make run DUCK=microduck@<ip>)) /var/lib/robot/zkduck/python/bin/python3 /var/lib/robot/zkduck/zkduck.py run

s1-bundle: fetch
	limactl shell zkduck -- sh -c 'cd $(CURDIR) && scripts/s1/bundle.sh'

s1-duck:
	scripts/s1/duck.sh $(DUCK)
