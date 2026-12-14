"""クラウド用PreToolUseフック（Agent）: サブエージェントのモデル配分を強制する。

方針: このプロジェクトでは haiku を約97%、sonnet を約3%にする。opus は使わない。
1. opus（型 implementer-opus、または model が opus）は拒否する。
2. sonnet（型 implementer-sonnet、または model が sonnet）は、依頼文に「sonnet理由:」で始まる行が無ければ拒否する。
3. .claude/agents/ に定義がある他の型は、model を定義ファイルから読む delegate_impl フックに任せる。
4. 汎用の型は、model が無ければ拒否する。haiku と sonnet（理由あり）だけ通す。

規則の正本は .claude/cloud-rules/SUBAGENT_RULES.md。違反は終了コード2とstderrで拒否する。
解析できない入力は許可し、理由をstderrへ出す。
"""

# モジュール: PreToolUseフックのスクリプト。標準入力の Agent 呼び出しJSONを検査する。

import json
import os
import re
import sys

SONNET_REASON_PREFIX = "sonnet理由:"
# 定義ファイル名に使える文字（パス区切りなどを含む名前は受け付けない）
NAME_RE = re.compile(r"^[A-Za-z0-9_-]+$")
# 定義済みの型とモデルの対応（この表の型は、ここで検査する）
TYPE_MODEL = {"implementer": "haiku", "implementer-sonnet": "sonnet", "implementer-opus": "opus"}


# {"責務":{"deny":"理由をstderrへ出して終了コード2で拒否する"},
#  "処理":["理由を出力する","終了コード2で終了する"],
#  "引数":{"msg":"拒否理由"},
#  "戻り値":[],
#  "副作用":{"stderr":"理由を出力","exit":"終了コード2"}}
def deny(msg):
    sys.stderr.write("[agent-model-guard] " + msg + "\n")
    sys.exit(2)


# {"責務":{"defined_agent":"subagent_type が .claude/agents の定義ファイルを持つか判定する"},
#  "処理":["型名が英数字・-・_だけかを確かめる","CLAUDE_PROJECT_DIR（無ければ現在の作業フォルダ）の .claude/agents/<型名>.md があるか調べる"],
#  "引数":{"name":"subagent_type の値"},
#  "戻り値":{"defined":"定義ファイルがあればTrue"}}
def defined_agent(name):
    if not NAME_RE.match(name):
        return False
    base = os.environ.get("CLAUDE_PROJECT_DIR") or os.getcwd()
    return os.path.isfile(os.path.join(base, ".claude", "agents", name + ".md"))


# {"責務":{"has_reason":"依頼文に指定の理由行（接頭辞で始まる行）があるか判定する"},
#  "処理":["依頼文を行に分ける","接頭辞で始まり、後ろに中身がある行があればTrueにする"],
#  "引数":{"prompt":"依頼文","prefix":"理由行の接頭辞"},
#  "戻り値":{"found":"理由行があればTrue"}}
def has_reason(prompt, prefix):
    return any(
        line.strip().startswith(prefix) and len(line.strip()) > len(prefix)
        for line in prompt.splitlines()
    )


# {"責務":{"check":"Agent 呼び出しのモデルを検査し、opus の拒否と sonnet の理由を確かめる"},
#  "処理":["定義済みの型（TYPE_MODEL 以外）は delegate_impl に任せて通す","実効のモデル（型または model 指定）を決める","opus は拒否する","sonnet は理由行が無ければ拒否する","汎用の型は model が無ければ拒否する"],
#  "引数":{"tool_input":"Agent 呼び出しの入力（dict）"},
#  "戻り値":[],
#  "エラー":{"拒否":"opus を使った・sonnet の理由が無い・汎用の型で model が無い"}}
def check(tool_input):
    name = str(tool_input.get("subagent_type", "")).strip()
    prompt = str(tool_input.get("prompt", ""))
    model = str(tool_input.get("model", "")).strip().lower()
    if name in TYPE_MODEL:
        model = TYPE_MODEL[name]
    elif name and defined_agent(name):
        return
    if not model:
        deny("Agent 呼び出しには model か、定義済みの型（implementer）を指定する。.claude/cloud-rules/SUBAGENT_RULES.md を参照。")
    if model == "opus":
        deny("このプロジェクトでは opus は使わない（implementer-opus・model opus を拒否）。実装は haiku（implementer）を既定にする。")
    if model not in ("haiku", "sonnet"):
        deny("model は haiku か sonnet（opus は使わない）。指定値: " + model)
    if model == "sonnet" and not has_reason(prompt, SONNET_REASON_PREFIX):
        deny("sonnet は約3%に限る。依頼文に「sonnet理由: ...」を1行書く（haiku が2回失敗した、または複雑な設計判断が要る、など）。")


# {"責務":{"main":"標準入力の Agent 呼び出しを読み、モデル配分を検査する"},
#  "処理":["入力JSONを読む（解析できなければ許可して終了）","tool_name が Agent なら検査する"],
#  "引数":[],
#  "戻り値":[],
#  "副作用":{"exit":"拒否時は終了コード2"}}
def main():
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
