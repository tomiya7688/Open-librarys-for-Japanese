# jp_hits（Python）

## 要約

有向グラフの辺の列から、HITS（Hyperlink-Induced Topic Search）の Hub 得点と Authority 得点を反復で求めるライブラリです。標準ライブラリ（`math`）のみを使い、他のライブラリには依存しません。

## 使い方

```python
from jp_hits import hits
from jp_hits.日本語 import HITS

edges = [("a", "b"), ("a", "c"), ("b", "c")]
hub, authority = hits(edges, 2)
```

- `hits(edges, iterations)`: 辺の列から `(hub, authority)` の辞書の組を返します。
- `HITS`: 日本語の別名です（`hits` と同じ関数）。

## 引数と戻り値

- `edges`: `(from, to)` の列です。ノードはハッシュ可能で比較可能な値にしてください。
- `iterations`: 反復回数です。1 以上の `int` を指定します。
- 戻り値: `hub` と `authority` の辞書です。キーはノード名、値は L2 正規化された得点（`float`）です。

## 例外

- `iterations` が `int` でない、または `bool` のとき `TypeError` になります。
- `iterations` が 0 以下のとき `ValueError` になります。

## 計算の方針

1. 全ノードの hub と authority を 1 で初期化します。
2. 反復ごとに、`authority(v)` を「v へ向かう辺の起点の hub の総和」で求めます。
3. 続けて、`hub(u)` を「u から出る辺の終点の（新しい）authority の総和」で求めます。
4. 反復の後に hub と authority をそれぞれ L2 正規化します。ノルムが 0 の場合は値を変えません。

辺が 1 本も無いときは `({}, {})` を返します。同じ辺が複数あれば、その分だけ加算されます。

## テスト

```
python3 -I -m unittest discover -s Python/original/jp_hits -p "test_*.py" -v
```

## 参考

- Kleinberg, J. M. (1999). Authoritative sources in a hyperlinked environment.
- 設計書: `docs/libraries/jp-hits.md`
