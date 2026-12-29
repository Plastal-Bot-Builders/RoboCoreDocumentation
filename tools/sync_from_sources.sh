#!/bin/zsh
# Copy the working sources of every RoboCore department into this repo, ready to commit.
#   tools/sync_from_sources.sh          dry run: list what would change
#   tools/sync_from_sources.sh --apply  copy for real
# Sources stay where the chats work on them; this repo is the clean, shareable copy.
# Nothing is deleted here: files removed at the source must be removed by hand (git rm).
set -e
REPO=${0:A:h:h}
GYP=$HOME/Projects/Gypul_The_Balancing_Robot
V2=$GYP/PCB-Design/RoboCoreDesign/RoboCore_V2
RCP=$HOME/RoboCoreProjects
DRY=(-n)
[[ $1 == --apply ]] && DRY=()
EXCL=(--exclude .DS_Store --exclude '*-backups/' --exclude .history/ --exclude fp-info-cache --exclude '_autosave-*'
      --exclude '*.lck' --exclude '*.kicad_prl' --exclude '*.bak' --exclude '*.bak[0-9]' --exclude '~*' --exclude __pycache__/
      --exclude '*.pyc' --exclude node_modules/ --exclude '*.log' --exclude .cache/ --exclude '*.blend1'
      --exclude '*.rev5' --exclude '*.rev5stand' --exclude '*.rev6nose' --exclude '*.rev5work' --exclude out_tuckend/ --exclude out_before_copperbelt/)
sync() {   # sync SRC/ DST/ [extra rsync args]
  local src=$1 dst=$2; shift 2
  [[ -e $src ]] || { echo "skip (missing): $src"; return }
  mkdir -p $REPO/$dst
  echo "== $dst  <-  $src"
  rsync -rlt --checksum --itemize-changes ${DRY[@]} ${EXCL[@]} "$@" $src $REPO/$dst | grep -v '/$' || true
}
refresh() {   # refresh SRC/ DST/ [paths to leave alone]: update only the files that git already tracks in DST, never add one
  local src=$1 dst=$2 f; shift 2
  [[ -d $src ]] || { echo "skip (missing): $src"; return }
  echo "== $dst  <-  $src  (published files only)"
  git -C $REPO/$dst -c core.quotePath=false ls-files -- . ":(exclude)"${^@} |
    while IFS= read -r f; do if [[ -f $src$f ]]; then print -r -- $f; fi; done |
    rsync -rlt --checksum --itemize-changes ${DRY[@]} --files-from=- $src $REPO/$dst | grep -v '/$' || true
}
# hardware: V2 controller (KiCad project, fab files, libraries, tools, reference), sensor boards
for f in RoboCore_V2.kicad_pcb RoboCore_V2.kicad_pro RoboCore_V2.kicad_sch io.kicad_sch mcu.kicad_sch motors.kicad_sch power.kicad_sch fp-lib-table sym-lib-table; do
  sync $V2/$f hardware/controller_v2/
done
# EO Robotics work (Obward arm encoder + joint driver) shares the V2 tools and footprint library: keep it out.
# build_sensor.py and make_parts.py only gained EO entries since 2026-10; re-include them when RoboCore changes them.
EO=(--exclude 'spec_joint*.py' --exclude spec_encoder.py --exclude build_sensor.py --exclude make_parts.py
    --exclude 'SolderWire_*' --exclude 'TestPads_*')
for d in fab lib tools technicalreference; do sync $V2/$d/ hardware/controller_v2/$d/ ${EO[@]}; done
sync $V2/sensors/ hardware/sensors/
# docs: specs, costing, component lists, errata, checks, photos, posters (PDF + README only), progress, hand-offs
sync $V2/docs/ docs/ --exclude renders/ --exclude 'posters/src*/' --exclude posters/preview/ --exclude 'posters/*.html' --exclude 'Handoff_*' --exclude 'Task_PCB_*' --exclude board_tests/v2_board_tests_page.html
# mechanical: the robot (Fusion generator, print files, renders, packaging, cardboard)
sync $V2/mech/robot/ mechanical/robot_v2/
# software: firmware, IDE design (Figma plugins, app icon, specs), system architecture
sync $GYP/Firmware/motion/ software/firmware/motion/
sync $RCP/RoboCore_IDE_Design/ software/ide_design/
sync $RCP/RoboCore_Architecture/ software/architecture/
# design: event branding (Figma plugin, scripts, review previews; not the 3D models, raw renders or elevation data)
sync $RCP/RoboCore_Event_Branding/ design/event_branding/ --exclude 3d/renders_raw/ --exclude '3d/*.step' --exclude '3d/*.glb' \
  --exclude topo/dem/ --exclude assets/
# added 2026-12-03 (Fred: push the RoboCore project files that haven't been pushed yet)
# firmware: V2 bring-up program (serial protocol in docs/RoboCore_V2_twin_protocol.md)
sync $V2/firmware/ software/firmware/
# mechanical: V3 flat-pack robot (generator, docs, laser-cut exports; not the per-stage STEP frames, logs or raw renders)
sync $V2/mech/robot_v3/ mechanical/robot_v3/ --exclude renders/ --exclude '*.step' --exclude '*.jsonl'
sync $V2/mech/sensor_housing/ mechanical/sensor_housing/
# mechanical: wheel-leg / balance bot. Its working folder also holds untested parts and working notes, so this only refreshes
# files that are already in this repo. Add a new file by hand (git add), once it has been tested and read through.
# The pages after the folders were edited in this repo for its readers; the sliced rev 3 plates are finished and stay as they are.
refresh $V2/mech/balance_bot/ mechanical/balance_bot/ README.md urdf/README.md urdf/view.py urdf/build_log_v4.txt \
  print/wheel_leg_rev3/PRINT_GUIDE.md print/wheel_leg_rev3/sliced
# design: V3 render pipeline (tools, cards, box rev 2; not raw renders or mesh caches) and the social brand kit
sync $RCP/RoboCore_V3_Renders/ design/v3_renders/ --exclude renders/ --exclude fusion_export/ --exclude '*.npz' --exclude '*.bin'
sync $RCP/RoboCore_Social/brand_kit/ design/brand_kit/
# docs: manuals (drafts + Figma plugin source), build/shopping lists, V3 metal parts, progress tracker
sync $RCP/RoboCore_Docs/ docs/manuals/ --exclude figma-plugin/out/ --exclude assets/
sync $RCP/RoboCore_Build_List/ docs/build_list/ --exclude pdf_build/ --exclude parts_pdf_build/
sync $RCP/RoboCore_V3_Metal_Parts_and_Wheels/ docs/v3_metal_parts/
# software: board twin (web page + firmware, not build output), RoboCore Play app concept
sync $RCP/RoboCore_Board_Twin/ software/board_twin/ --exclude build/ --exclude .pio/
sync $RCP/RoboCore_Play_App/ software/play_app/
# wheel-leg robot phone app (web page + bring-up firmware that serves it): no build output, no Fusion mesh export
sync $RCP/RoboCore_WheelLeg_App/ software/wheel_leg_app/ --exclude dist/ --exclude model_src/
# not synced: community posts (Community_Updates_*), social posts, business cards, grant applications, crowdfunding
# answers, pitch decks (MineTech), pitch and other videos, EO Robotics work
