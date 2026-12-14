"""クラウド用PreToolUseフック（Agent）: サブエージェントのモデル配分を数えて強制する。

方針: haiku を約97%、sonnet を約3%にする。opus は使わない。
1. opus（型 implementer-opus、または model が opus）は拒否する。
2. sonnet は、依頼文に「sonnet理由:」で始まる行が無ければ拒否する。
3. sonnet は、全体の呼び出し回数の3%を超える時は理由があっても拒否する（回数は .git/agent_model_counts.json に記録する）。
4. 汎用の型は、model が無ければ拒否する。定義済みの型（.claude/agents/）は、定義ファイルの model を使う。
5. 通った呼び出しは、model ごとに回数を1増やす（拒否された呼び出しは数えない）。

`python3 .claude/hooks/agent_model_guard.py --stats` で、現在の回数と割合を表示する。
規則の正本は .claude/cloud-rules/SUBAGENT_RULES.md。違反は終了コード2とstderrで拒否する。
解析できない入力は許可し、理由をstderrへ出す。
"""

# モジュール: PreToolUseフックのスクリプト。標準入力の Agent 呼び出しJSONを検査し、回数を記録する。

import json
import os
import re
import sys

SONNET_REASON_PREFIX = "sonnet理由:"
SONNET_SHARE_LIMIT = 0.03
# 定義ファイル名に使える文字（パス区切りなどを含む名前は受け付けない）
NAME_RE = re.compile(r"^[A-Za-z0-9_-]+$")
# 定義済みの型とモデルの対応（この表の型は、ここで検査する）
TYPE_MODEL = {"implementer": "haiku", "implementer-sonnet": "sonnet", "implementer-opus": "opus"}
MODEL_RE = re.compile(r"^model:\s*([A-Za-z]+)\s*$", re.M)


# {"責務":{"deny":"理由をstderrへ出して終了コード2で拒否する"},
#  "処理":["理由を出力する","終了コード2で終了する"],
#  "引数":{"msg":"拒否理由"},
#  "戻り値":[],
#  "副作用":{"stderr":"理由を出力","exit":"終了コード2"}}
def deny(msg):
    sys.stderr.write("[agent-model-guard] " + msg + "\n")
    sys.exit(2)


# {"責務":{"project_dir":"プロジェクトの基準フォルダを返す"},
#  "処理":["CLAUDE_PROJECT_DIR があればそれを返す","無ければ現在の作業フォルダを返す"],
#  "戻り値":{"path":"基準フォルダのパス"}}
def project_dir():
    return os.environ.get("CLAUDE_PROJECT_DIR") or os.getcwd()


# {"責務":{"agent_file":"subagent_type に対応する .claude/agents の定義ファイルのパスを返す"},
#  "処理":["型名が英数字・-・_だけかを確かめる","基準フォルダの .claude/agents/<型名>.md が存在すればそのパスを返す"],
#  "引数":{"name":"subagent_type の値"},
#  "戻り値":{"path":"定義ファイルのパス。無ければ None"}}
def agent_file(name):
    if not NAME_RE.match(name):
        return None
    path = os.path.join(project_dir(), ".claude", "agents", name + ".md")
    return path if os.path.isfile(path) else None


# {"責務":{"defined_model":"定義ファイルの model 行からモデル名を読む"},
#  "処理":["ファイルを読む（読めなければ haiku とする）","model: の行を探し、小文字にして返す"],
#  "引数":{"path":"定義ファイルのパス"},
#  "戻り値":{"model":"モデル名（haiku・sonnet・opus など）"}}
def defined_model(path):
    try:
        with open(path, encoding="utf-8") as f:
            match = MODEL_RE.search(f.read(4000))
    except OSError:
        return "haiku"
    return match.group(1).lower() if match else "haiku"


# {"責務":{"counts_path":"回数を記録するファイルのパスを返す"},
#  "処理":[".git フォルダがあれば .git/agent_model_counts.json を返す","無ければ None を返し、記録を行わない"],
#  "戻り値":{"path":"記録ファイルのパス。記録しない時は None"}}
def counts_path():
    git_dir = os.path.join(project_dir(), ".git")
    return os.path.join(git_dir, "agent_model_counts.json") if os.path.isdir(git_dir) else None


# {"責務":{"load_counts":"記録ファイルから haiku・sonnet・total の回数を読む"},
#  "処理":["記録ファイルが無い・読めない時は0を返す","haiku・sonnet・total の数を整数にして返す"],
#  "引数":{"path":"記録ファイルのパス（None なら0）"},
#  "戻り値":{"counts":"haiku・sonnet・total の回数の辞書"}}
def load_counts(path):
    counts = {"haiku": 0, "sonnet": 0, "total": 0}
    if path is None or not os.path.isfile(path):
        return counts
    try:
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
        for key in counts:
            counts[key] = int(data.get(key, 0))
    except (OSError, ValueError):
        return {"haiku": 0, "sonnet": 0, "total": 0}
    return counts


# {"責務":{"save_counts":"回数を記録ファイルに書く"},
#  "処理":["記録先が無ければ何もしない","JSONで書き込む（失敗したら警告だけ出し、呼び出しは止めない）"],
#  "引数":{"path":"記録ファイルのパス（None なら何もしない）","counts":"haiku・sonnet・total の回数"},
#  "副作用":{"ファイル":".git/agent_model_counts.json を上書きする","stderr":"書けなかった時に警告"}}
def save_counts(path, counts):
    if path is None:
        return
    try:
        with open(path, "w", encoding="utf-8") as f:
            json.dump(counts, f, ensure_ascii=False)
    except OSError:
        sys.stderr.write("[agent-model-guard] 回数を記録できなかった\n")


# {"責務":{"has_reason":"依頼文に指定の理由行（接頭辞で始まる行）があるか判定する"},
#  "処理":["依頼文を行に分ける","接頭辞で始まり、後ろに中身がある行があればTrueにする"],
#  "引数":{"prompt":"依頼文","prefix":"理由行の接頭辞"},
#  "戻り値":{"found":"理由行があればTrue"}}
def has_reason(prompt, prefix):
    return any(
        line.strip().startswith(prefix) and len(line.strip()) > len(prefix)
        for line in prompt.splitlines()
    )


# {"責務":{"decide":"Agent 呼び出しのモデルを決め、opus と理由の無い sonnet を拒否する"},
#  "処理":["型名が表（TYPE_MODEL）にあればそのモデルを使う","定義ファイルがあればその model を使う","model 指定があればそれを使う","モデルが無い・opus・haiku と sonnet 以外は拒否する","sonnet は理由行が無ければ拒否する"],
#  "引数":{"tool_input":"Agent 呼び出しの入力（dict）"},
#  "戻り値":{"model":"決まったモデル（haiku か sonnet）"},
#  "エラー":{"拒否":"モデルが無い・opus・sonnet で理由が無い"}}
def decide(tool_input):
    name = str(tool_input.get("subagent_type", "")).strip()
    prompt = str(tool_input.get("prompt", ""))
    model = str(tool_input.get("model", "")).strip().lower()
    if name in TYPE_MODEL:
        model = TYPE_MODEL[name]
    elif name and agent_file(name):
        model = defined_model(agent_file(name))
    if not model:
        deny("Agent 呼び出しには model か、定義済みの型（implementer）を指定する。.claude/cloud-rules/SUBAGENT_RULES.md を参照。")
    if model == "opus":
        deny("このプロジェクトでは opus は使わない（implementer-opus・model opus を拒否）。実装は haiku（implementer）を既定にする。")
    if model not in ("haiku", "sonnet"):
        deny("model は haiku か sonnet（opus は使わない）。指定値: " + model)
    if model == "sonnet" and not has_reason(prompt, SONNET_REASON_PREFIX):
        deny("sonnet は約3%に限る。依頼文に「sonnet理由: ...」を1行書く（haiku が2回失敗した、または複雑な設計判断が要る、など）。")
    return model


# {"責務":{"check":"Agent 呼び出しを検査し、sonnet が3%を超えないことを確かめてから回数を1増やす"},
#  "処理":["decide でモデルを決める","sonnet なら、増やした後も sonnet が全体の3%以下か確かめる。超えるなら拒否する","通った呼び出しの model の回数と total を1増やし、記録する"],
#  "引数":{"tool_input":"Agent 呼び出しの入力（dict）"},
#  "戻り値":[],
#  "副作用":{"ファイル":"回数の記録ファイルを更新する"},
#  "エラー":{"拒否":"sonnet が全体の3%を超える"}}
def check(tool_input):
    model = decide(tool_input)
    path = counts_path()
    counts = load_counts(path)
    if model == "sonnet" and (counts["sonnet"] + 1) > SONNET_SHARE_LIMIT * (counts["total"] + 1):
        deny("sonnet は全体の3%%まで。現在 sonnet %d 回 / 全体 %d 回。haiku で進める。" % (counts["sonnet"], counts["total"]))
    counts[model] += 1
    counts["total"] += 1
    save_counts(path, counts)


# {"責務":{"show_stats":"回数と割合を表示する"},
#  "処理":["記録ファイルの回数を読む","haiku・sonnet の割合を計算して表示する"],
#  "副作用":{"stdout":"回数と割合"}}
def show_stats():
    counts = load_counts(counts_path())
    total = counts["total"]
    share = (counts["sonnet"] / total * 100) if total else 0.0
    print("haiku %d 回 / sonnet %d 回 / 全体 %d 回（sonnet %.1f%%、上限 3%%）" % (counts["haiku"], counts["sonnet"], total, share))


# {"責務":{"main":"標準入力の Agent 呼び出しを読んで検査し、--stats なら回数を表示する"},
#  "処理":["--stats なら回数を表示して終了する","入力JSONを読む（解析できなければ許可して終了）","tool_name が Agent なら検査する"],
#  "引数":[],
#  "戻り値":[],
#  "副作用":{"exit":"拒否時は終了コード2"}}
def main():
    if "--stats" in sys.argv:
        show_stats()
        return
    try:
        data = json.loads(sys.stdin.buffer.read().decode("utf-8", "replace"))
    except ValueError:
        sys.stderr.write("[agent-model-guard] 入力を解析できないため、許可する\n")
        return
    if data.get("tool_name") != "Agent":
        return
    tool_input = data.get("tool_input") or {}
    if not isinstance(tool_input, dict):
        return
    check(tool_input)


main()
