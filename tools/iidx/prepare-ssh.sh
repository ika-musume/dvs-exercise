#!/bin/bash
# Build a RAM-only Dropbear bundle for the Debian 12 arm64 initramfs.
set -euo pipefail
cd "$(dirname "$0")"
umask 077
mkdir -p tmp
work=$(mktemp -d "$PWD/tmp/dropbear.XXXXXX")
trap 'rm -rf "$work"' EXIT
fetch() {
    curl -fsSL "https://deb.debian.org/debian/pool/main/$1" -o "$work/package.deb"
    echo "$2  $work/package.deb" | sha256sum -c -
    dpkg-deb -x "$work/package.deb" "$work/root"
}
fetch d/dropbear/dropbear-bin_2022.83-1+deb12u3_arm64.deb 5ac2b0026ee47cbbb2378e339400a183196e9fe291d4794754b144b2dd8723e0
fetch g/gmp/libgmp10_6.2.1+dfsg1-1.1_arm64.deb 9906387c1dd806518c915bd8616d072c741061d7fa26b222e52763456060b31a
fetch libt/libtomcrypt/libtomcrypt1_1.18.2-6_arm64.deb e9fb6df9fde6b428fd7ae0dbbd012a20b77db999adbf38e4b331357c0ca04ec3
fetch libt/libtommath/libtommath1_1.2.0-6+deb12u1_arm64.deb 517fb3c1c0a0277fa55f332bdf7b5e6f9d9bd35edfbc95344c3eb2edc3cd365b
if [[ ! -f boardkey ]]; then ssh-keygen -q -t ed25519 -C iidx -N '' -f boardkey; fi
mkdir "$work/bundle"
ssh-keygen -y -f boardkey > "$work/bundle/boardkey.pub"
cp -L "$work"/root/usr/{bin/dropbearkey,sbin/dropbear,lib/aarch64-linux-gnu/{libgmp.so.10,libtomcrypt.so.1,libtommath.so.1}} "$work/bundle/"
tar -C "$work" -czf bundle.tgz bundle
