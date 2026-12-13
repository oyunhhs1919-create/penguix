SHELL := /bin/bash
SNAPSHOT ?= 20251201T000000Z
SUITE ?= forky
PY := /usr/bin/python3

.PHONY: help deps assets debs repo rootfs iso test lint clean distclean

help:
	@echo "Penguix build targets"
	@echo "  make deps     install build dependencies (sudo)"
	@echo "  make assets   generate logos, wallpapers, boot frames"
	@echo "  make debs     build local .deb packages"
	@echo "  make repo     build and sign the APT repository"
	@echo "  make rootfs   build a minimal Penguix root filesystem"
	@echo "  make iso      build the install ISO"
	@echo "  make test     boot the ISO in QEMU"
	@echo "  make lint     check scripts, configs and packages"
	@echo "  make clean    remove build outputs"

deps:
	sudo apt-get update
	sudo DEBIAN_FRONTEND=noninteractive apt-get install -y \
	  mmdebstrap debootstrap live-build squashfs-tools xorriso rsync \
	  python3-pil fastfetch dpkg-dev apt-utils gnupg qemu-system-x86 shellcheck

assets:
	$(PY) tools/gen_assets.py

debs: assets
	./packages/build-debs.sh

repo: debs
	./repo/setup-repo.sh

rootfs: debs
	SNAPSHOT=$(SNAPSHOT) SUITE=$(SUITE) ./tools/build-rootfs.sh

iso: repo
	SNAPSHOT=$(SNAPSHOT) SUITE=$(SUITE) ./tools/build-iso.sh

test:
	./tools/vm-test.sh

lint:
	./tools/lint.sh

clean:
	rm -rf build out

distclean: clean
	rm -rf repo/keys
