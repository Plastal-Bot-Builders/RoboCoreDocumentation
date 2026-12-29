# Simulation model of the current wheel-legged robot (v4)

This folder contains the newest simulation model of the RoboCore wheel-legged robot. It follows version 91 of the CAD model, which has the open lattice frame, the side plates on screws, the two-part wheels and the stiffer legs.

## Files

| File | Content |
| --- | --- |
| [`robocore_wheel_leg_v4.urdf`](robocore_wheel_leg_v4.urdf) | The robot in URDF, a standard format that describes the parts, the joints and the weights |
| [`robocore_wheel_leg_v4_scene.xml`](robocore_wheel_leg_v4_scene.xml) | The same robot for the MuJoCo physics simulator, with a floor, motors, servos and sensors |
| [`balance_lqr.txt`](balance_lqr.txt) | The gains of the reference balance controller |
| [`meshes/`](meshes/) | The shape of each moving part |

![The model standing at its normal height in the simulator](sim_stand.png)

## Comparison with the previous model

The names, the joints, the motors and the sensors are the same as in the previous model, v3. A program written for v3 therefore also runs with v4.

| Property, with the legs level | v3 | v4 |
| --- | --- | --- |
| Weight of the robot | 521 g | 595 g |
| Height of the balance point above the axle | 65.6 mm | 62.1 mm |
| Distance of the balance point ahead of the axle | 2.9 mm | 1.8 mm |
| Distance between the wheels | 163.6 mm | 173.0 mm |

The weights are calculated. Those of the printed parts come from the slicer, which is the program that prepares a part for printing, and those of the bought parts come from suppliers' data.

## Results of the simulated checks

The checks use the reference controller in this folder, and the [build log](../build_log_v4.txt) contains the complete results.

| Check | Result in simulation |
| --- | --- |
| Pushes of 0.5 to 2.5 N, each lasting 0.1 s | The robot remains upright after every push. |
| Change of height while balancing, from the lowest to the highest position | The robot remains upright, and the body tilts by at most 7.5°. |
| Largest load on a leg servo while holding the body | The load is 0.106 N·m, and the limit in the model is 0.20 N·m. |
| Parking on the tail skid | The robot comes to rest with its body tilted back by about 24°. |

## Running the model

The viewer in the folder above opens the model and drives it with the keyboard. It requires [uv](https://docs.astral.sh/uv/), which downloads Python and the simulator automatically. Run these commands in `mechanical/balance_bot/urdf`.

```bash
uv run --no-project --python 3.12 --with mujoco --with numpy mjpython view.py --v4
```

The next command runs the same model without a window and prints the measurements of each check.

```bash
uv run --no-project --python 3.12 --with mujoco --with numpy python view.py --v4 --test
```

The script [`build_urdf_v4.py`](../build_urdf_v4.py) shows how the model was built. It reads exports from the CAD model that are not part of this repository, so it is included for reference only.
