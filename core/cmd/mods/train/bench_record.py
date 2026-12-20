# 小型モデルの比較の記録を 1 件 1 レコードの辞書にする（Issue #136）。外部への通信・保存は行わない。
# {"責務":{"module":"小型モデル比較の 1 件分の記録を、欠損は None、数値は範囲検査を通して辞書にする"},
#  "処理":["_check_number: 数値項目が None か有限の数値（bool を除く）で、範囲を満たすか確かめる","make_record: 各項目を検査して辞書にまとめる"],
#  "補足":"欠けた項目は None として残す。bpb・ram_gb・vram_gb は 0 以上、seed は int であることを求める。"}
import math


# {"責務":{"_check_number":"数値項目が None、または範囲内の有限な数値であることを確かめる"},
#  "処理":["None はそのまま通す","bool・文字列など数値でない値は拒否する","NaN と無限大は拒否する","minimum が指定されていれば下限を確かめる"],
#  "引数":{"name":"項目名（エラー文に使う）","value":"検査する値","minimum":"下限（None なら下限なし）"},
#  "戻り値":{"value":"検査を通った値（None の時は None）"},
#  "エラー":"数値でない、NaN・無限大、または下限未満の時は ValueError"}
def _check_number(name, value, minimum=None):
    # 欠けた項目は記録に None として残す
    if value is None:
        return None
    # bool は int の仲間だが、数値の記録としては受け付けない
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{name} は数値または None で指定してください")
    if not math.isfinite(value):
        raise ValueError(f"{name} は有限の数値で指定してください")
    if minimum is not None and value < minimum:
        raise ValueError(f"{name} は {minimum} 以上で指定してください")
    return value


# {"責務":{"make_record":"小型モデル比較の 1 件分の記録を辞書にまとめ、範囲外の値を拒否する"},
#  "処理":["name・arch は文字列か None か確かめる","bpb・ram_gb・vram_gb は 0 以上の数値か確かめる","task_acc・tokens_per_sec・watt は数値か None か確かめる","seed は int か確かめる","検査を通した値を辞書にまとめる"],
#  "引数":{"name":"モデルの名前（文字列、欠けたら None）","arch":"構成の名前（文字列、欠けたら None）","bpb":"bits per byte（0 以上、欠けたら None）","task_acc":"タスクの正解率（欠けたら None）","ram_gb":"使用メモリ GB（0 以上、欠けたら None）","vram_gb":"使用 VRAM GB（0 以上、欠けたら None）","tokens_per_sec":"処理速度 tokens/秒（欠けたら None）","watt":"消費電力 W（欠けたら None）","seed":"乱数の種（int、欠けたら None）"},
#  "戻り値":{"record":"上記の項目を持つ辞書。欠けた項目は None"},
#  "エラー":"範囲外の数値、数値でない値、seed が int でない時は ValueError"}
def make_record(name, arch, bpb, task_acc, ram_gb, vram_gb, tokens_per_sec, watt, seed):
    # 名前と構成は文字列のみ受け付ける
    for label, text in (("name", name), ("arch", arch)):
        if text is not None and not isinstance(text, str):
            raise ValueError(f"{label} は文字列または None で指定してください")

    # seed は乱数の種なので int だけを受け付ける（bool は除く）
    if seed is not None and (isinstance(seed, bool) or not isinstance(seed, int)):
        raise ValueError("seed は int または None で指定してください")

    return {
        "name": name,
        "arch": arch,
        "bpb": _check_number("bpb", bpb, minimum=0),
        "task_acc": _check_number("task_acc", task_acc),
        "ram_gb": _check_number("ram_gb", ram_gb, minimum=0),
        "vram_gb": _check_number("vram_gb", vram_gb, minimum=0),
        "tokens_per_sec": _check_number("tokens_per_sec", tokens_per_sec),
        "watt": _check_number("watt", watt),
        "seed": seed,
    }
