#!/bin/zsh
# Kit drawings (box floor grid, website): single parts as navy line art, iso front-left.
HERE=${0:A:h}; ROOT=${HERE:h}; B=/Applications/Blender.app/Contents/MacOS/Blender; OUT=$ROOT/renders/lineart
la() { ONLY="$1" $B -b --python $HERE/lineart_v3.py -- iso_fl $OUT 1600 2.0 ${3:-0} "$2" 2>&1 | grep -E "RENDERED|Error|Traceback" || true; }
la '^Stage 18 Frame' part_frame
la '^Stage 11 Battery cradle|^Battery cells' part_cradle
la '^V-slot wheel POM 24 mm with 2 x 625ZZ \(bought\):5' part_vwheel
la '^Stage 10 Lift' part_lift
la '^Stage 18 Rear deck' part_deck
la '^Stage 18 Upper bridge' part_handle
la '^Battery cells' part_cells
la '^Wheel \(3\):7|^Tyre \(2\):7' part_wheel
echo PARTS DONE
