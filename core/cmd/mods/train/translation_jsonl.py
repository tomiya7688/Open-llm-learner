# 翻訳データの検査と結合（U3904）。JSONL の各行が src と dst の非空の文字列を持つかを検査し、二つの組の列を重複なしに結合する。
# {"責務":{"translation_jsonl":"翻訳の JSONL の行を検査し、組の列を重複を除いて結合する"},
#  "副作用":{"ファイル":"なし（呼び出し元が行を渡す）"},"エラー":{"ValueError":"引数の型が不正な時"}}
import json


# 値が空でない str かを確かめる。空白だけの文字列も空として扱う。
# {"責務":{"_is_nonempty_str":"値が空でない str かを真偽値で返す"},
#  "処理":["str でなければ False を返す","strip した結果が空なら False を返す","それ以外は True を返す"],
#  "引数":{"value":"検査する値"},"戻り値":{"ok":"空でない str なら True（bool）"},
#  "副作用":{"ファイル":"なし"},"エラー":[]}
def _is_nonempty_str(value):
    return isinstance(value, str) and value.strip() != ""


# 1行の JSON を検査し、問題があれば理由を返す。問題がなければ None を返す。
# {"責務":{"_check_line":"1行が src と dst を持つ JSON オブジェクトかを確かめ、問題の理由を返す"},
#  "処理":["JSON として読めなければ理由を返す","オブジェクトでなければ理由を返す","src と dst が空でない str でなければ理由を返す"],
#  "引数":{"line":"1行の文字列（str）"},
#  "戻り値":{"reason":"問題の理由（str）。問題がなければ None"},
#  "副作用":{"ファイル":"なし"},"エラー":[]}
def _check_line(line):
    if line.strip() == "":
        return "空行です"
    try:
        obj = json.loads(line)
    except json.JSONDecodeError as e:
        return f"JSON として読めません: {e.msg}"
    if not isinstance(obj, dict):
        return "JSON オブジェクトではありません"
    if not _is_nonempty_str(obj.get("src")):
        return "src は空でない文字列にしてください"
    if not _is_nonempty_str(obj.get("dst")):
        return "dst は空でない文字列にしてください"
    return None


# JSONL の行の列を検査し、正しい行の数と、問題のあった行番号と理由を返す。
# {"責務":{"check_pairs":"翻訳の JSONL の各行を検査し、正しい数と問題の一覧を返す"},
#  "処理":["lines が list か、各要素が str かを確かめる","行ごとに _check_line で検査する","問題がなければ ok を増やし、問題があれば行番号（1 始まり）と理由を errors に足す"],
#  "引数":{"lines":"JSONL の行の列（list of str）"},
#  "戻り値":{"result":"{\"ok\": 正しい行の数（int）, \"errors\": [{\"line\": 行番号（int, 1 始まり）, \"reason\": str}]}"},
#  "副作用":{"ファイル":"なし"},"エラー":{"ValueError":"lines が list でない、または要素が str でない時"}}
def check_pairs(lines):
    if not isinstance(lines, list):
        raise ValueError("lines は list にしてください")
    ok = 0
    errors = []
    for i, line in enumerate(lines, start=1):
        if not isinstance(line, str):
            raise ValueError("lines の要素は str にしてください")
        reason = _check_line(line)
        if reason is None:
            ok += 1
        else:
            errors.append({"line": i, "reason": reason})
    return {"ok": ok, "errors": errors}


# 組の列を結合する。(src, dst) が同じ組は2つ目以降を捨て、最初に現れた順を保つ。
# {"責務":{"merge_pairs":"二つの組の列をつなぎ、同じ (src, dst) の組を最初の一つだけ残す"},
#  "処理":["a と b が list か、各要素が src と dst を持つ dict かを確かめる","a の後に b の組を順に見る","(src, dst) が未出なら結果に足し、出ていれば捨てる"],
#  "引数":{"a":"組の列（list of {\"src\": str, \"dst\": str}）","b":"組の列（同じ形）"},
#  "戻り値":{"merged":"結合して重複を除いた組の列（list of dict）"},
#  "副作用":{"ファイル":"なし"},"エラー":{"ValueError":"a か b が list でない、または要素に src か dst がない時"}}
def merge_pairs(a, b):
    if not isinstance(a, list) or not isinstance(b, list):
        raise ValueError("a と b は list にしてください")
    seen = set()
    merged = []
    for pair in a + b:
        if not isinstance(pair, dict) or "src" not in pair or "dst" not in pair:
            raise ValueError("組は src と dst を持つ dict にしてください")
        key = (pair["src"], pair["dst"])
        if key in seen:
            continue
        seen.add(key)
        merged.append(pair)
    return merged
