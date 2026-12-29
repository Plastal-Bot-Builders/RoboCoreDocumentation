# Wheel-legged robot: print files for the body and the wheels

This folder contains the current print files for the body and the wheels of the RoboCore wheel-legged robot. They were exported from version 91 of the CAD model, and they replace the matching parts in [`wheel_leg_rev3`](../wheel_leg_rev3/PRINT_GUIDE.md), which is an earlier design. The set does not include the parts of the legs.

The frame is built around a lattice core, with a flat plate on each side and a deck on top. The battery and the servos sit inside, and the controller board is mounted on the deck.

![The parts of the frame and the wheels, each drawn in the position in which it is printed](parts_on_the_printer.png)

## Parts and print settings

Every file in the [`stl`](stl/) folder is already turned to its printing position, and no part needs support material. The settings are for a printer with a 0.4 mm nozzle and 0.2 mm layers. The times and weights come from Bambu Studio, for a Bambu Lab A1 mini and for one piece of each part.

| File | Number | Plastic | Walls | Infill | Time for one | Weight of one |
| --- | --- | --- | --- | --- | --- | --- |
| [Core](stl/RoboCore_WheelLeg_v91_01_Core_x1.stl) | 1 | PLA | 3 | 20% | 134 minutes | 47 g |
| [Side plate, SERVO 1](stl/RoboCore_WheelLeg_v91_02_Side_plate_SERVO_1_x1.stl) | 1 | PLA | 4 | 30% | 48 minutes | 18 g |
| [Side plate, SERVO 2](stl/RoboCore_WheelLeg_v91_03_Side_plate_SERVO_2_x1.stl) | 1 | PLA | 4 | 30% | 48 minutes | 18 g |
| [Deck](stl/RoboCore_WheelLeg_v91_04_Deck_x1.stl) | 1 | PLA | 4 | 30% | 42 minutes | 21 g |
| [Battery tray](stl/RoboCore_WheelLeg_v91_05_Battery_tray_x1.stl) | 1 | PLA | 4 | 30% | 35 minutes | 15 g |
| [Tail skid](stl/RoboCore_WheelLeg_v91_06_Tail_skid_x1.stl) | 1 | PLA | 4 | 30% | 23 minutes | 7 g |
| [Wheel](stl/RoboCore_WheelLeg_v91_07_Wheel_x2.stl) | 2 | PLA | 4 | 30% | 35 minutes | 16 g |
| [Clamp ring](stl/RoboCore_WheelLeg_v91_08_Clamp_ring_x2.stl) | 2 | PLA | 4 | 30% | 9 minutes | 4 g |
| [Tyre](stl/RoboCore_WheelLeg_v91_09_Tyre_TPU_x2.stl) | 2 | TPU | 4 | 100% | 81 minutes | 17 g |

The infill of the PLA parts is gyroid, a curved pattern that is about equally strong in every direction. TPU is a flexible plastic that gives the tyres their grip.

The side plates, the deck, the wheels and the clamp rings have edges that must meet their neighbours closely. For these parts, set the elephant-foot compensation to 0.15 mm, because this setting stops the first layer from spreading.

## Screws and threaded inserts

The parts are joined with metric screws. Most of the screws turn into brass inserts, which are small threaded sleeves pressed into the plastic with a soldering iron at about 190 °C.

| Joint | Screws | Inserts |
| --- | --- | --- |
| Side plates to the core | 8 of M3x10 | 8 of M3, in the core |
| Deck to the core | 4 of M3x10 | 4 of M3, in the core |
| Battery tray to the core | 4 of M3x10 | 4 of M3, in the core |
| Tail skid to the core | 2 of M3x10 | 2 of M3, in the skid |
| Lower pivots of the legs | Supplied with the legs | 2 of M3, in the side plates |
| Servos to the side plates | 4 of M2x6 | 4 of M2, in the side plates |
| Controller board to the deck | 4 of M2x6 | 4 of M2, in the deck |
| Clamp rings to the wheels | 12 of M2x6 | 12 of M2, in the wheels |

The holes for the M3 inserts are 4.0 mm wide, for inserts 5 mm long. The holes for the M2 inserts are 3.2 mm wide, for inserts with an outer diameter of 3.5 mm and a length of 3 mm. A short test print of one hole shows whether a particular make of insert fits well.

## Notes for assembly

- The front of the robot is the end with the USB socket. From behind the robot, SERVO 1 is on the right and SERVO 2 is on the left.
- Fasten the tail skid before the battery tray goes in, because its two screws enter from inside the core. The skid belongs at the USB end.
- The M3 insert for the lower pivot of each leg must stand 0.5 mm above the outer surface of the side plate, because the joint closes against it.
- Stretch each tyre over its wheel first, then fasten the clamp ring, which holds the tyre in place.

The [complete documentation](../../../../docs/wheel_leg/RoboCore_WheelLeg_Documentation.pdf) describes the full assembly in eight steps.
