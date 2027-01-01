# jp_bitpack（C++17）

## 要約

指定したビット幅で整数の列を詰めて書き、読み出す C++17 のヘッダライブラリです。

## 状態

- 文書の状態: 実装済み（テスト通過: 60件）
- 最終確認日: 2026-12-24

## 目的

小さい値だけの列を、必要なビット数だけで保存するための処理です。

## 公開する関数

| 関数 | 日本語の別名 | 役割 |
| --- | --- | --- |
| `bitpack_encode(values, width)` | `ビット詰め` | 幅 width（1〜64）で詰めた bytes を返す |
| `bitpack_decode(bytes, width, count)` | `ビット展開` | bytes から count 個の値を取り出す |

## 出典と方針

- 固定幅ビットパッキングの一般的な定義（ビッグエンディアンのビット順）。
- 式とアルゴリズムは公開された記述から自前で書く。既存の実装のコードは読まない。

## 規則

- width は 1 以上 64 以下。範囲外は std::invalid_argument。
- 値が width ビットに収まらない場合は std::out_of_range。
- bytes が足りない場合は std::invalid_argument。

## テスト方針

- 往復一致（幅 1・7・8・63・64）。
- 既知の詰め方と照合すること。
- 範囲外・不足の例外。

## 実装での判断

- ビット幅は std::size_t で受け、0 と 65 以上は std::invalid_argument。負の値を渡した場合は巨大値になり、同じく範囲外扱いになる。
- encode は全値の範囲検査を書き込みより前に行い、範囲外があれば部分的な結果を返さず std::out_of_range を投げる。
- 規則に無い例外を追加: ビット数（個数 × 幅）が std::size_t で表せない場合は std::length_error。
- decode は count × width が bytes のビット数を超えるときだけ std::invalid_argument にし、末尾の余りビットは読まない。
- 値の個数 0 は空の bytes（encode）・空の列（decode）を返し、例外にしない。
