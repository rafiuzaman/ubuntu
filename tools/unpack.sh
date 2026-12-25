#!/bin/bash
set -eu; H=$(cd "$(dirname "$0")/.." && pwd); mkdir -p "$H/work"; for a in "$H"/runs/*.tgz; do tar xzf "$a" -C "$H/work"; done; ls "$H/work"
