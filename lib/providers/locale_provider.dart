import 'package:flutter/material.dart';
import 'package:shared_preferences/shared_preferences.dart';

import '../localization/app_localizations.dart';

class LocaleProvider extends ChangeNotifier {
  LocaleProvider() {
    _load();
  }

  /// Sync provider for tests / screenshots.
  LocaleProvider.preloaded(AppLocalizations l10n)
      : _localeCode = l10n.localeCode,
        _l10n = l10n,
        _ready = true;

  static const _prefsKey = 'locale_code';

  String _localeCode = 'ru';
  AppLocalizations? _l10n;
  bool _ready = false;

  String get localeCode => _localeCode;
  AppLocalizations get l10n => _l10n!;
  bool get ready => _ready;
  bool get isRussian => _localeCode == 'ru';

  Future<void> _load() async {
    final prefs = await SharedPreferences.getInstance();
    _localeCode = prefs.getString(_prefsKey) ?? 'ru';
    _l10n = await AppLocalizations.load(_localeCode);
    _ready = true;
    notifyListeners();
  }

  Future<void> setLocale(String code) async {
    if (code == _localeCode && _ready) return;
    _localeCode = code;
    _l10n = await AppLocalizations.load(code);
    final prefs = await SharedPreferences.getInstance();
    await prefs.setString(_prefsKey, code);
    notifyListeners();
  }

  Future<void> toggleLocale() async {
    await setLocale(isRussian ? 'en' : 'ru');
  }
}
