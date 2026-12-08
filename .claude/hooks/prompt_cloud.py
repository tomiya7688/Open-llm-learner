"""クラウド用UserPromptSubmitフック: 単独の「次」を共通の読み替え指示に展開する（個人情報・E:依存なし）。"""

import json
import os
import subprocess
import sys

NEXT_WORDS = {"次", "つぎ", "次へ", "next", "n"}
NEXT_TEXT = (
    "[自動読み替え] ユーザーの「次」は次の指示を意味する: 現在の目標・Issue・設計書に沿って、設計または実装を"
    "1回の「次」は1作業単位。量のゲート(tools/cloud/unit_gate.sh)が exit 0（実測が下限4000行以上）になるまで、同じターンの中で候補を実装・試験・設計書更新して続ける。"
    "途中で報告して止まらない（停止フックが止めます）。コミット・push・PR作成は依頼がある場合だけ行う。迷う時は進める。"
    "ゲートが通った後で、結果と次の候補を1回だけ短く報告する。"
    "破壊的操作・課金・秘密・必須レビュー/CIの迂回は従来どおり確認する。"
)


# {"責務":{"main":"「次」だけの入力に読み替え指示を添える"},
#  "処理":["入力JSONを読む","promptが「次」類なら追加文脈を出力する"],
#  "引数":[],"戻り値":[],"副作用":{"stdout":"追加文脈のJSON"}}
def main():
    try:
        data = json.loads(sys.stdin.buffer.read().decode("utf-8", "replace"))
    except ValueError:
        return
    if str(data.get("prompt", "")).strip().lower() in NEXT_WORDS:
        # 単位の基点を記録し、停止フックを有効にする（失敗しても入力は通す）
        try:
            subprocess.run(["tools/cloud/unit_start.sh"], capture_output=True, timeout=30,
                           cwd=os.environ.get("CLAUDE_PROJECT_DIR", "."))
        except (OSError, subprocess.SubprocessError):
            pass
        out = {
            "hookSpecificOutput": {
                "hookEventName": "UserPromptSubmit",
                "additionalContext": NEXT_TEXT,
            }
        }
        print(json.dumps(out, ensure_ascii=False))


main()
