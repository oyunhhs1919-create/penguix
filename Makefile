SHELL := /bin/bash
PY ?= python3

.PHONY: help repo iso site test clean

help:
@echo "Penguix (Arch) targets"
@echo "  make repo   build the pacman repo (arch container)"
@echo "  make iso    build the ISO (arch container, privileged)"
@echo "  make site   generate the website"
@echo "  make test   boot the ISO in QEMU"
@echo "  make clean  remove build outputs"

repo:
./arch/repo/build-repo.sh

iso:
./arch/archiso/build-iso.sh

site:
$(PY) arch/tools/gen-repo-index.py

test:
qemu-system-x86_64 -m 2048 -smp 2 -enable-kvm -cdrom out/penguix-*.iso

clean:
rm -rf out
