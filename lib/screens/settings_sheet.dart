import 'package:flutter/material.dart';
import 'package:provider/provider.dart';

import '../providers/locale_provider.dart';
import '../providers/settings_provider.dart';
import '../theme/app_theme.dart';

Future<void> showSettingsSheet(BuildContext context) {
  return showModalBottomSheet<void>(
    context: context,
    isScrollControlled: true,
    backgroundColor: Colors.transparent,
    builder: (context) => const _SettingsSheet(),
  );
}

class _SettingsSheet extends StatelessWidget {
  const _SettingsSheet();

  @override
  Widget build(BuildContext context) {
    final l10n = context.watch<LocaleProvider>().l10n;
    final settings = context.watch<SettingsProvider>();
    final locale = context.watch<LocaleProvider>();

    return Container(
      margin: const EdgeInsets.all(12),
      padding: const EdgeInsets.fromLTRB(20, 16, 20, 28),
      decoration: BoxDecoration(
        color: Colors.white,
        borderRadius: BorderRadius.circular(28),
        boxShadow: [
          BoxShadow(
            color: Colors.black.withValues(alpha: 0.12),
            blurRadius: 20,
            offset: const Offset(0, 8),
          ),
        ],
      ),
      child: SafeArea(
        top: false,
        child: Column(
          mainAxisSize: MainAxisSize.min,
          crossAxisAlignment: CrossAxisAlignment.stretch,
          children: [
            Center(
              child: Container(
                width: 44,
                height: 5,
                decoration: BoxDecoration(
                  color: Colors.brown.shade100,
                  borderRadius: BorderRadius.circular(99),
                ),
              ),
            ),
            const SizedBox(height: 16),
            Text(
              l10n.t('settings'),
              textAlign: TextAlign.center,
              style: const TextStyle(
                fontSize: 22,
                fontWeight: FontWeight.w900,
                color: AppTheme.ink,
              ),
            ),
            const SizedBox(height: 18),
            _SettingsTile(
              icon: Icons.language_rounded,
              title: l10n.t('language'),
              trailing: SegmentedButton<String>(
                segments: const [
                  ButtonSegment(value: 'ru', label: Text('RU')),
                  ButtonSegment(value: 'en', label: Text('EN')),
                ],
                selected: {locale.localeCode},
                onSelectionChanged: (values) {
                  locale.setLocale(values.first);
                },
              ),
            ),
            const SizedBox(height: 10),
            _SettingsTile(
              icon: Icons.volume_up_rounded,
              title: l10n.t('sound'),
              trailing: Switch.adaptive(
                value: settings.soundEnabled,
                activeColor: AppTheme.accentTeal,
                onChanged: settings.setSoundEnabled,
              ),
            ),
            const SizedBox(height: 10),
            ListTile(
              contentPadding: EdgeInsets.zero,
              leading: const CircleAvatar(
                backgroundColor: Color(0xFFE0F2F1),
                child: Icon(Icons.privacy_tip_outlined, color: AppTheme.accentTeal),
              ),
              title: Text(
                l10n.t('privacy_policy'),
                style: const TextStyle(fontWeight: FontWeight.w700),
              ),
              trailing: const Icon(Icons.chevron_right_rounded),
              onTap: () {
                Navigator.pop(context);
                Navigator.of(context).push(
                  MaterialPageRoute(builder: (_) => const PrivacyScreen()),
                );
              },
            ),
            const SizedBox(height: 8),
            Text(
              l10n.t('version_label').replaceAll('{v}', '1.0.0'),
              textAlign: TextAlign.center,
              style: TextStyle(color: Colors.brown.shade300, fontSize: 13),
            ),
          ],
        ),
      ),
    );
  }
}

class _SettingsTile extends StatelessWidget {
  const _SettingsTile({
    required this.icon,
    required this.title,
    required this.trailing,
  });

  final IconData icon;
  final String title;
  final Widget trailing;

  @override
  Widget build(BuildContext context) {
    return Container(
      padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 8),
      decoration: BoxDecoration(
        color: const Color(0xFFFFF8E7),
        borderRadius: BorderRadius.circular(18),
      ),
      child: Row(
        children: [
          Icon(icon, color: AppTheme.inkSoft),
          const SizedBox(width: 10),
          Expanded(
            child: Text(
              title,
              style: const TextStyle(
                fontWeight: FontWeight.w700,
                fontSize: 16,
                color: AppTheme.ink,
              ),
            ),
          ),
          trailing,
        ],
      ),
    );
  }
}

class PrivacyScreen extends StatelessWidget {
  const PrivacyScreen({super.key});

  @override
  Widget build(BuildContext context) {
    final l10n = context.watch<LocaleProvider>().l10n;
    return Scaffold(
      appBar: AppBar(title: Text(l10n.t('privacy_policy'))),
      body: Container(
        decoration: AppTheme.pageGradient,
        child: ListView(
          padding: const EdgeInsets.all(20),
          children: [
            Text(
              l10n.t('privacy_body'),
              style: const TextStyle(
                fontSize: 16,
                height: 1.45,
                fontWeight: FontWeight.w500,
                color: AppTheme.ink,
              ),
            ),
          ],
        ),
      ),
    );
  }
}
