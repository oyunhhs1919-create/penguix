#!/bin/bash
set -euo pipefail

ISO="${1:-out/penguix-1.0-amd64.iso}"
[ -f "$ISO" ] || { echo "no iso: $ISO" >&2; exit 1; }

command -v qemu-system-x86_64 >/dev/null 2>&1 || {
  echo "qemu missing: sudo apt install qemu-system-x86" >&2
  exit 1
}

echo "booting $ISO (text console). Ctrl-A X to quit."
exec qemu-system-x86_64 \
  -m 4096 -smp 2 -enable-kvm \
  -cdrom "$ISO" \
  -boot d \
  -nographic \
  -serial mon:stdio
