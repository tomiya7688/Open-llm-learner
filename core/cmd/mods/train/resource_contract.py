# 資源交換契約の検査（R01・#166）。学習の時間・メモリ・目標精度の値が規則に合うかを確かめ、問題の説明文の一覧を返す（17.1）。
# 外部への通信・現在日時の取得・保存は行わない（同じ入力なら必ず同じ結果になるようにする）。


# {"責務":{"_is_number":"値が int または float の数値か（bool は数値として扱わない）を判定する"},
#  "処理":["bool を先に除外する","int または float なら True を返す"],
#  "引数":{"value":"判定する値"},
#  "戻り値":{"bool":"数値なら True、それ以外は False"},
#  "副作用":"なし",
#  "エラー":"例外は出さない",
#  "補足":"True や False は int の一種だが、資源の量としては誤りなので数値に含めない"}
def _is_number(value):
    # bool は int のサブクラスなので、先に除外する
    if isinstance(value, bool):
        return False
    return isinstance(value, (int, float))


# {"責務":{"check_resource_contract":"学習の時間・メモリ・目標精度が資源交換契約の規則に合うかを検査し、問題の説明文を返す"},
#  "処理":["4 つの引数がすべて数値かを確かめ、数値でなければ TypeError を出す","時間・RAM・VRAM が 0 より大きいかを確かめ、満たさなければ説明文を追加する","目標精度が 0 以上 1 以下かを確かめ、外れていれば説明文を追加する","問題の説明文の一覧を返す"],
#  "引数":{"max_time_s":"最大の学習時間（秒）","max_ram_gb":"最大の RAM 量（GB）","max_vram_gb":"最大の VRAM 量（GB）","target_accuracy":"目標精度（0〜1）"},
#  "戻り値":{"list[str]":"問題の日本語説明文の一覧。問題が無ければ空の一覧"},
#  "副作用":"なし",
#  "エラー":"いずれかの引数が数値（bool を除く）でない時は TypeError。値の範囲外は例外にせず説明文として返す",
#  "補足":"NaN は比較で規則を満たさないため、範囲外の問題として説明文に入る。メモリは RAM と VRAM の両方に 0 より大きい規則を適用する"}
def check_resource_contract(max_time_s, max_ram_gb, max_vram_gb, target_accuracy):
    # 型の誤りは説明文ではなく例外で知らせる（呼び出し側の不具合のため）
    values = {
        "max_time_s": max_time_s,
        "max_ram_gb": max_ram_gb,
        "max_vram_gb": max_vram_gb,
        "target_accuracy": target_accuracy,
    }
    for name, value in values.items():
        if not _is_number(value):
            raise TypeError(f"{name} は数値で指定してください: {value!r}")

    problems = []
    # 時間とメモリは 0 より大きくなければ学習の計画が成り立たない
    if not max_time_s > 0:
        problems.append(f"最大時間は 0 より大きい必要があります（指定: {max_time_s}）")
    if not max_ram_gb > 0:
        problems.append(f"最大 RAM は 0 より大きい必要があります（指定: {max_ram_gb}）")
    if not max_vram_gb > 0:
        problems.append(f"最大 VRAM は 0 より大きい必要があります（指定: {max_vram_gb}）")
    # 目標精度は割合なので 0 以上 1 以下に限る
    if not 0 <= target_accuracy <= 1:
        problems.append(f"目標精度は 0 以上 1 以下の必要があります（指定: {target_accuracy}）")
    return problems
