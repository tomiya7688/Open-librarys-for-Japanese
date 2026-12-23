# jp_kasai_lcp（C++17）

## 要約

接尾辞配列から最長共通接頭辞（LCP）配列を線形時間で求める C++17 のヘッダライブラリです。

## 状態

- 文書の状態: 作成中（設計の段階。実装は未着手）
- 最終確認日: 2026-12-23

## 目的

接尾辞配列の隣接する接尾辞の一致長を求め、部分文字列の検索や繰り返しの検出に使うための処理です。

## 公開する関数

| 関数 | 日本語の別名 | 役割 |
| --- | --- | --- |
| `kasai_lcp(std::string_view text, const std::vector<std::size_t>& suffix_array)` | `LCP 配列の計算` | lcp[i] を suffix_array[i] と suffix_array[i-1] の一致長として返す（lcp[0] は 0） |

## 出典と方針

- Kasai, Lee, Arimura, Arikawa, Park（2001）の線形時間の LCP 計算。接尾辞配列は jp_suffix_array と同じ規則で作る。

## 規則

- suffix_array の長さは text の長さと一致する必要がある。違えば std::invalid_argument。
- 各要素は text の範囲内の重複のない位置である必要がある。違反は std::invalid_argument。
- 空の text は空の配列を返す。

## テスト方針

- 既知の例と、総当たりの一致長の計算を比べる。
- 範囲外や重複のある配列の検査を行う。

## 実装での判断

- （実装後に記入します）
