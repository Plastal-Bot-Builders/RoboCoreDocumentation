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
    final short = wide || MediaQuery.sizeOf(context).height < 680;
    void resetHeight() => r.height = 20.0.clamp(r.wiring.low, r.wiring.high);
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
        segments<double>(
          options: speeds,
          selected: r.speedLimit,
          enabled: (v) => v <= r.topSpeed,
          label: (v) => v.toStringAsFixed(r.own ? 2 : 1),
          select: (v) {
            r.stick(0, 0);
            r.speedLimit = v;
          },
        ),
        if (!r.own) ...[
          if (!short) gap,
          Row(
            children: [
              Expanded(
                child: Text(
                  'Height · ${heightMm(r.height).round()}\u00a0mm',
                  style: caption,
                ),
              ),
              if (short)
                IconButton(
                  tooltip: 'Reset height',
                  onPressed: resetHeight,
                  icon: const Icon(Icons.restart_alt_rounded, size: 22),
                ),
            ],
          ),
          Slider(
            min: r.wiring.low,
            max: r.wiring.high,
            value: r.height.clamp(r.wiring.low, r.wiring.high),
            padding: const EdgeInsets.symmetric(horizontal: 8, vertical: 20),
            semanticFormatterCallback: (v) =>
                '${heightMm(v).round()} millimetres',
            onChanged: (v) => r.height = v.roundToDouble(),
          ),
          if (!short)
            TextButton(
              onPressed: resetHeight,
              child: const Text('Reset height'),
            ),
        ],
        if (wide && r.simulated && mode == 'balancing') disturbances(),
      ],
    );
  }

  Widget disturbances() => Wrap(
    alignment: WrapAlignment.spaceEvenly,
    children: [
      TextButton(onPressed: () => r.push(1.5), child: const Text('Push')),
      TextButton(onPressed: () => r.push(-1.5), child: const Text('Pull')),
      TextButton(
        onPressed: () => r.push(5, duration: 280),
        child: const Text('Knock over'),
      ),
    ],
  );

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
        if (r.simulated && !wide && MediaQuery.sizeOf(context).height >= 680)
          const Text('Simulator', style: caption),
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
        : r.steerable
        ? 'Enable the joystick to resume driving.'
        : r.active
        ? 'Wait for the robot to be ready.'
        : 'Start balancing to use the joystick.';
    final pad = Stick(r, key: ValueKey((r.session, r.mode)));
    if (wide) {
      return LayoutBuilder(
        builder: (context, box) {
          final small = box.maxWidth < 585, inset = small ? 8.0 : gutter;
          final d = min(
            275.0,
            min(box.maxHeight - 2 * inset, box.maxWidth * .31),
          ).clamp(0.0, 275.0);
          return Padding(
            padding: EdgeInsets.all(inset),
            child: Row(
              children: [
                SizedBox(
                  width: min(260, box.maxWidth * .30),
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
                      if (box.maxHeight > 245 && !small) ...[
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
    final compact = MediaQuery.sizeOf(context).height < 680;
    final d = min(235.0, min(w * .455, max(112.0, w - 178)));
    return Center(
      child: ConstrainedBox(
        constraints: const BoxConstraints(maxWidth: 560),
        child: SingleChildScrollView(
          padding: const EdgeInsets.all(gutter),
          child: Column(
            children: [
              panel([
                if (compact) ...[
                  SizedBox(
                    height: 76,
                    child: Row(
                      children: [
                        const SizedBox(width: 4),
                        Expanded(child: info),
                        const SizedBox(width: 8),
                        SizedBox(width: 96, child: ModelView(r)),
                      ],
                    ),
                  ),
                ] else ...[
                  info,
                  gap,
                  SizedBox(
                    height: (MediaQuery.sizeOf(context).height * .215).clamp(
                      120.0,
                      245.0,
                    ),
                    child: ModelView(r),
                  ),
                ],
                gap,
                stats,
              ], padding: 12),
              gap,
              Row(
                crossAxisAlignment: compact
                    ? CrossAxisAlignment.start
                    : CrossAxisAlignment.center,
                children: [
                  Expanded(child: controls(context)),
                  const SizedBox(width: 8),
                  SizedBox.square(dimension: d, child: pad),
                ],
              ),
              gap,
              Text(hint, style: caption, textAlign: TextAlign.center),
              if (r.simulated && r.mode == 'balancing') ...[
                gap,
                const Divider(height: 1),
                disturbances(),
              ],
            ],
          ),
        ),
      ),
    );
  }
}
