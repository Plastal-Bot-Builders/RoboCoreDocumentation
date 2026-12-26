import 'package:flutter/foundation.dart' show listEquals;
import 'dart:async';
import 'dart:convert';
import 'dart:typed_data';

import 'package:crypto/crypto.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:material_ui/material_ui.dart';
import 'package:shared_preferences/shared_preferences.dart';
import 'package:wheel_leg/bluetooth.dart';
import 'package:wheel_leg/controller.dart';
import 'package:wheel_leg/main.dart';

const board = (id: '00:11:22:33:44:55', name: 'RoboCore-ABCD', rssi: -55);
const testKey = 'test-fixture';

class TestRadio extends BleRadio {
  final scanEvents = StreamController<NearbyRobot>.broadcast();
  final connectionEvents = StreamController<bool>.broadcast();
  final packets = StreamController<Uint8List>.broadcast();
  final commands = <String>[];
  int number = 0, opens = 0, closes = 0, packetSize = 185;
  bool scanning = false, denied = false, busy = false;
  Completer<void>? block;
  Uint8List? proof;
  Uint8List get nonce =>
      Uint8List.fromList(List.generate(16, (i) => i + opens));
  @override
  Future<void> prepare() async {
    if (denied) throw const BleProblem('Bluetooth access denied');
  }

  @override
  Stream<NearbyRobot> get devices => scanEvents.stream;
  @override
  Future<void> scan() async {
    scanning = true;
    scanEvents.add(board);
  }

  @override
  Future<void> stopScan() async {
    scanning = false;
  }

  @override
  Future<void> connect(String id) async {
    expect(id, board.id);
    opens++;
    proof = null;
  }

  @override
  Future<void> disconnect(String id) async {
    closes++;
  }

  @override
  Stream<bool> connection(String id) => connectionEvents.stream;
  @override
  Stream<Uint8List> notifications(String id) => packets.stream;
  @override
  Future<void> discover(String id) async {}
  @override
  Future<int> mtu(String id) async => packetSize;
  @override
  Future<void> subscribe(String id) async {}
  @override
  Future<Uint8List> readAuth(String id) async {
    if (proof == null) return nonce;
    final valid = Hmac(sha256, utf8.encode(testKey)).convert(nonce).bytes;
    return Uint8List.fromList([
      busy
          ? 2
          : listEquals(valid, proof!)
          ? 1
          : 0,
    ]);
  }

  void send(Map<String, dynamic> m) {
    final frame = ++number;
    final bytes = utf8.encode(jsonEncode(m));
    for (int i = 0; i < bytes.length; i += 20) {
      final end = (i + 20).clamp(0, bytes.length);
      packets.add(
        Uint8List.fromList([
          frame,
          (i ~/ 20) | (end == bytes.length ? 128 : 0),
          ...bytes.sublist(i, end),
        ]),
      );
    }
  }

  void state(String mode) => send({
    'type': 'state',
    't': 100 * number,
    'q': [1, 0, 0, 0],
    'bat': 3.95,
    'enc': [2, 5],
    'mode': mode,
  });
  @override
  Future<void> write(String id, String characteristic, Uint8List bytes) async {
    if (characteristic == authId) {
      proof = bytes;
      return;
    }
    expect(characteristic, commandId);
    final cmd = utf8.decode(bytes);
    commands.add(cmd);
    if (cmd == 'stream on') {
      send({
        'type': 'hello',
        'caps': ['drive', 'own'],
        'cpt': 585,
        'wheels': [
          [2, 0, 0],
          [1, 0, 1],
        ],
        'hips': [
          [2, 1],
          [1, 0],
        ],
        'max': [0.2, 1.2],
      });
      state('idle');
    }
    if (cmd == 'balance on') state('balancing');
    if (cmd == 'stop') state('idle');
    await block?.future;
  }
}

void main() {
  test('BLE discards incomplete, out-of-order and oversized packets', () {
    final f = BleFrames();
    Uint8List part(int n, int i, String text) =>
        Uint8List.fromList([n, i, ...utf8.encode(text)]);
    expect(f.add(part(1, 0, '{"a":')), isNull);
    expect(f.add(part(1, 130, '1}')), isNull);
    expect(f.add(part(2, 0, '{"a":')), isNull);
    expect(f.add(part(3, 129, '1}')), isNull);
    expect(f.add(part(4, 128, '{"a":"${"x" * 800}"}')), isNull);
    expect(f.add(part(5, 128, '{"a":1}')), {'a': 1});
  });
  test(
    'No commands before authentication or on an incompatible link',
    () async {
      for (final mode in ['wrong', 'busy', 'small']) {
        final g = TestRadio()
          ..busy = mode == 'busy'
          ..packetSize = mode == 'small' ? 23 : 185;
        final r = Robot(radio: g);
        r.connectBle(board, mode == 'wrong' ? 'invalid' : testKey);
        await Future<void>.delayed(Duration.zero);
        expect(r.link, Link.offline);
        expect(
          r.problem,
          contains(
            {
              'wrong': 'password',
              'busy': 'controller',
              'small': 'packet',
            }[mode]!,
          ),
        );
        expect(g.commands, isEmpty);
        expect(g.closes, 1);
        r.dispose();
      }
    },
  );
  test(
    'BLE drives, drops queued motion for Stop, reauthenticates and reconnects unarmed',
    () async {
      final g = TestRadio();
      final r = Robot(radio: g);
      addTearDown(r.dispose);
      r.connectBle(board, testKey);
      await Future<void>.delayed(Duration.zero);
      expect(r.live, true);
      expect(r.transport, 'BLE');
      expect(r.reading!.enc, [5, -2]);
      final first = g.proof;
      expect(first!.length, 32);
      expect(g.commands, ['stream on']);
      r.armed = Setup.floor;
      r.start();
      await Future<void>.delayed(Duration.zero);
      g.block = Completer<void>();
      r.stick(0, 1);
      await Future<void>.delayed(const Duration(milliseconds: 140));
      expect(g.commands.last, startsWith('drive 0.100'));
      r.stick(1, 0);
      await Future<void>.delayed(const Duration(milliseconds: 110));
      r.stop();
      g.block!.complete();
      await Future<void>.delayed(Duration.zero);
      expect(g.commands.last, 'stop');
      expect(g.commands.where((c) => c.startsWith('drive ')).length, 1);
      r.armed = Setup.bench;
      g.connectionEvents.add(false);
      await Future<void>.delayed(const Duration(milliseconds: 520));
      expect(g.opens, 2);
      expect(r.live, true);
      expect(r.armed, isNull);
      expect(g.proof, isNot(equals(first)));
      expect(r.forward, 0);
      expect(r.turn, 0);
      expect(r.messages.join(), isNot(contains(testKey)));
    },
  );
  test('Disconnect preserves a queued STOP and discards motion', () async {
    final g = TestRadio();
    final link = BleLink(g, board.id, (_) {}, () => fail('Unexpected loss'));
    await link.open(testKey);
    g.block = Completer<void>();
    link.send('ping');
    link.send('drive 0.100 0.000 20.0');
    link.send('stop');
    link.send('stream off');
    final closing = link.close();
    expect(g.closes, 0);
    g.block!.complete();
    await closing;
    expect(g.commands, ['ping', 'stop']);
    expect(g.closes, 1);
  });
  testWidgets(
    'BLE picker permits Wi-Fi fallback, scan, select, authenticate and disconnect',
    (tester) async {
      SharedPreferences.setMockInitialValues({});
      final prefs = await SharedPreferences.getInstance();
      final g = TestRadio();
      final r = Robot(radio: g);
      await tester.pumpWidget(RoboCore(prefs, robot: r));
      Future<void> tap(String label) async {
        final target = find.text(label).first;
        if (target.hitTestable().evaluate().isEmpty) {
          await tester.ensureVisible(target);
        }
        await tester.pump();
        await tester.tap(target);
        await tester.pump(const Duration(milliseconds: 100));
        await tester.pump();
      }

      await tap('Wi-Fi');
      expect(find.text('Wi-Fi password'), findsOneWidget);
      await tap('Bluetooth');
      g.denied = true;
      await tap('Scan for robots');
      expect(find.text('Bluetooth access denied'), findsOneWidget);
      g.denied = false;
      await tap('Scan for robots');
      await tap(board.name);
      expect(find.text("Robot password"), findsOneWidget);
      expect(g.scanning, false);
      await tester.enterText(find.byType(TextField), testKey);
      await tap('Connect');
      expect(r.live, true);
      expect(prefs.getKeys(), isEmpty);
      await tap('Disconnect');
      expect(r.live, false);
      await tester.pumpWidget(const SizedBox());
    },
  );
}
