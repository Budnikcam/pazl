import 'dart:math';

import 'package:confetti/confetti.dart';
import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:provider/provider.dart';

import '../models/animal.dart';
import '../providers/locale_provider.dart';
import '../providers/settings_provider.dart';
import '../theme/app_theme.dart';
import '../utils/audio_player.dart';
import '../utils/confetti_helper.dart';
import '../utils/responsive.dart';
import '../widgets/puzzle_board.dart';
import '../widgets/puzzle_piece.dart';

/// Puzzle browser: swipe / arrows to move between animals of one continent.
class PuzzleScreen extends StatefulWidget {
  const PuzzleScreen({
    super.key,
    required this.animals,
    this.initialIndex = 0,
  });

  final List<Animal> animals;
  final int initialIndex;

  @override
  State<PuzzleScreen> createState() => _PuzzleScreenState();
}

class _PuzzleScreenState extends State<PuzzleScreen> {
  late final PageController _pageController;
  late int _index;

  @override
  void initState() {
    super.initState();
    _index = widget.initialIndex.clamp(0, widget.animals.length - 1);
    _pageController = PageController(initialPage: _index);
  }

  @override
  void dispose() {
    _pageController.dispose();
    super.dispose();
  }

  void _goTo(int page) {
    if (page < 0 || page >= widget.animals.length) return;
    HapticFeedback.selectionClick();
    _pageController.animateToPage(
      page,
      duration: const Duration(milliseconds: 320),
      curve: Curves.easeOutCubic,
    );
  }

  @override
  Widget build(BuildContext context) {
    final l10n = context.watch<LocaleProvider>().l10n;
    final animal = widget.animals[_index];
    final canPrev = _index > 0;
    final canNext = _index < widget.animals.length - 1;

    return Scaffold(
      body: Container(
        decoration: AppTheme.pageGradient,
        child: SafeArea(
          child: Column(
            children: [
              Padding(
                padding: const EdgeInsets.fromLTRB(4, 0, 4, 0),
                child: Row(
                  children: [
                    IconButton(
                      iconSize: 32,
                      onPressed: () => Navigator.of(context).pop(),
                      icon: const Icon(Icons.arrow_back_rounded),
                    ),
                    IconButton(
                      iconSize: 30,
                      onPressed: canPrev ? () => _goTo(_index - 1) : null,
                      icon: const Icon(Icons.chevron_left_rounded),
                    ),
                    Expanded(
                      child: Column(
                        children: [
                          Text(
                            l10n.t(animal.nameKey),
                            textAlign: TextAlign.center,
                            style: const TextStyle(
                              fontSize: 20,
                              fontWeight: FontWeight.w900,
                              color: AppTheme.ink,
                            ),
                          ),
                          Text(
                            l10n.t('swipe_puzzles'),
                            textAlign: TextAlign.center,
                            style: const TextStyle(
                              fontSize: 12,
                              fontWeight: FontWeight.w600,
                              color: AppTheme.inkSoft,
                            ),
                          ),
                          const SizedBox(height: 4),
                          _PageDots(
                            count: widget.animals.length,
                            index: _index,
                          ),
                        ],
                      ),
                    ),
                    IconButton(
                      iconSize: 30,
                      onPressed: canNext ? () => _goTo(_index + 1) : null,
                      icon: const Icon(Icons.chevron_right_rounded),
                    ),
                    const SizedBox(width: 8),
                  ],
                ),
              ),
              Expanded(
                child: PageView.builder(
                  controller: _pageController,
                  itemCount: widget.animals.length,
                  onPageChanged: (i) => setState(() => _index = i),
                  itemBuilder: (context, i) {
                    return _AnimalPuzzlePage(
                      key: ValueKey(widget.animals[i].id),
                      animal: widget.animals[i],
                    );
                  },
                ),
              ),
            ],
          ),
        ),
      ),
    );
  }
}

class _PageDots extends StatelessWidget {
  const _PageDots({required this.count, required this.index});

  final int count;
  final int index;

  @override
  Widget build(BuildContext context) {
    return Row(
      mainAxisAlignment: MainAxisAlignment.center,
      children: List.generate(count, (i) {
        final active = i == index;
        return AnimatedContainer(
          duration: const Duration(milliseconds: 200),
          margin: const EdgeInsets.symmetric(horizontal: 3),
          width: active ? 14 : 7,
          height: 7,
          decoration: BoxDecoration(
            color: active ? AppTheme.accentTeal : const Color(0xFFB0BEC5),
            borderRadius: BorderRadius.circular(4),
          ),
        );
      }),
    );
  }
}

class _AnimalPuzzlePage extends StatefulWidget {
  const _AnimalPuzzlePage({super.key, required this.animal});

  final Animal animal;

  @override
  State<_AnimalPuzzlePage> createState() => _AnimalPuzzlePageState();
}

class _AnimalPuzzlePageState extends State<_AnimalPuzzlePage>
    with AutomaticKeepAliveClientMixin {
  static const int cols = 4;
  static const int rows = 3;
  static const int totalPieces = cols * rows;

  late final ImageProvider _image;
  late final VictoryAudioPlayer _audio;
  late final ConfettiHelper _confetti;
  late List<int> _trayPieces;
  final Set<int> _placed = {};
  bool _completed = false;

  @override
  bool get wantKeepAlive => true;

  @override
  void initState() {
    super.initState();
    _image = AssetImage(widget.animal.imageAsset);
    _audio = VictoryAudioPlayer();
    _confetti = ConfettiHelper();
    _resetPuzzle(shuffle: true);
  }

  @override
  void dispose() {
    _audio.dispose();
    _confetti.dispose();
    super.dispose();
  }

  void _resetPuzzle({required bool shuffle}) {
    _placed.clear();
    _completed = false;
    _trayPieces = List<int>.generate(totalPieces, (i) => i);
    if (shuffle) {
      _trayPieces.shuffle(Random());
    }
    setState(() {});
  }

  Future<void> _onPiecePlaced(int index) async {
    if (_placed.contains(index) || _completed) return;

    setState(() {
      _placed.add(index);
      _trayPieces.remove(index);
    });
    HapticFeedback.mediumImpact();

    if (_placed.length == totalPieces) {
      setState(() => _completed = true);
      _confetti.celebrate();
      final soundOn = context.read<SettingsProvider>().soundEnabled;
      if (soundOn) {
        await _audio.playVictory();
      }
    }
  }

  @override
  Widget build(BuildContext context) {
    super.build(context);
    final l10n = context.watch<LocaleProvider>().l10n;
    final isLandscape =
        MediaQuery.orientationOf(context) == Orientation.landscape;

    final board = Padding(
      padding: AppBreakpoints.of(context).puzzleBoardPad,
      child: Center(
        child: PuzzleBoard(
          image: _image,
          placed: _placed,
          onPiecePlaced: _onPiecePlaced,
          cols: cols,
          rows: rows,
        ),
      ),
    );

    final side = _completed
        ? _VictoryActions(
            playAgainLabel: l10n.t('play_again'),
            chooseAnotherLabel: l10n.t('choose_another'),
            onPlayAgain: () => _resetPuzzle(shuffle: true),
            onChooseAnother: () => Navigator.of(context).pop(),
          )
        : _PieceTray(
            image: _image,
            pieces: _trayPieces,
            cols: cols,
            rows: rows,
          );

    return Stack(
      children: [
        if (isLandscape)
          Row(
            children: [
              Expanded(flex: 6, child: board),
              Expanded(flex: 4, child: side),
            ],
          )
        else
          Column(
            children: [
              Text(
                _completed ? l10n.t('well_done') : l10n.t('puzzle_hint'),
                style: TextStyle(
                  fontSize: 14,
                  fontWeight: FontWeight.w600,
                  color: _completed
                      ? const Color(0xFF43A047)
                      : AppTheme.inkSoft,
                ),
              ),
              if (!_completed)
                Text(
                  l10n.t('swipe_pieces'),
                  style: const TextStyle(
                    fontSize: 12,
                    fontWeight: FontWeight.w600,
                    color: AppTheme.inkSoft,
                  ),
                ),
              const SizedBox(height: 4),
              Expanded(flex: 6, child: board),
              const SizedBox(height: 8),
              Expanded(flex: 3, child: side),
            ],
          ),
        Align(
          alignment: Alignment.topCenter,
          child: ConfettiWidget(
            confettiController: _confetti.controller,
            blastDirectionality: BlastDirectionality.explosive,
            shouldLoop: false,
            numberOfParticles: 30,
            maxBlastForce: 28,
            minBlastForce: 10,
            emissionFrequency: 0.05,
            gravity: 0.25,
            colors: ConfettiHelper.kidColors,
          ),
        ),
      ],
    );
  }
}

class _PieceTray extends StatefulWidget {
  const _PieceTray({
    required this.image,
    required this.pieces,
    required this.cols,
    required this.rows,
  });

  final ImageProvider image;
  final List<int> pieces;
  final int cols;
  final int rows;

  @override
  State<_PieceTray> createState() => _PieceTrayState();
}

class _PieceTrayState extends State<_PieceTray> {
  @override
  Widget build(BuildContext context) {
    final bp = AppBreakpoints.of(context);
    final pieces = widget.pieces;

    return Container(
      margin: EdgeInsets.fromLTRB(
        bp.isTablet ? 20 : 12,
        0,
        bp.isTablet ? 20 : 12,
        bp.isTablet ? 16 : 12,
      ),
      padding: const EdgeInsets.fromLTRB(10, 8, 10, 8),
      decoration: BoxDecoration(
        color: Colors.white.withValues(alpha: 0.9),
        borderRadius: BorderRadius.circular(24),
        border: Border.all(color: const Color(0xFFBCAAA4)),
      ),
      child: LayoutBuilder(
        builder: (context, constraints) {
          final coreW = bp.pieceCoreWidth(constraints.maxWidth);
          final coreH = coreW * (widget.cols / widget.rows);
          // Full piece size includes jigsaw tabs — keep row from clipping outlines.
          final tab = coreW < coreH ? coreW * 0.26 : coreH * 0.26;
          final itemW = coreW + tab * 2;
          final itemH = coreH + tab * 2;

          return ScrollConfiguration(
            behavior: const _NoGlowBehavior(),
            child: Center(
              child: SizedBox(
                height: itemH,
                child: ListView.separated(
                  scrollDirection: Axis.horizontal,
                  physics: const BouncingScrollPhysics(),
                  clipBehavior: Clip.hardEdge,
                  padding: const EdgeInsets.symmetric(horizontal: 4),
                  itemCount: pieces.length,
                  separatorBuilder: (_, __) => const SizedBox(width: 8),
                  itemBuilder: (context, i) {
                    final index = pieces[i];
                    return SizedBox(
                      width: itemW,
                      height: itemH,
                      child: LongPressDraggable<int>(
                        data: index,
                        delay: const Duration(milliseconds: 160),
                        feedback: Material(
                          color: Colors.transparent,
                          elevation: 10,
                          child: PuzzlePiece(
                            image: widget.image,
                            pieceIndex: index,
                            cols: widget.cols,
                            rows: widget.rows,
                            coreWidth: coreW * 1.1,
                            coreHeight: coreH * 1.1,
                          ),
                        ),
                        childWhenDragging: PuzzlePiece(
                          image: widget.image,
                          pieceIndex: index,
                          cols: widget.cols,
                          rows: widget.rows,
                          coreWidth: coreW,
                          coreHeight: coreH,
                          dimmed: true,
                        ),
                        child: PuzzlePiece(
                          image: widget.image,
                          pieceIndex: index,
                          cols: widget.cols,
                          rows: widget.rows,
                          coreWidth: coreW,
                          coreHeight: coreH,
                        ),
                      ),
                    );
                  },
                ),
              ),
            ),
          );
        },
      ),
    );
  }
}

/// Hides Android/iOS overscroll glow that looked like a line on the right.
class _NoGlowBehavior extends ScrollBehavior {
  const _NoGlowBehavior();

  @override
  Widget buildOverscrollIndicator(
    BuildContext context,
    Widget child,
    ScrollableDetails details,
  ) {
    return child;
  }
}

class _VictoryActions extends StatelessWidget {
  const _VictoryActions({
    required this.playAgainLabel,
    required this.chooseAnotherLabel,
    required this.onPlayAgain,
    required this.onChooseAnother,
  });

  final String playAgainLabel;
  final String chooseAnotherLabel;
  final VoidCallback onPlayAgain;
  final VoidCallback onChooseAnother;

  @override
  Widget build(BuildContext context) {
    return Padding(
      padding: const EdgeInsets.fromLTRB(20, 8, 20, 20),
      child: Column(
        mainAxisAlignment: MainAxisAlignment.center,
        children: [
          ElevatedButton.icon(
            onPressed: onPlayAgain,
            icon: const Icon(Icons.replay_rounded, size: 28),
            label: Text(playAgainLabel),
            style: ElevatedButton.styleFrom(
              backgroundColor: const Color(0xFF66BB6A),
              foregroundColor: Colors.white,
              minimumSize: const Size(double.infinity, 58),
            ),
          ),
          const SizedBox(height: 12),
          ElevatedButton.icon(
            onPressed: onChooseAnother,
            icon: const Icon(Icons.pets_rounded, size: 28),
            label: Text(chooseAnotherLabel),
            style: ElevatedButton.styleFrom(
              backgroundColor: const Color(0xFF4FC3F7),
              foregroundColor: Colors.white,
              minimumSize: const Size(double.infinity, 58),
            ),
          ),
        ],
      ),
    );
  }
}
