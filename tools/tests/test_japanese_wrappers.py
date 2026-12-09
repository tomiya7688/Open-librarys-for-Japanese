"""日本語名ラッパー（tools/日本語/）の単体テスト。

実行: python3 -m unittest discover -s tools/tests -p "test_*.py"
  各日本語名が、英語名と同じ関数オブジェクトを指すことを確かめる。
"""

import importlib
import inspect
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

# 日本語モジュール名: (英語モジュール名, {英語名: 日本語名})
MAPPING = {
    "楽譜MIDI変換": ("mscx_to_midi", {
        "is_grace": "装飾音符か判定",
        "duration_of": "音符の長さを求める",
        "measure_length": "小節の長さを求める",
        "measure_voices": "小節の声部を分ける",
        "measure_start": "小節の開始時刻を求める",
        "measure_time_sig": "小節の拍子を求める",
        "playback_order": "演奏順を求める",
        "build_plan": "演奏計画を作る",
        "played_measures": "演奏する小節を順に返す",
        "read_score_tempo": "テンポを読み取る",
        "read_staff_notes": "段の音符を読み取る",
        "mscx_to_midi": "楽譜をMIDIに変換",
        "main": "実行",
    }),
    "MIDI楽譜変換": ("midi_to_score", {
        "read_notes": "MIDIの音符を読み取る",
        "fix_lane": "声部の音を整える",
        "assign_voices": "音を声部に振り分ける",
        "split_units": "小節の線で区切る",
        "note_element": "音符要素を作る",
        "timeline_pieces": "音を小節ごとの音価に分ける",
        "voice_bars": "声部を小節ごとに分ける",
        "part_element": "楽器パートを作る",
        "midi_to_musicxml": "MIDIを楽譜に変換",
        "main": "実行",
    }),
    "楽譜音声変換": ("score_to_audio", {
        "to_midi": "MIDIを用意する",
        "render_wav": "WAVに書き出す",
        "main": "実行",
    }),
    "音声MIDI変換": ("audio_to_midi", {
        "audio_to_midi": "音源をMIDIに採譜",
        "main": "実行",
    }),
    "設計書検査": ("check_docs", {
        "strip_code": "コードを除く",
        "collect": "文書を集める",
        "links_of": "リンクを取り出す",
        "check_summary": "冒頭の要約を検査する",
        "check_dir": "設計書フォルダを検査する",
        "main": "実行",
    }),
    "リンク検査": ("check_links", {
        "check_document": "文書のリンクを検査",
        "main": "実行",
    }),
    "クラシック音楽構築": ("build_classical_music", {
        "load_manifest_data": "目録を読み込む",
        "save_manifest_data": "目録を書き戻す",
        "validate_work": "作品を検査する",
        "download_source": "原典を取得する",
        "build_work": "作品を構築する",
        "build_openscore_work": "OpenScore作品を構築する",
        "discover_works": "作品を探す",
        "discover_openscore": "OpenScoreから作品を探す",
        "main": "実行",
    }),
    "クラシック音楽採点": ("score_classical_music", {
        "render_wav": "WAVに変換する",
        "split_wav": "WAVを区間に分割する",
        "score_wavs": "WAVを採点する",
        "summarize_aesthetics": "採点を集計する",
        "main": "実行",
    }),
}

# 対応表に載せていない公開関数が無いか確かめるモジュール（全関数を対応させたもの）
FULL_COVERAGE = ("楽譜MIDI変換", "MIDI楽譜変換", "楽譜音声変換", "音声MIDI変換", "設計書検査", "リンク検査", "クラシック音楽採点")


# {"責務":{"JapaneseWrapperTest":"日本語名の別名が英語名と同じ関数を指すことを確かめる"},
#  "フィールド":{"MAPPING":"日本語モジュール名から、英語モジュール名と日本語名の対応を引く表"}}
class JapaneseWrapperTest(unittest.TestCase):
    # {"責務":{"test_wrappers_are_english_functions":"各日本語名が、対応する英語名と同じオブジェクトであることを確かめる"},
    #  "処理":["日本語モジュールと英語モジュールを読み込む","対応する名前ごとに assertIs で同一のオブジェクトか比べる"]}
    def test_wrappers_are_english_functions(self):
        # 日本語モジュールごとに対応を確かめる
        for jp_module, (en_module, names) in MAPPING.items():
            with self.subTest(module=jp_module):
                jp = importlib.import_module(f"日本語.{jp_module}")
                en = importlib.import_module(en_module)
                for en_name, jp_name in names.items():
                    with self.subTest(name=jp_name):
                        self.assertIs(getattr(jp, jp_name), getattr(en, en_name))

    # {"責務":{"test_every_public_function_has_a_wrapper":"対応表に載せたモジュールで、英語側の公開関数がすべて別名を持つことを確かめる"},
    #  "処理":["英語モジュールで定義された公開関数を集める","対応表の英語名と比べ、抜けが無いか確かめる"]}
    def test_every_public_function_has_a_wrapper(self):
        # 公開関数の抜けが無いことを確かめる
        for jp_module in FULL_COVERAGE:
            en_module, names = MAPPING[jp_module]
            with self.subTest(module=jp_module):
                en = importlib.import_module(en_module)
                public = {
                    name
                    for name, obj in vars(en).items()
                    if not name.startswith("_")
                    and inspect.isfunction(obj)
                    and obj.__module__ == en_module
                }
                self.assertEqual(public, set(names))


if __name__ == "__main__":
    unittest.main()
