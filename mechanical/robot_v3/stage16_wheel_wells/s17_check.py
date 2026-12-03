"""Stage 17 checks on in-memory frames: the Stage 16 frame (to re-validate its checks) and the Stage 17 frame.
Usage: uv run --offline --no-project --python 3.12 --with cadquery python -u -I s17_check.py"""
import sys
import cadquery as cq

sys.path.insert(0, '.')
from s16_load import S
import s16_check
import s16_frame
import s17_frame

print('===== Stage 17 frame (in memory)', flush=True)
s16_check.main(s17_frame.build())
