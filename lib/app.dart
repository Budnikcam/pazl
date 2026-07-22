import 'package:flutter/material.dart';
import 'package:provider/provider.dart';

import 'providers/locale_provider.dart';
import 'screens/splash_screen.dart';
import 'theme/app_theme.dart';
import 'utils/page_transitions.dart';

class AnimalPuzzleApp extends StatelessWidget {
  const AnimalPuzzleApp({super.key});

  @override
  Widget build(BuildContext context) {
    final locale = context.watch<LocaleProvider>();
    final title = locale.ready ? locale.l10n.t('app_title') : 'GEO Pazl';

    return MaterialApp(
      title: title,
      debugShowCheckedModeBanner: false,
      theme: AppTheme.light(),
      builder: (context, child) {
        return MediaQuery(
          data: MediaQuery.of(context).copyWith(
            textScaler: TextScaler.linear(
              MediaQuery.of(context).textScaler.scale(1).clamp(0.85, 1.35),
            ),
          ),
          child: child ?? const SizedBox.shrink(),
        );
      },
      home: locale.ready
          ? const SplashScreen()
          : const Scaffold(
              backgroundColor: AppTheme.softCream,
              body: Center(
                child: CircularProgressIndicator(color: AppTheme.accentTeal),
              ),
            ),
    );
  }
}

/// Shared navigation helper with soft slide+fade.
Future<T?> pushSoft<T extends Object?>(BuildContext context, Widget page) {
  return Navigator.of(context).push<T>(softRoute(page));
}
