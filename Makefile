.PHONY: fetch vm s1-bundle s1-duck

fetch:
	scripts/fetch-upstream.sh

vm:  # Debian 13 arm64 VM for building the duck's verifier (Lima, native on Apple silicon)
	limactl list -q | grep -qx zkduck || limactl start --name zkduck --cpus 8 --memory 16 --disk 60 \
	  --vm-type vz --mount-only $(CURDIR):w --tty=false template:debian-13
	limactl shell zkduck -- sh -c 'sudo apt-get update -qq && sudo DEBIAN_FRONTEND=noninteractive \
	  apt-get install -y -qq --no-install-recommends rustup xz-utils python3 python3-numpy git ca-certificates build-essential'

s1-bundle: fetch
	limactl shell zkduck -- sh -c 'cd $(CURDIR) && scripts/s1/bundle.sh'

s1-duck:
	scripts/s1/duck.sh $(DUCK)
