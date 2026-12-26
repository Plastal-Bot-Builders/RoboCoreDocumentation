import 'dart:io';
import 'dart:ui' as ui;
import 'package:flutter/rendering.dart';
import 'package:flutter/services.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:material_ui/material_ui.dart';
import 'package:shared_preferences/shared_preferences.dart';
import 'package:wheel_leg/main.dart';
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
    if (fonts == null) return;
    for (final font in ['Roboto', 'MaterialIcons']) {
      final loader = FontLoader(font);
      for (final suffix
          in font == 'Roboto'
              ? ['Regular.ttf', 'Bold.ttf', 'Medium.ttf']
              : ['Regular.otf']) {
        loader.addFont(
          Future.value(
            ByteData.sublistView(
              File('$fonts/$font-$suffix').readAsBytesSync(),
            ),
          ),
        );
      }
      await loader.load();
    }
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

  for (final size in [
    const Size(390, 844),
    const Size(844, 390),
    const Size(320, 568),
    const Size(568, 320),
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
          for (final path in ['assets/robot.png', 'assets/gear.png']) {
            await precacheImage(
              AssetImage(path),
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
        if (pad.hitTestable().evaluate().isEmpty) {
          await tester.ensureVisible(pad);
        }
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
