import 'package:flutter/gestures.dart';
import 'dart:convert';
import 'dart:io';
import 'dart:math';
import 'package:material_ui/material_ui.dart';
import 'package:webview_flutter/webview_flutter.dart';
import 'controller.dart';

const navy = Color(0xff1b2a41),
    gold = Color(0xfff2b01e),
    muted = Color(0xff576981),
    red = Color(0xffc81e2b),
    green = Color(0xff167449),
    bg = Color(0xfff1f4f8),
    stage = Color(0xffe4ebf2);
const gap = SizedBox(height: 12);
const title = TextStyle(
  fontSize: 19,
  fontWeight: FontWeight.w800,
  letterSpacing: -.4,
  color: navy,
);
const caption = TextStyle(fontSize: 13, height: 1.4, color: muted);
Widget panel(List<Widget> children, {double padding = 16}) => Container(
  padding: EdgeInsets.all(padding),
  decoration: BoxDecoration(
    color: Colors.white,
    borderRadius: BorderRadius.circular(18),
    border: Border.all(color: const Color(0xffdfe5ec)),
  ),
  child: Material(
    type: MaterialType.transparency,
    child: Column(
      crossAxisAlignment: CrossAxisAlignment.stretch,
      mainAxisSize: MainAxisSize.min,
      children: children,
    ),
  ),
);
Widget heading(String text, IconData icon) => Row(
  children: [
    Icon(icon, color: navy, size: 21),
    const SizedBox(width: 9),
    Expanded(child: Text(text, style: title)),
  ],
);
Widget action(
  String label,
  IconData icon,
  VoidCallback? onTap, {
  bool secondary = false,
  Color? color,
}) {
  final style = FilledButton.styleFrom(
    backgroundColor: color ?? (secondary ? stage : gold),
    foregroundColor: color == null ? navy : Colors.white,
    minimumSize: const Size(0, 48),
    padding: const EdgeInsets.symmetric(horizontal: 14),
    textStyle: const TextStyle(
      fontFamily: 'Roboto',
      fontSize: 15,
      fontWeight: FontWeight.bold,
    ),
    shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(12)),
  );
  return FilledButton.icon(
    onPressed: onTap,
    style: style,
    icon: Icon(icon, size: 20),
    label: Text(label, textAlign: TextAlign.center),
  );
}

Widget facts(Map<String, String> items) => Column(
  children: [
    for (final e in items.entries)
      Padding(
        padding: const EdgeInsets.symmetric(vertical: 4),
        child: Row(
          children: [
            Expanded(child: Text(e.key, style: caption)),
            Flexible(
              flex: 2,
              child: Text(
                e.value,
                textAlign: TextAlign.end,
                style: const TextStyle(fontWeight: FontWeight.w600),
              ),
            ),
          ],
        ),
      ),
  ],
);
Widget metrics(Map<String, String> items) => Row(
  children: [
    for (final e in items.entries)
      Expanded(
        child: Column(
          children: [
            Text(e.key, style: caption.copyWith(fontSize: 12)),
            const SizedBox(height: 2),
            FittedBox(
              child: Text(
                e.value,
                style: title.copyWith(
                  fontSize: 17,
                  fontFeatures: [const FontFeature.tabularFigures()],
                ),
              ),
            ),
          ],
        ),
      ),
  ],
);

Future<void> arm(BuildContext context, Robot robot, Setup setup) async {
  final session = robot.session;
  final floor = setup == Setup.floor;
  final ok = await showDialog<bool>(
    context: context,
    builder: (ctx) => AlertDialog(
      title: Text(floor ? 'Ready to balance?' : 'Ready for bench tests?'),
      content: Text(
        floor
            ? 'Hold the robot upright on a clear floor. Keep supporting it until the light turns green. Hold it again before stopping.'
            : 'Support the robot securely with both wheels clear of the table. Keep fingers and cables away from the wheels and leg joints.',
      ),
      actions: [
        if (robot.active)
          FilledButton(
            style: FilledButton.styleFrom(backgroundColor: red),
            onPressed: () {
              robot.stop();
              Navigator.pop(ctx, false);
            },
            child: const Text('STOP'),
          ),
        TextButton(
          onPressed: () => Navigator.pop(ctx, false),
          child: const Text('Cancel'),
        ),
        FilledButton(
          onPressed: () => Navigator.pop(ctx, true),
          child: const Text('I’m ready'),
        ),
      ],
    ),
  );
  if (context.mounted && ok == true && robot.live && robot.session == session) {
    robot.armed = setup;
    if (!robot.active && floor) {
      ScaffoldMessenger.of(context).showSnackBar(
        const SnackBar(
          content: Text('Press Start balancing again when upright.'),
          duration: Duration(seconds: 2),
        ),
      );
    }
  }
}

// A local WebGL canvas is the only web content. No network, credentials,
// incoming JS channel or board commands are exposed to it.
class ModelView extends StatefulWidget {
  const ModelView(this.robot, {super.key, this.bench = false});
  final Robot robot;
  final bool bench;
  @override
  State<ModelView> createState() => _ModelViewState();
}

class _ModelViewState extends State<ModelView> {
  WebViewController? web;
  bool loaded = false, sending = false;
  String last = '';
  @override
  void initState() {
    super.initState();
    if (Platform.isAndroid || Platform.isIOS) _init();
  }

  Future<void> _init() async {
    try {
      final c = WebViewController();
      await c.setJavaScriptMode(JavaScriptMode.unrestricted);
      await c.setBackgroundColor(stage);
      await c.setNavigationDelegate(
        NavigationDelegate(
          onPageFinished: (_) {
            if (mounted) {
              setState(() => loaded = true);
              _update();
            }
          },
        ),
      );
      if (!mounted) return;
      setState(() => web = c);
      await c.loadFlutterAsset('assets/viewer.html');
    } on Exception {
      if (mounted) setState(() => web = null);
    }
  }

  @override
  void didUpdateWidget(ModelView old) {
    super.didUpdateWidget(old);
    _update();
  }

  Future<void> _update() async {
    if (!loaded || sending || web == null) return;
    final r = widget.robot, s = r.reading;
    final data = jsonEncode({
      'pitch': s?.pitch ?? 0,
      'roll': s?.roll ?? 0,
      'onStand': widget.bench && !r.active,
      'hip': [
        for (int i = 0; i < 2; i++)
          s?.hip[i] ?? r.angles[i] ?? (r.own ? 0 : 20),
      ],
      'wheel': [
        for (int i = 0; i < 2; i++) (s?.enc[i] ?? 0) * 2 * pi / r.wiring.counts,
      ],
      'heading': r.heading,
      'floor': [r.position.x * 1000, r.position.y * 1000, pi / 2],
    });
    if (data == last) return;
    sending = true;
    try {
      await web!.runJavaScript('window.pose($data)');
      last = data;
    } on Exception {
      last = '';
    } finally {
      sending = false;
    }
  }

  @override
  Widget build(BuildContext context) => ClipRRect(
    borderRadius: BorderRadius.circular(16),
    child: ColoredBox(
      color: stage,
      child: Stack(
        fit: StackFit.expand,
        children: [
          Image.asset(
            'assets/robot.png',
            fit: BoxFit.contain,
            semanticLabel: 'RoboCore wheel-leg robot',
          ),
          if (web != null) WebViewWidget(controller: web!),
          if (loaded)
            const Positioned(
              bottom: 8,
              right: 10,
              child: IgnorePointer(
                child: Icon(Icons.threed_rotation, size: 19, color: muted),
              ),
            ),
        ],
      ),
    ),
  );
}

class Stick extends StatefulWidget {
  const Stick(this.robot, {super.key});
  final Robot robot;
  @override
  State<Stick> createState() => _StickState();
}

class _StickState extends State<Stick> {
  int? finger;
  Offset point = Offset.zero;
  @override
  void didUpdateWidget(Stick old) {
    super.didUpdateWidget(old);
    if (!widget.robot.canSteer) {
      finger = null;
      point = Offset.zero;
    }
  }

  void up(PointerEvent event) {
    if (finger != event.pointer) return;
    finger = null;
    setState(() => point = Offset.zero);
    widget.robot.stick(0, 0);
  }

  @override
  Widget build(BuildContext context) => LayoutBuilder(
    builder: (context, size) {
      final d = size.biggest.shortestSide;
      final enabled = widget.robot.canSteer;
      void move(PointerEvent event) {
        if (finger != event.pointer || !enabled) return;
        final p = (event.localPosition - Offset(d / 2, d / 2)) / (d * .34);
        setState(() => point = p / max(1, p.distance));
        widget.robot.stick(point.dx, -point.dy);
      }

      return Center(
        child: Semantics(
          label:
              'Drive stick. Up moves forward, sideways turns. Release to stop.',
          enabled: enabled,
          child: Listener(
            key: const Key('stick'),
            behavior: HitTestBehavior.opaque,
            onPointerDown: (e) {
              if (!enabled || finger != null) return;
              finger = e.pointer;
              move(e);
            },
            onPointerMove: move,
            onPointerUp: up,
            onPointerCancel: up,
            child: SizedBox.square(
              dimension: d,
              // Keep a vertical thumb drag out of the portrait scroll view.
              child: RawGestureDetector(
                gestures: {
                  if (enabled)
                    EagerGestureRecognizer:
                        GestureRecognizerFactoryWithHandlers<
                          EagerGestureRecognizer
                        >(EagerGestureRecognizer.new, (_) {}),
                },
                child: CustomPaint(painter: _Pad(point, enabled)),
              ),
            ),
          ),
        ),
      );
    },
  );
}

class _Pad extends CustomPainter {
  _Pad(this.point, this.enabled);
  final Offset point;
  final bool enabled;
  @override
  void paint(Canvas c, Size size) {
    final d = size.width;
    c.translate(d / 2, d / 2);
    c.scale(d / 200);
    final paint = Paint()..color = enabled ? navy : const Color(0xffdbe3eb);
    c.drawCircle(Offset.zero, 100, paint);
    paint
      ..style = PaintingStyle.stroke
      ..color = enabled ? const Color(0xff566880) : const Color(0xffabbaca);
    c.drawCircle(Offset.zero, 69, paint);
    c.drawCircle(Offset.zero, 39, paint);
    for (int i = 0; i < 4; i++) {
      paint.strokeWidth = 1;
      c.drawLine(const Offset(0, -70), const Offset(0, -28), paint);
      paint
        ..strokeWidth = 3
        ..strokeCap = StrokeCap.round
        ..color = enabled ? Colors.white : muted;
      c.drawPath(
        Path()
          ..moveTo(-6, -81)
          ..lineTo(0, -87)
          ..lineTo(6, -81),
        paint,
      );
      c.rotate(pi / 2);
      paint.color = enabled ? const Color(0xff566880) : const Color(0xffabbaca);
    }
    final p = point * 68;
    paint
      ..style = PaintingStyle.fill
      ..color = Colors.black12;
    c.drawCircle(p + const Offset(0, 3), 30, paint);
    paint.color = enabled ? gold : Colors.white;
    c.drawCircle(p, 29, paint);
    paint
      ..style = PaintingStyle.stroke
      ..strokeWidth = 1.4
      ..color = enabled ? const Color(0xffb77c11) : stage;
    c.drawCircle(p, 21, paint);
    paint
      ..style = PaintingStyle.fill
      ..color = enabled ? navy : muted;
    c.drawCircle(p, 4, paint);
  }

  @override
  bool shouldRepaint(_Pad old) => point != old.point || enabled != old.enabled;
}
