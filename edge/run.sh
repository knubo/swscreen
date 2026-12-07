#!/bin/sh
# Bygger EdgeTouch (ved behov) og viser GM-skjermen på Xeneon Edge med touch.
# Ekstra valg sendes videre, f.eks.: edge/run.sh --debug
set -e
cd "$(dirname "$0")"
if [ ! -x EdgeTouch ] || [ EdgeTouch.swift -nt EdgeTouch ]; then
  swiftc -O -swift-version 5 -o EdgeTouch EdgeTouch.swift
fi
export OS_ACTIVITY_MODE=disable
exec ./EdgeTouch --show "$(cd .. && pwd)/edge.html" "$@"
