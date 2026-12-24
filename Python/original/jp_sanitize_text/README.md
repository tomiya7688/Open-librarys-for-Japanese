# jp_sanitize_text（Python）

HTML の危険な要素を、標準ライブラリ（`html.parser`）だけで取り除く Python のライブラリです。

> **注意**: 完全な安全性は保証しません。表示や保存の前の補助として使い、必要な場合は専用のサニタイズ手段を併用してください。

## 使い方

```python
from jp_sanitize_text import strip_dangerous

strip_dangerous("<p>こんにちは</p><script>alert(1)</script>")
# => "こんにちは"

# 日本語の別名（同じ関数）
from 日本語 import 危険要素除去
```

## 公開する関数

| 関数 | 日本語の別名 | 役割 |
| --- | --- | --- |
| `strip_dangerous(html)` | `危険要素除去` | script と style の要素とタグを除き、残りの文字を返す |

## 動作

- `script` と `style` の要素は、開始タグから対応する終了タグまでの内容ごと除きます。閉じ忘れの場合は入力の終わりまで除きます。
- それ以外のタグは取り除き、テキストはそのまま残します。
- 文字参照（`&amp;`、`&#12354;` など）は変換せず、元の形で残します。終端の `;` が無かった場合も `;` を付けて出します。
- コメント、宣言、処理命令は残しません。
- 入力が `str` 以外の場合は `TypeError` を出します。

## 制限

- 完全な安全性は保証しません。タグの属性（`onerror` など）はタグと一緒に取り除きますが、テキストとして書かれた `javascript:` などの文字列は残ります。
- HTML 以外の不正な入力は、`html.parser` の規則に従って解析します。

## 依存

- 標準ライブラリのみ。外部の HTML 解析ライブラリは使いません。

## テスト

```sh
python3 -I -m unittest discover -s Python/original/jp_sanitize_text -p "test_*.py" -v
```
