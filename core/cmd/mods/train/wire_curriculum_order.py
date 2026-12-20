# カリキュラム学習の順序付け処理を、オペレーション名で呼べる形に接続する薄いラッパー。
# 外部への通信・保存・学習の実行は行わない。
import curriculum_order

# このオペレーションの名前。呼び出し側はこの名前で run を指定する。
OP_NAME = "utility_curriculum_order_op"


# {"責務": "文字列の列を文字数の昇順に並べた index の列を、オペレーションとして返す", "処理": "params の型と texts の有無を検査し、curriculum_order.curriculum_order を呼んで結果を order として包む", "引数": "params: texts キーを持つ dict（texts は文字列の列）", "戻り値": "{\"order\": 元の index の昇順ではなく文字数順に並んだ index の list} の dict", "フィールド": "なし", "副作用": "なし。params は変更しない", "エラー": "params が dict でなければ TypeError。texts キーが無ければ ValueError。texts 内の非文字列は curriculum_order 側の TypeError をそのまま伝える", "補足": "同じ長さの文は元の順を保つ。空の texts は空の order を返す。"}
def run(params: dict) -> dict:
    # 入力が dict でなければ、後続の処理に入る前に止める
    if not isinstance(params, dict):
        raise TypeError("params は dict で指定してください（型: %s）" % type(params).__name__)
    # texts が無い場合は必須項目の欠落として ValueError にする
    if "texts" not in params:
        raise ValueError("params に必須キー texts がありません")
    # 元の dict を書き換えず、texts をそのまま順序付け処理へ渡す
    order = curriculum_order.curriculum_order(params["texts"])
    return {"order": order}
