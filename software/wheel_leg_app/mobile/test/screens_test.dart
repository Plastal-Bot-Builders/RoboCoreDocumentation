import 'dart:io';
import 'dart:ui' as ui;
import 'package:flutter/rendering.dart';
import 'package:flutter/services.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:material_ui/material_ui.dart';
import 'package:shared_preferences/shared_preferences.dart';
import 'package:wheel_leg/main.dart';
import 'package:wheel_leg/drive.dart';
import 'package:wheel_leg/controller.dart';

void main() {
  const boundary = Key('capture');
  final fonts =
      Platform.environment['ROBOCORE_FONT_DIR'] ??
      (const bool.fromEnvironment('CAPTURE')
          ? '${File(Platform.resolvedExecutable).parent.parent.parent.path}/material_fonts'
          : null);
  TestWidgetsFlutterBinding.ensureInitialized();
  setUpAll(() async {
    final symbols = FontLoader('RoboSymbols');
    symbols.addFont(rootBundle.load('fonts/RoboSymbols.ttf'));
    await symbols.load();
    for (final entry in {
      'Barlow': ['Regular', 'SemiBold'],
      'BarlowCondensed': ['Bold'],
    }.entries) {
      final loader = FontLoader(entry.key);
      for (final weight in entry.value) {
        loader.addFont(rootBundle.load('fonts/${entry.key}-$weight.ttf'));
      }
      await loader.load();
    }
    if (fonts == null) return;
    final icons = FontLoader('MaterialIcons');
    icons.addFont(
      Future.value(
        ByteData.sublistView(
          File('$fonts/MaterialIcons-Regular.otf').readAsBytesSync(),
        ),
      ),
    );
    await icons.load();
  });
  Future<void> capture(WidgetTester tester, String name) async {
    if (fonts == null) return;
    await tester.pump(const Duration(milliseconds: 300));
    final render = tester.renderObject<RenderRepaintBoundary>(
      find.byKey(boundary),
    );
    await tester.runAsync(() async {
      final im = await render.toImage(pixelRatio: 2);
      final data = await im.toByteData(format: ui.ImageByteFormat.png);
      await File(
        '/tmp/robocore-$name.png',
      ).writeAsBytes(data!.buffer.asUint8List());
      im.dispose();
    });
  }

  testWidgets('Offline tabs, form recovery and large text on a small phone', (
    tester,
  ) async {
    tester.view.devicePixelRatio = 1;
    tester.view.physicalSize = const Size(320, 568);
    tester.platformDispatcher.textScaleFactorTestValue = 1.5;
    addTearDown(tester.view.resetPhysicalSize);
    addTearDown(tester.view.resetDevicePixelRatio);
    addTearDown(tester.platformDispatcher.clearTextScaleFactorTestValue);
    SharedPreferences.setMockInitialValues({});
    final prefs = await SharedPreferences.getInstance();
    final r = Robot();
    await tester.pumpWidget(RoboCore(prefs, robot: r));
    Future<void> tap(String name) async {
      final target = find.text(name).first;
      if (target.hitTestable().evaluate().isEmpty) {
        await tester.ensureVisible(target);
        await tester.pump();
      }
      await tester.tap(target);
      await tester.pump(const Duration(milliseconds: 250));
      await tester.pump();
      expect(tester.takeException(), isNull);
    }

    await tap('Log');
    expect(find.textContaining('record live readings'), findsOneWidget);
    await tap('Test');
    expect(find.text('Connect for bench tests'), findsOneWidget);
    await tap('Drive');
    expect(find.text('Connect to drive'), findsOneWidget);
    await tap('Wi-Fi');
    await tap('Connect');
    expect(find.text('Enter the Wi-Fi password.'), findsOneWidget);
    await tap('Robot address');
    await tester.enterText(find.byType(TextField).last, 'bad.address');
    await tap('Connect');
    expect(find.textContaining('private IPv4'), findsOneWidget);
    expect(r.live, isFalse);
    await tap('Bluetooth');
    expect(find.textContaining('private IPv4'), findsNothing);
    await tap('Try the simulator');
    await tap('Start balancing');
    await tester.pump(const Duration(seconds: 1));
    expect(r.mode, 'balancing');
    expect(find.text('STOP').hitTestable(), findsOneWidget);
    await tap('STOP');
    await tap('Test');
    await tap('Log');
    await tap('Start recording');
    await tap('Stop recording');
    await tester.pumpWidget(const SizedBox());
  });

  for (final size in [
    const Size(390, 844),
    const Size(844, 390),
    const Size(320, 568),
    const Size(568, 320),
    const Size(768, 1024),
    const Size(1280, 800),
  ]) {
    testWidgets(
      'Phone ${size.width} · connect, drive, cancel, stop, test and log',
      (tester) async {
        tester.view.devicePixelRatio = 1;
        tester.view.physicalSize = size;
        addTearDown(tester.view.resetPhysicalSize);
        addTearDown(tester.view.resetDevicePixelRatio);
        SharedPreferences.setMockInitialValues({});
        final prefs = await SharedPreferences.getInstance();
        final robot = Robot();
        await tester.pumpWidget(
          RepaintBoundary(
            key: boundary,
            child: RoboCore(prefs, robot: robot),
          ),
        );
        await tester.runAsync(() async {
          for (final path in ['assets/robot.png', 'assets/wordmark.png']) {
            await precacheImage(
              path.endsWith('wordmark.png')
                  ? ResizeImage(
                      const AssetImage('assets/wordmark.png'),
                      width: 480,
                    )
                  : AssetImage(path),
              tester.element(find.byType(Home)),
            );
          }
        });
        await tester.pumpAndSettle();
        final name = size.width.round();
        await capture(tester, 'home-$name');
        Future<void> tap(String text) async {
          final target = find.text(text).first;
          if (target.hitTestable().evaluate().isEmpty) {
            await tester.ensureVisible(target);
          }
          await tester.pump();
          await tester.tap(target);
          await tester.pump(const Duration(milliseconds: 100));
          expect(tester.takeException(), isNull);
        }

        await tap('Try the simulator');
        await tap('Start balancing');
        await tester.pump(const Duration(milliseconds: 850));
        expect(robot.mode, 'balancing');
        final pad = find.byKey(const Key('stick'));
        final area = tester.getRect(pad);
        final driveViewport = tester.getRect(find.byType(Drive));
        expect(area.top, greaterThanOrEqualTo(driveViewport.top));
        expect(area.bottom, lessThanOrEqualTo(driveViewport.bottom + .1));
        await tester.pump();
        final centre = tester.getCenter(pad);
        final gesture = await tester.startGesture(centre);
        await gesture.moveBy(const Offset(0, -58));
        await tester.pump(const Duration(milliseconds: 180));
        expect(robot.forward, greaterThan(0));
        expect(tester.getCenter(pad), centre);
        await capture(tester, 'drive-$name');
        await gesture.cancel();
        await tester.pump();
        expect(robot.forward, 0);
        final right = await tester.startGesture(centre + const Offset(50, 0));
        expect(robot.turn, lessThan(0));
        await right.up();
        expect(robot.turn, 0);
        await tap('STOP');
        expect(robot.mode, 'idle');
        await tap('Test');
        await capture(tester, 'test-$name');
        final wheel = find.text('Forward').first;
        await tester.ensureVisible(wheel);
        await tester.pump();
        final hold = await tester.startGesture(tester.getCenter(wheel));
        await tester.pump(const Duration(milliseconds: 650));
        expect(robot.reading!.ma[0], greaterThan(0));
        await hold.cancel();
        await tester.pump(const Duration(milliseconds: 100));
        expect(robot.reading!.ma[0], 0);
        await tap('Log');
        await tap('Start recording');
        await tester.pump(const Duration(milliseconds: 500));
        await tap('Stop recording');
        expect(robot.rows, isNotEmpty);
        await capture(tester, 'log-$name');
        await tap('Robot');
        await tap('Disconnect');
        expect(robot.live, false);
        await tester.pumpWidget(const SizedBox());
      },
    );
  }
}
