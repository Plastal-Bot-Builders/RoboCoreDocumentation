#!/bin/zsh
# Master render set of the RoboCore V3 robot for every publication (about an hour on the M1 Pro).
#   tools/render_all.sh            -> renders/raw/*.png, then python3 tools/finish.py
set -e
HERE=${0:A:h}; ROOT=${HERE:h}
B=/Applications/Blender.app/Contents/MacOS/Blender
RAW=$ROOT/renders/raw
mkdir -p $RAW
run() { $B -b --python $HERE/render_v3.py -- "$@" 2>&1 | grep -E "RENDERED|LIFT|Error|Traceback" || true; }
run iso_fl $RAW 4000 128 0 robot                                   # the hero on every event piece
run iso_fr,iso_rl,iso_rr,low_fl,hero $RAW 2400 96 0 robot
run front,back,left,right,top $RAW 2400 96 0 robot                 # orthographic set (one scale per view)
for a in -44 0 40; do FRAME_POSES="-44,0,40" run left $RAW 2000 96 $a "arm${a}"; done
echo ALL DONE
