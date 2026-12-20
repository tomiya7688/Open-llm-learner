"""プロンプト雛形の埋め込みを配信 op として公開する薄い層。

設計書 docs/design/user-utilities-19.md の W24 節に従う。
純粋関数 prompt_template_render.render_prompt_template を呼ぶだけで、
入出力の形だけを op の契約（params の dict と {"prompt": s}）に合わせる。
"""

from prompt_template_render import render_prompt_template

# 配信 op の名前。OPS への登録は親が行う。
OP_NAME = "utility_prompt_render_op"


# {"責務": "雛形の埋め込み op の入口として、params から雛形と値を取り出し描画結果を返す", "処理": "params が dict かを確かめ、template と values を取り出して render_prompt_template に渡し、結果を prompt キーの dict に包む", "引数": "params は template（str）と values（str から str への dict）を持つ dict", "戻り値": "{\"prompt\": 描画済みの str} の dict", "エラー": "params が dict でなければ TypeError、template が無ければ KeyError、その他の不正入力は render_prompt_template が出す KeyError・TypeError・ValueError をそのまま伝える", "補足": "副作用は無く、params を変更しない。外部資源は使わない"}
def run(params: dict) -> dict:
    # 入口の形を確かめる。dict 以外は契約違反として TypeError にする
    if not isinstance(params, dict):
        raise TypeError("params は dict である必要があります")

    # 欄が無ければ KeyError がそのまま上がる（呼び出し側へ伝える）
    template = params["template"]
    values = params["values"]

    # 描画は純粋関数に任せ、結果を契約どおり prompt キーで返す
    return {"prompt": render_prompt_template(template, values)}
