# jp_furigana（Python）

フリガナ（読み仮名）の検査と、ひらがなとカタカナの相互変換を行う小さなライブラリです。標準ライブラリだけで動きます。設計の正本は `docs/libraries/jp-furigana.md` です。

## 使い方

```python
from jp_furigana import is_katakana_reading, to_hiragana, to_katakana

is_katakana_reading("ヤマダ タロウ")  # True
is_katakana_reading("やまだ")          # False
to_katakana("やまだ")                  # "ヤマダ"
to_katakana("ぎゅーにゅー")            # "ギューニュー"（長音符は残る）
to_hiragana("ヤマダ")                  # "やまだ"
```

日本語の別名は `日本語.py` にあり、英語名と同じ関数オブジェクトです。

```python
import 日本語

日本語.フリガナ検査("ヤマダ タロウ")  # True
日本語.カタカナ化("やまだ")            # "ヤマダ"
日本語.ひらがな化("ヤマダ")            # "やまだ"
```

## 公開する関数

| 英語名 | 日本語の別名 | 役割 |
| --- | --- | --- |
| `is_katakana_reading(text)` | `フリガナ検査` | カタカナ・長音符（ー）・中黒（・）・空白だけなら `True` |
| `to_katakana(text)` | `カタカナ化` | ひらがなをカタカナに変える |
| `to_hiragana(text)` | `ひらがな化` | カタカナをひらがなに変える |

## 規則

- 入力は `str` です。それ以外は `TypeError` になります。
- ひらがな（U+3041〜U+3096）とカタカナ（U+30A1〜U+30F6）は、コードポイントを 0x60 ずらして対応させます。ヴ（U+30F4）と ゔ（U+3094）も対応します。
- 空白は半角の空白（U+0020）と全角の空白（U+3000）です。
- `is_katakana_reading` は、空白を除いた結果が空なら `False` を返します。カタカナ・長音符・中黒以外の文字が1つでもあれば `False` です。
- `to_katakana` は、ひらがな・カタカナ・長音符・中黒・空白だけを受け付けます。それ以外（漢字・英数字・記号など）は `ValueError` になります。長音符・中黒・空白はそのまま残します。
- `to_hiragana` は、カタカナ・長音符・中黒・空白だけを受け付けます。それ以外（ひらがなを含む）は `ValueError` になります。長音符・中黒・空白はそのまま残します。

## テスト

```bash
cd /home/user/Open-librarys-for-Japanese
python3 -I -m unittest discover -s Python/original/jp_furigana -p "test_*.py"
```
