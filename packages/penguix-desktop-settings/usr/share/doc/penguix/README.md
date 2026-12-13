# Penguix

Penguix is a Debian-testing-snapshot based distribution with a text installer
and a choice of desktop environments.

## Commands

- `pengu` — package, driver, gaming and snapshot helper
- `penguix-update` — update and maintenance TUI
- `penguix-welcome` — first-run helper
- `fastfetch` — system information with the Tux logo

## Kernel

- `linux-image-penguix-lts` — Debian LTS kernel (default)
- `linux-image-penguix-edge` — mainline kernel built by Penguix

## Snapshots

If you installed on Btrfs, `pengu rollback list` shows snapshots and
`pengu rollback restore <id>` restores one.
