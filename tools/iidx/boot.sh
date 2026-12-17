#!/bin/bash
set -eu
cd "$(dirname "$0")"
a(){ env/bin/python acm.py "$1"; }
dev=$(for i in /sys/class/net/enx*; do grep -q E850 "$i/device/../product" && basename "$i"; done || :)
test -n "$dev"
test -w /dev/ttyACM0 || pkexec /usr/bin/setfacl -m "u:$(id -un):rw" /dev/ttyACM0
a 'ip link set usb0 up; mkdir -p /dev/pts /root/.ssh; grep -q devpts /proc/mounts || mount -t devpts devpts /dev/pts'
if ! nmcli -g GENERAL.CONNECTION device show "$dev" | grep -q "^iidx-usb"; then
    nmcli connection add save no type ethernet ifname "$dev" con-name "iidx-usb-$dev" ipv4.method disabled ipv6.method link-local ipv6.never-default yes
    nmcli connection up "iidx-usb-$dev"
fi
sleep 2
addr=$(a 'ip addr show usb0'|awk '/inet6 fe80/{split($2,x,"/"); print x[1]}')
test -n "$addr"
echo "$addr%$dev" > target
a 'cd /tmp; python3 -c "import socket,shutil;s=socket.socket(10);s.settimeout(15);s.bind((\"::\",8850));s.listen();shutil.copyfileobj(s.accept()[0].makefile(\"rb\"),open(\"bundle.tgz\",\"wb\"))"'
env/bin/python -c 'import socket; s=socket.create_connection((open("target").read().strip(),8850),5);s.sendall(open("bundle.tgz","rb").read());s.close()'
sleep 1
a "cd /tmp; echo '$(sha256sum bundle.tgz)' | sha256sum -c - && tar xzf bundle.tgz && cd bundle && chmod 700 /root/.ssh && (grep -qs -F -f boardkey.pub /root/.ssh/authorized_keys || cat boardkey.pub >>/root/.ssh/authorized_keys) && export LD_LIBRARY_PATH=/tmp/bundle && (test -f host || ./dropbearkey -t ed25519 -f host) && ./dropbear -s -E -P /tmp/db.pid -r /tmp/bundle/host -p '[$addr%usb0]:2222' 2>/tmp/db.log"
a 'cat /tmp/db.log; sha256sum /tmp/bundle.tgz'
