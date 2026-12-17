# 評価の結果の辞書（verdict）を、「判定: 差あり」か「判定: 保留」の一行の文字列にする純粋な関数。ファイル I/O・ネットワーク・GUI は使わない。標準ライブラリのみ。
# 判断: verdict は「差あり」か「保留」だけを受け付ける。それ以外の文字列は ValueError、str でなければ TypeError にする
# 判断: 仕様に無いキーは無視する

from __future__ import annotations

# 受け付ける判定の値
VERDICTS = ("差あり", "保留")


# {"責務":"評価の結果の辞書を、判定を示す一行の文字列にする",
#  "処理":["result が辞書か確かめる","verdict が無い時は ValueError、str でない時は TypeError にする","verdict が「差あり」「保留」のどちらかか確かめる","「判定: verdict」の形にする"],
#  "引数":{"result":"キー verdict（「差あり」か「保留」の str）を持つ辞書"},
#  "戻り値":{"line":"「判定: 差あり」または「判定: 保留」の一行の str"},
#  "副作用":"なし（引数の result は変えない）",
#  "エラー":{"TypeError":"result が辞書でない時、または verdict が str でない時","ValueError":"verdict が無い時、または「差あり」「保留」以外の値の時"},
#  "補足":["判定の文字列は前後の空白を取らずに完全一致で検査する"]}
def eval_line(result: dict) -> str:
    # 評価の結果は辞書で受け取る
    if not isinstance(result, dict):
        raise TypeError("result は dict で指定してください")

    # 判定は str で必ず与えられている必要がある
    if "verdict" not in result:
        raise ValueError("result に verdict がありません")
    verdict = result["verdict"]
    if not isinstance(verdict, str):
        raise TypeError("verdict は str で指定してください")

    # 既定の二つの値以外は受け付けない
    if verdict not in VERDICTS:
        raise ValueError("verdict は「差あり」か「保留」で指定してください")

    return "判定: " + verdict
