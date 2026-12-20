# 保存先の空き容量の警告（Q106）。必要な容量に余裕を加えた量と空き容量を比べ、足りなければ日本語の警告文を返す。ファイルには触れない。

import math


# {"責務":{"_is_count":"値がバイト数として使える int（真偽値を除く・0 以上）かどうかを判定する"},
#  "処理":["真偽値は整数として扱わない","int であり 0 以上かを返す"],
#  "引数":{"value":"判定する値"},"戻り値":"バイト数として有効なら True、それ以外は False",
#  "エラー":"なし（判定のみ）"}
def _is_count(value):
    # bool は int の下位型なので、先に除外する
    if isinstance(value, bool):
        return False
    return isinstance(value, int) and value >= 0


# {"責務":{"_validate_margin":"余裕の割合が 0 以上の有限の数（真偽値を除く）であることを検査する"},
#  "処理":["真偽値は数として扱わない","int か float であることを確かめる","NaN と無限大を拒否し、0 未満を拒否する"],
#  "引数":{"margin":"余裕の割合（0.1 は 10%）"},"戻り値":"なし（不正なら例外）",
#  "エラー":"不正な余裕は ValueError"}
def _validate_margin(margin):
    # 真偽値は数として扱わない
    if isinstance(margin, bool) or not isinstance(margin, (int, float)):
        raise ValueError("余裕の割合は数にしてください")
    # 小数の NaN と無限大は比較が意味を持たないので拒否する
    if isinstance(margin, float) and not math.isfinite(margin):
        raise ValueError("余裕の割合は有限の数にしてください")
    if margin < 0:
        raise ValueError("余裕の割合は 0 以上にしてください")


# {"責務":{"storage_space_warning":"保存先の空き容量が、必要な容量に余裕を加えた量に足りるかを判定し、足りなければ警告文を返す"},
#  "処理":["空き容量・必要容量が 0 以上の int であることを確かめる","余裕の割合が 0 以上の有限の数であることを確かめる","空き容量が必要容量と余裕の積に満たなければ日本語の警告文を組み立てる"],
#  "引数":{"free_bytes":"保存先の空き容量（バイト）","needed_bytes":"必要な容量（バイト）","margin":"余裕の割合。既定は 0.1（10%）"},
#  "戻り値":"足りなければ日本語の警告文の str、足りていれば None",
#  "フィールド":{},
#  "副作用":{"ファイル":"なし"},
#  "エラー":"空き容量・必要容量が 0 未満または int でなければ ValueError。余裕が 0 未満または数でなければ ValueError",
#  "補足":"判定は free_bytes < needed_bytes * (1 + margin) で行う。等しい場合は足りているとみなす"}
def storage_space_warning(free_bytes: int, needed_bytes: int, margin: float = 0.1) -> str | None:
    # 入力を先に検査し、不正な値で判定を進めないようにする
    if not _is_count(free_bytes):
        raise ValueError("空き容量は 0 以上の整数にしてください")
    if not _is_count(needed_bytes):
        raise ValueError("必要な容量は 0 以上の整数にしてください")
    _validate_margin(margin)

    # 余裕を加えた必要量と比べ、下回ったときだけ警告する
    # 浮動小数の誤差（110.00000000000001 など）で境界の判定が狂わないよう、6 桁で丸めてから比べる
    if free_bytes < round(needed_bytes * (1 + margin), 6):
        percent = f"{margin * 100:g}"
        return (
            "保存先の空きが足りません。"
            f"空き {free_bytes} バイト、必要 {needed_bytes} バイト（余裕 {percent}%）"
        )
    return None
