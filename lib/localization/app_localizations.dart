import 'dart:convert';

import 'package:flutter/services.dart';

class AppLocalizations {
  AppLocalizations(this.localeCode, this._strings);

  final String localeCode;
  final Map<String, String> _strings;

  static Future<AppLocalizations> load(String localeCode) async {
    final path = 'lib/localization/$localeCode.json';
    final jsonString = await rootBundle.loadString(path);
    final Map<String, dynamic> jsonMap =
        json.decode(jsonString) as Map<String, dynamic>;
    final strings = jsonMap.map(
      (key, value) => MapEntry(key, value.toString()),
    );
    return AppLocalizations(localeCode, strings);
  }

  String t(String key) => _strings[key] ?? key;

  bool get isRussian => localeCode == 'ru';
}
