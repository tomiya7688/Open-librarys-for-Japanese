"""離散隠れマルコフモデル（HMM）の前向き・後ろ向きアルゴリズムと事後確率を求める（標準ライブラリの math のみ）。

確率は dict で与える。前向き変数・後ろ向き変数はスケーリング（Rabiner 1989）で計算し、倍精度の範囲で扱う。
"""

import math

# 行和が 1 かどうかを判定するときの許容誤差
_SUM_TOLERANCE = 1e-9


# {
#   "責務": {"_check_observations": "観測列を検査し、list に変換する"},
#   "処理": [
#     "list・tuple・str 以外なら TypeError を送出する",
#     "空の観測列なら ValueError を送出する",
#     "str は 1 文字ずつの観測として扱うため、list に変換して返す"
#   ],
#   "引数": {"observations": "観測列（list・tuple・str のいずれか）"},
#   "戻り値": {"observed": "観測の list（1 つ以上）"},
#   "エラー": {
#     "TypeError": "list・tuple・str のいずれでもない",
#     "ValueError": "観測列が空"
#   },
#   "補足": ["観測の要素はハッシュ可能である必要がある（辞書の鍵に使うため）"]
# }
def _check_observations(observations):
    if not isinstance(observations, (list, tuple, str)):
        raise TypeError("observations は list・tuple・str のいずれかである必要があります")
    observed = list(observations)
    # 空の観測列には尤度も事後確率も定義されない
    if len(observed) == 0:
        raise ValueError("observations は 1 つ以上必要です")
    return observed


# {
#   "責務": {"_check_states": "状態の一覧を検査し、そのまま list として返す"},
#   "処理": [
#     "list か tuple でなければ TypeError を送出する",
#     "空なら ValueError を送出する",
#     "重複があれば ValueError を送出する",
#     "検査を通った状態の list を返す（計算の順序に使う）"
#   ],
#   "引数": {"states": "隠れ状態の名前の list か tuple"},
#   "戻り値": {"order": "状態名の list（宣言された順）"},
#   "エラー": {
#     "TypeError": "list・tuple でない",
#     "ValueError": "空、または同じ名前の状態が重複している"
#   },
#   "補足": ["状態名が str かどうかは問わない（辞書の鍵として使えれば良い）"]
# }
def _check_states(states):
    if not isinstance(states, (list, tuple)):
        raise TypeError("states は list か tuple である必要があります")
    if len(states) == 0:
        raise ValueError("states は 1 つ以上必要です")
    if len(set(states)) != len(states):
        raise ValueError("states に同じ名前の状態が重複しています")
    return list(states)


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
#   "補足": ["和が 1 かどうかは見ない（行和の検査は _check_table で行う）"]
# }
def _check_probability(value, name) -> None:
    # bool は int の部分類だが、フラグを確率として渡した誤りを防ぐため拒否する
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise TypeError(name + " は数値である必要があります")
    if math.isnan(value) or math.isinf(value):
        raise ValueError(name + " は有限の数である必要があります")
    if value < 0:
        raise ValueError(name + " は 0 以上である必要があります")


# {
#   "責務": {"_check_table": "開始確率・遷移確率・出力確率の表を検査する"},
#   "処理": [
#     "開始確率の各状態の値を検査し、和が 1 であることを確かめる",
#     "遷移確率の各行の値を検査し、各行の和が 1 であることを確かめる",
#     "出力確率は観測に現れる記号の値だけを検査する"
#   ],
#   "引数": {
#     "observed": "観測の list",
#     "order": "状態名の list",
#     "start_p": "初期分布 {状態: 確率}",
#     "trans_p": "遷移確率 {前の状態: {次の状態: 確率}}",
#     "emit_p": "出力確率 {状態: {観測: 確率}}"
#   },
#   "戻り値": {"result": "なし（検査のみ）"},
#   "エラー": {
#     "TypeError": "確率が数値でない、または表の型が dict でない",
#     "ValueError": "必要な鍵が無い、確率が不正、または行和（初期分布を含む）が 1 でない"
#   },
#   "補足": ["出力確率の行和は検査しない（設計書の規則に従う）"]
# }
def _check_table(observed, order, start_p, trans_p, emit_p) -> None:
    if not isinstance(start_p, dict) or not isinstance(trans_p, dict) or not isinstance(emit_p, dict):
        raise TypeError("start_p・trans_p・emit_p は dict である必要があります")

    # 初期分布は全状態の値が必要で、和が 1 でなければならない
    for state in order:
        if state not in start_p:
            raise ValueError("start_p に状態 " + repr(state) + " の値がありません")
        _check_probability(start_p[state], "start_p[" + repr(state) + "]")
    if abs(sum(start_p[state] for state in order) - 1.0) > _SUM_TOLERANCE:
        raise ValueError("start_p の和は 1 である必要があります")

    # 遷移確率は各行が全状態の値を持ち、行和が 1 でなければならない
    for prev in order:
        if prev not in trans_p:
            raise ValueError("trans_p に状態 " + repr(prev) + " の行がありません")
        row = trans_p[prev]
        if not isinstance(row, dict):
            raise TypeError("trans_p の各行は dict である必要があります")
        for nxt in order:
            if nxt not in row:
                raise ValueError("trans_p[" + repr(prev) + "] に状態 " + repr(nxt) + " の値がありません")
            _check_probability(row[nxt], "trans_p[" + repr(prev) + "][" + repr(nxt) + "]")
        if abs(sum(row[nxt] for nxt in order) - 1.0) > _SUM_TOLERANCE:
            raise ValueError("trans_p[" + repr(prev) + "] の行和は 1 である必要があります")

    # 出力確率は、観測に現れる記号の値だけを検査する
    for state in order:
        if state not in emit_p:
            raise ValueError("emit_p に状態 " + repr(state) + " の行がありません")
        row = emit_p[state]
        if not isinstance(row, dict):
            raise TypeError("emit_p の各行は dict である必要があります")
        for symbol in observed:
            if symbol not in row:
                raise ValueError("emit_p[" + repr(state) + "] に観測 " + repr(symbol) + " の値がありません")
            _check_probability(row[symbol], "emit_p[" + repr(state) + "][" + repr(symbol) + "]")


# {
#   "責務": {"_scaled_forward": "スケーリングつきの前向き変数と、各時刻のスケール係数を計算する"},
#   "処理": [
#     "時刻 0 の前向き変数を初期分布と出力確率から求め、和で割って正規化する",
#     "各時刻の正規化係数 c_t を記録する",
#     "次の時刻は遷移確率を掛けて和をとり、出力確率を掛けてから正規化する",
#     "係数が 0 なら、その観測が起こり得ないので ValueError を送出する"
#   ],
#   "引数": {
#     "observed": "観測の list（1 つ以上）",
#     "order": "状態名の list",
#     "start_p": "初期分布 {状態: 確率}",
#     "trans_p": "遷移確率 {前の状態: {次の状態: 確率}}",
#     "emit_p": "出力確率 {状態: {観測: 確率}}"
#   },
#   "戻り値": {
#     "alphas": "各時刻の正規化済み前向き変数 {状態: 値} の list",
#     "scales": "各時刻の正規化係数 c_t の list"
#   },
#   "エラー": {"ValueError": "どの状態からも観測が出ない時刻がある（係数が 0）"},
#   "補足": [
#     "対数尤度は sum(log c_t) で得られる",
#     "後ろ向きも同じ係数で揃えると、事後確率を α と β の積から正しく求められる"
#   ]
# }
def _scaled_forward(observed, order, start_p, trans_p, emit_p):
    alphas = []
    scales = []

    # 時刻 0：初期分布と出力確率の積を正規化する
    current = {state: start_p[state] * emit_p[state][observed[0]] for state in order}
    scale = sum(current.values())
    if scale == 0:
        raise ValueError("観測列の確率が 0 です（時刻 0 で起こり得ない観測です）")
    current = {state: current[state] / scale for state in order}
    alphas.append(current)
    scales.append(scale)

    # 時刻 1 以降：前の時刻から遷移して出力確率を掛け、正規化する
    for symbol in observed[1:]:
        nxt = {}
        for state in order:
            total = 0.0
            for prev in order:
                total += current[prev] * trans_p[prev][state]
            nxt[state] = total * emit_p[state][symbol]
        scale = sum(nxt.values())
        if scale == 0:
            raise ValueError("観測列の確率が 0 です（ある時刻で起こり得ない観測です）")
        current = {state: nxt[state] / scale for state in order}
        alphas.append(current)
        scales.append(scale)
    return alphas, scales


# {
#   "責務": {"hmm_forward": "観測列の対数尤度 log P(観測列 | モデル) を前向きのアルゴリズムで求める"},
#   "処理": [
#     "観測列・状態・確率の表を検査する",
#     "スケーリングつきの前向き計算をする",
#     "各時刻の正規化係数の対数の和を返す"
#   ],
#   "引数": {
#     "observations": "観測の列（list・tuple・str のいずれか）",
#     "states": "隠れ状態の名前の list か tuple（重複なし）",
#     "start_p": "初期分布 {状態: 確率}",
#     "trans_p": "遷移確率 {前の状態: {次の状態: 確率}}",
#     "emit_p": "出力確率 {状態: {観測: 確率}}"
#   },
#   "戻り値": {"log_likelihood": "観測列の対数尤度（自然対数）"},
#   "エラー": {
#     "TypeError": "引数の型が仕様と違う（bool を含む）",
#     "ValueError": "観測列が空、表が不正、または観測列の確率が 0"
#   },
#   "補足": ["対数で足し合わせるため、観測列が長くてもアンダーフローしない"]
# }
def hmm_forward(observations, states, start_p, trans_p, emit_p):
    # 引数の型と値を先に確かめる
    observed = _check_observations(observations)
    order = _check_states(states)
    _check_table(observed, order, start_p, trans_p, emit_p)

    _, scales = _scaled_forward(observed, order, start_p, trans_p, emit_p)
    # 係数の積が尤度なので、対数では和になる
    return sum(math.log(scale) for scale in scales)


# {
#   "責務": {"hmm_backward": "スケーリングつきの後ろ向き変数を、各時刻について求める"},
#   "処理": [
#     "観測列・状態・確率の表を検査する",
#     "前向き計算で得たスケール係数を求める",
#     "最後の時刻の後ろ向き変数を 1 にし、時刻を逆にたどって遷移と出力の積で更新する",
#     "各更新で前向きと同じ係数で割り、時刻ごとの結果を観測順に並べて返す"
#   ],
#   "引数": {
#     "observations": "観測の列（list・tuple・str のいずれか）",
#     "states": "隠れ状態の名前の list か tuple（重複なし）",
#     "start_p": "初期分布 {状態: 確率}",
#     "trans_p": "遷移確率 {前の状態: {次の状態: 確率}}",
#     "emit_p": "出力確率 {状態: {観測: 確率}}"
#   },
#   "戻り値": {
#     "betas": "各時刻の後ろ向き変数 {状態: 値} の list（観測と同じ長さ）"
#   },
#   "エラー": {
#     "TypeError": "引数の型が仕様と違う（bool を含む）",
#     "ValueError": "観測列が空、表が不正、または観測列の確率が 0"
#   },
#   "補足": [
#     "戻り値は前向きと同じ係数で割った値で、hmm_posterior の計算に使える",
#     "最後の時刻の値は常に 1 になる"
#   ]
# }
def hmm_backward(observations, states, start_p, trans_p, emit_p):
    observed = _check_observations(observations)
    order = _check_states(states)
    _check_table(observed, order, start_p, trans_p, emit_p)

    # 前向きと同じ係数を使い、尺度を揃える
    _, scales = _scaled_forward(observed, order, start_p, trans_p, emit_p)
    length = len(observed)

    # 最後の時刻の後ろ向き変数は 1
    betas = [None] * length
    betas[length - 1] = {state: 1.0 for state in order}

    # 時刻を逆にたどり、次の時刻の値から現在の値を求める
    for t in range(length - 2, -1, -1):
        following = betas[t + 1]
        symbol = observed[t + 1]
        current = {}
        for state in order:
            total = 0.0
            for nxt in order:
                total += trans_p[state][nxt] * emit_p[nxt][symbol] * following[nxt]
            # 前向きの係数 c_{t+1} で割り、尺度を揃える
            current[state] = total / scales[t + 1]
        betas[t] = current
    return betas


# {
#   "責務": {"hmm_posterior": "各時刻で各状態にいる事後確率 P(q_t = i | 観測列) を求める"},
#   "処理": [
#     "観測列・状態・確率の表を検査する",
#     "前向き変数と後ろ向き変数を求める",
#     "時刻ごとに前向きと後ろ向きの積を作り、和が 1 になるように正規化する"
#   ],
#   "引数": {
#     "observations": "観測の列（list・tuple・str のいずれか）",
#     "states": "隠れ状態の名前の list か tuple（重複なし）",
#     "start_p": "初期分布 {状態: 確率}",
#     "trans_p": "遷移確率 {前の状態: {次の状態: 確率}}",
#     "emit_p": "出力確率 {状態: {観測: 確率}}"
#   },
#   "戻り値": {
#     "posteriors": "各時刻の事後確率 {状態: 確率} の list（観測と同じ長さ、各時刻の和は 1）"
#   },
#   "エラー": {
#     "TypeError": "引数の型が仕様と違う（bool を含む）",
#     "ValueError": "観測列が空、表が不正、または観測列の確率が 0"
#   },
#   "補足": ["正規化するので、前向き・後ろ向きの係数の値そのものには依存しない"]
# }
def hmm_posterior(observations, states, start_p, trans_p, emit_p):
    observed = _check_observations(observations)
    order = _check_states(states)
    _check_table(observed, order, start_p, trans_p, emit_p)

    alphas, scales = _scaled_forward(observed, order, start_p, trans_p, emit_p)
    betas = hmm_backward(observed, order, start_p, trans_p, emit_p)

    posteriors = []
    for alpha, beta in zip(alphas, betas):
        # 前向きと後ろ向きの積を作り、時刻ごとに和で割って 1 にそろえる
        joint = {state: alpha[state] * beta[state] for state in order}
        total = sum(joint.values())
        posteriors.append({state: joint[state] / total for state in order})
    return posteriors
