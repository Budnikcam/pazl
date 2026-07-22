import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:provider/provider.dart';

import '../app.dart';
import '../data/animals_data.dart';
import '../models/animal.dart';
import '../providers/locale_provider.dart';
import '../theme/app_theme.dart';
import '../utils/responsive.dart';
import '../widgets/world_map.dart';
import 'continent_screen.dart';
import 'settings_sheet.dart';

class HomeScreen extends StatefulWidget {
  const HomeScreen({super.key});

  @override
  State<HomeScreen> createState() => _HomeScreenState();
}

class _HomeScreenState extends State<HomeScreen> {
  String? _selectedId;

  void _openContinent(Continent continent) {
    setState(() => _selectedId = continent.id);
    pushSoft(context, ContinentScreen(continent: continent));
  }

  @override
  Widget build(BuildContext context) {
    final locale = context.watch<LocaleProvider>();
    final l10n = locale.l10n;
    final bp = AppBreakpoints.of(context);

    return Scaffold(
      body: Container(
        decoration: AppTheme.pageGradient,
        child: SafeArea(
          child: Padding(
            padding: EdgeInsets.fromLTRB(
              bp.pagePad,
              bp.isLandscape ? 6 : 8,
              bp.pagePad,
              bp.isLandscape ? 8 : 12,
            ),
            child: bp.isLandscape
                ? _LandscapeHome(
                    title: l10n.t('app_title'),
                    subtitle: l10n.t('tap_continent_map'),
                    isRussian: locale.isRussian,
                    selectedId: _selectedId,
                    chipWidth: bp.landscapeChipWidth,
                    onOpen: _openContinent,
                    onToggleLocale: () {
                      HapticFeedback.selectionClick();
                      locale.toggleLocale();
                    },
                    onSettings: () => showSettingsSheet(context),
                    nameOf: (c) => l10n.t(c.nameKey),
                  )
                : _PortraitHome(
                    title: l10n.t('app_title'),
                    subtitle: l10n.t('tap_continent_map'),
                    isRussian: locale.isRussian,
                    selectedId: _selectedId,
                    chipHeight: bp.mapChipHeight,
                    onOpen: _openContinent,
                    onToggleLocale: () {
                      HapticFeedback.selectionClick();
                      locale.toggleLocale();
                    },
                    onSettings: () => showSettingsSheet(context),
                    nameOf: (c) => l10n.t(c.nameKey),
                  ),
          ),
        ),
      ),
    );
  }
}

class _PortraitHome extends StatelessWidget {
  const _PortraitHome({
    required this.title,
    required this.subtitle,
    required this.isRussian,
    required this.selectedId,
    required this.chipHeight,
    required this.onOpen,
    required this.onToggleLocale,
    required this.onSettings,
    required this.nameOf,
  });

  final String title;
  final String subtitle;
  final bool isRussian;
  final String? selectedId;
  final double chipHeight;
  final void Function(Continent) onOpen;
  final VoidCallback onToggleLocale;
  final VoidCallback onSettings;
  final String Function(Continent) nameOf;

  @override
  Widget build(BuildContext context) {
    return Column(
      crossAxisAlignment: CrossAxisAlignment.stretch,
      children: [
        _TopBar(
          title: title,
          subtitle: subtitle,
          isRussian: isRussian,
          compact: false,
          onToggleLocale: onToggleLocale,
          onSettings: onSettings,
        ),
        const SizedBox(height: 12),
        Expanded(
          flex: 5,
          child: WorldMap(
            selectedId: selectedId,
            onContinentSelected: onOpen,
          ),
        ),
        const SizedBox(height: 10),
        SizedBox(
          height: chipHeight,
          child: _ContinentChips(
            selectedId: selectedId,
            onOpen: onOpen,
            nameOf: nameOf,
            scrollDirection: Axis.horizontal,
          ),
        ),
      ],
    );
  }
}

class _LandscapeHome extends StatelessWidget {
  const _LandscapeHome({
    required this.title,
    required this.subtitle,
    required this.isRussian,
    required this.selectedId,
    required this.chipWidth,
    required this.onOpen,
    required this.onToggleLocale,
    required this.onSettings,
    required this.nameOf,
  });

  final String title;
  final String subtitle;
  final bool isRussian;
  final String? selectedId;
  final double chipWidth;
  final void Function(Continent) onOpen;
  final VoidCallback onToggleLocale;
  final VoidCallback onSettings;
  final String Function(Continent) nameOf;

  @override
  Widget build(BuildContext context) {
    return Row(
      crossAxisAlignment: CrossAxisAlignment.stretch,
      children: [
        Expanded(
          flex: 7,
          child: WorldMap(
            selectedId: selectedId,
            onContinentSelected: onOpen,
          ),
        ),
        const SizedBox(width: 12),
        SizedBox(
          width: chipWidth,
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.stretch,
            children: [
              _TopBar(
                title: title,
                subtitle: subtitle,
                isRussian: isRussian,
                compact: true,
                onToggleLocale: onToggleLocale,
                onSettings: onSettings,
              ),
              const SizedBox(height: 8),
              Expanded(
                child: _ContinentChips(
                  selectedId: selectedId,
                  onOpen: onOpen,
                  nameOf: nameOf,
                  scrollDirection: Axis.vertical,
                ),
              ),
            ],
          ),
        ),
      ],
    );
  }
}

class _TopBar extends StatelessWidget {
  const _TopBar({
    required this.title,
    required this.subtitle,
    required this.isRussian,
    required this.compact,
    required this.onToggleLocale,
    required this.onSettings,
  });

  final String title;
  final String subtitle;
  final bool isRussian;
  final bool compact;
  final VoidCallback onToggleLocale;
  final VoidCallback onSettings;

  @override
  Widget build(BuildContext context) {
    return Row(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Expanded(
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Text(
                title,
                style: TextStyle(
                  fontSize: compact ? 22 : 28,
                  fontWeight: FontWeight.w900,
                  color: AppTheme.ink,
                  letterSpacing: -0.3,
                ),
              ),
              const SizedBox(height: 2),
              Text(
                subtitle,
                style: TextStyle(
                  fontSize: compact ? 12 : 15,
                  fontWeight: FontWeight.w600,
                  color: AppTheme.inkSoft,
                ),
              ),
            ],
          ),
        ),
        _RoundIconButton(icon: Icons.settings_rounded, onTap: onSettings),
        const SizedBox(width: 8),
        _LanguageChip(isRussian: isRussian, onTap: onToggleLocale),
      ],
    );
  }
}

class _ContinentChips extends StatelessWidget {
  const _ContinentChips({
    required this.selectedId,
    required this.onOpen,
    required this.nameOf,
    required this.scrollDirection,
  });

  final String? selectedId;
  final void Function(Continent) onOpen;
  final String Function(Continent) nameOf;
  final Axis scrollDirection;

  @override
  Widget build(BuildContext context) {
    return ListView.separated(
      scrollDirection: scrollDirection,
      physics: const BouncingScrollPhysics(),
      itemCount: continents.length,
      separatorBuilder: (_, __) => SizedBox(
        width: scrollDirection == Axis.horizontal ? 8 : 0,
        height: scrollDirection == Axis.vertical ? 8 : 0,
      ),
      itemBuilder: (context, index) {
        final c = continents[index];
        final selected = c.id == selectedId;
        final color = Color(c.colorValue);
        return Material(
          color: Colors.white.withValues(alpha: 0.92),
          borderRadius: BorderRadius.circular(18),
          elevation: selected ? 3 : 0,
          child: InkWell(
            borderRadius: BorderRadius.circular(18),
            onTap: () {
              HapticFeedback.lightImpact();
              onOpen(c);
            },
            child: AnimatedContainer(
              duration: const Duration(milliseconds: 180),
              padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 8),
              decoration: BoxDecoration(
                borderRadius: BorderRadius.circular(18),
                border: Border.all(
                  color: selected ? color : color.withValues(alpha: 0.35),
                  width: selected ? 2.5 : 1.2,
                ),
              ),
              child: Row(
                mainAxisSize: scrollDirection == Axis.horizontal
                    ? MainAxisSize.min
                    : MainAxisSize.max,
                children: [
                  ContinentSilhouette(
                    continentId: c.id,
                    color: color,
                    size: 40,
                  ),
                  const SizedBox(width: 8),
                  Flexible(
                    child: Text(
                      nameOf(c),
                      maxLines: 2,
                      overflow: TextOverflow.ellipsis,
                      style: const TextStyle(
                        fontSize: 13,
                        fontWeight: FontWeight.w800,
                        color: AppTheme.ink,
                        height: 1.1,
                      ),
                    ),
                  ),
                ],
              ),
            ),
          ),
        );
      },
    );
  }
}

class _LanguageChip extends StatelessWidget {
  const _LanguageChip({required this.isRussian, required this.onTap});

  final bool isRussian;
  final VoidCallback onTap;

  @override
  Widget build(BuildContext context) {
    return Material(
      color: Colors.white.withValues(alpha: 0.92),
      borderRadius: BorderRadius.circular(18),
      elevation: 1,
      child: InkWell(
        onTap: onTap,
        borderRadius: BorderRadius.circular(18),
        child: Padding(
          padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 10),
          child: Text(
            isRussian ? 'RU' : 'EN',
            style: const TextStyle(
              fontSize: 15,
              fontWeight: FontWeight.w900,
              color: AppTheme.ink,
            ),
          ),
        ),
      ),
    );
  }
}

class _RoundIconButton extends StatelessWidget {
  const _RoundIconButton({required this.icon, required this.onTap});

  final IconData icon;
  final VoidCallback onTap;

  @override
  Widget build(BuildContext context) {
    return Material(
      color: Colors.white.withValues(alpha: 0.92),
      shape: const CircleBorder(),
      elevation: 1,
      child: InkWell(
        customBorder: const CircleBorder(),
        onTap: onTap,
        child: Padding(
          padding: const EdgeInsets.all(10),
          child: Icon(icon, color: AppTheme.ink, size: 24),
        ),
      ),
    );
  }
}
