// Generated from web/js/ui_test.js and physics.js by tool/prepare.mjs.
const checks = [
  {
    'id': 'T0',
    'title': 'Free swing',
    'tool': 'limp',
    'how':
        'Assemble one leg (crank, rocker, leg plate, bearings, pins) and leave the servo horn screw out. Lift the leg to the top and let go.',
    'pass': 'It falls to the bottom by itself, with no tight spot.',
  },
  {
    'id': 'T1',
    'title': 'Kitchen-scale push',
    'tool': 'scale',
    'how':
        'Clamp the frame at the bench edge with the wheel on a kitchen scale, links level (0°). Note the scale with the servo off. Then send the leg down and note the reading again.',
    'pass':
        'At 0° the scale shows at least 364 g more than with the servo off. That is twice the 182 g one leg carries when standing.',
  },
  {
    'id': 'T2',
    'title': 'Holding heat',
    'tool': 'hold0',
    'how':
        'Same rig, leg at 0°, pushing about 180 g on the scale for 10 minutes. Watch the current and feel the servo case.',
    'pass':
        'The case is warm but can be held (under about 50 °C), the leg sags less than 1 mm and the current stays steady.',
  },
  {
    'id': 'T3',
    'title': 'Full-robot hold',
    'tool': 'hold0',
    'how':
        'The whole robot on its wheels, body held upright by hand or a strap, both servos at 0° for 10 minutes.',
    'pass':
        'The body drops less than 2 mm. No creaks, and no buzzing from the servos.',
  },
  {
    'id': 'T4',
    'title': 'Drops',
    'tool': 'hold20',
    'how':
        'With the servos holding +20°, drop the robot onto a table from 1 cm, then 2 cm, then 5 cm. Look and listen after each drop.',
    'pass':
        'No whitening or cracks on the leg plate, crank, rocker or horn. The leg comes back to the same angle within 2°. No clicking from the servo gears.',
  },
  {
    'id': 'T5',
    'title': 'Cycling',
    'tool': 'cycle',
    'how':
        'Slow up and down moves over the whole leg travel, carrying the robot’s weight. Hold the robot upright with a strap.',
    'pass':
        'No new play at the pins, the lock nuts are still tight and the servos are not too hot to touch.',
  },
  {
    'id': 'T6',
    'title': 'Power off',
    'tool': '',
    'how': 'While the robot stands, switch the power off.',
    'pass':
        'The legs fold and the robot settles on its tail skid. Nothing touches the deck or the board.',
  },
];
const gains = <List<double>>[
  [
    -5.214900614084136,
    -0.5242880426603139,
    -3.997037825008486,
    -1.9227006722834639,
  ],
  [
    -5.638150145600402,
    -0.5838130482233376,
    -4.038804332501034,
    -1.9686680775251368,
  ],
  [
    -6.090885136955388,
    -0.655190445985575,
    -4.088217156428212,
    -2.0140431451580287,
  ],
  [
    -6.517353103060281,
    -0.729588838621309,
    -4.135816237667935,
    -2.052320986765602,
  ],
  [
    -6.873755517472367,
    -0.7970238800573738,
    -4.175111173249799,
    -2.080826067242241,
  ],
];
