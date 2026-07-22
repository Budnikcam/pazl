import 'package:flutter_test/flutter_test.dart';
import 'package:shared_preferences/shared_preferences.dart';

import 'package:animal_puzzle/data/animals_data.dart';
import 'package:animal_puzzle/localization/app_localizations.dart';

void main() {
  TestWidgetsFlutterBinding.ensureInitialized();

  setUp(() {
    SharedPreferences.setMockInitialValues({});
  });

  test('animals data has 6 continents and 36 animals', () {
    expect(continents.length, 6);
    final total = continents.fold<int>(0, (sum, c) => sum + c.animals.length);
    expect(total, 36);
  });

  test('ru and en localization load including settings keys', () async {
    final ru = await AppLocalizations.load('ru');
    final en = await AppLocalizations.load('en');
    expect(ru.t('animal_lion'), 'Лев');
    expect(en.t('animal_lion'), 'Lion');
    expect(ru.t('settings'), 'Настройки');
    expect(en.t('privacy_policy'), 'Privacy Policy');
  });
}
