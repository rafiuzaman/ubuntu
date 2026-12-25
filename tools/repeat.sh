#!/bin/bash
# repeat.sh NS3DIR BUILDING RULE TRAFFIC BLOCK -- builds src/apt.cc in ns-3.48 if needed, repeats one run and compares it with the stored one. Set APT to the path of a built program to skip the build
set -eu; H=$(cd "$(dirname "$0")/.." && pwd); N=$1; S=$2; R=$3; T=$4; B=$5; W=$H/work; mkdir -p "$W"; [ -d "$W/F" ] || "$H/tools/unpack.sh"
if [ -n "${APT:-}" ]; then X=$APT; else
    cmp -s "$H/src/apt.cc" "$N/scratch/apt.cc" || cp "$H/src/apt.cc" "$N/scratch/apt.cc"
    (cd "$N" && ./ns3 build scratch/apt > /dev/null); X=$(ls "$N"/build/scratch/ns3.48-apt-* | head -1)
fi
python3 "$H/tools/make_layout.py" "$S" "$R" "$T" "$B" "$W/one.lay"; D=4; [ "$T" = evening ] && D=2
LD_LIBRARY_PATH="$N/build/lib" "$X" --f="$W/one.lay" --T=$D --seed=1 | grep '^RESULT' > "$W/one.txt"
case "$R$T" in 5cheavy|5cevening) F=$W/G/${S}_${R}_${T}_$B.out;; p*heavy) F=$W/extra/r200-$R-$S-$B.out;; *100) F=$W/extra/r100-$R-$S-$B.out;; *50) F=$W/extra/r50-$R-$S-$B.out;; *) F=$W/F/${S}_${R}_${T}_$B.out;; esac
grep '^RESULT' "$F" | cmp - "$W/one.txt" && echo "identical to the stored run"
