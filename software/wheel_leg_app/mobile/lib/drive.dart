import 'dart:math';
import 'package:material_ui/material_ui.dart';
import 'controller.dart';
import 'widgets.dart';
import 'simulator.dart';

class Drive extends StatelessWidget {
  const Drive(this.r, this.wide, {super.key});
  final Robot r;
  final bool wide;

  Widget controls(BuildContext context) {
    final speeds = r.own ? [.1, .15, .2] : [.1, .2, .3];
    final mode = r.mode;
    final label = switch (mode) {
      'balancing' => r.own ? 'Stop balancing' : 'Park',
      'bench' => 'Stop wheels',
      'starting' => 'Cancel',
      'parking' => 'Parking…',
      'fallen' => 'Stand up again',
      _ => 'Start balancing',
    };
    void start(bool bench) {
      final setup = bench ? Setup.bench : Setup.floor;
      if (!r.simulated && r.armed != setup) {
        arm(context, r, setup);
        return;
      }
      r.start(bench: bench);
    }

    return Column(
      mainAxisSize: MainAxisSize.min,
      crossAxisAlignment: CrossAxisAlignment.stretch,
      children: [
        action(
          label,
          r.active ? Icons.stop_circle_outlined : Icons.play_arrow_rounded,
          r.stopping || mode == 'parking'
              ? null
              : r.active
              ? r.park
              : r.available && r.reading!.ready
              ? () => start(false)
              : null,
        ),
        if (r.steerable && !r.canSteer)
          TextButton(
            onPressed: () =>
                arm(context, r, mode == 'bench' ? Setup.bench : Setup.floor),
            child: const Text('Enable joystick'),
          ),
        if (r.supports('bench') && !r.active)
          TextButton(
            onPressed: r.available ? () => start(true) : null,
            child: const Text('Wheels in the air'),
          ),
        gap,
        const Text('Top speed · m/s', style: caption),
        const SizedBox(height: 6),
        Row(
          children: [
            for (final v in speeds)
              Expanded(
                child: Padding(
                  padding: const EdgeInsets.symmetric(horizontal: 1),
                  child: FilledButton(
                    onPressed: v > r.topSpeed
                        ? null
                        : () {
                            r.stick(0, 0);
                            r.speedLimit = v;
                          },
                    style: FilledButton.styleFrom(
                      minimumSize: const Size(0, 44),
                      padding: EdgeInsets.zero,
                      shape: RoundedRectangleBorder(
                        borderRadius: BorderRadius.circular(8),
                      ),
                      backgroundColor: v == r.speedLimit ? navy : stage,
                      foregroundColor: v == r.speedLimit ? Colors.white : navy,
                    ),
                    child: FittedBox(
                      child: Text(v.toStringAsFixed(r.own ? 2 : 1)),
                    ),
                  ),
                ),
              ),
          ],
        ),
        if (!r.own) ...[
          gap,
          Text('Height · ${heightMm(r.height).round()} mm', style: caption),
          Slider(
            min: r.wiring.low,
            max: r.wiring.high,
            value: r.height.clamp(r.wiring.low, r.wiring.high),
            padding: const EdgeInsets.symmetric(horizontal: 8, vertical: 14),
            onChanged: (v) => r.height = v.roundToDouble(),
          ),
          TextButton(
            onPressed: () => r.height = 20.0.clamp(r.wiring.low, r.wiring.high),
            child: const Text('Reset height'),
          ),
        ],
        if (r.simulated && mode == 'balancing')
          Wrap(
            alignment: WrapAlignment.center,
            children: [
              TextButton(
                onPressed: () => r.push(1.5),
                child: const Text('Push'),
              ),
              TextButton(
                onPressed: () => r.push(-1.5),
                child: const Text('Pull'),
              ),
              TextButton(
                onPressed: () => r.push(5, duration: 280),
                child: const Text('Knock over'),
              ),
            ],
          ),
      ],
    );
  }

  @override
  Widget build(BuildContext context) {
    if (!r.supports('drive')) {
      return const Center(
        child: Padding(
          padding: EdgeInsets.all(24),
          child: Text(
            'This board supports bench tests only. Open Test to check wheels and hips.',
            style: title,
          ),
        ),
      );
    }
    final s = r.reading!;
    final status = switch (r.mode) {
      'starting' => r.simulated ? 'Standing up…' : 'Hold upright',
      'balancing' => 'Balancing',
      'bench' => 'Wheels in the air',
      'fallen' => 'Fallen',
      'parking' => 'Parking…',
      _ => s.ready ? 'Ready' : 'Lay it still first',
    };
    final info = Row(
      children: [
        Icon(
          Icons.circle,
          size: 10,
          color: r.mode == 'fallen'
              ? red
              : r.steerable
              ? green
              : gold,
        ),
        const SizedBox(width: 7),
        Expanded(
          child: Text(
            status,
            style: title,
            maxLines: 1,
            overflow: TextOverflow.ellipsis,
          ),
        ),
        if (r.simulated) const Text('Simulator', style: caption),
      ],
    );
    final stats = metrics({
      'Speed': '${s.speed.toStringAsFixed(2)} m/s',
      'Tilt': '${s.pitch.toStringAsFixed(1)}°',
      'Motors': '${(max(s.duty[0].abs(), s.duty[1].abs()) * 100).round()}%',
    });
    final hint = r.own && !r.active
        ? 'Wait for the blue light. Hold upright until green.'
        : r.canSteer
        ? 'Up drives forward. Release to stop moving.'
        : 'Start balancing to unlock the stick.';
    final pad = Stick(r, key: ValueKey((r.session, r.mode)));
    if (wide) {
      return LayoutBuilder(
        builder: (context, box) {
          final small = box.maxWidth < 585, inset = small ? 8.0 : 14.0;
          final d = min(
            275.0,
            min(box.maxHeight - 2 * inset, box.maxWidth * .31),
          ).clamp(0.0, 275.0);
          return Padding(
            padding: EdgeInsets.all(inset),
            child: Row(
              children: [
                SizedBox(
                  width: min(225, box.maxWidth * .30),
                  child: SingleChildScrollView(child: controls(context)),
                ),
                SizedBox(width: inset),
                Expanded(
                  child: Column(
                    children: [
                      if (box.maxHeight > 158) info,
                      const SizedBox(height: 6),
                      Expanded(child: ModelView(r)),
                      const SizedBox(height: 8),
                      if (box.maxHeight > 158) stats,
                    ],
                  ),
                ),
                SizedBox(width: inset),
                SizedBox(
                  width: d,
                  child: Column(
                    mainAxisAlignment: MainAxisAlignment.center,
                    children: [
                      Flexible(
                        child: SizedBox.square(dimension: d, child: pad),
                      ),
                      if (box.maxHeight > 245) ...[
                        gap,
                        Text(hint, style: caption, textAlign: TextAlign.center),
                      ],
                    ],
                  ),
                ),
              ],
            ),
          );
        },
      );
    }
    final w = MediaQuery.sizeOf(context).width;
    final d = min(235.0, w * .46);
    return Center(
      child: ConstrainedBox(
        constraints: const BoxConstraints(maxWidth: 560),
        child: SingleChildScrollView(
          padding: const EdgeInsets.all(14),
          child: Column(
            children: [
              panel([
                info,
                gap,
                SizedBox(
                  height: (MediaQuery.sizeOf(context).height * .24).clamp(
                    120.0,
                    245.0,
                  ),
                  child: ModelView(r),
                ),
                gap,
                stats,
              ], padding: 12),
              gap,
              Row(
                children: [
                  Expanded(child: controls(context)),
                  const SizedBox(width: 8),
                  SizedBox.square(dimension: d, child: pad),
                ],
              ),
              gap,
              Text(hint, style: caption, textAlign: TextAlign.center),
            ],
          ),
        ),
      ),
    );
  }
}
