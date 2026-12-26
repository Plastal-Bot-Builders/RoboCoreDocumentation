import 'dart:math';

typedef Json = Map<String, dynamic>;
const degrees = 180 / pi;

Uri endpoint(String input) {
  final parts = input.trim().split(':');
  final ip = InternetV4.parse(parts.first);
  final port = parts.length == 1 ? 81 : int.tryParse(parts.last);
  if (parts.length > 2 ||
      ip == null ||
      port == null ||
      port < 1 ||
      port > 65535) {
    throw const FormatException(
      'Enter a private IPv4 address and optional port.',
    );
  }
  return Uri(scheme: 'ws', host: ip, port: port, path: '/twin');
}

// The board accepts the Wi-Fi password as plain text. Only connect locally.
abstract final class InternetV4 {
  static String? parse(String address) {
    if (address == 'localhost') return '127.0.0.1';
    final bytes = address
        .split('.')
        .map((s) => int.tryParse(s, radix: 10) ?? -1)
        .toList();
    if (bytes.length != 4 || bytes.any((b) => b < 0 || b > 255)) return null;
    final [a, b, _, _] = bytes;
    if (a == 127 ||
        a == 10 ||
        a == 192 && b == 168 ||
        a == 172 && b >= 16 && b <= 31) {
      return bytes.join('.');
    }
    return null;
  }
}

class Wiring {
  Wiring([Json values = const {}]) {
    for (int i = 0; i < 2; i++) {
      motor[i] = values['motor']?[i] ?? i + 1;
      reverse[i] = values['reverse']?[i] ?? (i == 1);
      flip[i] = values['flip']?[i] ?? false;
      servo[i] = values['servo']?[i] ?? i + 1;
      mirrored[i] = values['mirrored']?[i] ?? (i == 1);
      centre[i] = values['centre']?[i] ?? 1500;
    }
    counts = values['counts'] ?? 585;
    pulse = values['pulse'] ?? 11.1;
    level = values['level'] ?? 0.0;
    roll = values['roll'] ?? 0.0;
    low = values['low'] ?? -38.0;
    high = values['high'] ?? 38.0;
  }
  Wiring.board(Json hello) {
    for (int i = 0; i < 2; i++) {
      final w = hello['wheels'][i], h = hello['hips'][i];
      motor[i] = w[0];
      reverse[i] = w[1] == 1;
      flip[i] = w[2] == 1;
      servo[i] = h[0];
      mirrored[i] = h[1] == 1;
    }
    counts = hello['cpt'];
    level = (hello['level'] as num?)?.toDouble() ?? 0;
    front = hello['front'] == -1 ? -1 : 1;
    if (motor.toSet().length != 2 ||
        !motor.contains(1) ||
        !motor.contains(2) ||
        servo.toSet().length != 2 ||
        servo.any((v) => v < 1 || v > 4) ||
        counts <= 0) {
      throw const FormatException('Invalid robot wiring');
    }
  }
  final motor = [1, 2], servo = [1, 2], centre = [1500, 1500];
  final reverse = [false, true],
      flip = [false, false],
      mirrored = [false, true];
  int counts = 585, front = 1;
  double pulse = 11.1, level = 0, roll = 0, low = -38, high = 38;
  Json toJson() => {
    'motor': motor,
    'servo': servo,
    'centre': centre,
    'reverse': reverse,
    'flip': flip,
    'mirrored': mirrored,
    'counts': counts,
    'pulse': pulse,
    'level': level,
    'roll': roll,
    'low': low,
    'high': high,
  };
  int micros(int i, double deg) =>
      (centre[i] + (mirrored[i] ? -1 : 1) * deg * pulse).round().clamp(
        500,
        2500,
      );
  List<String> get commands {
    String wheel(int i) =>
        '${motor[i]} ${reverse[i] ? 1 : 0} ${flip[i] ? 1 : 0}';
    String hip(int i) => '${servo[i]} ${mirrored[i] ? 1 : 0} ${centre[i]}';
    return [
      'wheels ${wheel(0)} ${wheel(1)} $counts',
      'hips ${hip(0)} ${hip(1)} $pulse',
      'level ${level.toStringAsFixed(1)}',
    ];
  }
}

class Reading {
  Reading(Json s, Wiring w, List<int> zero, List<double?> fallback) {
    t = s['t'] as int;
    mode = s['mode'] ?? 'test';
    if (!const [
      'test',
      'idle',
      'fallen',
      'balancing',
      'bench',
      'starting',
      'parking',
    ].contains(mode)) {
      throw const FormatException();
    }
    final [a, x, y, z] = (s['q'] as List).cast<num>();
    pitch =
        w.front *
        (asin((2 * (a * y - x * z)).clamp(-1, 1)) * degrees - w.level);
    roll =
        w.front *
        (atan2(2 * (y * z + a * x), a * a - x * x - y * y + z * z) * degrees -
            w.roll);
    battery = (s['bat'] as num).toDouble();
    temp = (s['temp'] as num?)?.toDouble();
    ready = s['ready'] != 0 && s['ready'] != false;
    fault = s['nfault'] == 1 || s['nfault'] == true;
    speed = (s['vel'] as num?)?.toDouble() ?? 0;
    turn = (s['yaw_rate'] as num?)?.toDouble() ?? 0;
    for (int i = 0; i < 2; i++) {
      final m = w.motor[i] - 1;
      enc[i] = (s['enc'][m] as int) * (w.reverse[i] != w.flip[i] ? -1 : 1);
      counts[i] = enc[i] - zero[i];
      ma[i] = (s['mot_ma']?[m] as num?)?.round() ?? 0;
      hip[i] = (s['hip']?[i] as num?)?.toDouble() ?? fallback[i];
      duty[i] = (s['duty']?[i] as num?)?.toDouble() ?? 0;
    }
    acc = _xyz(s['acc']);
    gyro = _xyz(s['gyr']);
    ref = _xyz(s['ref']);
  }
  static List<double?> _xyz(dynamic a) => [
    for (int i = 0; i < 3; i++) (a?[i] as num?)?.toDouble(),
  ];
  late final int t;
  late final String mode;
  late final bool ready, fault;
  late final double pitch, roll, battery, speed, turn;
  late final double? temp;
  late final List<double?> acc, gyro, ref;
  final enc = [0, 0],
      counts = [0, 0],
      ma = [0, 0],
      hip = <double?>[null, null],
      duty = [0.0, 0.0],
      rpm = [0.0, 0.0];
  static const columns =
      't_ms,pitch_deg,roll_deg,gyro_x,gyro_y,gyro_z,acc_x,acc_y,acc_z,battery_v,counts_left,counts_right,ma_left,ma_right,driver_fault,mode,speed,turn_rate,hip_left,hip_right,duty_left,duty_right,ask_speed,ask_turn,ask_hip';
  String get csv => <Object?>[
    t,
    pitch,
    roll,
    ...gyro,
    ...acc,
    battery,
    ...counts,
    ...ma,
    fault ? 1 : 0,
    mode,
    if (mode == 'test') ...[null, null] else ...[speed, turn],
    ...hip,
    if (mode == 'test') ...[null, null] else ...duty,
    ...ref,
  ].map((v) => v is double ? v.toStringAsFixed(3) : v ?? '').join(',');
}
