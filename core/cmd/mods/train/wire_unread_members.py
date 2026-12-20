#!/usr/bin/env python3
# 未読の名前を求める純粋な関数 unread_members を、配信用の op として配線する。外部への通信はしない。
# 注: unread_members の実体は circular_read.py にあるため、そこから取り込む。
# {"責務":{"wire_unread_members":"配信 op の params を検査し、unread_members に渡して結果を包む"},
#  "処理":["params が dict か検査する","roster と read の欠落を検査する","unread_members を呼ぶ","結果を unread キーで包む"],
#  "引数":{"params":"roster（名前の一覧）と read（既読の名前の一覧）を持つ dict"},
#  "戻り値":{"unread":"未読の名前の一覧（名簿の順）"},"副作用":{},"エラー":{"TypeError":"params が dict でない","ValueError":"roster か read のキーが無い、または unread_members が不正と判断した"}}

from circular_read import unread_members

# 配信 op の名前
OP_NAME = "utility_unread_members_op"

# {"責務":{"run":"配信 op の入口。params から未読の名前を求めて返す"},
#  "処理":["params の型を検査する","必要なキーの有無を検査する","unread_members を呼ぶ","結果を {\"unread\": 結果} で返す"],
#  "引数":{"params":"roster と read を持つ dict（変更しない）"},
#  "戻り値":{"unread":"未読の名前の一覧"},"副作用":{},"エラー":{"TypeError":"params が dict でない","ValueError":"roster か read が無い"}}
def run(params: dict) -> dict:
    # 入力の型を検査する（dict 以外は受け付けない）
    if not isinstance(params, dict):
        raise TypeError("params は dict である必要があります")
    # 必要なキーが揃っているか検査する
    for key in ("roster", "read"):
        if key not in params:
            raise ValueError("必要なキーがありません: " + key)
    # params は読むだけで変更しない
    result = unread_members(params["roster"], params["read"])
    return {"unread": result}
