# Neo の学習を再開してよいかと、再開地点・保持するチェックポイントをまとめて決める純粋な関数。ファイル I/O・ネットワークは使わない。標準ライブラリと同じフォルダの neo_resume_check・neo_checkpoint_keep・neo_checkpoint_plan のみ。
# 判断: 署名が違って再開できない時も、チェックポイントと wanted_step は同じ規則で検査し、不正なら例外にする（署名の結果に関係なく例外の有無を決めるため）
# 判断: 再開できない時は、reason だけを返し、step・keep・drop は None か空にする（保持の結果は使わない）
# 判断: 再開地点の候補は keep の中で step が 1 以上のものだけとする。resume_point は正の整数の列を前提とするため、step 0 は候補から外す。そのため step 0 しか残らない時は step が None になる
# 判断: 再開できた時の reason は「再開できます」とする

from __future__ import annotations

from neo_checkpoint_keep import keep_checkpoints
from neo_checkpoint_plan import resume_point
from neo_resume_check import can_resume


# {"責務":{"decide_resume":"署名の一致、チェックポイントの保持、再開地点をまとめて判定する"},
#  "処理":["can_resume で保存時と現在の署名を比べる","keep_checkpoints でチェックポイントの保持と捨てる分を求める（不正なら例外）","保持のうち step が 1 以上のものを昇順の候補にする","resume_point で wanted_step 以下の再開地点を求める（不正なら例外）","署名が違えば再開できないと返す","署名が一致すれば、再開地点と保持・捨てる分を返す"],
#  "引数":{"saved_signature":"保存時の署名（キー=値 を ; で区切った文字列）","current_signature":"現在の署名（同じ書式）","checkpoints":"{\"step\": 整数, \"bytes\": 整数} の配列","wanted_step":"再開したい step（0 以上の整数）","max_count":"残す最大件数（1 以上の整数）","max_bytes":"残す合計容量の上限（0 以上の整数）"},
#  "戻り値":{"ok":"再開できる時 True","reason":"判定の理由の文","step":"再開地点の step。無い時や再開できない時は None","keep":"残す step の配列（昇順）。再開できない時は空","drop":"捨てる step の配列（昇順）。再開できない時は空"},
#  "副作用":"なし（引数は変えない）",
#  "エラー":{"TypeError":"署名が文字列でない時、checkpoints が配列でない時、値が整数でない時、wanted_step が整数でない時","ValueError":"署名が解析できない時、チェックポイントの項目が足りない・重複する・負の時、max_count や max_bytes が範囲外の時、wanted_step が負の時"},
#  "補足":["署名が違う時は、違うキーの名前を reason に入れる","チェックポイントが空でも、再開できる署名なら step は None・keep と drop は空になる"]}
def decide_resume(saved_signature: str, current_signature: str, checkpoints: list[dict], wanted_step: int, max_count: int, max_bytes: int) -> dict:
    # 署名が一致するかを判定する（書式の不正は ValueError か TypeError）
    check = can_resume(saved_signature, current_signature)

    # 保持は署名に関係なく検査を通し、残す分と捨てる分を決める
    kept = keep_checkpoints(checkpoints, max_count, max_bytes)

    # 再開地点の候補は、正の整数の step だけを昇順に並べる
    candidates = sorted(step for step in kept["keep"] if step > 0)
    step = resume_point(candidates, wanted_step)

    # 署名が違う時は再開せず、保持の結果も返さない
    if not check["ok"]:
        return {"ok": False, "reason": check["reason"], "step": None, "keep": [], "drop": []}

    # 署名が一致した時は、再開地点と保持の結果を返す
    return {"ok": True, "reason": "再開できます", "step": step, "keep": kept["keep"], "drop": kept["drop"]}
