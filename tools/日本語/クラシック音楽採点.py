"""収録済みの MIDI を音源で WAV にし、音の採点を manifest に記録するツールの日本語名ラッパー。

対応する英語モジュール: tools/score_classical_music.py
英語名の公開関数に、日本語名の別名を付けるだけです。動作は英語名の関数と同じで、変更していません。
英語名との対応（英語名 → 日本語名）:
- render_wav → WAVに変換する
- split_wav → WAVを区間に分割する
- score_wavs → WAVを採点する
- summarize_aesthetics → 採点を集計する
- main → 実行

使い方: from 日本語 import クラシック音楽採点 として、クラシック音楽採点.<日本語名>(...) の形で呼ぶ。
"""

from score_classical_music import (
    render_wav,
    split_wav,
    score_wavs,
    summarize_aesthetics,
    main,
)


# {"責務":{"WAVに変換する":"MIDI を General MIDI 音源で WAV に変換する"},
#  "処理":["fluidsynth の存在を確認する","曲の全体を WAV に書き出す"],
#  "引数":{"midi":"MIDI のパス","wav":"出力する WAV のパス"},
#  "戻り値":{"wav":"出力した WAV のパス"},
#  "エラー":{"RuntimeError":"fluidsynth が無い、または変換に失敗した"},
#  "副作用":{"wav":"WAV ファイルを作成する"}}
WAVに変換する = render_wav


# {"責務":{"WAVを区間に分割する":"WAV を指定秒数の区間に分割し、区間ごとの WAV を書き出す"},
#  "処理":["WAV の形式を読む","区間ごとのフレームを読む","区間ごとに同じ形式の WAV を書く"],
#  "引数":{"wav":"分割する WAV のパス","seconds":"1区間の長さ（秒）","out_dir":"区間の WAV を置くフォルダ"},
#  "戻り値":{"segments":"区間の WAV パスの配列（順番どおり）"},
#  "補足":["最後の区間は短くなることがある","区間を分けて採点するのは、全長を一度に読むとメモリ不足になるため"]}
WAVを区間に分割する = split_wav


# {"責務":{"WAVを採点する":"WAV の一覧を Audiobox Aesthetics で採点し、作品ごとの結果を返す"},
#  "処理":["採点用の JSONL を作る","モデルで推論する","出力を作品順に戻す"],
#  "引数":{"items":"作品IDと WAV パスの組の配列","work_dir":"一時ファイルの置き場所"},
#  "戻り値":{"scores":"作品IDから、区間ごとの4軸の辞書の配列へのマップ"},
#  "エラー":{"ImportError":"audiobox_aesthetics が無い"},
#  "補足":["軸は CE（内容の楽しさ）、CU（内容の有用性）、PC（制作の複雑さ）、PQ（制作の品質）"]}
WAVを採点する = score_wavs


# {"責務":{"採点を集計する":"採点済みの作品に並べ替え用の平均を付け、採点の高い順に並べる"},
#  "処理":["各作品の CE・CU・PQ の平均を aesthetics_mean に記録する","aesthetics_mean の高い順に作品を並べる（採点が無い作品は後ろ）"],
#  "引数":{"data":"manifest 全体の辞書"},
#  "戻り値":{"data":"同じ辞書（作品の並び順と aesthetics_mean を更新済み）"},
#  "副作用":{"data":"作品の aesthetics_mean を追加し、works を並べ替える"},
#  "補足":["PC は制作の複雑さの指標なので平均に含めない"]}
採点を集計する = summarize_aesthetics


# {"責務":{"実行":"収録済みの MIDI を採点し、manifest に結果を記録する"},
#  "処理":["manifest を読む","各作品を WAV に変換する","WAV を採点する","結果を manifest に保存する"],
#  "引数":{},
#  "戻り値":{"exit_code":"0 は成功、1 は失敗"}}
実行 = main
