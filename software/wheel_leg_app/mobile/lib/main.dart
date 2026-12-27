import 'dart:convert';
import 'package:material_ui/material_ui.dart';
import 'package:flutter/services.dart';
import 'package:shared_preferences/shared_preferences.dart';
import 'board.dart';
import 'ble_picker.dart';
import 'controller.dart';
import 'symbols.dart';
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
      fontFamily: 'Barlow',
      focusColor: focus.withValues(alpha: .2),
      dividerTheme: const DividerThemeData(color: line, thickness: 1),
      textButtonTheme: TextButtonThemeData(
        style: TextButton.styleFrom(
          foregroundColor: navy,
          textStyle: labelStyle,
          minimumSize: const Size(48, 48),
          shape: const RoundedRectangleBorder(borderRadius: corners),
        ),
      ),
      switchTheme: SwitchThemeData(
        trackColor: WidgetStateProperty.resolveWith(
          (states) => states.contains(WidgetState.selected) ? navy : stage,
        ),
        thumbColor: WidgetStateProperty.resolveWith(
          (states) => states.contains(WidgetState.selected) ? gold : muted,
        ),
      ),
      colorScheme: ColorScheme.fromSeed(
        seedColor: navy,
        primary: navy,
        onPrimary: Colors.white,
        onSurface: navy,
        error: red,
        secondary: gold,
        surface: Colors.white,
      ),
      scaffoldBackgroundColor: bg,
      inputDecorationTheme: InputDecorationTheme(
        filled: true,
        labelStyle: caption,
        errorMaxLines: 3,
        enabledBorder: const OutlineInputBorder(
          borderRadius: corners,
          borderSide: BorderSide(color: line),
        ),
        focusedBorder: const OutlineInputBorder(
          borderRadius: corners,
          borderSide: BorderSide(width: 2, color: focus),
        ),
        errorBorder: const OutlineInputBorder(
          borderRadius: corners,
          borderSide: BorderSide(color: red),
        ),
        fillColor: bg,
        border: OutlineInputBorder(
          borderRadius: BorderRadius.circular(12),
          borderSide: BorderSide.none,
        ),
      ),
      sliderTheme: const SliderThemeData(
        trackHeight: 6,
        activeTrackColor: navy,
        inactiveTrackColor: line,
        overlayColor: Color(0x24f6b821),
        thumbShape: RoundSliderThumbShape(enabledThumbRadius: 11, elevation: 3),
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
  String? wifiError, addressError;
  bool hidden = true, edit = false, landscape = false;
  static const names = ['Robot', 'Test', 'Drive', 'Log'];
  static const icons = [
    RoboSymbols.robot,
    RoboSymbols.test,
    RoboSymbols.drive,
    RoboSymbols.log,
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
    setState(() {
      wifiError = password.text.isEmpty ? 'Enter the Wi-Fi password.' : null;
      try {
        endpoint(address.text);
        addressError = null;
      } on FormatException catch (error) {
        addressError = error.message;
        edit = true;
      }
    });
    if (wifiError != null || addressError != null) return;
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
    final statusColor = !r.live
        ? const Color(0xffb5c6d9)
        : r.reading!.fault
        ? const Color(0xffff8691)
        : r.simulated
        ? gold
        : const Color(0xff59dfaa);
    final dense =
        r.live &&
        MediaQuery.textScalerOf(context).scale(15) > 18 &&
        MediaQuery.sizeOf(context).width < 400;
    final status = Semantics(
      button: true,
      label: 'Robot connection',
      child: InkWell(
        onTap: () => go(0),
        borderRadius: corners,
        child: SizedBox(
          height: 48,
          child: Center(
            child: FittedBox(
              fit: BoxFit.scaleDown,
              child: Padding(
                padding: const EdgeInsets.symmetric(horizontal: 8),
                child: Row(
                  mainAxisSize: MainAxisSize.min,
                  children: [
                    Icon(Icons.circle, size: 9, color: statusColor),
                    const SizedBox(width: 8),
                    Text(
                      state,
                      style: labelStyle.copyWith(
                        color: Colors.white,
                        fontSize: 15,
                        fontFeatures: const [FontFeature.tabularFigures()],
                      ),
                    ),
                  ],
                ),
              ),
            ),
          ),
        ),
      ),
    );
    return SizedBox(
      height: wide ? 56 : 64,
      child: Padding(
        padding: const EdgeInsets.only(left: gutter, right: 12),
        child: Row(
          children: [
            if (!dense)
              Expanded(
                child: Align(
                  alignment: Alignment.centerLeft,
                  child: Image.asset(
                    'assets/wordmark.png',
                    color: Colors.white,
                    width: wide ? 112 : 120,
                    cacheWidth: 480,
                    semanticLabel: 'RoboCore Zambia',
                  ),
                ),
              ),
            if (r.recording)
              const Padding(
                padding: EdgeInsets.only(right: 4),
                child: Icon(
                  Icons.fiber_manual_record,
                  semanticLabel: 'Recording',
                  color: Color(0xffff8691),
                  size: 16,
                ),
              ),
            if (dense) Expanded(child: status) else status,
            if (r.live) ...[
              const SizedBox(width: 4),
              action('STOP', Icons.stop_rounded, r.stop, color: red),
            ],
          ],
        ),
      ),
    );
  }

  Widget nav(bool wide) => Material(
    color: instrument,
    child: Flex(
      direction: wide ? Axis.vertical : Axis.horizontal,
      children: [
        for (int i = 0; i < names.length; i++)
          Expanded(
            child: Semantics(
              selected: tab == i,
              button: true,
              child: InkWell(
                onTap: () => go(i),
                child: Stack(
                  alignment: Alignment.center,
                  children: [
                    if (tab == i)
                      Align(
                        alignment: wide
                            ? Alignment.centerLeft
                            : Alignment.topCenter,
                        child: Container(
                          width: wide ? 4 : 36,
                          height: wide ? 36 : 3,
                          decoration: const BoxDecoration(
                            color: gold,
                            borderRadius: corners,
                          ),
                        ),
                      ),
                    Padding(
                      padding: const EdgeInsets.symmetric(vertical: 6),
                      child: FittedBox(
                        fit: BoxFit.scaleDown,
                        child: Column(
                          mainAxisSize: MainAxisSize.min,
                          children: [
                            Icon(
                              icons[i],
                              size: 26,
                              color: tab == i ? gold : cream,
                            ),
                            const SizedBox(height: 2),
                            Text(
                              names[i],
                              style: labelStyle.copyWith(
                                fontSize: 14,
                                color: tab == i ? gold : paleInk,
                                fontWeight: tab == i
                                    ? FontWeight.w600
                                    : FontWeight.w400,
                              ),
                            ),
                          ],
                        ),
                      ),
                    ),
                  ],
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
    final compact = MediaQuery.sizeOf(context).height < 660;
    void setLandscape(bool value) {
      setState(() => landscape = value);
      widget.prefs.setBool('landscape', value);
      _rotate();
    }

    final lock = SwitchListTile(
      contentPadding: const EdgeInsets.symmetric(horizontal: gutter),
      title: const Text('Lock landscape', style: caption),
      secondary: const Icon(
        Icons.screen_rotation_outlined,
        size: 20,
        color: muted,
      ),
      value: landscape,
      onChanged: setLandscape,
    );
    final form = Column(
      crossAxisAlignment: CrossAxisAlignment.stretch,
      mainAxisSize: MainAxisSize.min,
      children: [
        if (r.problem.isNotEmpty) ...[warning(r.problem), gap],
        if (s != null)
          panel([
            heading(
              r.simulated ? 'Simulator' : 'Connected',
              r.simulated
                  ? RoboSymbols.simulator
                  : r.bluetooth
                  ? Icons.bluetooth_connected
                  : RoboSymbols.signal,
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
              warning(
                'Disconnecting leaves the robot standing. Hold it and press USER to switch it off.',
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
              r.bluetooth ? Icons.bluetooth : RoboSymbols.signal,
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
            heading(switch (tab) {
              1 => 'Connect for bench tests',
              2 => 'Connect to drive',
              _ => 'Connect to robot',
            }, RoboSymbols.robot),
            if (compact) const SizedBox(height: 8) else gap,
            segments<bool>(
              options: const [true, false],
              selected: useBle,
              label: (ble) => ble ? 'Bluetooth' : 'Wi-Fi',
              icon: (ble) => ble ? Icons.bluetooth : RoboSymbols.signal,
              select: (ble) {
                if (ble == useBle) return;
                FocusManager.instance.primaryFocus?.unfocus();
                password.clear();
                setState(() {
                  useBle = ble;
                  wifiError = addressError = null;
                  hidden = true;
                  r.problem = '';
                });
              },
            ),
            if (compact) const SizedBox(height: 8) else gap,
            if (useBle)
              BlePicker(r)
            else ...[
              const Text(
                'Join RoboCore-XXXX in Wi-Fi settings. Stay connected even without internet.',
                style: caption,
              ),
              gap,
              TextField(
                controller: password,
                onChanged: (_) {
                  if (wifiError != null) setState(() => wifiError = null);
                },
                obscureText: hidden,
                autocorrect: false,
                enableSuggestions: false,
                onSubmitted: (_) => connect(),
                decoration: InputDecoration(
                  labelText: 'Wi-Fi password',
                  errorText: wifiError,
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
                  onChanged: (_) => setState(() => addressError = null),
                  autocorrect: false,
                  keyboardType: TextInputType.url,
                  decoration: InputDecoration(
                    errorText: addressError,
                    labelText: 'Local IPv4 address or IP:port',
                  ),
                ),
                gap,
              ],
              action('Connect', Icons.link, connect),
            ],
          ], padding: compact ? 12 : gutter),
          gap,
          Material(
            color: Colors.white,
            shape: const RoundedRectangleBorder(
              borderRadius: panelCorners,
              side: BorderSide(color: line),
            ),
            clipBehavior: Clip.antiAlias,
            child: ListTile(
              contentPadding: const EdgeInsets.symmetric(horizontal: gutter),
              leading: iconTile(RoboSymbols.simulator),
              title: const Text('Try the simulator', style: labelStyle),
              subtitle: compact
                  ? null
                  : const Text(
                      'Practice offline without a robot',
                      style: caption,
                    ),
              trailing: const Icon(Icons.chevron_right_rounded, color: navy),
              onTap: () {
                FocusManager.instance.primaryFocus?.unfocus();
                password.clear();
                r.simulate();
                go(tab == 1 ? 1 : 2);
              },
            ),
          ),
        ],
        if (!wide && !compact) lock,
      ],
    );
    final hero = Stack(
      fit: StackFit.expand,
      children: [
        ModelView(r),
        if (compact && !wide)
          Positioned(
            top: 0,
            right: 0,
            child: IconButton(
              tooltip: landscape ? 'Unlock rotation' : 'Lock landscape',
              onPressed: () => setLandscape(!landscape),
              icon: Icon(
                landscape
                    ? Icons.screen_lock_landscape
                    : Icons.screen_rotation_outlined,
                size: 22,
                color: navy,
              ),
            ),
          ),
        const Positioned(
          left: 16,
          top: 14,
          child: IgnorePointer(
            child: Row(
              children: [
                SizedBox(width: 4, height: 16, child: ColoredBox(color: gold)),
                SizedBox(width: 6),
                Text(
                  'WHEEL-LEG',
                  style: TextStyle(
                    fontFamily: 'BarlowCondensed',
                    fontWeight: FontWeight.w700,
                    letterSpacing: 1.2,
                    fontSize: 16,
                    color: navy,
                  ),
                ),
              ],
            ),
          ),
        ),
      ],
    );
    if (wide) {
      return Padding(
        padding: EdgeInsets.all(
          MediaQuery.sizeOf(context).height < 360 ? 8 : gutter,
        ),
        child: Row(
          children: [
            Expanded(
              child: LayoutBuilder(
                builder: (context, size) => Column(
                  children: [
                    Expanded(child: hero),
                    if (size.maxHeight >= 148) lock,
                  ],
                ),
              ),
            ),
            const SizedBox(width: gutter),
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
                height: compact
                    ? 100
                    : (MediaQuery.sizeOf(context).height * .29).clamp(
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
                color: warningSurface,
                child: Row(
                  children: [
                    const SizedBox(width: gutter),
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
                    if (r.reading?.fault == true)
                      const Padding(
                        padding: EdgeInsets.all(12),
                        child: Icon(Icons.warning_amber_rounded, color: red),
                      )
                    else
                      IconButton(
                        tooltip: 'Dismiss alert',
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
