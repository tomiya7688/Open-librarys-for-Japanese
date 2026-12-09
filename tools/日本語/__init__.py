"""tools/ の公開関数に日本語名の別名を付けたモジュールをまとめるパッケージ。

使い方: from 日本語 import 楽譜MIDI変換 のように、対応するモジュールを読み込む。
対応表は docs/score-audio/README.md の「日本語名の対応」を見る。
各モジュールは英語名のモジュールを import するため、tools/ を sys.path に入れる。
"""

import sys
from pathlib import Path

# 英語名のモジュール（tools/ 直下）を import できるように、tools/ を sys.path に入れる
_TOOLS_DIR = str(Path(__file__).resolve().parent.parent)
if _TOOLS_DIR not in sys.path:
    sys.path.insert(0, _TOOLS_DIR)
