import 'dart:convert';
import 'package:material_ui/material_ui.dart';
import 'package:shared_preferences/shared_preferences.dart';
import 'controller.dart';
import 'reference.dart';
import 'symbols.dart';
import 'widgets.dart';

class TestScreen extends StatefulWidget {
  const TestScreen(this.robot, this.prefs, this.wide, {super.key});
  final Robot robot;
  final SharedPreferences prefs;
  final bool wide;
  @override
  State<TestScreen> createState() => _TestScreenState();
}

class _TestScreenState extends State<TestScreen> {
  Robot get r => widget.robot;
  SharedPreferences get prefs => widget.prefs;
  bool linked = false;
  final timers = <int, DateTime>{};
  final noteRevision = <int, int>{};
  int repetitions = 200;
  String side(int i) => i == 0 ? 'Left' : 'Right';
  void save() {
    r.syncWiring();
    prefs.setString('wiring', jsonEncode(r.local));
  }

  void set(int i, double deg) {
    if (r.total > 0) return;
    r.setHip(i, deg);
    if (linked) r.setHip(1 - i, deg);
  }

  void both(double value) {
    for (int i = 0; i < 2; i++) {
      r.setHip(i, value);
    }
  }

  Widget number(
    String label,
    num value,
    void Function(double) change, {
    double min = 0,
    double max = 5000,
    bool decimal = false,
  }) {
    return Padding(
      padding: const EdgeInsets.symmetric(vertical: 8),
      child: TextFormField(
        initialValue: value.toString(),
        enabled: r.available,
        decoration: InputDecoration(labelText: label),
        keyboardType: TextInputType.numberWithOptions(
          decimal: decimal,
          signed: min < 0,
        ),
        autovalidateMode: AutovalidateMode.onUserInteraction,
        validator: (v) {
          final n = double.tryParse(v ?? '');
          return n != null &&
                  n >= min &&
                  n <= max &&
                  (decimal || n == n.round())
              ? null
              : 'Use ${min.round()} to ${max.round()}';
        },
        onChanged: (v) {
          final n = double.tryParse(v);
          if (n != null &&
              n >= min &&
              n <= max &&
              (decimal || n == n.round())) {
            change(n);
          }
        },
      ),
    );
  }

  Widget wiring() {
    final w = r.wiring;
    Widget toggle(String text, bool current, void Function(bool) update) =>
        SwitchListTile(
          contentPadding: EdgeInsets.zero,
          title: Text(text),
          value: current,
          onChanged: r.available
              ? (v) {
                  r.release();
                  update(v);
                  save();
                }
              : null,
        );
    void update(void Function() change) {
      r.release();
      change();
      save();
    }

    return ExpansionTile(
      tilePadding: EdgeInsets.zero,
      title: const Text('Wiring & calibration', style: title),
      children: [
        if (r.own)
          const Text('The board supplies its own settings.', style: caption),
        for (int i = 0; i < 2; i++) ...[
          Text(
            '${side(i)} · Motor ${w.motor[i]} / Servo ${w.servo[i]}',
            style: labelStyle,
          ),
          if (!r.own) ...[
            toggle('Reverse motor', w.reverse[i], (v) => w.reverse[i] = v),
            toggle('Flip encoder', w.flip[i], (v) => w.flip[i] = v),
            toggle('Reverse servo', w.mirrored[i], (v) => w.mirrored[i] = v),
            Row(
              children: [
                const Expanded(child: Text('Servo socket')),
                DropdownButton<int>(
                  value: w.servo[i],
                  items: [
                    for (int n = 1; n <= 4; n++)
                      DropdownMenuItem(value: n, child: Text('S$n')),
                  ],
                  onChanged: !r.available
                      ? null
                      : (n) => update(() {
                          if (n == w.servo[1 - i]) w.servo[1 - i] = w.servo[i];
                          w.servo[i] = n!;
                        }),
                ),
              ],
            ),
            number(
              'Centre · µs',
              w.centre[i],
              (v) => update(() => w.centre[i] = v.round()),
              min: 1000,
              max: 2000,
            ),
            gap,
          ],
        ],
        if (!r.own) ...[
          toggle(
            'Swap wheel sockets',
            w.motor[0] == 2,
            (v) => w.motor.setAll(0, v ? [2, 1] : [1, 2]),
          ),
          number(
            'Counts per turn',
            w.counts,
            (v) => update(() => w.counts = v.round()),
            min: 50,
            max: 20000,
          ),
          number(
            'Microseconds per degree',
            w.pulse,
            (v) => update(() => w.pulse = v),
            min: 5,
            max: 20,
            decimal: true,
          ),
          number(
            'Lower limit · °',
            w.low,
            (v) => update(() => w.low = v),
            min: -40,
            max: -5,
          ),
          number(
            'Upper limit · °',
            w.high,
            (v) => update(() => w.high = v),
            min: 5,
            max: 40,
          ),
        ] else
          Text('${w.counts} counts per turn'),
      ],
    );
  }

  Widget wheel(int i) {
    final s = r.reading!;
    return Column(
      crossAxisAlignment: CrossAxisAlignment.stretch,
      children: [
        Row(
          children: [
            Expanded(child: Text('${side(i)} wheel', style: labelStyle)),
            TextButton(onPressed: () => r.zero(i), child: const Text('Zero')),
          ],
        ),
        metrics({
          'Counts': '${s.counts[i]}',
          'rpm': s.rpm[i].toStringAsFixed(1),
          'mA': '${s.ma[i]}',
        }),
        gap,
        Row(
          children: [
            for (final sign in [-1, 1])
              Expanded(
                child: Padding(
                  padding: EdgeInsets.only(
                    left: sign == 1 ? 4 : 0,
                    right: sign == -1 ? 4 : 0,
                  ),
                  child: _WheelButton(r, i, sign),
                ),
              ),
          ],
        ),
        if (r.simulated)
          TextButton(
            onPressed: r.canTest ? () => r.turnWheel(i) : null,
            child: const Text('Simulate one turn'),
          ),
      ],
    );
  }

  Widget hips() {
    return panel([
      heading('Hip servos', RoboSymbols.servo),
      SwitchListTile(
        contentPadding: EdgeInsets.zero,
        title: const Text('Move both legs together'),
        value: linked,
        onChanged: (v) => setState(() => linked = v),
      ),
      for (int i = 0; i < 2; i++) ...[
        Row(
          children: [
            Expanded(
              child: Text(
                '${side(i)} · ${r.angles[i]?.round() ?? "Off"}${r.angles[i] == null ? "" : "°"}',
                style: caption,
              ),
            ),
            TextButton(
              onPressed: r.canTest && r.total == 0 ? () => set(i, 0) : null,
              child: const Text('Level'),
            ),
            TextButton(
              onPressed: r.canTest
                  ? () {
                      r.limp(i);
                      if (linked) r.limp(1 - i);
                    }
                  : null,
              child: const Text('Off'),
            ),
          ],
        ),
        Slider(
          semanticFormatterCallback: (v) =>
              '${side(i)} hip, ${v.round()} degrees',
          value: (r.targets[i] ?? 0).clamp(r.wiring.low, r.wiring.high),
          min: r.wiring.low,
          max: r.wiring.high,
          onChanged: r.canTest && r.total == 0
              ? (v) => set(i, v.roundToDouble())
              : null,
        ),
      ],
      if (r.total > 0)
        action(
          'Stop cycle · ${r.moves}/${r.total}',
          Icons.pause,
          r.cancelCycle,
        ),
      wiring(),
    ]);
  }

  Widget check(int i) {
    final c = checks[i], id = c['id']!;
    final key = '${r.simulated ? "sim" : "real"}.$id';
    final result = prefs.getString(key);
    final extra =
        (prefs.getDouble('$key.on') ?? 0) - (prefs.getDouble('$key.off') ?? 0);
    final left = timers[i]?.difference(DateTime.now()).inSeconds;
    final allowed = r.canTest && r.total == 0;
    return ExpansionTile(
      tilePadding: EdgeInsets.zero,
      title: Text(
        '$id   ${c["title"]}',
        style: const TextStyle(fontWeight: FontWeight.w600),
      ),
      subtitle: result == null
          ? null
          : Text(
              result,
              style: TextStyle(color: result == 'Pass' ? green : red),
            ),
      expandedCrossAxisAlignment: CrossAxisAlignment.stretch,
      children: [
        Text(c['how']!),
        gap,
        Text(
          'Pass when ${c["pass"]![0].toLowerCase()}${c["pass"]!.substring(1)}',
          style: caption,
        ),
        gap,
        if (i == 0 || i == 1)
          TextButton(
            onPressed: r.canTest
                ? () {
                    r.limp(0);
                    r.limp(1);
                  }
                : null,
            child: const Text('Release servos'),
          ),
        if (i == 1) ...[
          for (final k in ['off', 'on'])
            number(
              'Servo $k · g',
              prefs.getDouble('$key.$k') ?? 0,
              (v) => prefs.setDouble('$key.$k', v),
              decimal: true,
            ),
          Text('Extra push · ${extra.round()} g  ${extra >= 364 ? "✓" : ""}'),
          Wrap(
            children: [
              for (int j = 0; j < 2; j++)
                TextButton(
                  onPressed: allowed ? () => r.setHip(j, 0) : null,
                  child: Text('${side(j)} 0°'),
                ),
            ],
          ),
        ],
        if (i >= 2 && i <= 4)
          TextButton(
            onPressed: allowed ? () => both(i == 4 ? 20 : 0) : null,
            child: Text('Hold both at ${i == 4 ? 20 : 0}°'),
          ),
        if (i == 2 || i == 3)
          TextButton(
            onPressed: () {
              if (left != null) {
                timers.remove(i);
              } else {
                timers[i] = DateTime.now().add(const Duration(minutes: 10));
              }
            },
            child: Text(
              left == null
                  ? 'Start 10-minute timer'
                  : left <= 0
                  ? 'Finished · Reset'
                  : '${left ~/ 60}m ${left % 60}s · Cancel',
            ),
          ),
        if (i == 5) ...[
          number(
            'Moves',
            repetitions,
            (v) => repetitions = v.round(),
            min: 1,
            max: 1000,
          ),
          action(
            r.total > 0 ? 'Stop · ${r.moves}/${r.total}' : 'Start cycle',
            Icons.repeat,
            r.total > 0
                ? r.cancelCycle
                : allowed
                ? () => r.cycle(repetitions)
                : null,
          ),
          gap,
        ],
        TextFormField(
          key: ValueKey((key, noteRevision[i])),
          initialValue: prefs.getString('$key.note'),
          decoration: const InputDecoration(labelText: 'Observations'),
          onChanged: (v) => prefs.setString('$key.note', v),
        ),
        Wrap(
          children: [
            for (final label in ['Pass', 'Fail', 'Clear'])
              TextButton(
                onPressed: () {
                  if (label == 'Clear') {
                    prefs.remove(key);
                    prefs.remove('$key.note');
                    setState(
                      () => noteRevision[i] = (noteRevision[i] ?? 0) + 1,
                    );
                  } else {
                    prefs.setString(key, label);
                  }
                },
                child: Text(label),
              ),
          ],
        ),
      ],
    );
  }

  @override
  Widget build(BuildContext context) {
    final s = r.reading!;
    final readings = metrics({
      'Pitch': '${s.pitch.toStringAsFixed(1)}°',
      'Roll': '${s.roll.toStringAsFixed(1)}°',
      'Board': '${s.temp?.toStringAsFixed(1) ?? "–"} °C',
    });
    return Padding(
      padding: EdgeInsets.all(widget.wide ? 12 : gutter),
      child: Row(
        children: [
          if (widget.wide) ...[
            Expanded(
              child: Column(
                children: [
                  Expanded(child: ModelView(r, bench: true)),
                  gap,
                  readings,
                ],
              ),
            ),
            const SizedBox(width: 12),
          ],
          Expanded(
            child: SingleChildScrollView(
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.stretch,
                children: [
                  if (!widget.wide) ...[
                    SizedBox(height: 160, child: ModelView(r, bench: true)),
                    gap,
                    readings,
                  ],
                  if (!r.own)
                    TextButton(
                      onPressed: r.available
                          ? () {
                              r.local.level += s.pitch;
                              r.local.roll += s.roll;
                              save();
                            }
                          : null,
                      child: const Text('Set level here'),
                    ),
                  if (r.active)
                    const Text(
                      'Stop driving before testing motors or servos.',
                      style: caption,
                    )
                  else if (!r.simulated) ...[
                    gap,
                    action(
                      r.canTest ? 'Disable tests' : 'Enable bench tests',
                      Icons.shield_outlined,
                      r.canTest
                          ? () {
                              r.release();
                              r.armed = null;
                            }
                          : () => arm(context, r, Setup.bench),
                    ),
                  ],
                  gap,
                  panel([
                    Row(
                      children: [
                        Expanded(
                          child: heading('Wheels', RoboSymbols.wheel),
                        ),
                        Text('${r.wheelPower}% power', style: labelStyle),
                      ],
                    ),
                    const SizedBox(height: 8),
                    const Text(
                      'Hold a direction to run. Release to stop.',
                      style: caption,
                    ),
                    Slider(
                      value: r.wheelPower.toDouble(),
                      min: 10,
                      max: 100,
                      divisions: 18,
                      semanticFormatterCallback: (v) =>
                          '${v.round()} percent power',
                      onChanged: (v) => r.wheelPower = v.round(),
                    ),
                    wheel(0),
                    const Divider(height: 26),
                    wheel(1),
                  ]),
                  gap,
                  hips(),
                  gap,
                  panel([
                    heading('Bench checks', RoboSymbols.check),
                    gap,
                    Text(
                      r.simulated
                          ? 'Practice results are saved separately.'
                          : 'Results are saved on this phone.',
                      style: caption,
                    ),
                    for (int i = 0; i < checks.length; i++) check(i),
                  ]),
                ],
              ),
            ),
          ),
        ],
      ),
    );
  }
}

class _WheelButton extends StatefulWidget {
  const _WheelButton(this.r, this.i, this.sign);
  final Robot r;
  final int i, sign;
  @override
  State<_WheelButton> createState() => _WheelButtonState();
}

class _WheelButtonState extends State<_WheelButton> {
  bool running = false;
  void end() {
    if (!running) return;
    widget.r.releaseWheel(widget.i);
    setState(() => running = false);
  }

  @override
  Widget build(BuildContext context) {
    final enabled = widget.r.canTest;
    final ink = !enabled
        ? muted
        : running
        ? navy
        : Colors.white;
    return Semantics(
      button: true,
      label:
          '${widget.i == 0 ? "Left" : "Right"} wheel, ${widget.sign == 1 ? "forward" : "reverse"}',
      hint: 'Hold to run. Release to stop.',
      enabled: enabled,
      liveRegion: running,
      // A scroll starting on a button must never energise a motor.
      child: GestureDetector(
        onLongPressStart: enabled
            ? (_) {
                if (widget.r.hold(widget.i, widget.sign)) {
                  setState(() => running = true);
                }
              }
            : null,
        onLongPressEnd: (_) => end(),
        onLongPressCancel: end,
        onLongPressMoveUpdate: (e) {
          if (!(Offset.zero & context.size!).contains(e.localPosition)) end();
        },
        child: Container(
          constraints: const BoxConstraints(minHeight: 52),
          padding: const EdgeInsets.symmetric(horizontal: 4, vertical: 8),
          alignment: Alignment.center,
          decoration: BoxDecoration(
            color: enabled ? (running ? gold : navy) : bg,
            borderRadius: BorderRadius.circular(12),
            border: Border.all(
              color: running
                  ? navy
                  : enabled
                  ? line
                  : stage,
              width: 1,
            ),
          ),
          child: Row(
            mainAxisAlignment: MainAxisAlignment.center,
            children: [
              Icon(
                widget.sign == 1
                    ? Icons.keyboard_double_arrow_up_rounded
                    : Icons.keyboard_double_arrow_down_rounded,
                size: 22,
                color: enabled && !running ? gold : ink,
              ),
              const SizedBox(width: 4),
              Flexible(
                child: Text(
                  running
                      ? 'Running'
                      : widget.sign == 1
                      ? 'Forward'
                      : 'Reverse',
                  style: labelStyle.copyWith(color: ink),
                ),
              ),
            ],
          ),
        ),
      ),
    );
  }
}
