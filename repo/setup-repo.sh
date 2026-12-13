#!/bin/bash
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
KEYDIR="$ROOT/repo/keys"
POOL="$ROOT/out/repo"
DEBS="$ROOT/out/debs"
KEYRING_PKG="$ROOT/packages/penguix-archive-keyring/usr/share/keyrings"

mkdir -p "$KEYDIR" "$POOL/pool/main" "$KEYRING_PKG"

export GNUPGHOME="$KEYDIR/gnupg"
mkdir -p "$GNUPGHOME"
chmod 700 "$GNUPGHOME"

if ! gpg --list-secret-keys --with-colons 2>/dev/null | grep -q '^sec'; then
  echo "generating Penguix archive key"
  gpg --batch --quiet --passphrase '' --quick-generate-key \
    "Penguix Archive <archive@penguix.local>" rsa3072 sign never
fi

KEYID=$(gpg --list-secret-keys --with-colons | awk -F: '/^sec/{print $5; exit}')
gpg --armor --export "$KEYID" > "$POOL/penguix-archive-keyring.asc"
gpg --export "$KEYID" > "$KEYRING_PKG/penguix-archive-keyring.gpg"

cp "$DEBS"/*.deb "$POOL/pool/main/" 2>/dev/null || true

mkdir -p "$POOL/meta"
find "$ROOT/packages" -path "*/usr/share/penguix/meta/*.json" -exec cp {} "$POOL/meta/" \; 2>/dev/null || true

cd "$POOL"
apt-ftparchive packages pool > Packages
gzip -kf Packages
apt-ftparchive \
  -o APT::FTPArchive::Release::Origin=Penguix \
  -o APT::FTPArchive::Release::Label=Penguix \
  -o APT::FTPArchive::Release::Suite=penguix \
  -o APT::FTPArchive::Release::Codename=penguix \
  -o APT::FTPArchive::Release::Architectures="amd64 all" \
  -o APT::FTPArchive::Release::Components=main \
  release . > Release

gpg --batch --yes --armor --detach-sign --output Release.gpg Release
gpg --batch --yes --armor --clearsign --output InRelease Release

echo "repo ready: $POOL"
