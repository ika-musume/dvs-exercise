#!/bin/bash
set -eu
cd "$(dirname "$0")"
mkdir -p tmp
export ZIG_GLOBAL_CACHE_DIR="$PWD/tmp/zig" ZIG_LOCAL_CACHE_DIR="$PWD/tmp/local" TMPDIR="$PWD/tmp"
env/bin/python-zig cc -target aarch64-linux-gnu.2.36 -O3 -shared -fPIC events.c -o events.so
