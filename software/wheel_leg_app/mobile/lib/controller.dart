import 'dart:async';
import 'dart:collection';
import 'dart:convert';
import 'dart:io';
import 'dart:math';
import 'package:flutter/foundation.dart';
import 'board.dart';
import 'bluetooth.dart';
import 'simulator.dart';

enum Link { offline, connecting, streaming, live, retrying }

enum Setup { bench, floor }

class Robot extends ChangeNotifier {
  Robot({Wiring? wiring, this.radio = const BleRadio()})
    : local = wiring ?? Wiring();
  final Wiring local;
  Wiring? _own;
  Wiring get wiring => _own ?? local;
  bool get own => _own != null;
  Simulator? _sim;
  bool get simulated => _sim != null;
  Link link = Link.offline;
  bool get live => link == Link.live;
  Json hello = {};
  bool supports(String name) => hello['caps']?.contains(name) ?? false;
  Reading? reading;
  String get mode => reading?.mode ?? '';
  bool get active =>
      const ['starting', 'balancing', 'parking', 'bench'].contains(mode);
  bool get _fresh => live && _now - _lastState <= 350;
  bool get steerable =>
      _fresh &&
      !stopping &&
      reading?.fault == false &&
      (mode == 'balancing' || mode == 'bench');
  bool get available =>
      _fresh && !active && !stopping && reading?.fault == false;
  bool get canTest => available && (simulated || armed == Setup.bench);
  bool get canSteer =>
      steerable &&
      (simulated || armed == (mode == 'bench' ? Setup.bench : Setup.floor));
  Setup? armed;
  bool stopping = false;
  String problem = '', notice = '';
  final messages = <String>[];
  final rows = <String>[];
  bool recording = false;
  double speedLimit = .1, height = 20;
  double get topSpeed =>
      own ? min(.2, (hello['max']?[0] as num?)?.toDouble() ?? .2) : .3;
  double get topTurn =>
      own ? min(1.2, (hello['max']?[1] as num?)?.toDouble() ?? 1.2) : 2.0;
  int wheelPower = 40;
  final _clock = Stopwatch()..start();
  int get _now => _sim?.t ?? _clock.elapsedMilliseconds;
  int session = 0,
      _lastState = 0,
      _lastDrive = 0,
      _lastPing = 0,
      _asked = 0,
      _epoch = 0,
      _tries = 0;
  final BleRadio radio;
  BleLink? _ble;
  NearbyRobot? _device;
  bool get bluetooth => _device != null;
  String get transport => simulated
      ? 'Sim'
      : bluetooth
      ? 'BLE'
      : 'Wi-Fi';
  String? get deviceName => _device?.name;
  WebSocket? _socket;
  Uri? _address;
  String _key = '';
  Timer? _loop, _timeout, _retry;
  bool _authenticated = false, _foreground = true;
  final _held = <int, int>{};
  final _sent = [0, 0], _zero = [0, 0], _hipSent = [0, 0];
  final angles = <double?>[null, null], targets = <double?>[null, null];
  int moves = 0, total = 0;
  bool _up = false;
  double forward = 0, turn = 0;
  final history = Queue<Reading>();
  final _recent = Queue<Reading>();
  final _stamps = Queue<int>();
  int get hz => _stamps.length;
  final path = Queue<Point<double>>();
  double heading = 0;
  Point<double> position = const Point(0, 0);
  void clearPath() {
    heading = 0;
    position = const Point(0, 0);
    path.clear();
  }

  void clearMessages() {
    messages.clear();
    notifyListeners();
  }

  void _log(String text, {bool alert = false}) {
    messages.insert(
      0,
      '${DateTime.now().toString().substring(11, 19)}   $text',
    );
    if (messages.length > 200) messages.removeLast();
    if (alert) notice = text;
  }

  void simulate() {
    disconnect();
    _sim = Simulator();
    speedLimit = .2;
    hello = Simulator.hello;
    _receive(_sim!.frame());
    _run();
  }

  void connect(String address, String key) {
    disconnect();
    try {
      _address = endpoint(address);
    } on FormatException catch (e) {
      problem = e.message;
      notifyListeners();
      return;
    }
    if (key.isEmpty ||
        utf8.encode(key).length > 74 ||
        key.contains(RegExp(r'[\r\n\x00]'))) {
      problem = 'Enter the robot Wi-Fi password.';
      notifyListeners();
      return;
    }
    _key = key;
    _open();
  }

  void connectBle(NearbyRobot robot, String key) {
    disconnect();
    if (key.isEmpty) {
      problem = 'Enter the robot password.';
      notifyListeners();
      return;
    }
    _device = robot;
    _key = key;
    _open();
  }

  void _beginStream() {
    _authenticated = true;
    link = Link.streaming;
    _timeout?.cancel();
    _timeout = Timer(
      const Duration(seconds: 7),
      () => _lost('No telemetry. Check v2_bringup on the board.'),
    );
    _asked = _now;
    _send('stream on');
    _run();
    notifyListeners();
  }

  void _incoming(Json msg) {
    try {
      if (!live && msg['type'] == 'error') {
        _lost(msg['msg']?.toString() ?? 'Robot unavailable.', retry: false);
        return;
      }
      _receive(msg);
    } on FormatException {
      // Only valid telemetry refreshes the watchdog.
    } on TypeError {
      _lost('Unexpected board data.', retry: false);
    } on RangeError {
      _lost('Incomplete board data.', retry: false);
    } on StateError {
      _lost('Malformed board data.', retry: false);
    }
  }

  Future<void> _open() async {
    final id = ++_epoch;
    link = Link.connecting;
    notifyListeners();
    final device = _device;
    if (device != null) {
      final link = BleLink(
        radio,
        device.id,
        (msg) {
          if (_epoch == id && _authenticated) _incoming(msg);
        },
        () {
          if (_epoch == id) _lost('Bluetooth link lost.');
        },
      );
      _ble = link;
      try {
        await link.open(_key).timeout(const Duration(seconds: 16));
        if (_epoch == id) _beginStream();
      } on BleProblem catch (e) {
        if (_epoch == id) _lost(e.message, retry: false);
      } on Exception {
        if (_epoch == id) {
          _lost(
            'Cannot connect over Bluetooth. Check the board and scan again.',
          );
        }
      }
      return;
    }
    _timeout = Timer(
      const Duration(seconds: 5),
      () => _lost('No reply. Check the robot Wi-Fi network.'),
    );
    try {
      final ws = await WebSocket.connect(
        _address.toString(),
        compression: CompressionOptions.compressionOff,
      );
      if (id != _epoch) {
        await ws.close();
        return;
      }
      _socket = ws;
      void failed() {
        if (id == _epoch) _lost('Robot connection closed.');
      }

      ws.listen(
        (data) {
          if (id != _epoch || data is! String) return;
          try {
            final msg = jsonDecode(data);
            if (msg is! Json) return;
            if (!_authenticated) {
              if (msg['type'] != 'wifi-auth') return;
              if (msg['ok'] != true) {
                _lost(
                  msg['msg']?.toString().contains('session') == true
                      ? 'Another controller is connected.'
                      : 'Check the robot Wi-Fi password.',
                  retry: false,
                );
                return;
              }
              _beginStream();
            } else {
              _incoming(msg);
            }
          } on FormatException {
            // Ignore damaged frames. Only valid telemetry refreshes the watchdog.
          } on TypeError {
            _lost('Unexpected board data.', retry: false);
          } on RangeError {
            _lost('Incomplete board data.', retry: false);
          }
        },
        onDone: failed,
        onError: (_) => failed(),
        cancelOnError: true,
      );
      ws.add('auth $_key');
    } on Exception {
      if (id == _epoch) {
        _lost('Cannot reach the robot. Join RoboCore-XXXX in Wi-Fi settings.');
      }
    }
  }

  void _run() {
    _lastPing = _now;
    _loop = Timer.periodic(const Duration(milliseconds: 20), (_) => _tick());
  }

  void _send(String line) {
    if (simulated) {
      _sim!.send(line);
    } else if (_authenticated) {
      _ble?.send(line);
      _socket?.add(line);
    }
  }

  void _lost(String why, {bool retry = true}) {
    final again = retry && (live || _tries > 0) && _tries < 40;
    _log(why);
    _close();
    problem = why;
    if (again) {
      link = Link.retrying;
      _retry = Timer(Duration(milliseconds: _tries++ == 0 ? 400 : 1200), _open);
    } else {
      _device = null;
      _key = '';
    }
    notifyListeners();
  }

  void disconnect() {
    if (live) {
      release();
      _send('stream off');
      _log(
        own && active
            ? 'Disconnected. Hold the robot and press USER to switch it off.'
            : 'Disconnected',
      );
    }
    _close();
    _device = null;
    _key = '';
    _tries = 0;
    problem = '';
    notifyListeners();
  }

  void _close() {
    _epoch++;
    session++;
    _timeout?.cancel();
    _retry?.cancel();
    _loop?.cancel();
    _ble?.close();
    _ble = null;
    _socket?.close();
    _socket = null;
    _sim = null;
    _authenticated = false;
    link = Link.offline;
    armed = null;
    stopping = false;
    _own = null;
    hello = {};
    reading = null;
    _clearInputs();
    notice = '';
    _zero.fillRange(0, 2, 0);
    _lastDrive = 0;
    history.clear();
    _recent.clear();
    _stamps.clear();
    clearPath();
    recording = false;
    speedLimit = .1;
    height = 20;
  }

  @override
  void dispose() {
    disconnect();
    super.dispose();
  }

  void _receive(Json m) {
    switch (m['type']) {
      case 'hello':
        if (live) return;
        final ownBoard = m['caps']?.contains('own') == true
            ? Wiring.board(m)
            : null;
        hello = m;
        _own = ownBoard;
        speedLimit = min(speedLimit, topSpeed);
      case 'state':
        if (hello.isEmpty) return;
        final next = Reading(m, wiring, _zero, angles);
        final now = _now;
        final old = reading;
        reading = next;
        _lastState = now;
        if (!live) {
          link = Link.live;
          _tries = 0;
          _timeout?.cancel();
          problem = '';
          _log(simulated ? 'Simulator started' : '$transport connected');
          syncWiring();
        }
        if (old?.mode != mode) {
          if (mode == 'fallen' || (old != null && !active)) armed = null;
          _clearInputs();
          if (!active) stopping = false;
          _log(mode == 'fallen' ? 'Robot fell. Motors off.' : 'Mode · $mode');
        }
        if (next.fault && old?.fault != true) {
          release();
          armed = null;
          _log('Motor driver fault', alert: true);
        }
        _stamps.add(now);
        while (now - _stamps.first >= 1000) {
          _stamps.removeFirst();
        }
        if (old != null && next.t < old.t) {
          history.clear();
          _recent.clear();
        }
        _recent.add(next);
        while (next.t - _recent.first.t > 250 || _recent.length > 50) {
          _recent.removeFirst();
        }
        final dt = next.t - _recent.first.t;
        if (dt > 0) {
          for (int i = 0; i < 2; i++) {
            next.rpm[i] =
                (next.enc[i] - _recent.first.enc[i]) *
                60000 /
                dt /
                wiring.counts;
          }
        }
        history.add(next);
        while (next.t - history.first.t > 10000 || history.length > 550) {
          history.removeFirst();
        }
        if (old != null && active) {
          final step = (next.t - old.t).clamp(0, 200) / 1000;
          heading += next.turn * step;
          position += Point(cos(heading), sin(heading)) * (next.speed * step);
          if (path.isEmpty || position.distanceTo(path.last) > .01) {
            path.add(position);
          }
          if (path.length > 1500) path.removeFirst();
        }
        if (recording) {
          rows.add(next.csv);
          if (rows.length >= 30000) toggleRecord();
        }
        if (old?.mode != mode || old?.fault != next.fault) notifyListeners();
      case 'ack':
      case 'event':
      case 'error':
        final bad =
            m['ok'] == false ||
            m['type'] == 'error' ||
            ['fell', 'fault', 'stopped'].contains(m['event']);
        if (bad) {
          // Never retry a rejected drive command in response to its own ack.
          armed = null;
          release();
          stopping = false;
        }
        if (m['cmd'] == 'stop' && m['ok'] == true) {
          stopping = false;
          _log('Stop acknowledged');
        }
        final text = m['msg'] ?? m['event'];
        if (bad || text != null && text != '') {
          _log(
            text == null || text == '' ? 'Command refused' : text.toString(),
            alert: bad,
          );
        }
        if (bad) notifyListeners();
    }
  }

  void syncWiring() {
    if (!live || own || active || !supports('wiring')) return;
    for (final c in wiring.commands) {
      _send(c);
    }
  }

  void _tick() {
    final now = _now;
    if (simulated) _receive(_sim!.frame());
    if (!simulated && now - _lastPing >= 350) {
      _send('ping');
      _lastPing = now;
    }
    if (link == Link.streaming && now - _asked >= 2000) {
      _send('stream on');
      _asked = now;
    }
    if (!live) return;
    if (now - _lastState > 1500) {
      _lost('The robot stopped responding.');
      return;
    }
    if (now - _lastState > 350) {
      if (armed != null) {
        release();
        armed = null;
        notifyListeners();
      }
      return;
    }
    if (_foreground) {
      if (canSteer && now - _lastDrive >= 100) _drive();
      if (canTest) {
        for (final i in _held.keys) {
          if (now - _sent[i] >= 300) _motor(i, _held[i]!);
        }
        _moveLegs(now);
      }
    }
    if (_loop!.tick % 3 == 0) notifyListeners();
  }

  void _drive() {
    _lastDrive = _now;
    _send(
      'drive ${forward.toStringAsFixed(3)} ${turn.toStringAsFixed(3)} ${height.toStringAsFixed(1)}',
    );
  }

  void stick(double x, double y) {
    if (!canSteer || !_foreground || _now - _lastState > 350) return;
    double shape(double v) => v.sign * ((v.abs() - .12) / .88).clamp(0, 1);
    forward = shape(y) * min(speedLimit, topSpeed);
    turn = -shape(x) * topTurn;
    if (forward == 0 && turn == 0) _drive();
  }

  void _clearInputs() {
    _held.clear();
    forward = turn = 0;
    total = 0;
    targets.fillRange(0, 2, null);
    angles.fillRange(0, 2, null);
  }

  void release() {
    for (final i in _held.keys.toList()) {
      releaseWheel(i);
    }
    forward = turn = 0;
    if ((mode == 'balancing' || mode == 'bench') &&
        !stopping &&
        (simulated || armed != null)) {
      _drive();
    }
    if (!active && angles.any((a) => a != null)) {
      for (int i = 0; i < 2; i++) {
        if (angles[i] != null) limp(i);
      }
    }
    _clearInputs();
  }

  void foreground(bool value) {
    _foreground = value;
    if (!value) {
      release();
      armed = null;
    }
    notifyListeners();
  }

  void stop() {
    _clearInputs();
    armed = null;
    if (live) {
      stopping = active;
      _send('stop');
      _log('Stop sent');
      notice = '';
    } else {
      disconnect();
    }
    notifyListeners();
  }

  void start({bool bench = false}) {
    if (!available || !_foreground || !supports(bench ? 'bench' : 'drive')) {
      return;
    }
    if (!simulated && armed != (bench ? Setup.bench : Setup.floor)) return;
    if (!bench && !reading!.ready) return;
    release();
    clearPath();
    height = height.clamp(wiring.low, wiring.high);
    notice = '';
    _send(bench ? 'bench on' : 'balance on');
  }

  void park() {
    if (active) {
      release();
      _send(mode == 'bench' ? 'bench off' : 'balance off');
    }
  }

  void push(double force, {int duration = 100}) {
    if (simulated && mode == 'balancing') _sim!.send('push $force $duration');
  }

  void _motor(int i, int power) {
    _sent[i] = _now;
    _send('motor ${wiring.motor[i]} ${wiring.reverse[i] ? -power : power}');
  }

  bool hold(int i, int sign) {
    if (!canTest || !_foreground || _held.containsKey(i)) return false;
    _held[i] = (sign * wheelPower).clamp(-100, 100);
    _motor(i, _held[i]!);
    return true;
  }

  void releaseWheel(int i) {
    if (_held.remove(i) != null) _motor(i, 0);
  }

  void zero(int i) {
    if (live) _zero[i] = reading!.enc[i];
  }

  void turnWheel(int i) {
    _sim?.send('turnwheel ${wiring.motor[i]}');
  }

  void setHip(int i, double value) {
    if (!canTest || !_foreground) return;
    targets[i] = value.clamp(wiring.low, wiring.high);
    if (angles[i] == null) {
      angles[i] = targets[i];
      _servo(i);
    }
  }

  void _servo(int i) {
    _hipSent[i] = _now;
    _send('servo ${wiring.servo[i]} ${wiring.micros(i, angles[i]!)}');
  }

  void limp(int i) {
    cancelCycle();
    angles[i] = targets[i] = null;
    if (live && !active) _send('servo ${wiring.servo[i]} off');
  }

  void cycle(int count) {
    if (!canTest) return;
    moves = 0;
    total = count.clamp(1, 1000);
    _up = false;
    for (int i = 0; i < 2; i++) {
      setHip(i, wiring.low);
    }
  }

  void cancelCycle() {
    if (total == 0) return;
    total = 0;
    targets.setAll(0, angles);
  }

  void _moveLegs(int now) {
    bool done = true;
    for (int i = 0; i < 2; i++) {
      if (targets[i] == null || angles[i] == targets[i]) continue;
      done = false;
      final elapsed = now - _hipSent[i];
      if (elapsed < 50) continue;
      final step = (total == 0 ? 60 : 25) * min(100, elapsed) / 1000;
      final gap = targets[i]! - angles[i]!;
      angles[i] = gap.abs() <= step ? targets[i] : angles[i]! + gap.sign * step;
      _servo(i);
    }
    if (done && total > 0) {
      if (_up && ++moves >= total) {
        total = 0;
        _log('Cycling finished · $moves moves');
        return;
      }
      _up = !_up;
      targets.fillRange(0, 2, _up ? wiring.high : wiring.low);
    }
  }

  void toggleRecord() {
    if (recording) {
      recording = false;
      _log('Recorded ${rows.length} readings');
    } else if (live) {
      rows.clear();
      recording = true;
      _log('Recording started');
    }
    notifyListeners();
  }

  String get csv => [Reading.columns, ...rows, ''].join('\n');
}
