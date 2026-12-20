"""Agent 呼び出しのモデル配分を機械的に守る PreToolUse フックです。

haiku は常に許可します。sonnet・opus・モデル未指定は、許可後の割合が上限（既定 5%）を
超える時に拒否します。許可した呼び出しだけを台帳に数えます。
"""

import json
import os
import sys

# 台帳ファイルの場所です。プロジェクトの .claude/hooks の中に置きます。
LEDGER = os.path.join(os.path.dirname(os.path.abspath(__file__)), "agent_tier_ledger.json")
# 非 haiku の上限の割合です。CLAUDE.md の目安（sonnet 5 : haiku 95）に合わせます。
LIMIT = 0.05
# 拒否の終了コードです。Claude Code は 2 を拒否として扱い、stderr を利用者とモデルに見せます。
DENY = 2


# {"責務": "台帳を読み、Agent 呼び出しのモデルの許可を決めて台帳を更新する", "処理": "haiku は許可して数える。それ以外は、許可後の非 haiku の割合が上限以内の時だけ許可して数える", "引数": {"stdin": "Claude Code が渡す JSON（tool_name・tool_input）"}, "戻り値": "終了コード（許可は 0、拒否は 2）", "副作用": "台帳ファイルを書き換える（許可した時だけ）", "エラー": "入力の JSON が壊れていれば 0 で通す（別の検査に任せる）", "補足": "モデル未指定は other として数え、安全側に倒す"}
def decide(payload, ledger):
    # 呼び出しの可否を決め、許可した時だけ台帳を更新する
    tool = payload.get("tool_name", "")
    if tool != "Agent":
        return 0, ledger
    model = (payload.get("tool_input") or {}).get("model")
    key = model if model == "haiku" else ("sonnet" if model == "sonnet" else "other")
    if model == "opus":
        key = "opus"
    counts = dict(ledger)
    total = sum(counts.values()) + 1
    non_haiku = sum(v for k, v in counts.items() if k != "haiku")
    if key == "haiku":
        counts["haiku"] = counts.get("haiku", 0) + 1
        return 0, counts
    projected = (non_haiku + 1) / total
    if projected > LIMIT:
        sys.stderr.write(
            f"拒否: model={model or '未指定'} は非 haiku の上限 {LIMIT:.0%} を超えます"
            f"（許可後の割合 {projected:.1%}）。haiku を指定してください。\n"
        )
        return DENY, ledger
    counts[key] = counts.get(key, 0) + 1
    return 0, counts


# {"責務": "フックの入口。標準入力の呼び出しを検査し、台帳を保存して終了コードを返す", "処理": "stdin を読み、decide で判定し、許可した時だけ台帳を書き戻す", "引数": {}, "戻り値": "終了コード", "副作用": "台帳ファイルを読み書きする", "エラー": "JSON が読めない時は 0 を返す", "補足": "台帳が無い時は実績の初期値を使う"}
def main():
    # 標準入力を読み、判定の結果を返す入口
    try:
        payload = json.load(sys.stdin)
    except (ValueError, OSError):
        return 0
    try:
        with open(LEDGER, encoding="utf-8") as f:
            ledger = json.load(f)
    except (OSError, ValueError):
        ledger = {"haiku": 1027, "sonnet": 125, "other": 56}
    code, counts = decide(payload, ledger)
    if code == 0 and payload.get("tool_name") == "Agent":
        with open(LEDGER, "w", encoding="utf-8") as f:
            json.dump(counts, f, ensure_ascii=False)
    return code


if __name__ == "__main__":
    sys.exit(main())
