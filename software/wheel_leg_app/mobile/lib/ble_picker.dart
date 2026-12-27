import 'dart:async';
import 'package:material_ui/material_ui.dart';

import 'bluetooth.dart';
import 'controller.dart';
import 'symbols.dart';
import 'widgets.dart';

class BlePicker extends StatefulWidget {
  const BlePicker(this.robot, {super.key});
  final Robot robot;
  @override
  State<BlePicker> createState() => _BlePickerState();
}

class _BlePickerState extends State<BlePicker> with WidgetsBindingObserver {
  late final radio = widget.robot.radio;
  final password = TextEditingController();
  StreamSubscription<NearbyRobot>? subscription;
  final found = <String, NearbyRobot>{};
  NearbyRobot? selected;
  Timer? timer;
  int generation = 0;
  bool scanning = false, hidden = true;
  String message = '';

  @override
  void initState() {
    super.initState();
    WidgetsBinding.instance.addObserver(this);
  }

  @override
  void didChangeAppLifecycleState(AppLifecycleState state) {
    if (state == AppLifecycleState.paused && scanning) stop();
  }

  @override
  void dispose() {
    WidgetsBinding.instance.removeObserver(this);
    password.dispose();
    stop(refresh: false);
    super.dispose();
  }

  Future<void> stop({bool refresh = true}) async {
    generation++;
    timer?.cancel();
    final old = subscription;
    subscription = null;
    scanning = false;
    if (refresh && mounted) setState(() {});
    if (old != null) {
      unawaited(old.cancel());
      try {
        await radio.stopScan();
      } on Exception {
        /* The radio may already be off. */
      }
    }
  }

  Future<void> scan() async {
    final id = ++generation;
    setState(() {
      scanning = true;
      message = '';
      found.clear();
      selected = null;
      password.clear();
    });
    void fail(String why) {
      if (!mounted || generation != id) return;
      message = why;
      stop();
    }

    try {
      await radio.prepare();
      if (!mounted || generation != id) return;
      subscription = radio.devices.listen(
        (robot) {
          if (mounted && generation == id && found[robot.id] != robot) {
            setState(() => found[robot.id] = robot);
          }
        },
        onError: (_) =>
            fail('Scan interrupted. Turn on Bluetooth and try again.'),
      );
      await radio.scan();
      if (!mounted || generation != id) return;
      timer = Timer(const Duration(seconds: 10), () {
        if (found.isEmpty) {
          message =
              'No robots found. Check firmware 1.17 and move closer, or use Wi-Fi.';
        }
        stop();
      });
    } on BleProblem catch (e) {
      fail(e.message);
    } on Exception {
      fail('Cannot scan. Check Bluetooth and app permissions.');
    }
  }

  void connect() {
    if (selected == null) return;
    if (password.text.isEmpty) {
      setState(() => message = 'Enter the robot password.');
      return;
    }
    FocusManager.instance.primaryFocus?.unfocus();
    widget.robot.connectBle(selected!, password.text);
    password.clear();
  }

  @override
  Widget build(BuildContext context) {
    final choice = selected;
    return Column(
      crossAxisAlignment: CrossAxisAlignment.stretch,
      children: [
        if (choice == null) ...[
          const Text(
            'Turn on your robot and keep it nearby. Requires firmware 1.17 or later.',
            style: caption,
          ),
          gap,
          if (scanning) ...[
            Semantics(
              liveRegion: true,
              child: const Text(
                'Scanning for nearby robots…',
                style: labelStyle,
              ),
            ),
            gap,
            const LinearProgressIndicator(),
            gap,
          ],
          if (message.isNotEmpty) ...[warning(message), gap],
          for (final item in found.values)
            ListTile(
              contentPadding: EdgeInsets.zero,
              leading: const Icon(RoboSymbols.robot),
              title: Text(
                item.name,
                style: labelStyle,
                maxLines: 2,
                overflow: TextOverflow.ellipsis,
              ),
              subtitle: Text(
                '${item.id.substring(item.id.length > 8 ? item.id.length - 8 : 0)}${item.rssi == null ? "" : "  ·  ${item.rssi} dBm"}',
                style: caption,
              ),
              trailing: const Icon(Icons.chevron_right),
              onTap: () {
                stop();
                setState(() {
                  message = '';
                  selected = item;
                });
              },
            ),
          action(
            scanning
                ? 'Stop scanning'
                : found.isEmpty
                ? 'Scan for robots'
                : 'Scan again',
            scanning ? Icons.close : Icons.bluetooth_searching,
            scanning ? () => stop() : scan,
            secondary: scanning || found.isNotEmpty,
          ),
        ] else ...[
          Row(
            children: [
              Expanded(child: Text(choice.name, style: title)),
              TextButton(
                onPressed: () {
                  password.clear();
                  setState(() {
                    message = '';
                    hidden = true;
                    selected = null;
                  });
                },
                child: const Text('Change'),
              ),
            ],
          ),
          const Text(
            'Send “wifi” in the USB serial monitor to see the robot password.',
            style: caption,
          ),
          gap,
          TextField(
            controller: password,
            onChanged: (_) {
              if (message.isNotEmpty) setState(() => message = '');
            },
            obscureText: hidden,
            autocorrect: false,
            enableSuggestions: false,
            onSubmitted: (_) => connect(),
            decoration: InputDecoration(
              labelText: 'Robot password',
              errorText: message.isEmpty ? null : message,
              prefixIcon: const Icon(Icons.lock_outline, size: 20),
              suffixIcon: IconButton(
                tooltip: hidden ? 'Show password' : 'Hide password',
                onPressed: () => setState(() => hidden = !hidden),
                icon: Icon(
                  hidden
                      ? Icons.visibility_outlined
                      : Icons.visibility_off_outlined,
                  size: 20,
                ),
              ),
            ),
          ),
          gap,
          action('Connect', Icons.bluetooth_connected, connect),
        ],
      ],
    );
  }
}
