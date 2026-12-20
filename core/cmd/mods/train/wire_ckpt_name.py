"""チェックポイント名の配信 op（utility_ckpt_name_op）を置くモジュール。

設計書 docs/design/user-utilities-19.md の W23 に対応する。
純粋関数 checkpoint_name_sequence.next_checkpoint_name を呼び、結果を辞書で返す。
入出力以外の副作用は持たない。
"""

from checkpoint_name_sequence import next_checkpoint_name

# 配信 op の名前。OPS への登録は親が行う。
OP_NAME = "utility_ckpt_name_op"


# {"責務": "チェックポイント名の配信 op の入口として、existing_names から次の連番名を {\"name\": s} で返す", "処理": "params が dict か確かめ、existing_names の有無を確かめてから next_checkpoint_name を呼び、結果を name キーの辞書に入れる。入力は変更しない", "引数": "params: dict。existing_names（list of str）を含む", "戻り値": "dict。{\"name\": 次のチェックポイント名（例: ckpt-0003）}", "エラー": "params が dict でない、または existing_names が無い時は TypeError。existing_names の不正や連番の上限超過は next_checkpoint_name が出す TypeError・ValueError をそのまま伝える", "補足": "配信 op の入口は params の形だけを確かめ、名前の規則は checkpoint_name_sequence 側に任せる"}
def run(params):
    # 入力が辞書でなければ、キーを取り出せないので拒否する
    if not isinstance(params, dict):
        raise TypeError("params は dict である必要があります")

    # existing_names が無い時は、既定値で埋めずに拒否する
    if "existing_names" not in params:
        raise TypeError("params には existing_names が必要です")

    # 名前の規則と検査は純粋関数側で行い、そこで出た例外はそのまま呼び出し側へ伝える
    name = next_checkpoint_name(params["existing_names"])
    return {"name": name}
