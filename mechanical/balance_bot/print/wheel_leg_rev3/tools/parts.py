"""Printed parts of the wheel-leg bot rev 3 (Fusion "RoboCore Wheel-Leg Bot v2.1", final state of 2026-11-12:
body with RoboCore bays = R3w, tail skid = R3z, organic legs = R3n).
src   = best mesh for printing (Fusion 'High' refinement where one exists),
check = the final-state export made for the URDF at 17:45 on 12 Nov (low refinement, assembly coordinates), used to prove
        that the high-res file is not stale and to know the part's pose in the robot.
Paths are relative to mech/balance_bot/."""

BB = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/balance_bot/'
U = 'fusion_wl2/urdf_src_r3/'
PARTS = [
    # key, label, src, check, qty, material
    ('body', 'Body frame (RoboCore bays)', 'export/wheel_leg_v2/rev3_to/WL2r3rc_Body_frame_RoboCore_bays.stl', U + 'base_link/Frame__printed_PETG__1.stl', 1, 'PETG'),
    ('tail', 'Tail skid', U + 'base_link/Skid__printed_PETG__1.stl', U + 'base_link/Skid__printed_PETG__1.stl', 1, 'PETG'),
    ('deck', 'Deck', 'export/wheel_leg_v2/rev3/WL2r3_Deck.stl', U + 'base_link/Deck__printed_PETG__1.stl', 1, 'PETG'),
    ('tray', 'Battery tray', 'export/wheel_leg_v2/rev3/WL2r3_Battery_tray.stl', U + 'base_link/Battery_tray__printed_PETG__1.stl', 1, 'PETG'),
    ('crank', 'Crank with horn disc', 'export/wheel_leg_v2/rev3_to/WL2r3to_Crank_x2.stl', U + 'crank_r/Crank__printed_PETG___3__1.stl', 2, 'PETG'),
    ('rocker', 'Rocker', 'export/wheel_leg_v2/rev3_to/WL2r3to_Rocker_x2.stl', U + 'rocker_r/Rocker__printed_PETG___3__1.stl', 2, 'PETG'),
    ('leg_r', 'Leg plate R (with motor box)', 'export/wheel_leg_v2/rev3_to/WL2r3to_Leg_plate_R.stl', U + 'shin_r/Leg_plate_R__printed_PETG__1.stl', 1, 'PETG'),
    ('leg_l', 'Leg plate L (with motor box)', 'export/wheel_leg_v2/rev3_to/WL2r3to_Leg_plate_L.stl', U + 'shin_l/Leg_plate_L__printed_PETG__1.stl', 1, 'PETG'),
    ('wheel', 'Wheel 80', 'export/wheel_leg_v2/rev3/WL2r3_Wheel_80_x2.stl', U + 'wheel_r/Wheel_80__printed_PETG__1.stl', 2, 'PETG'),
    ('tyre', 'Tyre 80 treaded', 'export/wheel_leg_v2/rev3/WL2r3_Tyre_80_TPU_x2.stl', U + 'wheel_r/Tyre_80_treaded__printed_TPU__1.stl', 2, 'TPU'),
]
