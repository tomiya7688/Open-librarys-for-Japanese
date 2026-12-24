# jp_viterbi

隠れマルコフモデルの最尤の状態系列を、Viterbi アルゴリズムで求めるライブラリです。確率は `dict` で与えます。標準ライブラリ（`math`・`operator`）だけで動きます。

設計の正本は `docs/libraries/jp-viterbi.md` です。

## 使い方

```python
from jp_viterbi import viterbi, log_viterbi

states = ["H", "C"]
start_p = {"H": 0.6, "C": 0.4}
trans_p = {"H": {"H": 0.7, "C": 0.3}, "C": {"H": 0.4, "C": 0.6}}
emit_p = {"H": {1: 0.1, 2: 0.4, 3: 0.5}, "C": {1: 0.5, 2: 0.4, 3: 0.1}}

viterbi([3, 1, 3], states, start_p, trans_p, emit_p)      # (['H', 'C', 'H'], log(0.009))
log_viterbi([3, 1, 3], states, start_p, trans_p, emit_p)  # 同じ結果を対数領域で計算
```

日本語の名前でも使えます。

```python
import 日本語

日本語.最尤系列([3, 1, 3], states, start_p, trans_p, emit_p)
日本語.対数の最尤系列([3, 1, 3], states, start_p, trans_p, emit_p)
```

## 公開する関数

| 関数 | 日本語の別名 | 役割 |
| --- | --- | --- |
| `viterbi(observations, states, start_p, trans_p, emit_p)` | `最尤系列` | `(最尤の状態系列, 最尤経路の確率の対数)` を返す |
| `log_viterbi(observations, states, start_p, trans_p, emit_p)` | `対数の最尤系列` | 同じ入出力を対数領域で計算する |

- 戻り値の経路は状態名の `list` です。確率の値は対数で返します。
- 観測列が空の `list` のときは `([], 0.0)` を返します。
- 確率が 0 の経路は候補に入れません。

## 引数の規則

- `observations` は `list`・`tuple`・`str` のいずれかです。`str` は 1 文字ずつの観測として扱います。
- `states` は重複のない `str` の `list` か `tuple` です。空は `ValueError` です。
- `start_p` は `{状態: 確率}`、`trans_p` は `{前の状態: {次の状態: 確率}}`、`emit_p` は `{状態: {観測: 確率}}` の `dict` です。
- 必要な鍵が無いときは `ValueError` です。観測されない記号の値は検査しません。
- 確率が `bool` や数値でないときは `TypeError`、負・NaN・無限大のときは `ValueError` です。
- 確率の和が 1 でなくても例外にしません（正規化はしません）。

## 計算の方針

- Viterbi（1967）のアルゴリズムを、確率の積（`viterbi`）と対数の和（`log_viterbi`）の両方で書いています。
- 同点の経路は、状態名の辞書順で先のものを採ります。各状態で最も大きい値の経路を残すとき、同点なら経路を辞書順で比べます。
- 全経路の確率が 0 のときは、最尤の経路が無いため `ValueError` です。
- 長い観測列では、通常版の確率の積がアンダーフローして 0 になることがあります。その場合は `log_viterbi` を使ってください。

## テスト

標準ライブラリの unittest を使います。

```sh
python3 -I -m unittest discover -s Python/original/jp_viterbi -p "test_*.py" -v
```
