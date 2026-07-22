# GEO Pazl

Офлайн-пазл для детей: 6 континентов × 6 животных = 36 пазлов, 12 элементов с замочками, RU/EN, конфетти и звук победы. Карта и экраны адаптируются к портрету и ландшафту.

## Быстрый старт
```bash
flutter pub get
flutter run
```

## Релизные сборки
```bash
# Google Play (AAB)
flutter build appbundle --release

# APK (тест)
flutter build apk --release
```

Подпись Android: скопируйте `android/key.properties.example` → `android/key.properties` и создайте keystore (инструкция в `docs/STORE_PUBLISH.md`).

iOS IPA — только на macOS с Apple Developer аккаунтом.

## Публикация
См. **[docs/STORE_PUBLISH.md](docs/STORE_PUBLISH.md)** и **[docs/privacy_policy.md](docs/privacy_policy.md)**.

## ID
- Android / iOS: `com.kids.animalpuzzle`
- Version: `1.0.0+1`
