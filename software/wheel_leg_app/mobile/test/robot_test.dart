import 'dart:io';
import 'dart:convert';
import 'package:flutter_test/flutter_test.dart';
import 'package:wheel_leg/board.dart';
import 'package:wheel_leg/controller.dart';
import 'package:wheel_leg/simulator.dart';

Future<void> until(bool Function() condition) async {
  for (int i = 0; i < 350; i++) {
    if (condition()) return;
    await Future<void>.delayed(const Duration(milliseconds: 20));
  }
  fail('Condition not met in 7 seconds');
}

void main() {
  test('Default board path, custom ports and private address restriction', () {
    expect(endpoint('192.168.4.1').toString(), 'ws://192.168.4.1:81/twin');
    expect(endpoint('127.0.0.1:8181').port, 8181);
    for (final bad in [
      '8.8.8.8',
      '192.168.1.555',
      '192.168.4.1:70000',
      '1.2.3.4/path',
      'example.org',
    ]) {
      expect(() => endpoint(bad), throwsFormatException);
    }
  });
  test('Simulator balances, drives, parks and recovers after a fall', () {
    final sim = Simulator();
    void advance(int n) {
      for (int i = 0; i < n; i++) {
        sim.frame();
      }
    }

    sim.send('balance on');
    advance(36);
    expect(sim.mode, 'balancing');
    for (int i = 0; i < 24; i++) {
      sim.send('drive 0.2 0.0 20');
      advance(5);
    }
    expect(sim.frame()['vel'], closeTo(.2, .04));
    advance(100);
    expect(sim.frame()['vel'], closeTo(0, .03));
    sim.send('balance off');
    advance(130);
    expect(sim.mode, 'idle');
    sim.send('balance on');
    advance(40);
    sim.send('push 5 280');
    advance(70);
    expect(sim.mode, 'fallen');
    sim.send('balance on');
    advance(40);
    expect(sim.mode, 'balancing');
  });
  test(
    'Simulator stops wheel and servo commands on release and keeps CSV across disconnect',
    () async {
      final r = Robot()..simulate();
      addTearDown(r.dispose);
      expect(r.hold(1, 1), true);
      r.setHip(1, 15);
      r.toggleRecord();
      await until(() => r.reading!.counts[1] > 5);
      r.release();
      expect(r.angles, [null, null]);
      r.disconnect();
      expect(r.recording, false);
      expect(r.rows, isNotEmpty);
      expect(r.rows.first.split(',').length, Reading.columns.split(',').length);
    },
  );
  test('Silent telemetry cancels motion and reconnects without rearming', () async {
    final server = await HttpServer.bind(InternetAddress.loopbackIPv4, 0);
    final sockets = <WebSocket>[];
    final commands = <List<String>>[];
    addTearDown(() async {
      for (final socket in sockets) {
        await socket.close();
      }
      await server.close(force: true);
    });
    server.listen((request) async {
      final socket = await WebSocketTransformer.upgrade(request);
      sockets.add(socket);
      final log = <String>[];
      commands.add(log);
      socket.listen((line) {
        if (line == 'auth test') {
          socket.add('{"type":"wifi-auth","ok":true}');
        } else if (line == 'stream on') {
          socket.add('{"type":"hello","caps":["drive","bench","wiring"]}');
          socket.add(
            '{"type":"state","q":[1,0,0,0],"t":10,"bat":3.9,"enc":[0,0],"mode":"idle"}',
          );
        } else if (line == 'bench on') {
          socket.add(
            '{"type":"state","q":[1,0,0,0],"t":20,"bat":3.9,"enc":[0,0],"mode":"bench"}',
          );
        } else {
          log.add(line as String);
        }
      });
    });
    final r = Robot();
    addTearDown(r.dispose);
    r.connect('127.0.0.1:${server.port}', 'test');
    await until(() => r.live);
    r.armed = Setup.bench;
    r.start(bench: true);
    await until(() => r.canSteer);
    r.stick(0, 1);
    await until(() => commands.first.any((v) => v.startsWith('drive 0.100')));
    await until(() => r.armed == null);
    expect(r.forward, 0);
    expect(commands.first, containsAll(r.local.commands));
    await until(() => sockets.length == 2 && r.live);
    expect(r.armed, isNull);
    expect(r.canTest, false);
    expect(commands.last.any((line) => line.startsWith('drive ')), false);
  });
  for (final own in [false, true]) {
    test(
      'Wi-Fi against repository fake board · ${own ? "1.13" : "1.3"}',
      () async {
        final temp = await ServerSocket.bind('127.0.0.1', 0);
        final port = temp.port;
        await temp.close();
        final child = await Process.start('node', [
          '../tools/fake_board.mjs',
          '$port',
          'testing-only',
          if (own) 'own',
        ]);
        final lines = <String>[];
        child.stdout
            .transform(utf8.decoder)
            .transform(const LineSplitter())
            .listen(lines.add);
        child.stderr.drain<void>();
        addTearDown(() => child.kill());
        await until(() => lines.isNotEmpty);
        final r = Robot();
        addTearDown(r.dispose);
        final address = '127.0.0.1:$port';
        r.connect(address, 'wrong');
        await until(() => r.problem.isNotEmpty);
        expect(r.problem, contains('password'));
        r.connect(address, 'testing-only');
        await until(() => r.live);
        expect(r.own, own);
        expect(r.supports('drive'), own);
        expect(r.hold(0, 1), false);
        if (!own) {
          r.armed = Setup.bench;
          expect(r.hold(0, 1), true);
          await until(() => r.reading!.counts.first > 10);
          r.releaseWheel(0);
          r.start();
          expect(r.mode, 'test');
        } else {
          expect(r.wiring.motor, [2, 1]);
          expect(r.wiring.servo, [2, 1]);
          expect(r.reading!.pitch.abs(), lessThan(.1));
          await until(() => r.reading!.ready);
          r.start();
          expect(r.active, false);
          r.armed = Setup.floor;
          r.start();
          await until(() => r.steerable);
          expect(r.hold(1, 1), false);
          r.speedLimit = .3;
          r.stick(1, 1);
          expect(r.forward, .2);
          expect(r.turn, -1.2);
          await until(
            () => lines.any((v) => v.startsWith('drive 0.200 -1.200')),
          );
          r.foreground(false);
          expect(r.forward, 0);
          expect(r.turn, 0);
          await until(() => lines.last.startsWith('drive 0.000 0.000'));
          r.foreground(true);
          expect(r.canSteer, false);
          r.stop();
          await until(() => r.mode == 'idle');
          expect(lines, contains('stop'));
          expect(
            lines.any((s) => RegExp(r'^(wheels|hips|level) ').hasMatch(s)),
            false,
          );
        }
        r.disconnect();
        expect(r.link, Link.offline);
      },
    );
  }
}
