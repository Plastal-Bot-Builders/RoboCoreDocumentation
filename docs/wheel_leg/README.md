# The wheel-legged robot: findings and results

This page presents what we have learned from a small robot that balances on two wheels. We built it to test our own controller board, the RoboCore V2, in a demanding application: if the board responds too late or makes a mistake, the robot falls. The page covers the results on the real robot, the main findings, the mathematics behind the balance, and the results in simulation, including the AI.

The [complete documentation (PDF, 39 pages)](RoboCore_WheelLeg_Documentation.pdf) also describes the mechanics, the electronics, the assembly and the first run.

<p align="center">
  <img src="images/results.png" alt="Results from the robot's own records: a map of a drive from the control app, the shaking of the robot for each version of the program, and its recovery from a hard knock" width="85%">
</p>

## The robot in brief

Each wheel is mounted on a leg, which a small servo is designed to raise and lower. One board performs every task at the same time: it balances the robot, runs the two motors, moves the two servos, provides the control app over its own Wi-Fi network and records data.

| Item | Detail |
| --- | --- |
| Controller | RoboCore V2, our own board with an ESP32-S3 processor |
| Balance calculation | 200 times per second, on the board |
| Size | 181 mm wide and 108 mm long; 168 mm to the top of the board with the legs level |
| Motors and servos | Two geared motors with encoders, and two MG90S servos |
| Battery | Three 18650 cells in parallel, 9 Ah |
| Control | A button on the board, our control app on a phone, a tablet or a computer, or a USB cable |

Balancing is the main function of the robot, and it continues whichever way the robot is controlled.

<p align="center">
  <img src="images/system.png" alt="The whole system: the robot, its controller board, the control app and the USB cable, with the tasks that run on the board" width="85%">
</p>

## Results on the real robot

The figures in this section come from the data that the robot recorded about its own runs, with versions 1.6 to 1.16 of the program and with the first set of legs held level. The outdoor run is the only exception, because its result comes from film.

| Ability | Measured result |
| --- | --- |
| Balancing by itself | The robot stood for more than two minutes in one run. |
| Recovering from a push | In one run the robot was tipped by more than 5° on 25 occasions, by up to about 14°, and recovered each time. A later version of the program recovered from tips of about 19°. |
| Driving a set routine | The robot completed the routine twice and finished 2 to 3 cm from its starting point. Its turns were accurate to within 1° to 4°. |
| Following the control app | In 180 recorded seconds, the robot covered 19.7 m and made 12 full turns, at up to 0.20 m/s. It fell in the last half second. |
| Driving outdoors | The robot drove on smooth tiles for more than 50 seconds and withstood several pushes by hand, until a hard push tipped it over. |
| Shaking while standing | The typical front to back shaking fell from about 48 to 17 degrees per second between versions 1.8 and 1.16. |
| Timing | The longest delay between two balance calculations was 9 milliseconds, measured while the robot was driven from the app. |

<p align="center">
  <img src="images/testing.jpg" alt="Six frames from our films: the first motor test, the first run without a cable, a push by hand, the set routine, driving outdoors and a fall after a hard push" width="85%">
</p>

## Main findings

Most improvements followed from failures that we could measure. The findings below had the greatest effect on the robot.

| Finding | Evidence | Our response |
| --- | --- | --- |
| Gains that work in simulation can be too strong for the real robot. | The first version that stood upright shook eight times per second. | We fitted new gains to the robot's own recorded data. |
| One set of gains is not enough. | Strong gains catch a fall, but they make the robot buzz when it is nearly upright. | The program is gentle near upright, firm after a push, and uses a third set of gains while driving. |
| Friction hides small corrections. | The motors do not turn below about 13% power, and the robot rolled 14 cm to and fro. | The program adds extra power to every small correction and introduces it smoothly. |
| The gears have free play. | Each wheel can turn by about 8° to 9° before its gears engage, according to the recorded data. | The simulated robots now include the free play, and the program is tuned to allow for it. |
| The motors on the body reduce the effect of a lean. | A lean of 1° adds about 0.10 m/s to the speed in every second. The textbook value, without the motors, is 0.17 m/s. | The balance law supplies the lean that the first estimate leaves out. |
| The motors are faster than the first model assumed. | The top speed was measured at 26.1 radians per second, and the model had assumed 18. | The program and the simulated robots use the measured value. |
| A thin printed ring cannot set the clearance of a joint. | The first legs jammed when their screws were tight, and the wheels wobbled when the screws were loose. | The new joints are designed with pairs of bearings and brass inserts. |
| Printed layers are weak across a thin tab. | All the hidden tabs that held the side plates broke. | Four screws now hold each side plate. |

<p align="center">
  <img src="images/balance.png" alt="The four steps of the balance calculation, and the recorded shaking of the robot with versions 1.8 and 1.16 of the program" width="49%">
  <img src="images/stiffer_leg.png" alt="The stiffer leg separated into its parts, and its joints before and after the change" width="49%">
</p>

## The mathematics behind the balance

The program is a control loop. It measures the state of the robot, compares it with the wanted state and corrects the difference, 200 times per second.

<p align="center">
  <img src="images/control_loop.png" alt="The control loop that keeps the robot upright, with graphs of three of its equations" width="85%">
</p>

**Falling.** The robot behaves like an upside down pendulum. If nothing corrects a small lean θ, it grows to 2.7 times its size in every tenth of a second:

```math
\theta(t) = \theta_0 e^{t/T}, \qquad T \approx 0.1 \ \text{s}
```

**Balancing.** The program multiplies four errors by their gains and adds the results. The errors are those of the distance x, the lean θ, the speed v and the tipping rate. The result u is the torque of both wheels together. This method is called state feedback:

```math
u = -\left[ k_0 (x - x_{\text{ref}}) + k_1 (\theta - \theta_{\text{ref}}) + k_2 (v - v_{\text{ref}}) + k_3 \dot{\theta} \right]
```

**Choosing the gains.** The factor f rises from 0 to 1 as the lean grows from about 1° to about 6°, so the gains change gradually from calm to firm:

```math
k = k_{\text{calm}} + f (k_{\text{firm}} - k_{\text{calm}}), \qquad 0 \leq f \leq 1
```

| Set of gains | When it is used | k₀ | k₁ | k₂ | k₃ |
| --- | --- | --- | --- | --- | --- |
| Calm | The robot stands nearly upright | −0.279 | −0.352 | −0.326 | −0.0224 |
| Firm | The robot leans, or has just been pushed | −0.360 | −0.703 | −0.393 | −0.0438 |
| Driving | The robot is driven from the app | −0.244 | −0.501 | −0.327 | −0.0230 |

**Driving.** The robot gains speed for as long as it leans. While the motors drive the wheels forward, they also press the body backwards, so the acceleration a is only about 0.6 times the textbook value. The symbol g is the acceleration caused by gravity:

```math
a \approx 0.6 g \theta
```

The fitted gains were confirmed by tests on the real robot and not by a mathematical proof.

<p align="center">
  <img src="images/driving.png" alt="How the robot leans to set off and to stop, with the speed and the lean recorded on the real robot" width="85%">
</p>

## Results in simulation

We compile the board's own program on a computer, where it controls simulated robots that differ in motor strength, delay, free play in the gears and balance point. Version 1.16 passed all of the tests below.

| Test | Result |
| --- | --- |
| Three pushes for each robot, of up to 138° per second | 216 of 216 remained upright |
| Set routine | 40 of 40 finished upright |
| Rough driving, a lost connection and stopping | 33 of 33 remained upright |
| Driving in the style of the recorded drive | 42 of 42 remained upright |
| Moving the legs while balancing | 84 of 84 finished upright |

A second simulation is made directly from the design files of the robot. We use it to check changes to the design and to train the AI.

<p align="center">
  <img src="images/simulation.png" alt="The simulated robot in four positions, how its legs are described, and how far it leaned after four pushes" width="85%">
</p>

## AI: learning to balance through practice

We also trained a small neural network, a program that improves through practice, to balance and drive the robot. All of the training and every test in this section took place in simulation. The real robot balances with the program described above.

We built seven simulated robots that match the recorded data of the real one. In each test, every robot was started 20 times:

| Test on the seven matched robots | First network | Second network |
| --- | --- | --- |
| Standing for 6 seconds | 0 of 140 fell | 0 of 140 fell |
| Push of 1 N | 1 of 140 fell | 0 of 140 fell |
| Driving at 0.20 m/s and then stopping | 18 of 140 fell | 0 of 140 fell |
| Turning on the spot | 0 of 140 fell | 0 of 140 fell |
| Shaking while standing | 149° per second | 18° per second |

The tests led to three conclusions:

- **The second network stands more calmly than our own program.** It shook at about 18° per second, while our program shakes at about 34° per second on the same robots. It also completed 1,400 new tests without a fall.
- **It shakes too much when it drives.** Our goal is at most 21° per second while the robot moves. The network reaches 44° per second when driving and 38° when turning. Our own program also exceeds the goal, with 39° and 31°.
- **The main cause is the free play in the wheel gears.** When we removed the free play and changed nothing else, the shaking while driving fell to 2° per second. All seven robots met the goal with up to about 3° of free play.

The limit of the second network is a push of about 2.5 N that lasts a tenth of a second. With pushes of up to 2 N, none of 112 robots fell. At 2.5 N, 4 of 56 fell, and at 3 N, 41 of 56 fell.

<p align="center">
  <img src="images/ai.png" alt="How the AI is trained, how much it shakes compared with our own program, and how the free play in the gears affects the shaking" width="85%">
</p>

## Where to find the files

| Files | Location in this repository |
| --- | --- |
| Complete documentation | [`docs/wheel_leg/RoboCore_WheelLeg_Documentation.pdf`](RoboCore_WheelLeg_Documentation.pdf) |
| Firmware, control app and app tests | [`software/wheel_leg_app/`](../../software/wheel_leg_app/) |
| Circuit board: KiCad project, parts list and Gerbers | [`hardware/controller_v2/`](../../hardware/controller_v2/) |
| Current print files for the body and the wheels | [`mechanical/balance_bot/print/wheel_leg_v91_body_and_wheels/`](../../mechanical/balance_bot/print/wheel_leg_v91_body_and_wheels/) |
| Current robot model for simulation | [`mechanical/balance_bot/urdf/robocore_wheel_leg_v4/`](../../mechanical/balance_bot/urdf/robocore_wheel_leg_v4/) |
| Earlier designs, with their models and print files | [`mechanical/balance_bot/`](../../mechanical/balance_bot/) |

The firmware in this repository is version 1.17, which adds Bluetooth to version 1.16. All the results on this page come from version 1.16 or earlier.

The app also contains a simulated robot, which [runs in any web browser](https://plastal-bot-builders.github.io/RoboCoreDocumentation/wheel-leg/).

## Credits

RoboCore is the work of our team at Plastal-Bot Builders in Zambia. We designed the controller board, and PCBWay manufactured and assembled it. The layout of the legs draws on existing wheel-legged robots, and the drawings, the electronics and the code are our own. We used an AI assistant, Claude, during the design, programming and writing. The pictures are our own photos and drawings made from our design files.
