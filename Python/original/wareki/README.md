# wareki（Python）

西暦と和暦（元号）を相互に変換する Python のライブラリです。明治から令和までの元号の表を持ち、標準ライブラリの `datetime` だけで動きます。

設計の詳細は [wareki の設計書](../../../docs/libraries/wareki.md) を見てください。

## 導入

- 外部依存はありません。
- Python 3.8 以上で動きます。
- このフォルダ（`wareki`）を含む `Python/original` を `sys.path` に通して、`import wareki` で使います。

## 使い方

```python
import datetime
import wareki

# 西暦 → 和暦（文字列）
wareki.to_wareki(datetime.date(2019, 5, 1))   # "令和元年5月1日"
wareki.to_wareki(datetime.date(2026, 12, 18)) # "令和8年12月18日"

# 元号・年・月・日 → 西暦（datetime.date）
wareki.from_wareki("令和", 5, 3, 1)           # datetime.date(2023, 3, 1)
wareki.from_wareki("令和", "元", 5, 1)        # 「元」も受け付けます

# 和暦の文字列 → 西暦（datetime.date）
wareki.parse_wareki("令和5年3月1日")          # datetime.date(2023, 3, 1)
wareki.parse_wareki("平成元年1月8日")         # datetime.date(1989, 1, 8)
```

日本語の別名も使えます。

```python
from wareki import 日本語

日本語.和暦に変換(datetime.date(1989, 1, 8))  # "平成元年1月8日"
日本語.西暦に変換("平成", 1, 1, 8)             # datetime.date(1989, 1, 8)
日本語.和暦を解析("昭和64年1月7日")           # datetime.date(1989, 1, 7)
```

## 注意点

- 明治より前の日付は対象外です。`to_wareki` や `parse_wareki` は `ValueError` を出します。
- 表に無い元号（将来の元号など）は `from_wareki` や `parse_wareki` で `ValueError` になります。
- 元号の境目は、開始日の前日までが前の元号、開始日当日からが新しい元号です。例えば 1989年1月7日は昭和64年、1月8日は平成元年です。
- 元号の範囲に入らない組み合わせ（例: 平成元年1月7日）は `ValueError` になります。
- 元年は「元年」と書きます。
