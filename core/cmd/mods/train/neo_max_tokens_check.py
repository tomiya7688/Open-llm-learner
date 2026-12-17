# 判断: 最大トークン数と文脈長の bool・非 int は TypeError。文脈長が 1 未満は呼び出しの誤りとして ValueError にする。最大トークン数の範囲外と文脈長超過は problems に入れる。
from typing import Dict, List

MAX_TOKENS_MIN = 1
MAX_TOKENS_MAX = 131072


# {"責務": "生成の最大トークン数が有効範囲内で、文脈長を超えないかを検査する", "処理": "両引数の型を確認し、文脈長が1未満なら ValueError にし、最大トークン数の範囲外と文脈長超過を problems に記録する", "引数": {"max_tokens": "生成する最大トークン数。int で、1〜131072 が有効範囲", "context_len": "文脈長（トークン数）。int で、1 以上"}, "戻り値": "ok（bool）と problems（str のリスト）を持つ dict", "エラー": {"TypeError": "max_tokens または context_len が int でない、または bool", "ValueError": "context_len が 1 未満"}}
def check_max_tokens(max_tokens: int, context_len: int) -> Dict[str, object]:
    # 両方の型を先に確認する（bool は int の一種だが、トークン数としては扱わない）
    _require_int(max_tokens, "max_tokens")
    _require_int(context_len, "context_len")
    # 文脈長は検査の前提なので、1 未満は呼び出しの誤りとして扱う
    if context_len < 1:
        raise ValueError("context_len は 1 以上である必要があります")
    problems: List[str] = _max_tokens_problems(max_tokens, context_len)
    return {"ok": not problems, "problems": problems}


# {"責務": "int の引数であることを確かめる", "処理": "bool を含む非 int を取り除き、該当する場合は引数名を含む TypeError を送出する", "引数": {"value": "確かめる値", "name": "エラー文に出す引数名"}, "戻り値": "なし（問題がなければ何もしない）", "エラー": {"TypeError": "value が int でない、または bool"}}
def _require_int(value: int, name: str) -> None:
    # bool は int のサブクラスなので、先に除外する
    if isinstance(value, bool) or not isinstance(value, int):
        raise TypeError(f"{name} は int で指定してください")


# {"責務": "最大トークン数の範囲外と文脈長超過を文字列のリストにする", "処理": "最大トークン数が1〜131072の外なら説明文を入れ、最大トークン数が文脈長を超えるなら超過の説明文を入れる", "引数": {"max_tokens": "検査する最大トークン数（int）", "context_len": "文脈長（int、1 以上）"}, "戻り値": "問題の説明文のリスト。問題がなければ空リスト", "エラー": {"TypeError": "なし（呼び出し元で型を確認済みの前提）", "ValueError": "なし"}}
def _max_tokens_problems(max_tokens: int, context_len: int) -> List[str]:
    found: List[str] = []
    # 最大トークン数は 1〜131072 の範囲に限る
    if max_tokens < MAX_TOKENS_MIN or max_tokens > MAX_TOKENS_MAX:
        found.append(
            f"最大トークン数 {max_tokens} は {MAX_TOKENS_MIN} 以上 "
            f"{MAX_TOKENS_MAX} 以下である必要があります"
        )
    # 生成長が文脈長を超えると入力と出力が収まらないため問題にする
    if max_tokens > context_len:
        found.append(
            f"最大トークン数 {max_tokens} は文脈長 {context_len} を超えています"
        )
    return found
