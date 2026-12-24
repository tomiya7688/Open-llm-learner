# 学習画面の「チェックポイントの件数・合計容量・上限」の欄に出す情報を作る（Z116）。ファイルは消さず、読むだけ。

import os
import re

import checkpoint_cap
import checkpoint_retention  # 世代名の連番の検査（W08）

# チェックポイントのファイル名（checkpoint.pt と checkpoint-stepNNN.pt）
CKPT_NAME = re.compile(r"^checkpoint(-step[0-9]+)?\.pt$")
# 世代番号を取り出す（checkpoint-stepNNN.pt の NNN）
STEP_NAME = re.compile(r"^checkpoint-step([0-9]+)\.pt$")


# {"責務":{"_check_limit":"上限の値が 0 以上の int（bool 以外）かを確かめる"},"処理":["bool でないか確かめる","int か確かめる","0 未満でないか確かめる"],"引数":{"value":"確かめる上限","label":"エラー文に出す項目名"},"戻り値":{"value":"確かめた上限"},"副作用":{"対象":"なし"},"エラー":{"ValueError":"int でない・bool・負の値"}}
def _check_limit(value, label):
    # 上限は 0 以上の整数（0 は上限なし）
    if isinstance(value, bool) or not isinstance(value, int) or value < 0:
        raise ValueError(f"{label} は 0 以上の整数である必要があります")
    return value


# {"責務":{"_scan":"保存先の直下にあるチェックポイントの名前・更新時刻・大きさを集める"},"処理":["保存先が実フォルダでなければ空の一覧を返す","直下の通常のファイルのうち名前が CKPT_NAME に合うものだけを集める（リンクは除く）"],"引数":{"out_dir":"学習の保存先"},"戻り値":{"entries":"[{name, mtime, bytes}] の一覧"},"副作用":{"対象":"保存先の直下を読むだけ"}}
def _scan(out_dir):
    # 保存先が無い時は、まだ一つも保存されていないとみなす
    if not os.path.isdir(out_dir):
        return []
    entries = []
    for name in sorted(os.listdir(out_dir)):
        path = os.path.join(out_dir, name)
        # リンクや、チェックポイントの名前でないものは数えない
        if os.path.islink(path) or not os.path.isfile(path) or not CKPT_NAME.match(name):
            continue
        st = os.stat(path)
        entries.append({"name": name, "mtime": st.st_mtime, "bytes": st.st_size})
    return entries


# {"責務":{"checkpoint_status":"保存先のチェックポイントの件数・合計容量と、上限を超えた時に消す候補の名前を返す（Z116）"},"処理":["保存先（空でない文字列）と上限（0 以上の整数）を確かめる","直下のチェックポイントを集める","件数と合計容量を数える","checkpoint_cap.plan_cap で上限を超えた時に消す候補を求める（ファイルは消さない）"],"引数":{"req":"{out_dir: 文字列, max_count: 整数（0 は上限なし）, max_bytes: 整数（0 は上限なし）}"},"戻り値":{"result":"{out_dir, count, total_bytes, max_count, max_bytes, delete: 消す候補の名前（古い順）, over: 候補が一つでもあるか, has_checkpoint: 件数が 1 以上か, step: 世代番号の最大（無ければ null）}"},"副作用":{"対象":"読むだけ"},"エラー":{"ValueError":"out_dir が空・文字列でない、上限が不正"}}
def checkpoint_status(req):
    # 要求は辞書でなければならない
    if not isinstance(req, dict):
        raise ValueError("要求は辞書である必要があります")
    out_dir = req.get("out_dir")
    if not isinstance(out_dir, str) or not out_dir.strip():
        raise ValueError("out_dir は空でない文字列で指定してください")
    out_dir = out_dir.strip()
    max_count = _check_limit(req.get("max_count", 0), "max_count")
    max_bytes = _check_limit(req.get("max_bytes", 0), "max_bytes")
    entries = _scan(out_dir)
    delete = checkpoint_cap.plan_cap(entries, max_count, max_bytes)
    total = sum(item["bytes"] for item in entries)
    # 世代番号は checkpoint-stepNNN.pt からだけ取る（checkpoint.pt は番号が無い）
    steps = [int(m.group(1)) for m in (STEP_NAME.match(item["name"]) for item in entries) if m]
    return {"result": {"out_dir": out_dir, "count": len(entries), "total_bytes": total,
                       "max_count": max_count, "max_bytes": max_bytes,
                       "delete": delete, "over": len(delete) > 0,
                       "has_checkpoint": len(entries) > 0,
                       "step": max(steps) if steps else None}}


# {"責務":{"generation_order_check":"保存先の直下にある checkpoint-step で始まる通常ファイルの名前を、名前の順に並べて連番の形式を検査する（W08・読むだけ）"},"処理":["保存先が実フォルダでなければ空の列として検査する","checkpoint-step で始まる通常ファイル（リンクを除く）の名前を集めて昇順に並べる","checkpoint_retention.check_generation_order に渡して結果を返す"],"引数":{"out_dir":"学習の保存先"},"戻り値":{"order":"check_generation_order の結果 {ok, errors}"},"副作用":{"対象":"保存先の直下を読むだけ"}}
def generation_order_check(out_dir):
    # 保存先が無い時は、名前の列が空として扱う（ok になる）
    names = []
    if os.path.isdir(out_dir):
        for name in os.listdir(out_dir):
            path = os.path.join(out_dir, name)
            # 世代の名前の接頭辞だけを見る。リンクとフォルダは除く
            if name.startswith("checkpoint-step") and not os.path.islink(path) and os.path.isfile(path):
                names.append(name)
    return checkpoint_retention.check_generation_order(sorted(names))


# {"責務":{"checkpoint_status_read":"checkpoint_status に、check_order が真の時だけ世代名の連番検査の結果を足す（W08・既定は無効・読むだけ）"},"処理":["要求が辞書か確かめる","check_order を取り出し、bool でなければ ValueError にする","checkpoint_status の結果を得る","check_order が真の時だけ result に order を足す"],"引数":{"req":"checkpoint_status と同じ要求に、任意で check_order（bool、省略は False）"},"戻り値":{"result":"checkpoint_status の戻り値。check_order が真の時だけ order を含む"},"副作用":{"対象":"読むだけ"},"エラー":{"ValueError":"要求が辞書でない・check_order が bool でない・checkpoint_status のエラー"},"補足":["省略時の結果は checkpoint_status と同じ（キーを増やさない）"]}
def checkpoint_status_read(req):
    # 要求の形は checkpoint_status と同じ検査に任せ、その後で check_order を見る
    if not isinstance(req, dict):
        raise ValueError("要求は辞書である必要があります")
    check = req.get("check_order", False)
    if not isinstance(check, bool):
        raise ValueError("check_order は bool で指定してください")
    out = checkpoint_status(req)
    if check:
        out["result"]["order"] = generation_order_check(out["result"]["out_dir"])
    return out


# {"責務":{"checkpoint_status_op":"checkpoint_status を POST /ops/checkpoint_status の入口として包む（不正な入力は 400）"},"処理":["checkpoint_status を呼ぶ","ValueError は trainer.InputError（400）にする"],"引数":{"req":"要求の辞書"},"戻り値":{"result":"checkpoint_status の戻り値"},"エラー":{"InputError":"入力の誤り（400）"}}
def checkpoint_status_op(req):
    try:
        return checkpoint_status_read(req)
    except ValueError as exc:
        import trainer  # 重い読込みは誤りの時まで遅らせる
        raise trainer.InputError(str(exc)) from exc
