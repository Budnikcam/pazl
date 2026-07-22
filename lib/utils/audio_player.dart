import 'package:audioplayers/audioplayers.dart';

class VictoryAudioPlayer {
  AudioPlayer? _player;

  Future<void> playVictory() async {
    try {
      _player ??= AudioPlayer();
      await _player!.stop();
      await _player!.play(AssetSource('audio/victory.wav'));
    } catch (_) {
      // Audio is optional for gameplay; ignore device/codec issues.
    }
  }

  Future<void> dispose() async {
    await _player?.dispose();
    _player = null;
  }
}
