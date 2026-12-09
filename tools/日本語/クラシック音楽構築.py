"""パブリックドメインの楽譜から、収録用の MIDI を作るツール（公開関数の一部）の日本語名ラッパー。

対応する英語モジュール: tools/build_classical_music.py
英語名の公開関数に、日本語名の別名を付けるだけです。動作は英語名の関数と同じで、変更していません。
英語名との対応（英語名 → 日本語名）:
- load_manifest_data → 目録を読み込む
- save_manifest_data → 目録を書き戻す
- validate_work → 作品を検査する
- download_source → 原典を取得する
- build_work → 作品を構築する
- build_openscore_work → OpenScore作品を構築する
- discover_works → 作品を探す
- discover_openscore → OpenScoreから作品を探す
- main → 実行

使い方: from 日本語 import クラシック音楽構築 として、クラシック音楽構築.<日本語名>(...) の形で呼ぶ。
"""

from build_classical_music import (
    load_manifest_data,
    save_manifest_data,
    validate_work,
    download_source,
    build_work,
    build_openscore_work,
    discover_works,
    discover_openscore,
    main,
)


# {"責務":{"目録を読み込む":"manifest.json を読み込み、作品の配列を返す"},
#  "処理":["manifest を UTF-8 で開く","JSON として解析する","works 配列を返す"],
#  "引数":{},
#  "戻り値":{"works":"作品情報の辞書の配列"},
#  "エラー":{"FileNotFoundError":"manifest.json が無い","json.JSONDecodeError":"JSON として不正"}}
目録を読み込む = load_manifest_data


# {"責務":{"目録を書き戻す":"manifest 全体を UTF-8・整形済みの JSON として書き戻す"},
#  "処理":["作品の並びをそのまま保つ","インデント2で JSON を書く","日本語をエスケープせずに書く"],
#  "引数":{"data":"manifest 全体の辞書"},
#  "副作用":{"MANIFEST_PATH":"manifest.json を上書きする"}}
目録を書き戻す = save_manifest_data


# {"責務":{"作品を検査する":"作品1件の必須項目と sha256 の形式を検査する"},
#  "処理":["必須キーを確認する","source の必須キーを確認する","sha256 を64桁の16進数として確認する"],
#  "引数":{"work":"作品情報の辞書"},
#  "戻り値":{"errors":"問題点の文字列の配列（空なら問題なし）"}}
作品を検査する = validate_work


# {"責務":{"原典を取得する":"原典を取得し、sha256 が一致するか検査する"},
#  "処理":["URL から原典を取得する","sha256 を計算する","manifest の値と比較する"],
#  "引数":{"url":"原典の URL","expected_sha256":"期待する sha256","dest":"保存先のパス"},
#  "戻り値":{"dest":"検査済みの原典のパス"},
#  "エラー":{"ValueError":"sha256 が一致しない","urllib.error.URLError":"取得に失敗"},
#  "副作用":{"dest":"原典ファイルを作成する"}}
原典を取得する = download_source


# {"責務":{"作品を構築する":"作品1件を取得・検査・MIDI生成し、成果物を置く"},
#  "処理":["作品の検査結果を確認する","一時ディレクトリに原典を取得する","MIDI を生成する","成果物を DATA_DIR の作品フォルダへ置く"],
#  "引数":{"work":"作品情報の辞書","work_dir":"一時ファイルの置き場所"},
#  "戻り値":{"output":"置いた成果物のパス"},
#  "エラー":{"RuntimeError":"検査や生成に失敗した"},
#  "副作用":{"DATA_DIR":"作品フォルダと MIDI ファイルを作成・上書きする"}}
作品を構築する = build_work


# {"責務":{"OpenScore作品を構築する":"OpenScore Lieder の .mscx を取得し、MuseScore を使わず MIDI にして成果物を置く"},
#  "処理":["原典の .mscx を取得し sha256 を確認する","tools/mscx_to_midi.py で MIDI にする","成果物を作品フォルダへ置く"],
#  "引数":{"work":"作品情報の辞書","work_dir":"一時ファイルの置き場所"},
#  "戻り値":{"output":"置いた成果物のパス"},
#  "エラー":{"RuntimeError":"変換に失敗した","ValueError":"楽譜の構造が読めない"},
#  "副作用":{"DATA_DIR":"作品フォルダと MIDI ファイルを作成・上書きする"}}
OpenScore作品を構築する = build_openscore_work


# {"責務":{"作品を探す":"Mutopia から PD 作品を探し、作品数の少ない作曲者から順に manifest 用の情報を集める"},
#  "処理":["作曲者フォルダを一覧する","各作曲者の作品数を数えて少ない順に並べる","作品ごとに .ly を取得してヘッダーを読む","没年が基準以下で Public Domain の作品だけを採用する","上限件数に達したら止める"],
#  "引数":{"limit":"採用する作品数の上限","existing_ids":"既に manifest にある作品ID の集合（重複を避ける）"},
#  "戻り値":{"works":"manifest の works に追加できる作品情報の配列"},
#  "エラー":{"urllib.error.URLError":"一覧または原典の取得に失敗した（その作品は飛ばす）"},
#  "副作用":{"DATA_DIR":"なし（取得したファイルは一時ディレクトリに置く）"},
#  "補足":["作品数の少ない作曲者から探すのは、珍しい作品を優先するための目安","作品の取得に失敗したものは飛ばして続ける"]}
作品を探す = discover_works


# {"責務":{"OpenScoreから作品を探す":"OpenScore Lieder から没年が基準以下の楽譜を選び、作品として取り込む"},
#  "処理":["楽譜の一覧と没年を読む","没年が基準以下で、まだ manifest に無い楽譜を選ぶ","楽譜を取得して sha256 と作品名を記録する"],
#  "引数":{"limit":"取り込む上限","existing":"既存の作品ID（重複を避ける）","failed":"失敗記録の作品ID","work_dir":"一時ファイルの置き場所"},
#  "戻り値":{"found":"作品の辞書の配列"},
#  "エラー":{"urllib.error.URLError":"取得に失敗した楽譜は飛ばす"}}
OpenScoreから作品を探す = discover_openscore


# {"責務":{"実行":"コマンドライン引数を解釈し、対象作品をビルドまたは検査する"},
#  "処理":["引数を解析する","manifest を読む","対象作品を選ぶ","--check なら検査だけ行う","そうでなければ作品ごとにビルドする"],
#  "引数":{},
#  "戻り値":{"exit_code":"0は成功、1は失敗"}}
実行 = main
