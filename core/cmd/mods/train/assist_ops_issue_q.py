"""Issue #147 の仕様検査を配信 op として提供するモジュールです。

op は仕様の dict を受け取り、issue147_standard.check_spec の結果を返します。
学習の状態やファイルには触れません。
"""

import issue147_standard

# 配信 op の一覧です。キーは op 名、値は params を受け取る関数です。
OPS = {}


# {"責務":"仕様の検査を配信 op として実行し、問題の一覧を返す","処理":["params が dict かを確かめる","spec キーがあるかを確かめる","check_spec で仕様を検査する"],"引数":{"params":"キー spec を持つ dict"},"戻り値":"problems キーに問題の一覧を持つ dict","エラー":"params が dict でない時は TypeError。spec がない時は ValueError（日本語）"}
def run_spec_check(params):
    # 入力の形を先に確かめる。dict 以外は spec を取り出せない
    if not isinstance(params, dict):
        raise TypeError("params は dict にしてください。")
    # spec がないと検査の対象がないので、利用者に分かる文言で知らせる
    if "spec" not in params:
        raise ValueError("spec がありません。")
    return {"problems": issue147_standard.check_spec(params["spec"])}


OPS["utility_spec_check"] = run_spec_check
