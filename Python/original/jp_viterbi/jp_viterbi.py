"""隠れマルコフモデルの最尤状態系列を Viterbi アルゴリズムで求める（標準ライブラリの math と operator のみ）。

確率は dict で与える。通常の確率の版（viterbi）と、対数領域で計算する版（log_viterbi）を公開する。
式は Viterbi（1967）のアルゴリズムを自前で書く。
"""

import math
import operator

# 対数版で確率 0 を表す値（これより大きい値だけを有効な経路として扱う）
_LOG_ZERO = float("-inf")


# {
#   "責務": {"_check_observations": "観測列を検査し、list に変換する"},
#   "処理": [
#     "list・tuple・str 以外なら TypeError を送出する",
#     "str は 1 文字ずつの観測として扱うため、list に変換して返す"
#   ],
#   "引数": {"observations": "観測列（list・tuple・str のいずれか）"},
#   "戻り値": {"observed": "観測の list（空の観測列なら空の list）"},
#   "エラー": {"TypeError": "list・tuple・str のいずれでもない"},
#   "補足": ["観測の要素はハッシュ可能である必要がある（辞書の鍵に使うため）"]
# }
def _check_observations(observations):
    # 文字列も 1 文字ずつ並んだ観測列として受け付ける
    if not isinstance(observations, (list, tuple, str)):
        raise TypeError("observations は list・tuple・str のいずれかである必要があります")
    return list(observations)


# {
#   "責務": {"_check_states": "状態の一覧を検査し、名前の辞書順に並べて返す"},
#   "処理": [
#     "list か tuple でなければ TypeError を送出する",
#     "空なら ValueError を送出する",
#     "要素が str でなければ TypeError を送出する",
#     "重複があれば ValueError を送出する",
#     "状態名の辞書順に並べた list を返す（同点の判定に使う）"
#   ],
#   "引数": {"states": "隠れ状態の名前の list か tuple"},
#   "戻り値": {"order": "状態名を辞書順に並べた list"},
#   "エラー": {
#     "TypeError": "list・tuple でない、または要素が str でない",
#     "ValueError": "空、または重複がある"
#   },
#   "補足": ["状態名は str に限り、辞書順の比較を確実にする"]
# }
def _check_states(states):
    if not isinstance(states, (list, tuple)):
        raise TypeError("states は list か tuple である必要があります")
    if len(states) == 0:
        raise ValueError("states は 1 つ以上必要です")
    for state in states:
        if not isinstance(state, str):
            raise TypeError("states の要素は str である必要があります")
    if len(set(states)) != len(states):
        raise ValueError("states に同じ名前の状態が重複しています")
    return sorted(states)


# {
#   "責務": {"_check_probability": "1 つの確率の値が有効な数であることを確かめる"},
#   "処理": [
#     "bool または int・float 以外なら TypeError を送出する",
#     "NaN・無限大・負の値なら ValueError を送出する"
#   ],
#   "引数": {
#     "value": "検査する確率の値",
#     "name": "エラーメッセージに使う表示名"
#   },
#   "戻り値": {"result": "なし（検査のみ）"},
#   "エラー": {
#     "TypeError": "数値でない、または bool である",
#     "ValueError": "NaN・無限大・負の値である"
#   },
#   "補足": ["和が 1 かどうかは見ない（正規化はしない）"]
# }
def _check_probability(value, name) -> None:
    # bool は int の部分類だが、フラグを確率として渡した誤りを防ぐため拒否する
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise TypeError(f"{name} は int または float である必要があります")
    # NaN と無限大は比較が偽になるか計算が壊れるため、有限かどうかを先に確かめる
    if not (math.isfinite(value) and value >= 0):
        raise ValueError(f"{name} は 0 以上の有限な数である必要があります")


# {
#   "責務": {"_check_table": "確率の表が仕様どおりに揃っているかを確かめる"},
#   "処理": [
#     "start_p・trans_p・emit_p が dict でなければ TypeError を送出する",
#     "各状態について start_p の値が無ければ ValueError を送出する",
#     "各状態について trans_p の行と、全状態への遷移の値が無ければ ValueError を送出する",
#     "観測が 1 つ以上あるとき、各状態について emit_p の行と観測の値が無ければ ValueError を送出する",
#     "参照する確率の値を _check_probability で検査する"
#   ],
#   "引数": {
#     "observed": "観測の list",
#     "order": "状態名を辞書順に並べた list",
#     "start_p": "開始確率 {状態: 確率}",
#     "trans_p": "遷移確率 {前の状態: {次の状態: 確率}}",
#     "emit_p": "出力確率 {状態: {観測: 確率}}"
#   },
#   "戻り値": {"result": "なし（検査のみ）"},
#   "エラー": {
#     "TypeError": "辞書でない、または値が数値でない",
#     "ValueError": "必要な鍵が無い、または確率が範囲外"
#   },
#   "補足": ["使わない項目（観測されない記号など）は検査しない"]
# }
def _check_table(observed, order, start_p, trans_p, emit_p) -> None:
    for name, table in (("start_p", start_p), ("trans_p", trans_p), ("emit_p", emit_p)):
        if not isinstance(table, dict):
            raise TypeError(f"{name} は dict である必要があります")
    # 観測の記号は重複を除いて、出力確率の鍵として確かめる
    symbols = set(observed)
    for state in order:
        # 開始確率は全状態について必要
        if state not in start_p:
            raise ValueError(f"start_p に状態 {state!r} がありません")
        _check_probability(start_p[state], "start_p の値")
        # 遷移確率は、この状態から全状態への値が必要
        if state not in trans_p or not isinstance(trans_p[state], dict):
            raise ValueError(f"trans_p に状態 {state!r} の行がありません")
        for other in order:
            if other not in trans_p[state]:
                raise ValueError(f"trans_p[{state!r}] に状態 {other!r} がありません")
            _check_probability(trans_p[state][other], "trans_p の値")
        # 出力確率は、観測が 1 つ以上あるときだけ、観測された記号の値が必要
        if symbols:
            if state not in emit_p or not isinstance(emit_p[state], dict):
                raise ValueError(f"emit_p に状態 {state!r} の行がありません")
            for symbol in symbols:
                if symbol not in emit_p[state]:
                    raise ValueError(f"emit_p[{state!r}] に観測 {symbol!r} がありません")
                _check_probability(emit_p[state][symbol], "emit_p の値")


# {
#   "責務": {"_forward": "前向きの計算で、最尤の経路とその値を求める"},
#   "処理": [
#     "log_domain が偽なら値を確率のまま、真なら対数で扱い、結合の演算と 0 の値を選ぶ",
#     "各状態について、最初の観測での (値, 経路) を作り、値が 0 の状態は除く",
#     "次の観測ごとに、前の各状態から遷移して値を求め、状態ごとに最も大きい (値, 経路) を残す",
#     "同点なら経路を状態名の辞書順で比べ、先のものを残す",
#     "最後の観測で最も大きい (値, 経路) を選び、確率の場合は対数に直して返す"
#   ],
#   "引数": {
#     "observed": "観測の list（空でないことを前提とする）",
#     "order": "状態名を辞書順に並べた list",
#     "start_p": "開始確率の dict（検査済みを前提とする）",
#     "trans_p": "遷移確率の dict（検査済みを前提とする）",
#     "emit_p": "出力確率の dict（検査済みを前提とする）",
#     "log_domain": "True なら対数領域で計算する"
#   },
#   "戻り値": {
#     "result": "(経路の list, 対数の確率) の tuple"
#   },
#   "エラー": {
#     "ValueError": "全経路の確率が 0 で、最尤の経路が無い"
#   },
#   "補足": [
#     "経路は各状態について、同点の場合に辞書順で先のものを残すため、全体でも辞書順で先の最尤経路になる",
#     "確率が 0 の経路は候補に入れない",
#     "対数版では確率 0 を -inf として扱い、加算で計算する"
#   ]
# }
def _forward(observed, order, start_p, trans_p, emit_p, log_domain):
    # 対数版は確率を log に直して加算し、通常版は掛け算で計算する
    if log_domain:
        to_weight = _to_log
        combine = operator.add
        zero = _LOG_ZERO
    else:
        to_weight = float
        combine = operator.mul
        zero = 0.0

    # 各状態の (値, 経路) を持つ。経路は状態名の tuple
    best = {}
    first = observed[0]
    for state in order:
        value = combine(to_weight(start_p[state]), to_weight(emit_p[state][first]))
        # 確率 0 の状態は経路に含めない
        if value > zero:
            best[state] = (value, (state,))

    for symbol in observed[1:]:
        nxt = {}
        for state in order:
            emit_value = to_weight(emit_p[state][symbol])
            # 前の時刻の各状態から、この状態へ遷移する候補を比べる
            for prev_state, (prev_value, prev_path) in best.items():
                value = combine(
                    combine(prev_value, to_weight(trans_p[prev_state][state])),
                    emit_value,
                )
                if value <= zero:
                    continue
                path = prev_path + (state,)
                current = nxt.get(state)
                # 値が大きいもの、同点なら経路の辞書順で先のものを残す
                if current is None or value > current[0] or (
                    value == current[0] and path < current[1]
                ):
                    nxt[state] = (value, path)
        best = nxt
        # 有効な経路が無くなったら、以降の計算は不要
        if not best:
            break

    if not best:
        raise ValueError("全経路の確率が 0 のため、最尤の状態系列がありません")

    # 最後の時刻で最も大きい値を選ぶ。同点なら経路の辞書順で先のもの
    top_value, top_path = None, None
    for value, path in best.values():
        if top_value is None or value > top_value or (value == top_value and path < top_path):
            top_value, top_path = value, path

    # 通常版は対数に直して返し、対数版はそのまま返す
    log_prob = top_value if log_domain else math.log(top_value)
    return list(top_path), log_prob


# {
#   "責務": {"_to_log": "確率を対数に直す（確率 0 は -inf にする）"},
#   "処理": [
#     "確率が 0 なら -inf を返す",
#     "それ以外は自然対数を返す"
#   ],
#   "引数": {"probability": "0 より大きい、または 0 の確率"},
#   "戻り値": {"log_value": "自然対数の値（float）"},
#   "エラー": {},
#   "補足": ["負の値と NaN は呼び出し元の検査で除かれている"]
# }
def _to_log(probability):
    # 確率 0 は log が定義できないため、-inf で表す
    if probability == 0:
        return _LOG_ZERO
    return math.log(probability)


# {
#   "責務": {"viterbi": "観測列に対する最尤の隠れ状態系列を、通常の確率で求める"},
#   "処理": [
#     "観測列・状態・確率の表を検査する",
#     "観測列が空なら ([], 0.0) を返す",
#     "前向きの計算で最尤の経路を求め、その確率の対数を返す"
#   ],
#   "引数": {
#     "observations": "観測の列（list・tuple・str のいずれか）",
#     "states": "隠れ状態の名前の list か tuple（重複なしの str）",
#     "start_p": "開始確率 {状態: 確率}",
#     "trans_p": "遷移確率 {前の状態: {次の状態: 確率}}",
#     "emit_p": "出力確率 {状態: {観測: 確率}}"
#   },
#   "戻り値": {
#     "result": "(最尤の状態系列の list, 最尤経路の確率の自然対数) の tuple"
#   },
#   "エラー": {
#     "TypeError": "引数の型が仕様と違う（bool を含む）",
#     "ValueError": "辞書に必要な鍵が無い、確率が負・NaN・無限大、または全経路の確率が 0"
#   },
#   "補足": [
#     "確率の和が 1 でなくても例外にしない（正規化はしない）",
#     "長い観測列では確率の積がアンダーフローして 0 になることがある。その場合は log_viterbi を使う",
#     "同点の経路は状態名の辞書順で先のものを採る"
#   ]
# }
def viterbi(observations, states, start_p, trans_p, emit_p):
    # 引数の型と値を先に確かめる
    observed = _check_observations(observations)
    order = _check_states(states)
    _check_table(observed, order, start_p, trans_p, emit_p)

    # 観測が空なら、経路は空で確率は 1（対数は 0.0）
    if not observed:
        return [], 0.0
    return _forward(observed, order, start_p, trans_p, emit_p, log_domain=False)


# {
#   "責務": {"log_viterbi": "観測列に対する最尤の隠れ状態系列を、対数領域で求める"},
#   "処理": [
#     "観測列・状態・確率の表を検査する",
#     "観測列が空なら ([], 0.0) を返す",
#     "確率を対数に直し、加算で前向きの計算をして最尤の経路を求める",
#     "最尤経路の対数の確率を返す"
#   ],
#   "引数": {
#     "observations": "観測の列（list・tuple・str のいずれか）",
#     "states": "隠れ状態の名前の list か tuple（重複なしの str）",
#     "start_p": "開始確率 {状態: 確率}",
#     "trans_p": "遷移確率 {前の状態: {次の状態: 確率}}",
#     "emit_p": "出力確率 {状態: {観測: 確率}}"
#   },
#   "戻り値": {
#     "result": "(最尤の状態系列の list, 最尤経路の確率の自然対数) の tuple"
#   },
#   "エラー": {
#     "TypeError": "引数の型が仕様と違う（bool を含む）",
#     "ValueError": "辞書に必要な鍵が無い、確率が負・NaN・無限大、または全経路の確率が 0"
#   },
#   "補足": [
#     "viterbi と同じ入出力で、確率の積のアンダーフローを避けられる",
#     "確率 0 の遷移や出力は -inf として扱う",
#     "同点の経路は状態名の辞書順で先のものを採る"
#   ]
# }
def log_viterbi(observations, states, start_p, trans_p, emit_p):
    # 引数の型と値を先に確かめる
    observed = _check_observations(observations)
    order = _check_states(states)
    _check_table(observed, order, start_p, trans_p, emit_p)

    # 観測が空なら、経路は空で対数の確率は 0.0
    if not observed:
        return [], 0.0
    return _forward(observed, order, start_p, trans_p, emit_p, log_domain=True)
