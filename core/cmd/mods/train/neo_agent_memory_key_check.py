# 判断: 純粋関数。副作用なし。
import re

# 記憶の鍵として許す形（英小文字・数字・アンダースコアのみ、1〜64 字）
_KEY_PATTERN = re.compile(r"[a-z0-9_]{1,64}")


# {"責務":"エージェントの記憶の鍵が規則に合うかを確認する","処理":"型を確認し、英小文字・数字・アンダースコアだけで1〜64字か調べ、合えば ok、違えば問題を返す","引数":{"key":"記憶の鍵（str）"},"戻り値":"{\"ok\": bool, \"problems\": [str]} の辞書","エラー":{"TypeError":"key が str でない時"}}
def neo_agent_memory_key_check(key: str) -> dict:
    # 型を先に確認する
    if not isinstance(key, str):
        raise TypeError("key は str で指定してください")
    # fullmatch で全体を確かめ、末尾の改行などを許さない
    if _KEY_PATTERN.fullmatch(key):
        return {"ok": True, "problems": []}
    return {"ok": False, "problems": ["記憶の鍵が不正"]}
