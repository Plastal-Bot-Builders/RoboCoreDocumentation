#!/bin/zsh
# Studio renders of the RoboCore V2 controller in Blender.
#   tools/blender/render_board.sh                 all six shots, full size (~1 h on the M1 Pro; keep the lid open)
#   tools/blender/render_board.sh --pct 25 --samples 64 --shots hero_front     quick test
# Output: docs/renders/blender/<shot>.png (transparent + shadow), <shot>_white.jpg, <shot>_parts.json, contact_sheet.jpg
# and a published copy in ~/RoboCoreProjects/RoboCore/hardware/controller_v2/renders (share.py)
# Our own sensor boards (2026-12-10; designed 2026-10-05, not made), same studio and outputs:
#   tools/blender/render_board.sh --board line_sensor      (or --board ultrasonic; --board must come first)
#   -> docs/renders/blender_<board>/ and ~/RoboCoreProjects/RoboCore/hardware/sensors/<board>/renders
set -e
HERE=${0:A:h}
V2=${HERE:h:h}
BLENDER=/Applications/Blender.app/Contents/MacOS/Blender
KICAD_CLI=/Applications/KiCad.app/Contents/MacOS/kicad-cli
CACHE=$HERE/.cache
BOARD=controller
SENS=$V2/sensors; [[ -d $SENS ]] || SENS=${V2:h}/sensors   # RoboCore_V2/sensors here, hardware/sensors in the docs repo copy
if [[ $1 == --board ]]; then BOARD=$2; shift 2; fi
case $BOARD in
  controller)  PCB=$V2/RoboCore_V2.kicad_pcb; GLB=$CACHE/board.glb; OUT=$V2/docs/renders/blender
               SHARED_DEFAULT=$HOME/RoboCoreProjects/RoboCore/hardware/controller_v2/renders; PREFIX=robocore-controller ;;
  line_sensor) PCB=$SENS/line_sensor/RoboCore_LineSensor.kicad_pcb; GLB=$CACHE/line_sensor.glb; OUT=$V2/docs/renders/blender_line_sensor
               SHARED_DEFAULT=$HOME/RoboCoreProjects/RoboCore/hardware/sensors/line_sensor/renders; PREFIX=robocore-line-sensor ;;
  ultrasonic)  PCB=$SENS/ultrasonic/RoboCore_Ultrasonic.kicad_pcb; GLB=$CACHE/ultrasonic.glb; OUT=$V2/docs/renders/blender_ultrasonic
               SHARED_DEFAULT=$HOME/RoboCoreProjects/RoboCore/hardware/sensors/ultrasonic/renders; PREFIX=robocore-ultrasonic-sensor ;;
  *) echo "unknown board $BOARD (controller, line_sensor, ultrasonic)"; exit 1 ;;
esac
mkdir -p $CACHE $OUT

# 1. board model from KiCad, re-exported when the board file is newer
if [[ ! -f $GLB || $PCB -nt $GLB ]]; then
  echo "exporting ${GLB:t} from KiCad"
  $KICAD_CLI pcb export glb --subst-models --include-tracks --include-pads --include-zones \
    --include-silkscreen --include-soldermask -o $GLB $PCB | grep -v -i fontconfig || true
fi

# 2. render (pass any render_board.py options through, e.g. --shots, --pct, --samples, --out)
$BLENDER -b -P $HERE/render_board.py -- --board $BOARD --glb $GLB --out $OUT --parts "$@" 2>&1 | grep -E "wrote|Error|Traceback" || true

# 3. white copies + contact sheet (Pillow kept in .cache/pylib)
if ! PYTHONPATH=$CACHE/pylib python3 -c "import PIL" 2>/dev/null; then
  python3 -m pip install --quiet --target $CACHE/pylib pillow
fi
PYTHONPATH=$CACHE/pylib python3 $HERE/finish.py $OUT

# 4. publish to the shared RoboCore repo, where the software and design chats pick them up
SHARED=${ROBOCORE_SHARED:-$SHARED_DEFAULT}
if [[ -d ${SHARED:h} ]]; then
  PYTHONPATH=$CACHE/pylib python3 $HERE/share.py $OUT $SHARED $PREFIX
fi
