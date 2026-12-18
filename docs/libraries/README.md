# 日本語ライブラリ（並行開発の4件）

## 目的

日本語向けの小さなライブラリを、同時に4件開発します。

## 要約

このリポジトリで、同時に開発する日本語向けのライブラリ 4 件の設計書の親ページです。Python 3 件（`Python/original/`）と C++ 1 件（`Cpp/original/`）を、それぞれ独立に進めます。各ライブラリは、README の方針に従い Issue に紐づけてから実装します。

## 対象の4件

| ライブラリ | 言語 | 何をするか | 設計書 |
| --- | --- | --- | --- |
| `japanese_text` | Python | 全角・半角の変換、ひらがな・カタカナの変換 | [japanese-text.md](japanese-text.md) |
| `wareki` | Python | 西暦と和暦（元号）の相互変換 | [wareki.md](wareki.md) |
| `utf8_text` | C++ | UTF-8 の文字数の数え方、全角・半角の表示幅 | [utf8-text.md](utf8-text.md) |
| `kanji_numeral` | Python | 算用数字と漢数字の相互変換 | [kanji-numeral.md](kanji-numeral.md) |

## 共通の方針

- 外部のライブラリに依存せず、標準ライブラリ（Python）または標準の C++ だけで作ります。
- 公開する関数名と型は英語を正とし、日本語名の別名を `日本語` 形式で用意します（既存の `tools/日本語/` と同じ方式）。
- 関数・クラスには日本語の JSON 風コメントを付けます（規則は `.claude/cloud-rules/COMMENT_RULES.md`）。
- 各ライブラリには単体テストを付けます。
- 作業は Issue ごとに分け、1 件ずつ PR でマージします。

## 状態

- 文書の状態: 実装済み（4件すべて main に反映）
- 最終確認日: 2026-12-18

## 次の4件（並行開発の2回目）

| ライブラリ | 言語 | 何をするか | 設計書 |
| --- | --- | --- | --- |
| `jp_phone` | Python | 日本の電話番号の検査と整形 | [jp-phone.md](jp-phone.md) |
| `jp_postal` | Python | 郵便番号（7桁）の検査と表記の統一 | [jp-postal.md](jp-postal.md) |
| `kana_romaji` | Python | ひらがな・カタカナのヘボン式ローマ字変換 | [kana-romaji.md](kana-romaji.md) |
| `char_class` | C++ | 文字（コードポイント）の種類の判定 | [char-class.md](char-class.md) |

2回目の4件は実装済みです（ブランチ `library-batch-2`）。Issue は #59〜#62 に紐づけています。
