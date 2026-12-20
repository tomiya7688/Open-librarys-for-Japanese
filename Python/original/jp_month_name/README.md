# jp_month_name（Python）

月の和風の呼び名（睦月・如月・弥生など）と季節を求める Python のライブラリです。和風の呼び名から月の数字に戻すこともできます。外部依存はなく、標準ライブラリだけを使います。

設計は [jp-month-name.md](../../../docs/libraries/jp-month-name.md) を参照してください。

## 導入

このフォルダの `jp_month_name` を、利用するプログラムと同じ場所に置いて import します。`pip` での配布はしていません。

```python
from jp_month_name import month_name_ja, month_from_name, season_of
```

日本語の別名を使う場合は、`日本語` モジュールを import します。

```python
import 日本語
```

## 使い方

```python
from jp_month_name import month_name_ja, month_from_name, season_of

month_name_ja(1)           # "睦月"
month_name_ja(12)          # "師走"
month_from_name("師走")    # 12
season_of(2)              # "冬"
season_of(3)              # "春"
```

日本語の別名は次のとおりです。英語名と同じ関数オブジェクトです。

```python
import 日本語

日本語.和風月名(12)       # month_name_ja と同じ（"師走"）
日本語.月名解析("睦月")    # month_from_name と同じ（1）
日本語.季節(6)            # season_of と同じ（"夏"）
```

## 関数

| 関数 | 日本語の別名 | 役割 | 戻り値 |
| --- | --- | --- | --- |
| `month_name_ja(month)` | `和風月名` | 月（1〜12）の和風の呼び名を返す | 呼び名（str） |
| `month_from_name(name)` | `月名解析` | 和風の呼び名から月（1〜12）を返す | 月（int） |
| `season_of(month)` | `季節` | 月（1〜12）から季節を返す | 春・夏・秋・冬のいずれか（str） |

## 呼び名の対応

| 月 | 呼び名 | 月 | 呼び名 |
| --- | --- | --- | --- |
| 1 | 睦月 | 7 | 文月 |
| 2 | 如月 | 8 | 葉月 |
| 3 | 弥生 | 9 | 長月 |
| 4 | 卯月 | 10 | 神無月 |
| 5 | 皐月 | 11 | 霜月 |
| 6 | 水無月 | 12 | 師走 |

## 規則

- 季節の区切りは、気象庁の区分に従います。3〜5 月が「春」、6〜8 月が「夏」、9〜11 月が「秋」、12・1・2 月が「冬」です。
- `month_name_ja` と `season_of` の月は int です。1〜12 以外の値は `ValueError`、bool と int 以外は `TypeError` になります。
- `month_from_name` は、上の呼び名との完全一致だけを受け付けます。異体字（「彌生」など）や前後の空白（「睦月 」など）は `ValueError` になります。空白の除去や異体字の読み替えはしません。
- `month_from_name` で str 以外を渡すと `TypeError` になります。

## テスト

このフォルダで次のコマンドを実行します（リポジトリの直下から実行する場合）。

```bash
python3 -I -m unittest discover -s Python/original/jp_month_name -p "test_*.py"
```

## 対応バージョン

Python 3.8 以上を想定しています。
