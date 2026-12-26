import 'dart:convert';
import 'package:material_ui/material_ui.dart';
import 'package:flutter/services.dart';
import 'package:shared_preferences/shared_preferences.dart';
import 'board.dart';
import 'ble_picker.dart';
import 'controller.dart';
import 'widgets.dart';
import 'drive.dart';
import 'test_screen.dart';
import 'log.dart';

Future<void> main() async {
  WidgetsFlutterBinding.ensureInitialized();
  final prefs = await SharedPreferences.getInstance();
  runApp(RoboCore(prefs));
}

class RoboCore extends StatelessWidget {
  const RoboCore(this.prefs, {super.key, this.robot});
  final Robot? robot;
  final SharedPreferences prefs;
  @override
  Widget build(BuildContext context) => MaterialApp(
    title: 'RoboCore',
    debugShowCheckedModeBanner: false,
    theme: ThemeData(
      colorScheme: ColorScheme.fromSeed(
        seedColor: navy,
        primary: navy,
        secondary: gold,
        surface: Colors.white,
        onSurface: navy,
      ),
      scaffoldBackgroundColor: bg,
      inputDecorationTheme: InputDecorationTheme(
        filled: true,
        fillColor: bg,
        border: OutlineInputBorder(
          borderRadius: BorderRadius.circular(12),
          borderSide: BorderSide.none,
        ),
      ),
      sliderTheme: const SliderThemeData(
        activeTrackColor: navy,
        thumbColor: gold,
      ),
      dividerColor: stage,
    ),
    home: Home(prefs, robot: robot),
  );
}

class Home extends StatefulWidget {
  const Home(this.prefs, {super.key, this.robot});
  final SharedPreferences prefs;
  final Robot? robot;
  @override
  State<Home> createState() => _HomeState();
}

class _HomeState extends State<Home> with WidgetsBindingObserver {
  late final r =
      widget.robot ??
      Robot(
        wiring: Wiring(jsonDecode(widget.prefs.getString('wiring') ?? '{}')),
      );
  final address = TextEditingController(text: '192.168.4.1'),
      password = TextEditingController();
  int tab = 0;
  bool useBle = true;
  bool hidden = true, edit = false, landscape = false;
  static const names = ['Robot', 'Test', 'Drive', 'Log'];
  static const icons = [
    Icons.smart_toy_outlined,
    Icons.tune_rounded,
    Icons.sports_esports_outlined,
    Icons.show_chart_rounded,
  ];
  @override
  void initState() {
    super.initState();
    WidgetsBinding.instance.addObserver(this);
    landscape = widget.prefs.getBool('landscape') ?? false;
    if (landscape) _rotate();
  }

  void _rotate() {
    SystemChrome.setPreferredOrientations(
      landscape
          ? [DeviceOrientation.landscapeLeft, DeviceOrientation.landscapeRight]
          : [],
    );
  }

  @override
  void dispose() {
    WidgetsBinding.instance.removeObserver(this);
    password.dispose();
    address.dispose();
    r.dispose();
    super.dispose();
  }

  @override
  void didChangeAppLifecycleState(AppLifecycleState state) =>
      r.foreground(state == AppLifecycleState.resumed);
  @override
  void didChangeMetrics() {
    if (r.live) r.release();
  }

  void go(int index) {
    if (index == tab) return;
    FocusManager.instance.primaryFocus?.unfocus();
    r.release();
    setState(() => tab = index);
  }

  void connect() {
    FocusManager.instance.primaryFocus?.unfocus();
    r.connect(address.text, password.text);
    password.clear();
    setState(() => hidden = true);
  }

  Widget header(bool wide) {
    final state = switch (r.link) {
      Link.live =>
        '${r.transport}  ·  ${r.reading!.battery.toStringAsFixed(2)} V',
      Link.offline => 'Offline',
      Link.retrying => 'Retrying',
      _ => 'Connecting',
    };
    return SizedBox(
      height: wide ? 52 : 62,
      child: Row(
        children: [
          const SizedBox(width: 8),
          Image.asset('assets/gear.png', width: 39),
          if (!r.live || wide || MediaQuery.sizeOf(context).width > 350)
            const Flexible(
              child: FittedBox(
                child: Text(
                  'RoboCore',
                  style: TextStyle(
                    fontWeight: FontWeight.w900,
                    color: Colors.white,
                    fontSize: 20,
                    letterSpacing: -.7,
                  ),
                ),
              ),
            ),
          if (r.recording)
            const Icon(
              Icons.fiber_manual_record,
              color: Colors.redAccent,
              size: 14,
            ),
          Expanded(
            flex: 2,
            child: Align(
              alignment: Alignment.centerRight,
              child: TextButton(
                onPressed: () => go(0),
                child: FittedBox(
                  child: Row(
                    children: [
                      Icon(
                        Icons.circle,
                        size: 8,
                        color: r.live
                            ? (r.reading!.fault
                                  ? Colors.redAccent
                                  : r.simulated
                                  ? gold
                                  : Colors.greenAccent)
                            : Colors.white54,
                      ),
                      const SizedBox(width: 6),
                      Text(
                        state,
                        style: const TextStyle(
                          color: Colors.white,
                          fontWeight: FontWeight.w600,
                        ),
                      ),
                    ],
                  ),
                ),
              ),
            ),
          ),
          if (r.live)
            Padding(
              padding: const EdgeInsets.only(right: 10),
              child: action('STOP', Icons.stop_rounded, r.stop, color: red),
            ),
          if (!r.live) const SizedBox(width: 6),
        ],
      ),
    );
  }

  Widget nav(bool wide) => Material(
    color: Colors.white,
    child: Flex(
      direction: wide ? Axis.vertical : Axis.horizontal,
      children: [
        for (int i = 0; i < 4; i++)
          Expanded(
            child: InkWell(
              onTap: () => go(i),
              child: Semantics(
                selected: tab == i,
                button: true,
                child: Center(
                  child: FittedBox(
                    child: Column(
                      mainAxisSize: MainAxisSize.min,
                      children: [
                        Container(
                          width: 54,
                          height: 30,
                          decoration: BoxDecoration(
                            color: tab == i ? gold : Colors.transparent,
                            borderRadius: BorderRadius.circular(15),
                          ),
                          child: Icon(icons[i], color: tab == i ? navy : muted),
                        ),
                        const SizedBox(height: 2),
                        Text(
                          names[i],
                          style: TextStyle(
                            color: tab == i ? navy : muted,
                            fontSize: 12,
                            fontWeight: tab == i
                                ? FontWeight.bold
                                : FontWeight.w500,
                          ),
                        ),
                      ],
                    ),
                  ),
                ),
              ),
            ),
          ),
      ],
    ),
  );
  Widget connection(bool wide) {
    final s = r.reading;
    final busy = r.link != Link.offline;
    final form = Column(
      crossAxisAlignment: CrossAxisAlignment.stretch,
      mainAxisSize: MainAxisSize.min,
      children: [
        if (r.problem.isNotEmpty) ...[
          Text(r.problem, style: const TextStyle(color: red)),
          gap,
        ],
        if (s != null)
          panel([
            heading(
              r.simulated ? 'Simulator' : 'Connected',
              r.simulated
                  ? Icons.science_outlined
                  : r.bluetooth
                  ? Icons.bluetooth_connected
                  : Icons.wifi,
            ),
            gap,
            facts({
              if (!r.simulated)
                'Link': r.deviceName == null
                    ? 'Wi-Fi'
                    : 'Bluetooth · ${r.deviceName}',
              'Board': r.hello['board'] ?? 'RoboCore',
              'Firmware': r.hello['fw'] ?? '–',
              if (r.hello['mac'] != null) 'Address': r.hello['mac'],
              'Stream': '${r.hz} Hz',
              'Battery': '${s.battery.toStringAsFixed(2)} V',
              'Temperature': '${s.temp?.toStringAsFixed(1) ?? "–"} °C',
            }),
            if (!r.supports('drive'))
              const Text(
                'Test only. This board does not report drive support.',
                style: caption,
              ),
            if (r.own && r.active)
              const Text(
                'Disconnecting leaves the robot standing. Hold it and press USER to switch it off.',
                style: caption,
              ),
            gap,
            action(
              r.supports('drive') ? 'Go to Drive' : 'Go to Test',
              r.supports('drive') ? icons[2] : icons[1],
              () => go(r.supports('drive') ? 2 : 1),
            ),
            TextButton(
              onPressed: r.disconnect,
              child: const Text('Disconnect'),
            ),
          ])
        else if (busy)
          panel([
            heading(
              r.bluetooth ? 'Connecting over Bluetooth…' : 'Connecting…',
              r.bluetooth ? Icons.bluetooth : Icons.wifi_find,
            ),
            gap,
            const LinearProgressIndicator(),
            gap,
            Text(
              r.problem.isEmpty
                  ? 'Waiting for readings from the board.'
                  : 'Stay close to the robot. If it is balancing, hold it and press USER to switch it off.',
              style: caption,
            ),
            TextButton(onPressed: r.disconnect, child: const Text('Cancel')),
          ])
        else ...[
          panel([
            Row(
              children: [
                for (final ble in [true, false])
                  Expanded(
                    child: Padding(
                      padding: const EdgeInsets.symmetric(horizontal: 2),
                      child: FilledButton(
                        style: FilledButton.styleFrom(
                          backgroundColor: useBle == ble ? navy : stage,
                          foregroundColor: useBle == ble ? Colors.white : navy,
                          padding: const EdgeInsets.symmetric(horizontal: 6),
                          minimumSize: const Size(0, 46),
                          shape: RoundedRectangleBorder(
                            borderRadius: BorderRadius.circular(12),
                          ),
                        ),
                        onPressed: () {
                          if (ble == useBle) return;
                          FocusManager.instance.primaryFocus?.unfocus();
                          password.clear();
                          setState(() {
                            useBle = ble;
                            hidden = true;
                            r.problem = '';
                          });
                        },
                        child: FittedBox(
                          child: Row(
                            children: [
                              Icon(
                                ble ? Icons.bluetooth : Icons.wifi,
                                size: 18,
                              ),
                              const SizedBox(width: 5),
                              Text(ble ? 'Bluetooth' : 'Wi-Fi'),
                            ],
                          ),
                        ),
                      ),
                    ),
                  ),
              ],
            ),
            gap,
            if (useBle)
              BlePicker(r)
            else ...[
              const SizedBox(height: 8),
              const Text(
                'Join RoboCore-XXXX in Wi-Fi settings. Stay connected even if your phone says there’s no internet.',
                style: caption,
              ),
              gap,
              TextField(
                controller: password,
                obscureText: hidden,
                autocorrect: false,
                enableSuggestions: false,
                onSubmitted: (_) => connect(),
                decoration: InputDecoration(
                  labelText: 'Wi-Fi password',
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
              TextButton(
                onPressed: () => setState(() => edit = !edit),
                child: Row(
                  children: [
                    const Expanded(child: Text('Robot address')),
                    Flexible(
                      child: Text(
                        address.text,
                        textAlign: TextAlign.end,
                        overflow: TextOverflow.ellipsis,
                        style: caption,
                      ),
                    ),
                    Icon(edit ? Icons.expand_less : Icons.expand_more),
                  ],
                ),
              ),
              if (edit) ...[
                TextField(
                  controller: address,
                  autocorrect: false,
                  keyboardType: TextInputType.url,
                  decoration: const InputDecoration(
                    labelText: 'Local IPv4 address or IP:port',
                  ),
                ),
                gap,
              ],
              action('Connect', Icons.link, connect),
            ],
          ]),
          gap,
          action('Try the simulator', Icons.sports_esports_outlined, () {
            password.clear();
            r.simulate();
            go(2);
          }, secondary: true),
          const SizedBox(height: 5),
          const Text(
            'Works offline without a robot',
            textAlign: TextAlign.center,
            style: caption,
          ),
        ],
        SwitchListTile(
          contentPadding: EdgeInsets.zero,
          title: const Text('Lock landscape', style: caption),
          secondary: const Icon(Icons.screen_rotation_outlined, size: 20),
          value: landscape,
          onChanged: (v) {
            setState(() => landscape = v);
            widget.prefs.setBool('landscape', v);
            _rotate();
          },
        ),
      ],
    );
    final hero = Stack(
      fit: StackFit.expand,
      children: [
        ModelView(r),
        const Positioned(
          left: 14,
          top: 12,
          child: IgnorePointer(
            child: Text(
              'WHEEL-LEG',
              style: TextStyle(
                fontSize: 11,
                fontWeight: FontWeight.w900,
                letterSpacing: 1.4,
                color: navy,
              ),
            ),
          ),
        ),
      ],
    );
    if (wide) {
      return Padding(
        padding: const EdgeInsets.all(14),
        child: Row(
          children: [
            Expanded(child: hero),
            const SizedBox(width: 14),
            Expanded(child: SingleChildScrollView(child: form)),
          ],
        ),
      );
    }
    return Center(
      child: ConstrainedBox(
        constraints: const BoxConstraints(maxWidth: 520),
        child: SingleChildScrollView(
          padding: const EdgeInsets.all(16),
          child: Column(
            children: [
              SizedBox(
                height: (MediaQuery.sizeOf(context).height * .25).clamp(
                  132.0,
                  245.0,
                ),
                child: hero,
              ),
              gap,
              form,
            ],
          ),
        ),
      ),
    );
  }

  @override
  Widget build(BuildContext context) => AnimatedBuilder(
    animation: r,
    builder: (context, _) {
      final size = MediaQuery.sizeOf(context),
          wide = size.width > size.height && size.width >= 540;
      final content = tab == 3
          ? LogScreen(r)
          : tab == 0 || !r.live
          ? connection(wide)
          : tab == 1
          ? TestScreen(r, widget.prefs, wide)
          : Drive(r, wide);
      final body = Material(
        color: bg,
        child: Column(
          children: [
            if (r.notice.isNotEmpty || r.reading?.fault == true)
              Material(
                color: const Color(0xffffe1df),
                child: Row(
                  children: [
                    const SizedBox(width: 14),
                    Expanded(
                      child: Text(
                        r.reading?.fault == true
                            ? 'Motor driver fault'
                            : r.notice,
                        maxLines: 2,
                        overflow: TextOverflow.ellipsis,
                        style: const TextStyle(color: red),
                      ),
                    ),
                    IconButton(
                      onPressed: () => setState(() => r.notice = ''),
                      icon: const Icon(Icons.close, size: 18),
                    ),
                  ],
                ),
              ),
            Expanded(child: content),
          ],
        ),
      );
      final keyboard = MediaQuery.viewInsetsOf(context).bottom > 0;
      return PopScope(
        canPop: tab == 0,
        onPopInvokedWithResult: (popped, result) {
          if (!popped) go(0);
        },
        child: Scaffold(
          backgroundColor: navy,
          body: SafeArea(
            child: Column(
              children: [
                header(wide),
                Expanded(
                  child: wide
                      ? Row(
                          children: [
                            if (!keyboard)
                              SizedBox(width: 72, child: nav(true)),
                            Expanded(child: body),
                          ],
                        )
                      : body,
                ),
                if (!wide && !keyboard) SizedBox(height: 68, child: nav(false)),
              ],
            ),
          ),
        ),
      );
    },
  );
}
