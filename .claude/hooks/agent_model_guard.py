"""クラウド用PreToolUseフック（Agent）: サブエージェントの model 指定を強制する。

1. Agent 呼び出しの model が無い場合は拒否する（既定のモデルに任せない）。
2. model は haiku・sonnet・opus のいずれかに限る。
3. opus は、依頼文に「opus理由:」で始まる行が無ければ拒否する。

規則の正本は .claude/cloud-rules/SUBAGENT_RULES.md。違反は終了コード2とstderrで拒否する。
解析できない入力は許可し、理由をstderrへ出す。
"""

# モジュール: PreToolUseフックのスクリプト。標準入力の Agent 呼び出しJSONを検査する。

import json
import sys

ALLOWED_MODELS = {"haiku", "sonnet", "opus"}
OPUS_REASON_PREFIX = "opus理由:"


# {"責務":{"deny":"理由をstderrへ出して終了コード2で拒否する"},
#  "処理":["理由を出力する","終了コード2で終了する"],
#  "引数":{"msg":"拒否理由"},
#  "戻り値":[],
#  "副作用":{"stderr":"理由を出力","exit":"終了コード2"}}
def deny(msg):
    sys.stderr.write("[agent-model-guard] " + msg + "\n")
    sys.exit(2)


# {"責務":{"check":"Agent 呼び出しのモデル指定と opus の理由を検査する"},
#  "処理":["tool_input の model を取り出す","未指定・許可外なら拒否する","opus なら依頼文の理由行を確かめる"],
#  "引数":{"tool_input":"Agent 呼び出しの入力（dict）"},
#  "戻り値":[],
#  "エラー":{"拒否":"モデル指定が無い・許可されない・opus の理由が無い"}}
def check(tool_input):
    model = str(tool_input.get("model", "")).strip().lower()
    if not model:
        deny("Agent 呼び出しには model を指定する（haiku・sonnet・opus）。.claude/cloud-rules/SUBAGENT_RULES.md を参照。")
    if model not in ALLOWED_MODELS:
        deny("model は haiku・sonnet・opus のいずれか。指定値: " + model)
    if model == "opus":
        prompt = str(tool_input.get("prompt", ""))
        has_reason = any(
            line.strip().startswith(OPUS_REASON_PREFIX) and len(line.strip()) > len(OPUS_REASON_PREFIX)
            for line in prompt.splitlines()
        )
        if not has_reason:
            deny("opus を使うには、依頼文に「opus理由: ...」を1行書く（非常に複雑な作業のみ）。")


# {"責務":{"main":"標準入力の Agent 呼び出しを読み、モデル指定を検査する"},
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
