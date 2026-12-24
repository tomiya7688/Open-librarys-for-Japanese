# jp_bwt（C++17）

## 要約

Burrows-Wheeler 変換（BWT）と逆変換を行う C++17 のヘッダライブラリです。

## 状態

- 文書の状態: 実装済み（テスト通過: 1220件）
- 最終確認日: 2026-12-23

## 目的

文字列を、同じ文字が連続しやすい並びに並べ替える処理です。圧縮の前処理に使えます。

## 公開する関数

| 関数 | 日本語の別名 | 役割 |
| --- | --- | --- |
| `bwt_forward(std::string_view text)` | `前向き変換` | 変換結果の文字列と、主インデックスを返す |
| `bwt_inverse(std::string_view last, std::size_t primary)` | `逆変換` | 元の文字列を返す |

## 出典と方針

- Burrows と Wheeler（1994）の BWT。巡回シフトの辞書順ソートで求める。ソースは自前で書く。

## 規則

- 入力はバイト列。区切り記号は付けず、巡回シフトの比較で一意に定める（同じ行が並ぶ場合は位置順）。
- 空文字の変換は空文字で、主インデックスは 0 とする。
- primary が範囲外の逆変換は std::out_of_range。
- 所有権は std::string で値として持ち、例外安全を保つ。

## テスト方針

- 既知の例（banana など）と照合する。
- 逆変換で元に戻ることを、ランダムな文字列で確認する。
- ASan・UBSan 付きで通す。

## 実装での判断

- 公開 API は bwt_forward(std::string_view) -> bwt_result { std::string last; std::size_t primary; }、bwt_inverse(std::string_view last, std::size_t primary) -> std::string。
- 前向き変換は巡回シフトの倍加法（順位の組で std::sort、len が n 以上で打ち切り）で O(n log^2 n)。同じ巡回シフトが並ぶ場合は開始位置の昇順。
- 空文字列は前向き変換で last が空・primary が 0。逆変換は primary が 0 のときだけ有効で、それ以外は std::out_of_range。
- 逆変換は LF 対応をたどる。last が正しい BWT 出力でなくても例外にせず、何らかの文字列を返す。
- primary は元の文字列（開始位置 0）の行番号。日本語の別名は同名の inline 関数として提供する。
