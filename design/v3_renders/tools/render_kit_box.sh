#!/bin/zsh
# Kit pictures (single parts in colour) and the V3 box (closed / open) for the website and the event pieces.
HERE=${0:A:h}; ROOT=${HERE:h}; B=/Applications/Blender.app/Contents/MacOS/Blender; RAW=$ROOT/renders/raw
part() { ONLY="$2" ONLY_MAT="$3" $B -b --python $HERE/render_v3.py -- iso_fl $RAW 1600 96 0 "$1" 2>&1 | grep -E "RENDERED|ONLY|Error|Traceback" || true; }
part kit-printed '' '^PETG'
part kit-battery '^Battery cells' ''
part kit-wheel '^Wheel \(3\):7|^Tyre \(2\):7' ''
part kit-vwheel '^V-slot wheel POM 24 mm with 2 x 625ZZ \(bought\):5' ''
BOXDIR=/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot/packaging/out_v3
EV=/Users/fred/RoboCoreProjects/RoboCore_Event_Branding/3d/render_views.py
BOX_DIR=$BOXDIR $B -b --python $EV -- box_closed iso_fl,iso_fr,front,top $RAW 3000 128 2>&1 | grep -E "RENDERED|Error|Traceback" || true
BOX_DIR=$BOXDIR $B -b --python $EV -- box_open iso_fl,iso_fr $RAW 3000 128 2>&1 | grep -E "RENDERED|Error|Traceback" || true
echo KIT BOX DONE
