// Dart port of web/js/physics.js and simrobot.js. Plant steps are 1 ms,
// with a 100 Hz balance loop and a state frame every 20 ms.
import 'dart:math';
import 'reference.dart';

double _table(double hip, List<double> values) {
  final x = ((hip + 40) / 10).clamp(0.0, 8.0);
  final i = min(7, x.floor());
  return values[i] + (values[i + 1] - values[i]) * (x - i);
}

double heightMm(double hip) => _table(hip, const [
  84.7,
  90,
  96.9,
  104.55,
  112.2,
  119.9,
  127.6,
  134.6,
  141.6,
]);
double _step(double x, double target, double delta) =>
    x + (target - x).clamp(-delta, delta);

class Simulator {
  static const hello = {
    'board': 'RoboCore V2',
    'fw': 'Wheel-Leg simulator',
    'caps': ['drive', 'sim'],
  };
  int t = 0, _born = 0, _lastDrive = 0, _pushEnd = 0;
  String mode = 'idle';
  double _lean = 0, _rate = 0, _v = 0, _turn = 0, _travelErr = 0, _yawErr = 0;
  double _pitch = 0, _before = 0, _force = 0;
  double _speed = 0, _steer = 0, _height = 20, _refSpeed = 0, _refTurn = 0;
  final _hip = [20.0, 20.0],
      _duty = [0.0, 0.0],
      _enc = [0.0, 0.0],
      _current = [0.0, 0.0];
  final _motor = [0.0, 0.0],
      _spin = [0.0, 0.0],
      _until = [0, 0],
      _servo = [0, 0, 0, 0],
      _hand = [0, 0];
  bool _stand = true;
  bool get _driving => mode == 'balancing' || mode == 'parking';

  void _off() {
    for (int i = 0; i < 2; i++) {
      _motor[i] = 0;
      _hand[i] = 0;
      _duty[i] = 0;
    }
    _servo.fillRange(0, 4, 0);
    _pushEnd = 0;
    _speed = _steer = _refSpeed = _refTurn = _v = _turn = _travelErr = _yawErr =
        _lean = _rate = 0;
  }

  void send(String line) {
    final p = line.split(' ');
    switch (p.first) {
      case 'balance':
        if (p.last == 'on') {
          _off();
          _stand = false;
          mode = 'starting';
          _born = t;
          _height = 20;
        } else {
          mode = 'parking';
          _speed = _steer = 0;
          _height = -38;
        }
      case 'stop':
        _off();
        mode = 'idle';
      case 'drive':
        if (mode != 'balancing') return;
        _lastDrive = t;
        _speed = double.parse(p[1]);
        _steer = double.parse(p[2]);
        _height = double.parse(p[3]);
      case 'motor':
        _stand = true;
        final i = int.parse(p[1]) - 1;
        _motor[i] = double.parse(p[2]);
        _until[i] = t + 1000;
      case 'servo':
        _stand = true;
        _servo[int.parse(p[1]) - 1] = int.tryParse(p[2]) ?? 0;
      case 'turnwheel':
        _hand[int.parse(p[1]) - 1] = 1500;
      case 'push':
        _force = double.parse(p[1]);
        _pushEnd = t + int.parse(p[2]);
    }
  }

  void _control() {
    if (t - _lastDrive > 400) _speed = _steer = 0;
    _refSpeed = _step(_refSpeed, _speed, 0.005);
    _refTurn = _step(_refTurn, _steer, 0.05);
    _hip[0] = _hip[1] = _step(_hip[0], _height.clamp(-38, 38), .344);
    _travelErr = (_travelErr + (_v - _refSpeed) * .01).clamp(-.08, .08);
    _yawErr = (_yawErr + (_refTurn - _turn) * .01).clamp(-.5, .5);
    final x = (_hip[0] + 40) / 20, i = x.floor();
    double k(int j) => gains[i][j] + (x - i) * (gains[i + 1][j] - gains[i][j]);
    final u =
        _refSpeed / .72 -
        k(0) * _lean -
        k(1) * _rate -
        k(2) * (_v - _refSpeed) -
        k(3) * _travelErr;
    final turn = (.22 * (_refTurn - _turn) + 1.6 * _yawErr).clamp(-.5, .5);
    _duty[0] = (_duty[0] + (u - turn).clamp(-1, 1)) / 2;
    _duty[1] = (_duty[1] + (u + turn).clamp(-1, 1)) / 2;
  }

  void _advance() {
    const m = .4589, r = .04, half = .0818, rotor = .0006, wheel = .00006393;
    const m11 = (.062 + m) * r * r + wheel + rotor;
    const yawI =
        .0012 + (wheel + rotor) * half * half / (r * r) + .062 * half * half;
    final h = sin(_hip[0] * pi / 180), l = .0745 + .0348 * h;
    final s = sin(_lean), c = cos(_lean), m12 = m * r * l * c - rotor;
    final m22 = .000743 + .000421 * h + .000137 * h * h + m * l * l + rotor;
    final det = m11 * m22 - m12 * m12;
    double rate(int i) => (_v + (i == 0 ? -half : half) * _turn) / r - _rate;
    double torque(int i) => (.14 * (_duty[i] - rate(i) / 18)).clamp(-.2, .2);
    final a = torque(0), b = torque(1), force = t < _pushEnd ? _force : 0;
    final rhs1 = a + b + force * r + m * r * l * s * _rate * _rate;
    final rhs2 = -a - b + force * l * c + m * 9.81 * l * s;
    _v += (m22 * rhs1 - m12 * rhs2) / det * r * .001;
    _rate += (m11 * rhs2 - m12 * rhs1) / det * .001;
    _lean += _rate * .001;
    _turn += (b - a) * half / r / yawI * .001;
    for (int i = 0; i < 2; i++) {
      _enc[i] += (i == 0 ? 1 : -1) * rate(i) * .001 * 585 / (2 * pi);
      _current[i] = 70 + 730 * (_duty[i] - rate(i) / 18).abs();
    }
    _pitch =
        _lean * 180 / pi +
        _table(_hip[0], const [
          5.3,
          1.4,
          -1.1,
          -1.8,
          -2.5,
          -1.65,
          -.8,
          1.05,
          2.9,
        ]);
    if (_pitch <= -28 || _pitch >= 45) {
      _off();
      mode = 'fallen';
    } else if (mode == 'parking' && _hip[0] <= -37.5 && _v.abs() < .03) {
      _off();
      mode = 'idle';
    }
  }

  Map<String, dynamic> frame() {
    _before = _pitch;
    for (int n = 0; n < 20; n++) {
      t++;
      if (_driving) {
        if (t % 10 == 0) _control();
        _advance();
        continue;
      }
      final starting = mode == 'starting';
      if (starting) {
        _pitch = _step(_pitch, -.8, .15);
        if (t - _born >= 700) mode = 'balancing';
      } else {
        final rest = _stand
            ? 0.0
            : _pitch >= 45
            ? _table(_hip[0], const [
                70.2,
                67.2,
                66.8,
                68,
                70.1,
                72.9,
                76.2,
                79.9,
                83.9,
              ])
            : _table(_hip[0], const [
                -26.2,
                -36.1,
                -47,
                -57,
                -63.9,
                -67.5,
                -68.7,
                -68.2,
                -66.7,
              ]);
        _pitch += (rest - _pitch) / 90;
      }
      for (int i = 0; i < 2; i++) {
        if (t >= _until[i]) _motor[i] = 0;
        final lag = _motor[i] * .18 - _spin[i];
        _spin[i] += lag / 80;
        _enc[i] += _spin[i] * .001 * 585 / (2 * pi);
        if (_hand[i] > 0) {
          _enc[i] += 585 / 1500;
          _hand[i]--;
        }
        _current[i] = _motor[i] == 0
            ? 0
            : 60 + 2.2 * _motor[i].abs() + 500 * lag.abs() / 18;
        if (starting) {
          _hip[i] = _step(_hip[i], 20, .2);
        } else if (_servo[i] != 0) {
          _hip[i] = _step(
            _hip[i],
            (_servo[i] - 1500) / (i == 0 ? 11.1 : -11.1),
            .4,
          );
        }
      }
    }
    final angle = _pitch * pi / 180;
    return {
      'type': 'state',
      't': t,
      'mode': mode,
      'vel': _v,
      'yaw_rate': _turn,
      'q': [cos(angle / 2), 0, sin(angle / 2), 0],
      'acc': [-sin(angle), 0, cos(angle)],
      'gyr': [0, (_pitch - _before) * 50, _turn * 180 / pi],
      'bat': 3.95 - .00025 * (_current[0] + _current[1]),
      'temp': 36.5,
      'enc': [for (final e in _enc) e.round()],
      'mot_ma': [for (final m in _current) m.round()],
      'hip': [..._hip],
      'duty': [..._duty],
      'ref': [_refSpeed, _refTurn, _height],
    };
  }
}
