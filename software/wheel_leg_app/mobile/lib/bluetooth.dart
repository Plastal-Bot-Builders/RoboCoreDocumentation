import 'dart:async';
import 'dart:convert';
import 'dart:typed_data';

import 'package:crypto/crypto.dart';
import 'package:universal_ble/universal_ble.dart';

import 'board.dart';

const robotService = 'b292d900-7bf1-4d1d-b136-c2e46979b636';
const authId = 'b292d901-7bf1-4d1d-b136-c2e46979b636';
const commandId = 'b292d902-7bf1-4d1d-b136-c2e46979b636';
const replyId = 'b292d903-7bf1-4d1d-b136-c2e46979b636';

typedef NearbyRobot = ({String id, String name, int? rssi});

class BleProblem implements Exception {
  const BleProblem(this.message);
  final String message;
}

// Keep the platform API at the boundary so protocol tests can replace just
// the radio, including asynchronous connection and notification callbacks.
class BleRadio {
  const BleRadio();
  Future<void> prepare() async {
    try {
      await UniversalBle.requestPermissions();
    } on Exception {
      throw const BleProblem(
        'Allow Bluetooth access in phone settings and scan again.',
      );
    }
    if (await UniversalBle.getBluetoothAvailabilityState() !=
        AvailabilityState.poweredOn) {
      throw const BleProblem('Turn on Bluetooth and try again.');
    }
  }

  Stream<NearbyRobot> get devices => UniversalBle.scanStream
      .where((d) => d.services.contains(robotService) && d.connectable != false)
      .map(
        (d) => (
          id: d.deviceId,
          name: d.name?.isNotEmpty == true ? d.name! : 'RoboCore',
          rssi: d.rssi,
        ),
      );
  Future<void> scan() => UniversalBle.startScan(
    scanFilter: ScanFilter(withServices: [robotService]),
  );
  Future<void> stopScan() => UniversalBle.stopScan();
  Future<void> connect(String id) =>
      UniversalBle.connect(id, timeout: const Duration(seconds: 8));
  Future<void> disconnect(String id) =>
      UniversalBle.disconnect(id, timeout: const Duration(seconds: 2));
  Stream<bool> connection(String id) => UniversalBle.connectionStream(id);
  Stream<Uint8List> notifications(String id) =>
      UniversalBle.characteristicValueStream(
        id,
        replyId,
        serviceId: robotService,
      );

  Future<void> discover(String id) async {
    final services = await UniversalBle.discoverServices(id);
    if (!services.any(
      (s) =>
          s.uuid == robotService &&
          s.characteristics.map((c) => c.uuid).toSet().containsAll([
            authId,
            commandId,
            replyId,
          ]),
    )) {
      throw const BleProblem(
        'This device needs RoboCore BLE firmware 1.17 or later.',
      );
    }
  }

  Future<int> mtu(String id) => UniversalBle.requestMtu(id, 247);
  Future<void> subscribe(String id) =>
      UniversalBle.subscribeNotifications(id, robotService, replyId);
  Future<Uint8List> readAuth(String id) =>
      UniversalBle.read(id, robotService, authId);
  Future<void> write(String id, String characteristic, Uint8List bytes) =>
      UniversalBle.write(
        id,
        robotService,
        characteristic,
        bytes,
        timeout: const Duration(seconds: 2),
      );
}

/// One notification contains [sequence, part | final-bit, ...UTF-8 bytes].
/// Lose one part and the whole message is ignored, including its timestamp.
class BleFrames {
  int _frame = -1, _part = 0;
  final _bytes = BytesBuilder(copy: true);
  Json? add(Uint8List packet) {
    if (packet.length < 3) return null;
    final part = packet[1] & 127;
    if (part == 0) {
      _frame = packet[0];
      _part = 0;
      _bytes.clear();
    }
    if (packet[0] != _frame ||
        part != _part ||
        _bytes.length + packet.length - 2 > 768) {
      _frame = -1;
      _bytes.clear();
      return null;
    }
    _part++;
    _bytes.add(Uint8List.sublistView(packet, 2));
    if (packet[1] & 128 == 0) return null;
    _frame = -1;
    try {
      final value = jsonDecode(utf8.decode(_bytes.takeBytes()));
      return value is Json ? value : null;
    } on FormatException {
      return null;
    }
  }
}

class BleLink {
  BleLink(this.radio, this.device, this.receive, this.lost);
  final BleRadio radio;
  final String device;
  final void Function(Json) receive;
  final void Function() lost;
  final _frames = BleFrames();
  final _watch = Stopwatch()..start();
  StreamSubscription<bool>? _state;
  StreamSubscription<Uint8List>? _data;
  bool _closed = false, _authenticated = false;
  Future<void>? _draining;
  final _pending = <String, ({String line, int at})>{};

  Future<void> open(String key) async {
    await radio.connect(device);
    if (_closed) return;
    _state = radio.connection(device).listen((up) {
      if (!up) _failed();
    }, onError: (_) => _failed());
    await radio.discover(device);
    if (_closed) return;
    if (await radio.mtu(device) < 100) {
      throw const BleProblem('Bluetooth packet size is too small. Use Wi-Fi.');
    }
    if (_closed) return;
    _data = radio.notifications(device).listen((bytes) {
      if (_closed || !_authenticated) return;
      final msg = _frames.add(bytes);
      if (msg != null) receive(msg);
    }, onError: (_) => _failed());
    await radio.subscribe(device);
    if (_closed) return;
    final challenge = await radio.readAuth(device);
    if (_closed) return;
    if (challenge.length != 16) {
      throw const BleProblem(
        'Invalid robot challenge. Reconnect to the board.',
      );
    }
    final proof = Hmac(sha256, utf8.encode(key)).convert(challenge);
    await radio.write(device, authId, Uint8List.fromList(proof.bytes));
    if (_closed) return;
    final status = await radio.readAuth(device);
    if (status.length != 1 || status.first != 1) {
      throw BleProblem(
        status.length == 1 && status.first == 2
            ? 'Another controller is connected.'
            : 'Check the robot password.',
      );
    }
    _authenticated = true;
  }

  // Only one acknowledged write in flight. New stick and actuator values
  // supersede queued values, and STOP discards all unsent motion.
  void send(String line) {
    if (_closed || !_authenticated) return;
    if (line == 'stop') _pending.clear();
    final parts = line.split(' ');
    final key = const ['motor', 'servo'].contains(parts.first)
        ? '${parts.first} ${parts[1]}'
        : parts.first;
    _pending[key] = (line: line, at: _watch.elapsedMilliseconds);
    _draining ??= _drain();
  }

  Future<void> _drain() async {
    try {
      while (_pending.isNotEmpty) {
        final cmd = _pending.remove(_pending.keys.first)!;
        if (cmd.line != 'stop' && _watch.elapsedMilliseconds - cmd.at > 250) {
          _failed();
          return;
        }
        await radio
            .write(device, commandId, utf8.encode(cmd.line))
            .timeout(const Duration(milliseconds: 450));
      }
    } on Exception {
      _failed();
    } finally {
      _draining = null;
    }
  }

  void _failed() {
    if (!_closed) lost();
  }

  Future<void> close() async {
    if (_closed) return;
    _closed = true;
    // A disconnect must not cancel an explicit STOP behind an in-flight
    // write. Each write has a timeout, and no other queued commands survive.
    _pending.removeWhere((key, _) => key != 'stop');
    unawaited(_state?.cancel());
    unawaited(_data?.cancel());
    if (_pending.isNotEmpty) await _draining;
    try {
      await radio.disconnect(device);
    } on Exception {
      /* Already out of range. */
    }
  }
}
