# 取り込み前の容量確認（U1303）。取り込みを始める前に、成果物の大きさ（推定）と空きストレージを比べる。
# 空きの検出は user_profile.read_free_bytes（shutil.disk_usage）をそのまま使う。新しい検出方法は作らない。
# 取り込みの中身（datasets.open_dataset など）は変えず、呼び出し側が収まる時だけ従来どおり取り込む。
import math
import os

import datasets
import user_profile

# 推定の余裕（取り込み時の正規化や一時的な複製の分）。推定値であり、実測ではない
IMPORT_SIZE_MARGIN = 1.1


# {"責務":{"estimate_import_bytes":"取り込み元（ファイルまたはフォルダ）の大きさを、ディスク上のバイト数として推定する（推定値）"},
#  "処理":["ファイルならその大きさを使う","フォルダなら学習に使えるファイルの大きさを合計し、区切りの改行の分を足す","合計に IMPORT_SIZE_MARGIN を掛けて切り上げる"],
#  "引数":{"path":"取り込み元のファイルまたはフォルダのパス"},
#  "戻り値":{"bytes":"推定の必要容量（バイト）。実測ではなく推定"},
#  "副作用":{"ファイル":"なし（大きさを読むだけ）"},
#  "エラー":"パスが無い・読めない時は OSError をそのまま返す（呼び出し側で安全側に倒す）"}
def estimate_import_bytes(path):
    if os.path.isdir(path):
        names = datasets.accepted_names(path)
        total = 0
        for rel in names:
            total += os.path.getsize(os.path.join(path, rel))
        # 連結時の区切りの改行（1 文字 1 バイト）を、ファイルごとに足す
        total += len(names)
    else:
        total = os.path.getsize(path)
    return math.ceil(total * IMPORT_SIZE_MARGIN)


# {"責務":{"judge_capacity":"必要な容量と空き容量を比べ、収まるかと不足量を返す（取り込みは行わない）"},
#  "処理":["空きが None（取れない）なら、収まらないとして理由を返す（安全側）","必要量が空き以下（ちょうど同じ量を含む）なら収まると返す","空きが足りなければ、不足の量を理由とともに返す"],
#  "引数":{"required_bytes":"推定の必要容量（バイト）","free_bytes":"空きバイト数（取れなければ None）"},
#  "戻り値":{"fits":"収まれば True","required_bytes":"必要容量","free_bytes":"空き容量（None あり）","shortfall_bytes":"不足の量（収まる時は 0）","reason":"日本語の理由。必要量は推定である旨を含む"},
#  "副作用":"なし",
#  "補足":"必要量は推定。返り値の reason に、推定であることを明記する"}
def judge_capacity(required_bytes, free_bytes):
    if free_bytes is None or isinstance(free_bytes, bool) or not isinstance(free_bytes, int):
        return {"fits": False, "required_bytes": required_bytes, "free_bytes": None, "shortfall_bytes": 0,
                "reason": "空き容量が取れないため、安全側で取り込みを止めました（必要容量は推定値です）"}
    if required_bytes <= free_bytes:
        return {"fits": True, "required_bytes": required_bytes, "free_bytes": free_bytes, "shortfall_bytes": 0,
                "reason": "推定の必要容量が空き容量に収まるため、取り込みを続けます（必要容量は推定値です）"}
    short = required_bytes - free_bytes
    return {"fits": False, "required_bytes": required_bytes, "free_bytes": free_bytes, "shortfall_bytes": short,
            "reason": f"推定の必要容量に対して空きが {short} バイト足りないため、取り込みを始めません（必要容量は推定値です）"}


# {"責務":{"check_import_capacity":"取り込み元の推定の大きさと、保存先の空きを比べ、取り込みを始めてよいかを返す（U1303）"},
#  "処理":["estimate_import_bytes で推定の必要容量を求める。読めなければ安全側で止める","user_profile.read_free_bytes で保存先の空きを読む","judge_capacity で比べて結果を返す"],
#  "引数":{"path":"取り込み元のファイルまたはフォルダ","storage_path":"取り込み先（保存先）のパス"},
#  "戻り値":{"result":"judge_capacity と同じ形（fits・required_bytes・free_bytes・shortfall_bytes・reason）"},
#  "副作用":{"ファイル":"読むだけ（取り込みはしない）"},
#  "エラー":"取り込み元が読めない時は例外にせず、fits を False にして理由を返す"}
def check_import_capacity(path, storage_path):
    try:
        required = estimate_import_bytes(path)
    except OSError:
        return {"fits": False, "required_bytes": None, "free_bytes": None, "shortfall_bytes": 0,
                "reason": "取り込み元の大きさを読めないため、安全側で取り込みを止めました"}
    free = user_profile.read_free_bytes(storage_path)
    return judge_capacity(required, free)
