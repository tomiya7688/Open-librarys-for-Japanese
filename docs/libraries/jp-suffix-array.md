# jp_suffix_array（C++17）

## 要約

文字列の接尾辞配列を、倍加法（prefix doubling）で作るライブラリです。Kasai 法で最長共通接頭辞の配列も作ります。

## 状態

- 文書の状態: 実装済み（テスト通過: 299324 checks）
- 最終確認日: 2026-12-23

## 目的

公開された研究手法を、外部の辞書や形態素解析に頼らずに、日本語の文字列に使うための実装です。

## 公開する関数

| 関数 | 戻り値 | 役割 |
|---|---|---|
| `build_suffix_array(bytes)` | std::vector<std::size_t> | 接尾辞の開始位置を辞書順に並べた配列 |
| `build_lcp(bytes, sa)` | std::vector<std::size_t> | 隣り合う接尾辞の最長共通接頭辞の長さ |
| `contains(bytes, sa, pattern)` | bool | 二分探索で部分文字列の有無を判定 |

## 出典と方針

- 出典: Manber & Myers, "Suffix arrays: a new method for on-line string searches" (1993)。LCP は Kasai et al. (2001)
- 方針: 出典の手法の説明だけから式と手順を自前で実装します。既存の実装のコードは読みません。ライセンスの確認が要るデータは使いません。

## 規則

- 入力は UTF-8 のバイト列（string_view）とし、バイト単位で扱います。
- sa の大きさが文字列と違う場合は std::invalid_argument です。
- 所有権は標準コンテナだけを使い、生ポインタは使いません。

## テスト方針

- 小さな文字列の接尾辞配列が、全部の接尾辞を並べ替えた結果と一致すること。
- LCP の値が直接比較の結果と一致すること。
- ASan・UBSan と clang-tidy の検査を通すこと。

## 実装での判断

- build_lcp の戻り値は sa と同じ大きさです。lcp[0] = 0、lcp[r] は sa[r-1] と sa[r] の最長共通接頭辞の長さです。
- build_lcp と contains は、sa の大きさが違うと std::invalid_argument です。build_lcp は範囲外や重複のある sa も invalid_argument にします（範囲外の読み取りを防ぐための、設計書にない追加の検査）。
- 空のパターンは常に true です。
