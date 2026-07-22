import 'package:flutter/material.dart';
import 'package:shared_preferences/shared_preferences.dart';

class SettingsProvider extends ChangeNotifier {
  SettingsProvider(this._prefs) {
    _soundEnabled = _prefs.getBool(_soundKey) ?? true;
  }

  static const _soundKey = 'sound_enabled';

  final SharedPreferences _prefs;
  late bool _soundEnabled;

  bool get soundEnabled => _soundEnabled;

  Future<void> setSoundEnabled(bool value) async {
    if (_soundEnabled == value) return;
    _soundEnabled = value;
    await _prefs.setBool(_soundKey, value);
    notifyListeners();
  }

  Future<void> toggleSound() => setSoundEnabled(!_soundEnabled);
}
