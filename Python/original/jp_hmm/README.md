# jp_hmm

離散隠れマルコフモデル（HMM）の前向きアルゴリズム・後ろ向きアルゴリズム・事後確率を求めるライブラリです。確率は `dict` で与えます。標準ライブラリ（`math`）だけで動きます。

設計の正本は `docs/libraries/jp-hmm.md` です。

## 使い方

```python
from jp_hmm import hmm_forward, hmm_backward, hmm_posterior

states = ["H", "C"]
start_p = {"H": 0.6, "C": 0.4}
trans_p = {"H": {"H": 0.7, "C": 0.3}, "C": {"H": 0.4, "C": 0.6}}
emit_p = {"H": {1: 0.1, 2: 0.4, 3: 0.5}, "C": {1: 0.5, 2: 0.4, 3: 0.1}}

hmm_forward([3, 1, 3], states, start_p, trans_p, emit_p)    # 観測列の対数尤度
hmm_posterior([3, 1, 3], states, start_p, trans_p, emit_p)  # 各時刻の事後確率
```

日本語の名前でも使えます。

```python
import 日本語

日本語.隠れマルコフ_前向き([3, 1, 3], states, start_p, trans_p, emit_p)
日本語.隠れマルコフ_事後確率([3, 1, 3], states, start_p, trans_p, emit_p)
```

## 公開する関数

| 関数 | 日本語の別名 | 役割 |
| --- | --- | --- |
| `hmm_forward(observations, states, start_p, trans_p, emit_p)` | `隠れマルコフ_前向き` | 観測列の対数尤度 `log P(観測列)` を返す |
| `hmm_backward(observations, states, start_p, trans_p, emit_p)` | `隠れマルコフ_後ろ向き` | 各時刻の後ろ向き変数 `[{状態: 値}, ...]` を返す |
| `hmm_posterior(observations, states, start_p, trans_p, emit_p)` | `隠れマルコフ_事後確率` | 各時刻の事後確率 `[{状態: 確率}, ...]` を返す（各時刻の和は 1） |

## 引数の規則

- `observations` は `list`・`tuple`・`str` のいずれかです。空の観測列は `ValueError` です。
- `states` は重複のない `list` か `tuple` です。空や重複は `ValueError` です。
- `start_p` は `{状態: 確率}`、`trans_p` は `{前の状態: {次の状態: 確率}}`、`emit_p` は `{状態: {観測: 確率}}` の `dict` です。
- 初期分布と遷移行列は、各行の和が 1（許容誤差 1e-9）でなければ `ValueError` です。
- 出力確率は、観測列に現れる記号の値だけを検査します。
- 確率が `bool` や数値でないときは `TypeError`、負・NaN・無限大のときは `ValueError` です。

## 計算の方針

- Rabiner（1989）のスケーリングつき前向き・後ろ向き変数で計算します。
- 後ろ向き変数は、前向きと同じスケール係数で割った値です。そのため `hmm_posterior` は、前向きと後ろ向きの積を各時刻で正規化して求めます。
- 観測列の対数尤度は、スケール係数の対数の和です。長い観測列でもアンダーフローしにくい形です。
- 観測列の確率が 0（どの状態からも起こり得ない観測がある）ときは、対数尤度が定義できないため `ValueError` です。

## テスト

標準ライブラリの unittest を使います。

```sh
python3 -I -m unittest discover -s Python/original/jp_hmm -p "test_*.py" -v
```
