#!/usr/bin/env python3
"""Bootstrap: writes the 20 Penguix terminal helper tools into src/tools/."""
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "src" / "tools"

FILES = {}

FILES["pinfo"] = r'''#!/bin/bash
# pinfo - one-screen system summary
set -uo pipefail
. /etc/os-release 2>/dev/null || true
up=$(uptime -p 2>/dev/null | sed 's/^up //')
cpu=$(awk -F': ' '/model name/{print $2; exit}' /proc/cpuinfo | sed 's/  */ /g')
cores=$(nproc 2>/dev/null || echo "?")
mem=$(free -h | awk '/^Mem:/{print $3" / "$2}')
swap=$(free -h | awk '/^Swap:/{print $3" / "$2}')
disk=$(df -h / | awk 'NR==2{print $3" / "$2" ("$5")"}')
ip=$(hostname -I 2>/dev/null | awk '{print $1}')
load=$(cut -d' ' -f1-3 /proc/loadavg)

if [ "${1:-}" = "--json" ]; then
  printf '{"host":"%s","system":"%s","kernel":"%s","uptime":"%s","cpu":"%s","cores":%s,"memory":"%s","disk":"%s","address":"%s"}\n' \
    "$(hostname)" "${PRETTY_NAME:-Penguix}" "$(uname -r)" "${up:-?}" "${cpu:-?}" "${cores//[^0-9]/0}" "$mem" "$disk" "${ip:-none}"
  exit 0
fi

printf '\n  Penguix system summary\n'
printf '  %s\n' "--------------------------------------------------"
printf '  %-9s %s\n' "Host" "$(hostname)"
printf '  %-9s %s\n' "System" "${PRETTY_NAME:-Penguix}"
printf '  %-9s %s\n' "Kernel" "$(uname -r)"
printf '  %-9s %s\n' "Uptime" "${up:-?}"
printf '  %-9s %s (%s cores)\n' "CPU" "${cpu:-?}" "$cores"
printf '  %-9s %s\n' "Load" "$load"
printf '  %-9s %s\n' "Memory" "$mem"
printf '  %-9s %s\n' "Swap" "$swap"
printf '  %-9s %s\n' "Disk /" "$disk"
printf '  %-9s %s\n' "Address" "${ip:-none}"
printf '\n'
'''

FILES["pfree"] = r'''#!/bin/bash
# pfree - disk usage with colour thresholds
set -uo pipefail
warn=${PFREE_WARN:-85}
printf '%-24s %6s %6s %6s %5s  %s\n' SOURCE SIZE USED AVAIL USE MOUNT
df -h -x tmpfs -x devtmpfs -x squashfs --output=source,size,used,avail,pcent,target 2>/dev/null | tail -n +2 |
while read -r src size used avail pcent mnt; do
  n=${pcent%\%}
  if [ "${n:-0}" -ge "$warn" ]; then
    printf '\033[31m%-24s %6s %6s %6s %5s  %s\033[0m\n' "$src" "$size" "$used" "$avail" "$pcent" "$mnt"
  elif [ "${n:-0}" -ge 70 ]; then
    printf '\033[33m%-24s %6s %6s %6s %5s  %s\033[0m\n' "$src" "$size" "$used" "$avail" "$pcent" "$mnt"
  else
    printf '%-24s %6s %6s %6s %5s  %s\n' "$src" "$size" "$used" "$avail" "$pcent" "$mnt"
  fi
done
'''

FILES["pbig"] = r'''#!/bin/bash
# pbig - the largest files under a path
set -uo pipefail
path=${1:-$HOME}
count=${2:-20}
[ -d "$path" ] || { echo "pbig: not a directory: $path" >&2; exit 1; }
echo "largest $count files under $path"
find "$path" -xdev -type f -printf '%s\t%p\n' 2>/dev/null | sort -nr | head -n "$count" |
  awk -F'\t' '{printf "%9.1f MiB  %s\n", $1/1048576, $2}'
'''

FILES["pports"] = r'''#!/bin/bash
# pports - listening sockets with the owning process
set -uo pipefail
command -v ss >/dev/null 2>&1 || { echo "pports: ss is missing (install iproute2)" >&2; exit 1; }
printf '%-5s %-24s %-24s %s\n' PROTO LOCAL PEER PROCESS
ss -tulpnH 2>/dev/null | awk '{
  proc = $0; sub(/^.*users:\(\("/, "", proc); sub(/".*$/, "", proc);
  if (proc == $0) proc = "-";
  printf "%-5s %-24s %-24s %s\n", $1, $5, $6, proc
}' | sort -k2
'''

FILES["pnet"] = r'''#!/bin/bash
# pnet - quick network diagnosis: gateway, DNS, HTTPS
set -uo pipefail
ok() { printf '  \033[32mok\033[0m   %s\n' "$*"; }
bad() { printf '  \033[31mfail\033[0m %s\n' "$*"; }

gw=$(ip route 2>/dev/null | awk '/^default/{print $3; exit}')
echo "pnet: network check"
printf '  %-14s %s\n' "gateway" "${gw:-none}"
[ -n "$gw" ] && { ping -c1 -W2 "$gw" >/dev/null 2>&1 && ok "ping $gw" || bad "ping $gw"; }

for h in 1.1.1.1 deb.debian.org; do
  getent hosts "$h" >/dev/null 2>&1 && ok "resolve $h" || bad "resolve $h"
done

if curl -fsS --max-time 6 -o /dev/null https://deb.debian.org 2>/dev/null; then
  ok "https deb.debian.org"
else
  bad "https deb.debian.org"
fi

if command -v curl >/dev/null 2>&1; then
  printf '  %-14s %s\n' "public ip" "$(curl -fsS --max-time 5 https://ifconfig.me 2>/dev/null || echo unknown)"
fi
'''

FILES["pclean"] = r'''#!/bin/bash
# pclean - reclaim disk space safely
set -uo pipefail
dry=0
[ "${1:-}" = "--dry-run" ] && dry=1
[ "$(id -u)" -eq 0 ] || { echo "pclean: run with sudo" >&2; exit 1; }

before=$(df -k / | awk 'NR==2{print $4}')
run() {
  if [ "$dry" = 1 ]; then echo "  would run: $*"; else "$@" >/dev/null 2>&1 || true; fi
}

echo "pclean: reclaiming space"
echo "  apt cache";        run apt-get clean
echo "  journal (7 days)"; run journalctl --vacuum-time=7d
echo "  thumbnails";       [ "$dry" = 1 ] || find /home/*/.cache/thumbnails -type f -delete 2>/dev/null
echo "  /tmp older 7d";    [ "$dry" = 1 ] || find /tmp -maxdepth 1 -mtime +7 -exec rm -rf {} + 2>/dev/null
echo "  unused packages";  run apt-get autoremove -y

after=$(df -k / | awk 'NR==2{print $4}')
printf '  freed: %s MiB\n' "$(( (after - before) / 1024 ))"
'''

FILES["preport"] = r'''#!/bin/bash
# preport - collect a support bundle for bug reports
set -uo pipefail
out=${1:-/tmp/penguix-report-$(date +%Y%m%d-%H%M).tar.gz}
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT

{ uname -a; echo; cat /etc/os-release; echo; lscpu; echo; free -h; echo; df -h; echo; ip -brief address; } > "$tmp/summary.txt" 2>&1
journalctl -b -p 4 --no-pager > "$tmp/journal.txt" 2>/dev/null || true
lsmod > "$tmp/modules.txt" 2>/dev/null || true
lspci -nn > "$tmp/pci.txt" 2>/dev/null || true
lsusb > "$tmp/usb.txt" 2>/dev/null || true
dpkg -l > "$tmp/packages.txt" 2>/dev/null || true

tar -czf "$out" -C "$tmp" .
echo "preport: $out"
echo "review the file before sharing it; it contains system details."
'''

FILES["psvc"] = r'''#!/bin/bash
# psvc - small systemd service helper
set -uo pipefail
case "${1:-list}" in
  failed)  systemctl --failed --no-pager ;;
  list)    systemctl list-units --type=service --state=running --no-pager | head -30 ;;
  restart) [ -n "${2:-}" ] || { echo "usage: psvc restart <unit>" >&2; exit 1; }
           sudo systemctl restart "$2" && echo "psvc: restarted $2" ;;
  logs)    [ -n "${2:-}" ] || { echo "usage: psvc logs <unit>" >&2; exit 1; }
           journalctl -u "$2" -n 40 --no-pager ;;
  *) echo "usage: psvc failed|list|restart <unit>|logs <unit>" >&2; exit 1 ;;
esac
'''

FILES["pbat"] = r'''#!/bin/bash
# pbat - battery and power profile
set -uo pipefail
found=0
for b in /sys/class/power_supply/BAT*; do
  [ -e "$b" ] || continue
  found=1
  cap=$(cat "$b/capacity" 2>/dev/null || echo "?")
  st=$(cat "$b/status" 2>/dev/null || echo "?")
  printf 'battery %-4s %3s%%  %s\n' "$(basename "$b")" "$cap" "$st"
done
[ "$found" = 0 ] && echo "pbat: no battery (desktop or virtual machine)"
command -v powerprofilesctl >/dev/null 2>&1 && printf 'profile      %s\n' "$(powerprofilesctl get 2>/dev/null)"
command -v tlp-stat >/dev/null 2>&1 && sudo tlp-stat -s 2>/dev/null | grep -E 'Mode|Power' | head -3
'''

FILES["ptemp"] = r'''#!/bin/bash
# ptemp - temperature readout from thermal zones and hwmon
set -uo pipefail
seen=""
n=0
for f in /sys/class/thermal/thermal_zone*/temp /sys/class/hwmon/hwmon*/temp*_input; do
  [ -r "$f" ] || continue
  v=$(cat "$f" 2>/dev/null) || continue
  case "$v" in ''|*[!0-9]*) continue ;; esac
  c=$((v / 1000))
  [ "$c" -lt 5 ] && continue
  name=$(cat "$(dirname "$f")/name" 2>/dev/null || echo sensor)
  case " $seen " in *" $name "*) continue ;; esac
  seen="$seen $name"
  if [ "$c" -ge 85 ]; then color='\033[31m'; elif [ "$c" -ge 70 ]; then color='\033[33m'; else color='\033[32m'; fi
  printf '%-20s %s%3s C\033[0m\n' "$name" "$color" "$c"
  n=$((n + 1))
done
[ "$n" = 0 ] && echo "ptemp: no readable temperature sensors"
'''

FILES["pwho"] = r'''#!/bin/bash
# pwho - which process holds a port
set -uo pipefail
port=${1:-}
[ -n "$port" ] || { echo "usage: pwho <port>" >&2; exit 1; }
found=0
while read -r proto local peer proc; do
  case "$local" in *":$port"|*":$port "*)
    echo "$proto  $local  $proc"; found=1 ;;
  esac
done < <(ss -tulpnH 2>/dev/null | awk '{
  proc = $0; sub(/^.*users:\(\("/, "", proc); sub(/".*$/, "", proc);
  if (proc == $0) proc = "-";
  print $1, $5, $6, proc
}')
[ "$found" = 0 ] && echo "pwho: nothing listens on port $port"
'''

FILES["pdns"] = r'''#!/bin/bash
# pdns - compare DNS resolvers for a name
set -uo pipefail
dom=${1:-deb.debian.org}
echo "pdns: $dom"
for s in system 1.1.1.1 8.8.8.8 9.9.9.9; do
  t0=$(date +%s%N)
  if [ "$s" = system ]; then
    ip=$(getent hosts "$dom" 2>/dev/null | awk '{print $1; exit}')
  elif command -v dig >/dev/null 2>&1; then
    ip=$(dig +short +time=2 +tries=1 "@$s" "$dom" A 2>/dev/null | head -1)
  else
    ip=""
  fi
  t1=$(date +%s%N)
  printf '  %-10s %-18s %4s ms\n' "$s" "${ip:-fail}" "$(( (t1 - t0) / 1000000 ))"
done
'''

FILES["pkey"] = r'''#!/bin/bash
# pkey - create and show an SSH key, optionally copy it to a host
set -uo pipefail
key="$HOME/.ssh/id_ed25519"
if [ ! -f "$key" ]; then
  mkdir -p "$HOME/.ssh"
  chmod 700 "$HOME/.ssh"
  ssh-keygen -t ed25519 -N "" -C "$(whoami)@$(hostname)" -f "$key" >/dev/null || exit 1
  echo "pkey: created $key"
else
  echo "pkey: key already exists ($key)"
fi
echo
cat "$key.pub"
if [ -n "${1:-}" ]; then
  echo
  ssh-copy-id -i "$key.pub" "$1"
fi
'''

FILES["pfind"] = r'''#!/bin/bash
# pfind - find files by name, size or age
set -uo pipefail
name=""; bigger=""; newer=""; path="."
while [ $# -gt 0 ]; do
  case "$1" in
    --name)   name=${2:-}; shift 2 ;;
    --bigger) bigger=${2:-}; shift 2 ;;
    --newer)  newer=${2:-}; shift 2 ;;
    --path)   path=${2:-.}; shift 2 ;;
    -h|--help) echo "usage: pfind --name '*.log' [--bigger 10M] [--newer 7] [--path DIR]"; exit 0 ;;
    *) echo "pfind: unknown option $1" >&2; exit 1 ;;
  esac
done
[ -n "$name" ] || { echo "usage: pfind --name '*.log' [--bigger 10M] [--newer 7]" >&2; exit 1; }
args=(-type f -iname "$name")
[ -n "$bigger" ] && args+=(-size "+$bigger")
[ -n "$newer" ] && args+=(-mtime "-$newer")
find "$path" "${args[@]}" 2>/dev/null | head -50
'''

FILES["pdup"] = r'''#!/bin/bash
# pdup - report duplicate files in a directory
set -uo pipefail
dir=${1:-.}
[ -d "$dir" ] || { echo "pdup: not a directory: $dir" >&2; exit 1; }
echo "pdup: scanning $dir (files larger than 1 MiB)"
find "$dir" -xdev -type f -size +1M -exec md5sum {} + 2>/dev/null | sort |
  awk 'p == $1 { print "  duplicate: " $2 } { p = $1 }'
'''

FILES["pbackup"] = r'''#!/bin/bash
# pbackup - rsync your home to a drive and keep the last 5 copies
set -uo pipefail
target=${1:-}
[ -n "$target" ] || { echo "usage: pbackup /media/usb" >&2; exit 1; }
[ -d "$target" ] || { echo "pbackup: not a directory: $target" >&2; exit 1; }
stamp=$(date +%Y%m%d-%H%M)
dest="$target/penguix-backup-$stamp"
mkdir -p "$dest" || exit 1
rsync -aH --info=progress2 \
  --exclude=.cache --exclude='.local/share/Trash' --exclude='.mozilla/firefox/*/cache2' \
  "$HOME/" "$dest/home/" || { echo "pbackup: rsync failed" >&2; exit 1; }
echo "pbackup: written $dest"
ls -d "$target"/penguix-backup-* 2>/dev/null | sort | head -n -5 | xargs -r rm -rf
echo "pbackup: kept the newest 5 backups"
'''

FILES["pusb"] = r'''#!/bin/bash
# pusb - write an ISO to a USB device with a safety prompt
set -uo pipefail
iso=${1:-}; dev=${2:-}
[ -f "$iso" ] || { echo "usage: pusb image.iso /dev/sdX" >&2; exit 1; }
[ -b "$dev" ] || { echo "pusb: not a block device: $dev" >&2; exit 1; }
echo "pusb: about to erase $dev"
lsblk -o NAME,SIZE,MODEL,MOUNTPOINT "$dev" 2>/dev/null
printf 'type ERASE to continue: '
read -r answer
[ "$answer" = "ERASE" ] || { echo "pusb: cancelled"; exit 1; }
sudo dd if="$iso" of="$dev" bs=4M status=progress oflag=sync conv=fsync || exit 1
sync
echo "pusb: done; you can remove the device"
'''

FILES["pwhy"] = r'''#!/bin/bash
# pwhy - explain why a package is installed
set -uo pipefail
pkg=${1:-}
[ -n "$pkg" ] || { echo "usage: pwhy <package>" >&2; exit 1; }
dpkg-query -W -f='${Status}' "$pkg" 2>/dev/null | grep -q 'install ok installed' ||
  { echo "pwhy: $pkg is not installed" >&2; exit 1; }

echo "pwhy: $pkg"
if apt-mark showmanual "$pkg" 2>/dev/null | grep -qx "$pkg"; then
  echo "  reason: installed by hand"
else
  echo "  reason: pulled in as a dependency"
fi
echo "  size  : $(dpkg-query -W -f='${Installed-Size}' "$pkg" 2>/dev/null) KiB"
echo
echo "  installed packages that depend on it:"
apt-cache rdepends --installed "$pkg" 2>/dev/null | tail -n +3 | sed 's/^ *//' | sort -u | head -15 | sed 's/^/    /'
'''

FILES["pupd"] = r'''#!/bin/bash
# pupd - summarize pending updates, security ones first
set -uo pipefail
list=$(apt list --upgradable 2>/dev/null | tail -n +2)
if [ -z "$list" ]; then
  echo "pupd: system is up to date"
  exit 0
fi
total=$(printf '%s\n' "$list" | grep -c .)
sec=$(printf '%s\n' "$list" | grep -ci security || true)
printf 'pupd: %s update(s), %s security\n' "$total" "${sec:-0}"
printf '%s\n' "$list" | grep -i security | cut -d/ -f1 | head -10 | sed 's/^/  security: /'
printf '%s\n' "$list" | cut -d/ -f1 | head -15 | sed 's/^/  /'
echo
echo "run: sudo tux update"
'''

FILES["pmotd"] = r'''#!/bin/bash
# pmotd - print or install the Penguix message of the day
set -uo pipefail
. /etc/os-release 2>/dev/null || true
body=$(cat <<EOF

  ${PRETTY_NAME:-Penguix}  $(uname -r)
  uptime $(uptime -p 2>/dev/null | sed 's/^up //')   load $(cut -d' ' -f1-3 /proc/loadavg)
  memory $(free -h | awk '/^Mem:/{print $3" / "$2}')   disk $(df -h / | awk 'NR==2{print $5" used"}')
  updates: $(apt list --upgradable 2>/dev/null | grep -c . )   help: tux --help

EOF
)
if [ "${1:-}" = "--install" ]; then
  [ "$(id -u)" -eq 0 ] || { echo "pmotd: run with sudo" >&2; exit 1; }
  printf '%s' "$body" > /etc/motd
  echo "pmotd: written /etc/motd"
else
  printf '%s' "$body"
fi
'''


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    for name, text in FILES.items():
        path = OUT / name
        path.write_text(text, encoding="utf-8")
        path.chmod(0o755)
    print(f"wrote {len(FILES)} tools to {OUT}")


if __name__ == "__main__":
    main()
