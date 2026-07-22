import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:provider/provider.dart';

import '../app.dart';
import '../models/animal.dart';
import '../providers/locale_provider.dart';
import '../theme/app_theme.dart';
import '../utils/responsive.dart';
import '../widgets/animal_card.dart';
import '../widgets/world_map.dart';
import 'puzzle_screen.dart';

class ContinentScreen extends StatelessWidget {
  const ContinentScreen({super.key, required this.continent});

  final Continent continent;

  @override
  Widget build(BuildContext context) {
    final l10n = context.watch<LocaleProvider>().l10n;
    final color = Color(continent.colorValue);
    final bp = AppBreakpoints.of(context);

    return Scaffold(
      body: Container(
        decoration: BoxDecoration(
          gradient: LinearGradient(
            begin: Alignment.topCenter,
            end: Alignment.bottomCenter,
            colors: [
              color.withValues(alpha: 0.45),
              AppTheme.softCream,
              AppTheme.softMint,
            ],
          ),
        ),
        child: SafeArea(
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.stretch,
            children: [
              Padding(
                padding: EdgeInsets.fromLTRB(8, 4, bp.pagePad, 0),
                child: Row(
                  children: [
                    IconButton(
                      iconSize: bp.isTablet ? 36 : 32,
                      onPressed: () => Navigator.of(context).pop(),
                      icon: const Icon(Icons.arrow_back_rounded),
                    ),
                    ContinentSilhouette(
                      continentId: continent.id,
                      color: color,
                      size: bp.isTablet ? 52 : 42,
                    ),
                    const SizedBox(width: 8),
                    Expanded(
                      child: Text(
                        l10n.t(continent.nameKey),
                        style: TextStyle(
                          fontSize: bp.isTablet ? 28 : 24,
                          fontWeight: FontWeight.w900,
                          color: AppTheme.ink,
                        ),
                      ),
                    ),
                  ],
                ),
              ),
              Padding(
                padding: EdgeInsets.symmetric(horizontal: bp.pagePad + 4),
                child: Text(
                  l10n.t('choose_animal'),
                  style: TextStyle(
                    fontSize: bp.isTablet ? 19 : 17,
                    fontWeight: FontWeight.w600,
                    color: AppTheme.inkSoft,
                  ),
                ),
              ),
              const SizedBox(height: 12),
              Expanded(
                child: Padding(
                  padding: EdgeInsets.symmetric(horizontal: bp.pagePad),
                  child: LayoutBuilder(
                    builder: (context, constraints) {
                      final cols = bp.continentColumns(constraints.maxWidth);
                      return GridView.builder(
                        itemCount: continent.animals.length,
                        gridDelegate: SliverGridDelegateWithFixedCrossAxisCount(
                          crossAxisCount: cols,
                          mainAxisSpacing: bp.isTablet ? 16 : 12,
                          crossAxisSpacing: bp.isTablet ? 16 : 12,
                          childAspectRatio:
                              bp.continentAspect(constraints.maxWidth),
                        ),
                        itemBuilder: (context, index) {
                          final animal = continent.animals[index];
                          return AnimalCard(
                            animal: animal,
                            title: l10n.t(animal.nameKey),
                            onTap: () {
                              HapticFeedback.lightImpact();
                              pushSoft(
                                context,
                                PuzzleScreen(
                                  animals: continent.animals,
                                  initialIndex: index,
                                ),
                              );
                            },
                          );
                        },
                      );
                    },
                  ),
                ),
              ),
            ],
          ),
        ),
      ),
    );
  }
}
