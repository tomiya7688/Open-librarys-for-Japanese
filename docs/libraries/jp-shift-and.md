# jp_shift_and（C++17）

## 要約

ビット並列の Shift-And 法で、文字列から部分文字列を探すライブラリです。

## 状態

- 文書の状態: 実装済み（テスト通過: 6047件）
- 最終確認日: 2026-12-23

## 目的

公開された研究手法を、外部の辞書や形態素解析に頼らずに、日本語の文字列に使うための実装です。

## 公開する関数

| 関数 | 戻り値 | 役割 |
|---|---|---|
| `shift_and::find_all(text, pattern)` | std::vector<std::size_t> | 一致するすべての開始位置（コードポイント単位） |
| `shift_and::find_first(text, pattern)` | std::optional<std::size_t> | 最初の一致の位置 |

## 出典と方針

- 出典: Baeza-Yates & Gonnet, "A new approach to text searching" (1992)
- 方針: 出典の手法の説明だけから式と手順を自前で実装します。既存の実装のコードは読みません。ライセンスの確認が要るデータは使いません。

## 規則

- パターンは 1 〜 64 コードポイントです。空、または 64 を超えるパターンは std::invalid_argument です。
- 入力は UTF-8 とし、不正な UTF-8 は std::invalid_argument です。
- 所有権は標準コンテナだけを使い、生ポインタは使いません。

## テスト方針

- 一致位置が全部の直接探索と一致すること。
- 境界（先頭・末尾・ちょうど 64 文字）のパターン。
- ASan・UBSan と clang-tidy の検査を通すこと。

## 実装での判断

- scan の内部関数は、text と pattern の間に first_only（bool）を挟む引数順にしました（clang-tidy の easily-swappable 指摘の回避）。
- 不正な UTF-8 の検査は、一致の有無に関係なく、検索の前に本文とパターンの両方を走査して行います（例外は std::invalid_argument）。過長形式・サロゲート・U+10FFFF 超えを不正とします。
- 本文が空の場合は、非空のパターンでも例外にせず、空の列（find_first は std::nullopt）を返します。
- 検索の状態は uint64_t 1 個です（パターン長 64 が上限）。マスクは std::unordered_map で持ちます。
- 乱数検査の種は 20261223 で固定し、直接探索（コードポイント列）との比較を 3000 回行います。テスト内の UTF-8 符号化は検査専用の自前実装です。
