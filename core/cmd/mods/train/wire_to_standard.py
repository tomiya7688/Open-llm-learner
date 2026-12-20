"""方言から標準語への変換を、パラメータ辞書で呼べるようにする薄いラッパー。"""

from dialect import to_standard

OP_NAME = "utility_to_standard_op"


# {"責務":"方言の文を標準語へ変換する処理を、辞書形式の入力で呼べるようにする",
#  "処理":["params が dict かを検査する","text と region が両方あるかを検査する","dialect.to_standard を呼ぶ","結果を standard キーの辞書で返す"],
#  "引数":{"params":"キー text（変換する文）と region（kansai か tohoku）を持つ dict"},
#  "戻り値":{"standard":"dialect.to_standard の戻り値（text と changes を持つ dict）"},
#  "副作用":"なし（params は変更しない）",
#  "エラー":{"TypeError":"params が dict でない","ValueError":"text または region のキーが無い、または to_standard が region の不正を検出した"},
#  "補足":["入力の dict は読むだけで、書き換えない","変換の中身は dialect.to_standard に任せる"]}
def run(params: dict) -> dict:
    # 辞書でなければキーを確認できないので拒否する
    if not isinstance(params, dict):
        raise TypeError("params は dict にしてください")
    # 必要なキーが揃っているかを、変換の前に確認する
    missing = [key for key in ("text", "region") if key not in params]
    if missing:
        raise ValueError("params に必要なキーがありません: " + ", ".join(missing))
    # 入力の dict は変更せず、値だけを取り出して変換する
    result = to_standard(params["text"], params["region"])
    return {"standard": result}
