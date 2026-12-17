# 判断: 空白だけの入力は読めないものとし、NaN・Infinity などの標準外の定数は拒否する。
import json


# {
#   "責務": { "_reject_constant": "JSON 読み込み時の NaN・Infinity を標準外として例外にする" },
#   "処理": ["受け取った定数名で ValueError を出す"],
#   "引数": { "name": "読み込もうとした定数名（NaN など）" },
#   "戻り値": { "result": "返さない（常に例外を出す）" },
#   "エラー": { "ValueError": "常に出す（標準外の定数）" }
# }
def _reject_constant(name):
    # 標準の JSON にない値は、読めても学習データとして扱わない
    raise ValueError(name)


# {
#   "責務": { "is_valid_json_text": "文字列が JSON として読めるかを判定し、判定名と文言を返す" },
#   "処理": [
#     "入力が文字列か検査する",
#     "空白だけの入力を empty として返す",
#     "標準の JSON として読み込み、構文の誤りなら位置つきで返す",
#     "NaN などの標準外の定数を nonstandard_constant として返す",
#     "読めたら valid として返す"
#   ],
#   "引数": { "text": "判定する文字列" },
#   "戻り値": { "result": "{ \"valid\": 真偽値, \"verdict\": 判定名, \"message\": 文言 } の辞書" },
#   "エラー": {
#     "TypeError": "text が文字列でない",
#     "判定名 syntax_error": "構文の誤り（文言に行と列を入れる）",
#     "判定名 nonstandard_constant": "NaN・Infinity を含む"
#   },
#   "補足": ["判定名は empty・syntax_error・nonstandard_constant・valid の4つ"]
# }
def is_valid_json_text(text):
    # 型の検査
    if not isinstance(text, str):
        raise TypeError("text は文字列である必要があります")
    # 空白だけの入力は JSON の値がないので読めないとする
    if text.strip() == "":
        return {"valid": False, "verdict": "empty", "message": "入力が空です"}
    try:
        json.loads(text, parse_constant=_reject_constant)
    except json.JSONDecodeError as error:
        # 構文の誤りは行と列を文言に入れて返す
        return {
            "valid": False,
            "verdict": "syntax_error",
            "message": f"{error.lineno}行{error.colno}列付近で JSON として読めません",
        }
    except ValueError:
        # 標準外の定数（NaN など）は、判定名で区別する
        return {
            "valid": False,
            "verdict": "nonstandard_constant",
            "message": "標準外の値（NaN や Infinity）は使えません",
        }
    return {"valid": True, "verdict": "valid", "message": "JSON として読めます"}
