#!/bin/sh
set -eu
cd /tmp
test -d /sys/module/fimc_is || modprobe fimc-is
test -d /sys/module/is_cis_s5krc1s || modprobe is-cis-s5krc1s
test -e /sys/bus/i2c/devices/7-0010/driver
if test -f /tmp/iidx-lock/pid; then echo "Existing capture" >&2; exit 1; fi
mkdir /tmp/iidx-lock
echo $$ >/tmp/iidx-lock/pid
restore(){
 while read f v;do echo "$v" > "$f";done </tmp/iidx-lock/settings
 rm /tmp/iidx-lock/pid /tmp/iidx-lock/settings; rmdir /tmp/iidx-lock
}
trap restore EXIT
setval(){ echo "$1 $(cat "$1")" >>/tmp/iidx-lock/settings; echo "$2" > "$1"; }
for d in /sys/class/devfreq/*_mif /sys/class/devfreq/*_int /sys/class/devfreq/*_cam;do setval "$d/min_freq" "$(cat "$d/max_freq")"; done
setval /sys/module/fimc_is/parameters/e850_csi_err_stop 0
setval /sys/module/fimc_is/parameters/e850_csi_crc_keep 1
setval /sys/module/is_cis_s5krc1s/parameters/margin 17
setval /sys/module/is_cis_s5krc1s/parameters/flush_us 50
python3 stream.py --live --raw8 -W 8192 -H 127 -n "${1:-0}" -b 8 -B 16 -t 3
