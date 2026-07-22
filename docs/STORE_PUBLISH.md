# GEO Pazl — Store publish checklist

## Identifiers
- **Android applicationId:** `com.kids.animalpuzzle`
- **iOS Bundle ID:** `com.kids.animalpuzzle`
- **Version:** `1.0.0+1` (name+build in `pubspec.yaml`)

## What is already done in the project
- Portrait + landscape, adaptive map/puzzle layouts, splash, settings (language + sound)
- In-app Privacy Policy screen (required for stores)
- No ads, no analytics SDKs, no login, no IAP
- Android release minify + resource shrink
- Upload keystore support via `android/key.properties`
- App icons (Android adaptive + iOS AppIcon)
- Localized app name RU/EN on Android
- iOS `ITSAppUsesNonExemptEncryption = false`

## Google Play (AAB)
1. Create app in Play Console → category **Education** / **Puzzle**, audience **Kids / Designed for Families**.
2. Host privacy policy URL (copy text from in-app screen or `docs/privacy_policy.md`).
3. Build:
   ```bash
   flutter build appbundle --release
   ```
   Output: `build/app/outputs/bundle/release/app-release.aab`
4. Upload AAB, complete Data safety form: **no data collected**.
5. Content rating questionnaire, target age, store listing (screenshots).
6. Keep `android/upload-keystore.jks` + `android/key.properties` **private forever**.

## App Store (IPA — needs macOS + Apple Developer)
1. Create App ID `com.kids.animalpuzzle` in Apple Developer.
2. In Xcode: Signing & Capabilities → your Team.
3. Build:
   ```bash
   flutter build ipa --release
   ```
4. Upload with Transporter / Xcode Organizer.
5. App Privacy: Data Not Collected.
6. Age rating for kids puzzle; no unrestricted web.

## Store listing copy (EN)
**Title:** GEO Pazl  
**Subtitle:** 36 animals · 6 continents  
**Description:** Fun jigsaw puzzles for kids. Choose a continent on the world map, pick an animal, and build a 12-piece puzzle with snap-in pieces, confetti, and victory sound. Russian & English. Offline. No ads. Works in portrait and landscape.

## Store listing copy (RU)
**Название:** GEO Pazl  
**Описание:** Весёлые пазлы для детей: карта мира, 6 континентов, 36 животных, 12 элементов с замочками, конфетти и звук победы. Русский и английский. Офлайн. Без рекламы. Портрет и ландшафт.

## Screenshots needed
Phone portrait: Home · Continent · Puzzle (in progress) · Victory.  
Optional tablet if you enable iPad.

## Before submit
- [ ] Replace contact email in privacy text if needed
- [ ] Create Play / App Store listings
- [ ] Generate screenshots on a real device
- [ ] Confirm signing keystore backed up
- [ ] Bump `version:` in pubspec for each upload
