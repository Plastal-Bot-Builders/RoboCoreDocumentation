import 'dart:convert';
import 'dart:math';
import 'package:material_ui/material_ui.dart';
import 'package:share_plus/share_plus.dart';
import 'board.dart';
import 'controller.dart';
import 'symbols.dart';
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
      String scale,
      double range,
      List<double Function(Reading)> values, {
      (String, String)? legend,
    }) {
      return Column(
        crossAxisAlignment: CrossAxisAlignment.stretch,
        children: [
          Wrap(
            alignment: WrapAlignment.spaceBetween,
            crossAxisAlignment: WrapCrossAlignment.center,
            spacing: 8,
            runSpacing: 4,
            children: [
              Text(label, style: labelStyle),
              Text(scale, style: caption),
            ],
          ),
          const SizedBox(height: 8),
          Container(
            clipBehavior: Clip.antiAlias,
            decoration: const BoxDecoration(
              color: instrument,
              borderRadius: corners,
            ),
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.stretch,
              children: [
                if (legend != null)
                  Padding(
                    padding: const EdgeInsets.fromLTRB(12, 8, 12, 4),
                    child: Wrap(
                      spacing: 16,
                      runSpacing: 4,
                      children: [
                        _legend(legend.$1, _measured),
                        _legend(legend.$2, gold),
                      ],
                    ),
                  ),
                SizedBox(
                  height: 80,
                  child: CustomPaint(painter: _Plot(r, values, range)),
                ),
              ],
            ),
          ),
          const SizedBox(height: gutter),
        ],
      );
    }

    final record = panel([
      heading('Telemetry', RoboSymbols.pulse),
      gap,
      if (!r.live && r.rows.isEmpty)
        const Text(
          'Connect to a robot or start the simulator to record live readings.',
          style: caption,
        )
      else ...[
        Text(
          r.recording
              ? 'Recording  ·  ${r.rows.length} of 30,000 readings'
              : r.rows.isEmpty
              ? 'Record up to 30,000 readings per session.'
              : '${r.rows.length} readings ready to share',
          style: caption,
        ),
        gap,
        LayoutBuilder(
          builder: (context, box) {
            final start = action(
              r.recording ? 'Stop recording' : 'Start recording',
              r.recording ? Icons.stop : Icons.fiber_manual_record_outlined,
              r.live ? r.toggleRecord : null,
              color: r.recording ? red : null,
            );
            final export = action(
              'Share CSV',
              Icons.ios_share,
              r.recording || r.rows.isEmpty ? null : () => share(context),
              secondary: true,
            );
            if (!r.live) return export;
            if (box.maxWidth < 300 ||
                MediaQuery.textScalerOf(context).scale(16) > 18) {
              return Column(
                crossAxisAlignment: CrossAxisAlignment.stretch,
                children: [start, const SizedBox(height: 8), export],
              );
            }
            return Row(
              children: [
                Expanded(flex: 5, child: start),
                const SizedBox(width: 8),
                Expanded(flex: 4, child: export),
              ],
            );
          },
        ),
        if (!r.recording && r.rows.isNotEmpty) ...[
          const SizedBox(height: 8),
          const Text('A new recording replaces this one.', style: caption),
        ],
      ],
    ]);
    final messages = panel([
      Row(
        children: [
          const Expanded(child: Text('Messages', style: title)),
          TextButton(
            onPressed: r.messages.isEmpty ? null : r.clearMessages,
            child: const Text('Clear'),
          ),
        ],
      ),
      if (r.messages.isEmpty)
        const Text('Connection and robot updates appear here.', style: caption),
      for (final m in r.messages)
        Padding(
          padding: const EdgeInsets.symmetric(vertical: 6),
          child: Text(m, style: caption),
        ),
    ]);

    final live = r.live
        ? panel([
            heading('Last 10 seconds', RoboSymbols.log),
            gap,
            chart('Tilt', '±10°', 10, [(s) => s.pitch]),
            if (r.supports('drive')) ...[
              chart(
                'Speed',
                '±0.35 m/s',
                .35,
                [(s) => s.speed, (s) => s.ref[0] ?? 0],
                legend: ('Measured', 'Requested'),
              ),
              chart(
                'Motor duty',
                '±100%',
                1,
                [(s) => s.duty[0], (s) => s.duty[1]],
                legend: ('Left motor', 'Right motor'),
              ),
              Row(
                children: [
                  const Expanded(child: Text('Estimated path', style: title)),
                  TextButton(
                    onPressed: r.clearPath,
                    child: const Text('Clear path'),
                  ),
                ],
              ),
              ClipRRect(
                borderRadius: corners,
                child: SizedBox(
                  height: 170,
                  child: CustomPaint(painter: _Path(r)),
                ),
              ),
            ],
          ])
        : null;
    return Center(
      child: ConstrainedBox(
        constraints: BoxConstraints(maxWidth: live == null ? 640 : 1100),
        child: LayoutBuilder(
          builder: (context, size) {
            final split = live != null && size.maxWidth >= 700;
            final list = ListView(
              padding: const EdgeInsets.all(gutter),
              children: [
                record,
                gap,
                if (live != null && !split) ...[live, gap],
                messages,
              ],
            );
            if (!split) return list;
            return Row(
              children: [
                Expanded(child: list),
                Expanded(
                  child: ListView(
                    padding: const EdgeInsets.fromLTRB(
                      0,
                      gutter,
                      gutter,
                      gutter,
                    ),
                    children: [live],
                  ),
                ),
              ],
            );
          },
        ),
      ),
    );
  }
}

const _measured = Color(0xff7ddde6);

Widget _legend(String name, Color color) => Row(
  mainAxisSize: MainAxisSize.min,
  children: [
    SizedBox(width: 14, child: Divider(color: color, thickness: 3)),
    const SizedBox(width: 6),
    Flexible(
      child: Text(
        name,
        style: caption.copyWith(color: Colors.white, fontSize: 14),
      ),
    ),
  ],
);

class _Plot extends CustomPainter {
  _Plot(this.r, this.values, this.limit);
  final Robot r;
  final List<double Function(Reading)> values;
  final double limit;
  @override
  void paint(Canvas c, Size size) {
    if (r.history.isEmpty) return;
    final mid = size.height / 2;
    final p = Paint()..color = instrument;
    c.drawRect(Offset.zero & size, p);
    p.color = const Color(0xff30445c);
    for (int i = 0; i < 10; i++) {
      final dx = i * size.width / 10;
      c.drawLine(Offset(dx, 0), Offset(dx, size.height), p);
    }
    c.drawLine(
      Offset(0, mid),
      Offset(size.width, mid),
      p..color = const Color(0xff6a819a),
    );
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
          ..color = i == 0 ? _measured : gold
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
    final p = Paint()..color = instrument;
    c.drawRect(Offset.zero & size, p);
    p.color = const Color(0xff30445c);
    for (double i = 0; i < size.width; i += 24) {
      c.drawLine(Offset(i, 0), Offset(i, size.height), p);
    }
    for (double i = 0; i < size.height; i += 24) {
      c.drawLine(Offset(0, i), Offset(size.width, i), p);
    }
    c.translate(size.width / 2, size.height / 2);
    final radius = r.path.fold(.1, (v, a) => max(v, a.magnitude));
    final k = (size.shortestSide / 2 - 14) / radius;
    Offset project(Point<double> a) => Offset(-a.y * k, -a.x * k);
    final line = Path();
    if (r.path.isNotEmpty) line.addPolygon(r.path.map(project).toList(), false);
    c.drawPath(
      line,
      p
        ..color = _measured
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
