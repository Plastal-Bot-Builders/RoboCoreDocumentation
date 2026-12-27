import 'package:flutter/gestures.dart';
import 'dart:convert';
import 'dart:io';
import 'dart:math';
import 'package:material_ui/material_ui.dart';
import 'package:webview_flutter/webview_flutter.dart';
import 'controller.dart';

const instrument = Color(0xff11233b);
const cream = Color(0xfff7f1e3);
const paleInk = Color(0xffc5d6e9);
const navy = Color(0xff1b2a41),
    gold = Color(0xfff6b821),
    muted = Color(0xff495f77),
    red = Color(0xffbe2231),
    green = Color(0xff14704b),
    bg = Color(0xfff2f5f9),
    stage = Color(0xffe4ebf2),
    line = Color(0xffd3dee9),
    focus = Color(0xff2366ac),
    warningSurface = Color(0xffffedec);
const gap = SizedBox(height: 12);
const gutter = 16.0;
const corners = BorderRadius.all(Radius.circular(12));
const panelCorners = BorderRadius.all(Radius.circular(16));
const title = TextStyle(
  fontFamily: 'BarlowCondensed',
  fontSize: 24,
  height: 1.1,
  fontWeight: FontWeight.w700,
  color: navy,
);
const labelStyle = TextStyle(
  fontFamily: 'Barlow',
  fontSize: 16,
  fontWeight: FontWeight.w600,
  height: 1.25,
  color: navy,
);
const caption = TextStyle(
  fontFamily: 'Barlow',
  fontSize: 15,
  height: 1.32,
  color: muted,
);
const readingStyle = TextStyle(
  fontFamily: 'Barlow',
  fontSize: 18,
  height: 1.25,
  fontWeight: FontWeight.w600,
  color: navy,
  fontFeatures: [FontFeature.tabularFigures()],
);
Widget panel(List<Widget> children, {double padding = gutter}) => Material(
  color: Colors.white,
  elevation: 2,
  shadowColor: const Color(0x25334c6e),
  surfaceTintColor: Colors.transparent,
  shape: const RoundedRectangleBorder(
    borderRadius: panelCorners,
    side: BorderSide(color: line),
  ),
  child: Padding(
    padding: EdgeInsets.all(padding),
    child: Column(
      crossAxisAlignment: CrossAxisAlignment.stretch,
      mainAxisSize: MainAxisSize.min,
      children: children,
    ),
  ),
);
Widget iconTile(IconData icon) => SizedBox.square(
  dimension: 34,
  child: Icon(icon, color: navy, size: 31),
);

Widget heading(String text, IconData icon) => Row(
  children: [
    iconTile(icon),
    const SizedBox(width: 8),
    Expanded(
      child: Semantics(header: true, child: Text(text, style: title)),
    ),
  ],
);

Widget warning(String message) => Semantics(
  liveRegion: true,
  child: Container(
    padding: const EdgeInsets.all(12),
    decoration: const BoxDecoration(
      color: warningSurface,
      borderRadius: corners,
    ),
    child: Row(
      children: [
        const Icon(Icons.error_outline, size: 20, color: red),
        const SizedBox(width: 8),
        Expanded(
          child: Text(message, style: caption.copyWith(color: red)),
        ),
      ],
    ),
  ),
);

Widget action(
  String label,
  IconData icon,
  VoidCallback? onTap, {
  bool secondary = false,
  Color? color,
}) => FilledButton(
  onPressed: onTap,
  style: FilledButton.styleFrom(
    backgroundColor: color ?? (secondary ? stage : gold),
    foregroundColor: color == null ? navy : Colors.white,
    disabledBackgroundColor: bg,
    disabledForegroundColor: muted,
    elevation: secondary ? 0 : 2,
    shadowColor: const Color(0x55202f44),
    side: secondary ? const BorderSide(color: line) : null,
    overlayColor: color == null ? navy : Colors.white,
    minimumSize: const Size(0, 50),
    padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 8),
    textStyle: labelStyle.copyWith(fontSize: 17),
    shape: const RoundedRectangleBorder(borderRadius: corners),
  ),
  child: Row(
    mainAxisSize: MainAxisSize.min,
    children: [
      Icon(icon, size: 22),
      const SizedBox(width: 8),
      Flexible(child: Text(label, textAlign: TextAlign.center)),
    ],
  ),
);

Widget segments<T>({
  required List<T> options,
  required T selected,
  required String Function(T) label,
  required void Function(T) select,
  IconData Function(T)? icon,
  bool Function(T)? enabled,
}) => Container(
  decoration: const BoxDecoration(color: stage, borderRadius: corners),
  padding: const EdgeInsets.all(3),
  child: Row(
    children: [
      for (final value in options)
        Expanded(
          child: Semantics(
            selected: selected == value,
            child: FilledButton(
              style: FilledButton.styleFrom(
                minimumSize: const Size(0, 44),
                tapTargetSize: MaterialTapTargetSize.shrinkWrap,
                padding: const EdgeInsets.symmetric(horizontal: 2, vertical: 8),
                backgroundColor: selected == value ? navy : Colors.transparent,
                foregroundColor: selected == value ? Colors.white : navy,
                disabledForegroundColor: muted.withValues(alpha: .6),
                overlayColor: selected == value ? Colors.white : navy,
                shape: const RoundedRectangleBorder(
                  borderRadius: BorderRadius.all(Radius.circular(9)),
                ),
                textStyle: labelStyle,
              ),
              onPressed: enabled?.call(value) == false
                  ? null
                  : () => select(value),
              child: FittedBox(
                fit: BoxFit.scaleDown,
                child: Row(
                  children: [
                    if (icon != null) ...[
                      Icon(
                        icon(value),
                        size: 20,
                        color: selected == value ? gold : muted,
                      ),
                      const SizedBox(width: 6),
                    ],
                    Text(label(value)),
                  ],
                ),
              ),
            ),
          ),
        ),
    ],
  ),
);

Widget facts(Map<String, String> items) => Column(
  children: [
    for (final e in items.entries)
      Padding(
        padding: const EdgeInsets.symmetric(vertical: 6),
        child: Row(
          children: [
            Expanded(flex: 2, child: Text(e.key, style: caption)),
            Expanded(
              flex: 3,
              child: Text(e.value, textAlign: TextAlign.end, style: labelStyle),
            ),
          ],
        ),
      ),
  ],
);

Widget metrics(Map<String, String> items) => DecoratedBox(
  decoration: const BoxDecoration(
    borderRadius: corners,
    gradient: LinearGradient(colors: [Color(0xff253d59), instrument]),
  ),
  child: Padding(
    padding: const EdgeInsets.symmetric(vertical: 8),
    child: Row(
      children: [
        for (final e in items.entries) ...[
          if (e.key != items.keys.first)
            const SizedBox(
              height: 32,
              child: VerticalDivider(width: 1, color: Color(0xff48607a)),
            ),
          Expanded(
            child: MergeSemantics(
              child: Column(
                children: [
                  Text(
                    e.key,
                    style: caption.copyWith(
                      color: paleInk,
                      fontSize: 14,
                      height: 1.15,
                    ),
                    textAlign: TextAlign.center,
                  ),
                  const SizedBox(height: 2),
                  Padding(
                    padding: const EdgeInsets.symmetric(horizontal: 4),
                    child: FittedBox(
                      fit: BoxFit.scaleDown,
                      child: Text(
                        e.value,
                        style: readingStyle.copyWith(
                          color: Colors.white,
                          fontSize: 20,
                          height: 1.1,
                        ),
                      ),
                    ),
                  ),
                ],
              ),
            ),
          ),
        ],
      ],
    ),
  ),
);

Future<void> arm(BuildContext context, Robot robot, Setup setup) async {
  final session = robot.session;
  final floor = setup == Setup.floor;
  final ok = await showDialog<bool>(
    context: context,
    builder: (ctx) => AlertDialog(
      scrollable: true,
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
    borderRadius: panelCorners,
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
    if (enabled) {
      paint.shader = const RadialGradient(
        colors: [Color(0xff304d70), instrument, navy],
        stops: [0, .76, 1],
      ).createShader(const Rect.fromLTWH(-100, -100, 200, 200));
    }
    c.drawCircle(Offset.zero, 100, paint);
    paint.shader = null;
    paint
      ..style = PaintingStyle.stroke
      ..color = enabled ? const Color(0xff566880) : const Color(0xffabbaca);
    for (var i = 0; i < 48; i++) {
      paint.strokeWidth = i % 3 == 0 ? 1.6 : 1;
      c.drawLine(
        Offset(0, i % 3 == 0 ? -89 : -93),
        const Offset(0, -96),
        paint,
      );
      c.rotate(pi / 24);
    }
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
    if (enabled && p.distance > 2) {
      final theta = atan2(p.dy, p.dx);
      paint
        ..color = gold
        ..strokeWidth = 3;
      c.drawArc(
        const Rect.fromLTWH(-98, -98, 196, 196),
        theta - .28,
        .56,
        false,
        paint,
      );
      paint
        ..color = const Color(0x55f6b821)
        ..strokeWidth = 9;
      c.drawLine(Offset.zero, p, paint);
    }
    paint
      ..style = PaintingStyle.fill
      ..color = const Color(0x331b2a41);
    c.drawCircle(p + const Offset(0, 3), 30, paint);
    paint.color = enabled ? gold : Colors.white;
    if (enabled) {
      paint.shader = const LinearGradient(
        begin: Alignment.topCenter,
        end: Alignment.bottomCenter,
        colors: [Color(0xffffdf76), gold, Color(0xffde8b05)],
      ).createShader(Rect.fromCircle(center: p, radius: 29));
    }
    c.drawCircle(p, 29, paint);
    paint.shader = null;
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
