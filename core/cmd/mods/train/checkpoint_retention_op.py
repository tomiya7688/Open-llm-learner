# 学習画面の「保持の結果」の op（checkpoint_retention_op）。保存先の世代ファイルに対して checkpoint_retention.plan_retention で、残す・消す の計画を作る。ファイルは消さず、読むだけ。

import os

import checkpoint_retention as cr


# {"責務":{"checkpoint_retention_read":"保存先の世代ファイルから、件数と容量の上限に対する保持の計画を作る（読むだけ）"},
#  "処理":["要求が辞書か確かめる","out_dir が空でない文字列か確かめる","list_generations で世代ファイルを集め、name・step・bytes の一覧にする","plan_retention に上限（max_count・max_bytes）を渡して keep と delete を決める","上限の値を結果に足して返す"],
#  "引数":{"req":"{out_dir: 文字列, max_count: 1 以上の整数, max_bytes: 1 以上の整数}。他のキーは無視する"},
#  "戻り値":{"result":"{keep: [名前], delete: [名前], max_count, max_bytes}（keep・delete とも step の新しい順）"},
#  "エラー":{"ValueError":"要求が辞書でない・out_dir が不正・上限が無い・1 未満・整数でない（plan_retention の検査に従う）"},
#  "副作用":{"対象":"読むだけ。ファイルは消さない"},
#  "補足":["世代ファイル（checkpoint-stepNNN.pt）だけを数える。最新の checkpoint.pt は計画の対象にしない（消す候補にも入れない）"]}
def checkpoint_retention_read(req):
    # 要求の形を確かめる。上限の検査は plan_retention に任せる
    if not isinstance(req, dict):
        raise ValueError("要求は dict である必要があります")
    out_dir = req.get("out_dir")
    if not isinstance(out_dir, str) or not out_dir.strip():
        raise ValueError("out_dir は空でない文字列である必要があります")
    max_count = req.get("max_count")
    max_bytes = req.get("max_bytes")

    # 世代ファイルを名前・反復数・大きさの一覧にして、保持の計画を決める
    gens = cr.list_generations(out_dir.strip())
    checkpoints = [{"name": os.path.basename(path), "step": step, "bytes": size} for step, path, size, _ in gens]
    plan = cr.plan_retention(checkpoints, max_count, max_bytes)
    return {"result": {"keep": plan["keep"], "delete": plan["delete"], "max_count": max_count, "max_bytes": max_bytes}}


# {"責務":{"checkpoint_retention_op":"checkpoint_retention_read を POST /ops/checkpoint_retention_op の入口として包む（不正な入力は 400）"},
#  "処理":["checkpoint_retention_read を呼ぶ","ValueError は trainer.InputError（400）にする"],
#  "引数":{"req":"要求の辞書（out_dir・max_count・max_bytes）"},
#  "戻り値":{"result":"checkpoint_retention_read の戻り値"},
#  "エラー":{"InputError":"入力の誤り（400）"}}
def checkpoint_retention_op(req):
    try:
        return checkpoint_retention_read(req)
    except ValueError as exc:
        import trainer  # 重い読込みは誤りの時まで遅らせる
        raise trainer.InputError(str(exc)) from exc
