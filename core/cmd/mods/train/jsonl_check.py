# 学習データの JSONL 検査（U3202）。1行1オブジェクトの JSONL を行ごとに読み、必須キーと文字数の問題を行番号つきで返す。
# {"責務":{"jsonl_check":"JSONL の各行を検査し、正しい行数と問題の一覧を返す"},
#  "副作用":{"ファイル":"なし"},"エラー":{"ValueError":"引数の型や範囲が不正な時"}}
import json


# JSONL の1行を検査し、問題があれば理由の文字列を返す。問題がなければ None を返す。
# {"責務":{"_line_problem":"1行を JSON オブジェクトとして読み、必須キーと文字数を確かめる"},
#  "処理":["json.loads で読む。読めなければ理由を返す","オブジェクトでなければ理由を返す","必須キーごとに、有無・文字列であること・文字数の上限を順に確かめる","最初に見つけた問題の理由を返す"],
#  "引数":{"raw":"検査する1行（str、空行ではない）","required_keys":"必須キーの列（list of str）","max_chars":"値の文字数の上限（1 以上の int）"},
#  "戻り値":{"reason":"最初の問題の理由（str）。問題がなければ None"},
#  "副作用":{"ファイル":"なし"},"エラー":[]}
def _line_problem(raw, required_keys, max_chars):
    try:
        obj = json.loads(raw)
    except (ValueError, RecursionError):
        # JSONDecodeError は ValueError の子。極端な入れ子は RecursionError になるので同じ扱いにする
        return "JSON として読めない"
    if not isinstance(obj, dict):
        return "JSON オブジェクトでない"
    for key in required_keys:
        if key not in obj:
            return f"必須キーがない: {key}"
        value = obj[key]
        if not isinstance(value, str):
            return f"値が文字列でない: {key}"
        if len(value) > max_chars:
            return f"文字数が上限を超える: {key}"
    return None


# 学習データの JSONL を検査し、正しい行数と問題の一覧を返す。空行は数えない。
# {"責務":{"check_jsonl":"JSONL の各行が JSON オブジェクトで、必須キーの値が文字列かつ上限以内かを確かめる"},
#  "処理":["text を改行で分け、行番号を1始まりで付ける","空行（空白だけを含む行を含む）は数えずに飛ばす","各行を _line_problem で検査し、問題がなければ正しい行数を増やし、あれば問題の一覧に足す"],
#  "引数":{"text":"JSONL の文字列（str）","required_keys":"必須キーの列（list または tuple の str）","max_chars":"必須キーの値の文字数の上限（1 以上の int、bool 不可）"},
#  "戻り値":{"result":"{\"ok_lines\": 正しい行数（int）, \"problems\": [{\"line\": 行番号（1始まり）, \"reason\": 理由（str）}]}"},
#  "副作用":{"ファイル":"なし"},
#  "エラー":{"ValueError":"text が str でない時、required_keys が文字列の列でない時、max_chars が 1 未満の int でない時（bool を含む）"},
#  "補足":["1行に複数の問題があっても、最初に見つけた1件だけを返す","ok_lines と問題の行数を足すと、空行を除いた行数になる","改行は \\n で分ける。行末の \\r は JSON の空白として読める"]}
def check_jsonl(text, required_keys, max_chars):
    if not isinstance(text, str):
        raise ValueError("text は str にしてください")
    if not isinstance(required_keys, (list, tuple)) or not all(isinstance(k, str) for k in required_keys):
        raise ValueError("required_keys は文字列の列にしてください")
    # max_chars は bool を除いた 1 以上の int
    if isinstance(max_chars, bool) or not isinstance(max_chars, int):
        raise ValueError("max_chars は int にしてください")
    if max_chars < 1:
        raise ValueError("max_chars は 1 以上にしてください")

    ok_lines = 0
    problems = []
    # 行番号は1始まり。splitlines は JSON 文字列中の改行に似た文字でも分けてしまうので使わない
    for number, raw in enumerate(text.split("\n"), start=1):
        # 空白だけの行は数えない
        if not raw.strip():
            continue
        reason = _line_problem(raw, required_keys, max_chars)
        if reason is None:
            ok_lines += 1
        else:
            problems.append({"line": number, "reason": reason})
    return {"ok_lines": ok_lines, "problems": problems}
