import 'dart:convert';
import 'dart:math';
import 'package:material_ui/material_ui.dart';
import 'package:share_plus/share_plus.dart';
import 'board.dart';
import 'controller.dart';
import 'widgets.dart';

class LogScreen extends StatelessWidget {
  const LogScreen(this.r, {super.key});
  final Robot r;
  Future<void> share(BuildContext context) async {
    final name = 'wheel-leg-${DateTime.now().millisecondsSinceEpoch}.csv';
    final box = context.findRenderObject() as RenderBox;
    try {
      await Share.shareXFiles(
        [XFile.fromData(utf8.encode(r.csv), mimeType: 'text/csv', name: name)],
        fileNameOverrides: [name],
        sharePositionOrigin: box.localToGlobal(Offset.zero) & box.size,
      );
    } on Exception {
      if (context.mounted) {
        ScaffoldMessenger.of(context).showSnackBar(
          const SnackBar(content: Text('Could not share this recording.')),
        );
      }
    }
  }

  @override
  Widget build(BuildContext context) {
    Widget chart(
      String label,
      double range,
      List<double Function(Reading)> values,
    ) => Column(
      crossAxisAlignment: CrossAxisAlignment.stretch,
      children: [
        Text(label, style: caption),
        SizedBox(
          height: 78,
          child: CustomPaint(painter: _Plot(r, values, range)),
        ),
        gap,
      ],
    );
    return Center(
      child: ConstrainedBox(
        constraints: const BoxConstraints(maxWidth: 730),
        child: ListView(
          padding: const EdgeInsets.all(14),
          children: [
            panel([
              heading('Telemetry', Icons.graphic_eq_rounded),
              gap,
              Text(
                '${r.rows.length} / 30,000 readings  ·  CSV',
                style: caption,
              ),
              gap,
              Wrap(
                spacing: 10,
                runSpacing: 8,
                children: [
                  action(
                    r.recording ? 'Stop recording' : 'Start recording',
                    r.recording
                        ? Icons.stop
                        : Icons.fiber_manual_record_outlined,
                    r.live ? r.toggleRecord : null,
                  ),
                  action(
                    'Share CSV',
                    Icons.ios_share,
                    r.recording || r.rows.isEmpty ? null : () => share(context),
                    secondary: true,
                  ),
                ],
              ),
              if (!r.recording && r.rows.isNotEmpty)
                const Text(
                  'A new recording replaces this one.',
                  style: caption,
                ),
            ]),
            gap,
            if (r.live) ...[
              panel([
                heading('Last 10 seconds', Icons.show_chart),
                gap,
                chart('Tilt · ±10°', 10, [(s) => s.pitch]),
                if (r.supports('drive')) ...[
                  chart('Speed · ±0.35 m/s    /    Requested in gold', .35, [
                    (s) => s.speed,
                    (s) => s.ref[0] ?? 0,
                  ]),
                  chart('Motor duty · ±100%    /    Right in gold', 1, [
                    (s) => s.duty[0],
                    (s) => s.duty[1],
                  ]),
                  Row(
                    children: [
                      const Expanded(
                        child: Text('Estimated path', style: title),
                      ),
                      TextButton(
                        onPressed: r.clearPath,
                        child: const Text('Clear path'),
                      ),
                    ],
                  ),
                  SizedBox(height: 170, child: CustomPaint(painter: _Path(r))),
                ],
              ]),
              gap,
            ],
            panel([
              Row(
                children: [
                  const Expanded(child: Text('Messages', style: title)),
                  TextButton(
                    onPressed: () {
                      r.clearMessages();
                    },
                    child: const Text('Clear'),
                  ),
                ],
              ),
              if (r.messages.isEmpty)
                const Text('No messages yet', style: caption),
              for (final m in r.messages)
                Padding(
                  padding: const EdgeInsets.symmetric(vertical: 5),
                  child: Text(m, style: caption),
                ),
            ]),
          ],
        ),
      ),
    );
  }
}

class _Plot extends CustomPainter {
  _Plot(this.r, this.values, this.limit);
  final Robot r;
  final List<double Function(Reading)> values;
  final double limit;
  @override
  void paint(Canvas c, Size size) {
    if (r.history.isEmpty) return;
    final mid = size.height / 2;
    final p = Paint()..color = bg;
    c.drawRect(Offset.zero & size, p);
    p.color = stage;
    for (int i = 0; i < 10; i++) {
      final dx = i * size.width / 10;
      c.drawLine(Offset(dx, 0), Offset(dx, size.height), p);
    }
    c.drawLine(Offset(0, mid), Offset(size.width, mid), p..color = muted);
    for (int i = 0; i < values.length; i++) {
      final path = Path();
      bool first = true;
      for (final s in r.history) {
        final x = (1 - (r.history.last.t - s.t) / 10000) * size.width,
            y = mid - (values[i](s) / limit).clamp(-1, 1) * mid;
        if (first) {
          path.moveTo(x, y);
          first = false;
        } else {
          path.lineTo(x, y);
        }
      }
      c.drawPath(
        path,
        p
          ..color = i == 0 ? navy : gold
          ..style = PaintingStyle.stroke
          ..strokeWidth = 2,
      );
    }
  }

  @override
  bool shouldRepaint(_Plot old) => true;
}

class _Path extends CustomPainter {
  _Path(this.r);
  final Robot r;
  @override
  void paint(Canvas c, Size size) {
    final p = Paint()..color = bg;
    c.drawRect(Offset.zero & size, p);
    c.translate(size.width / 2, size.height / 2);
    final radius = r.path.fold(.1, (v, a) => max(v, a.magnitude));
    final k = (size.shortestSide / 2 - 14) / radius;
    Offset project(Point<double> a) => Offset(-a.y * k, -a.x * k);
    final line = Path();
    if (r.path.isNotEmpty) line.addPolygon(r.path.map(project).toList(), false);
    c.drawPath(
      line,
      p
        ..color = navy
        ..style = PaintingStyle.stroke
        ..strokeWidth = 2,
    );
    final pos = project(r.position);
    c.translate(pos.dx, pos.dy);
    c.rotate(-r.heading);
    c.drawPath(
      Path()
        ..moveTo(0, -10)
        ..lineTo(7, 7)
        ..lineTo(0, 4)
        ..lineTo(-7, 7)
        ..close(),
      p
        ..color = gold
        ..style = PaintingStyle.fill,
    );
  }

  @override
  bool shouldRepaint(_Path old) => true;
}
