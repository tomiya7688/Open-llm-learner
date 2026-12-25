"""時間・メモリ・精度のトレードオフ契約を扱う純粋関数群です。

I/O を行わず、与えられた値だけで判定と採点を行います。
計測や自動調整は含みません（設計は docs/design/issue-166-resource-contract.md を参照）。
"""

import math

# {"責務":"数値引数を検証して float に変換する","処理":["bool を先に拒否する","数値型以外は TypeError","NaN と inf は ValueError","float に変換して返す"],"引数":{"name":"項目名（エラー表示用）","value":"検証する値"},"戻り値":"検証済みの float","エラー":"bool・NaN・inf は ValueError、数値以外は TypeError"}
def _to_number(name, value):
    # bool は int の派生型なので、数値として扱う前に除外する
    if isinstance(value, bool):
        raise ValueError(f"{name} には真偽値ではなく数値を指定してください: {value!r}")
    if not isinstance(value, (int, float)):
        raise TypeError(f"{name} は数値で指定してください: {type(value).__name__}")
    number = float(value)
    if math.isnan(number) or math.isinf(number):
        raise ValueError(f"{name} は有限の数値で指定してください: {value!r}")
    return number


# {"責務":"契約の辞書を作成して検証する","処理":["3 つの値を数値として検証する","範囲（時間とメモリは正、精度は 0 以上 1 以下）を確認する","float に揃えた辞書を返す"],"引数":{"max_seconds":"許容する最大時間（秒、0 より大きい）","max_memory_gb":"許容する最大メモリ（GB、0 より大きい）","min_accuracy":"許容する最小精度（0 以上 1 以下）"},"戻り値":"契約の辞書 {max_seconds, max_memory_gb, min_accuracy}","エラー":"非数は TypeError、bool・NaN・inf・範囲外は ValueError"}
def make_contract(max_seconds, max_memory_gb, min_accuracy):
    seconds = _to_number("max_seconds", max_seconds)
    memory = _to_number("max_memory_gb", max_memory_gb)
    accuracy = _to_number("min_accuracy", min_accuracy)
    if seconds <= 0:
        raise ValueError(f"max_seconds は 0 より大きい値で指定してください: {max_seconds!r}")
    if memory <= 0:
        raise ValueError(f"max_memory_gb は 0 より大きい値で指定してください: {max_memory_gb!r}")
    if not 0 <= accuracy <= 1:
        raise ValueError(f"min_accuracy は 0 以上 1 以下で指定してください: {min_accuracy!r}")
    return {"max_seconds": seconds, "max_memory_gb": memory, "min_accuracy": accuracy}


# {"責務":"計測値の辞書から 3 つの項目を取り出して検証する","処理":["seconds・memory_gb・accuracy の存在を確認する","各値を数値として検証する"],"引数":{"measured":"計測値の辞書 {seconds, memory_gb, accuracy}"},"戻り値":"(seconds, memory_gb, accuracy) の float タプル","エラー":"キーが無い時は ValueError、値の型・範囲は _to_number に従う"}
def _read_measured(measured):
    if not isinstance(measured, dict):
        raise TypeError("計測値は辞書で指定してください")
    for key in ("seconds", "memory_gb", "accuracy"):
        if key not in measured:
            raise ValueError(f"計測値に必要なキーがありません: {key}")
    return (
        _to_number("seconds", measured["seconds"]),
        _to_number("memory_gb", measured["memory_gb"]),
        _to_number("accuracy", measured["accuracy"]),
    )


# {"責務":"計測値が契約の範囲内かを判定し、違反を日本語で列挙する","処理":["計測値を検証する","時間が max_seconds を超えたら違反を追加する","メモリが max_memory_gb を超えたら違反を追加する","精度が min_accuracy 未満なら違反を追加する（同値は許容）"],"引数":{"contract":"make_contract の戻り値","measured":"計測値の辞書 {seconds, memory_gb, accuracy}"},"戻り値":"違反メッセージのリスト（範囲内なら空リスト）","エラー":"キー欠落は ValueError、型不正は TypeError"}
def check_within(contract, measured):
    seconds, memory, accuracy = _read_measured(measured)
    violations = []
    if seconds > contract["max_seconds"]:
        violations.append(
            f"時間が上限を超えています: {seconds:g} 秒 > {contract['max_seconds']:g} 秒"
        )
    if memory > contract["max_memory_gb"]:
        violations.append(
            f"メモリが上限を超えています: {memory:g} GB > {contract['max_memory_gb']:g} GB"
        )
    if accuracy < contract["min_accuracy"]:
        violations.append(
            f"精度が下限を下回っています: {accuracy:g} < {contract['min_accuracy']:g}"
        )
    return violations


# {"責務":"計測値の契約適合度を 0 以上 1 未満の点数にする","処理":["範囲内なら 1.0 を返す","時間・メモリの超過率を上限比で求め、1 を超えないように抑える","精度を下限比で求める","3 つの積を 0.999 で頭打ちにして返す"],"引数":{"measured":"計測値の辞書 {seconds, memory_gb, accuracy}","contract":"make_contract の戻り値（min_accuracy は 0 より大きいこと）"},"戻り値":"範囲内は 1.0、範囲外は [0, 0.999] の float","エラー":"min_accuracy が 0 以下は ValueError、キー欠落・型不正は check_within に従う"}
def trade_score(measured, contract):
    if contract["min_accuracy"] <= 0:
        raise ValueError("trade_score には min_accuracy が 0 より大きい契約が必要です")
    if not check_within(contract, measured):
        return 1.0
    seconds, memory, accuracy = _read_measured(measured)
    # 範囲外では seconds > max_seconds > 0 となるため、ここでは 0 除算は起きない
    time_factor = min(1.0, contract["max_seconds"] / seconds) if seconds > 0 else 1.0
    memory_factor = min(1.0, contract["max_memory_gb"] / memory) if memory > 0 else 1.0
    accuracy_factor = accuracy / contract["min_accuracy"]
    score = time_factor * memory_factor * accuracy_factor
    # 0 未満にならないように抑え、1.0 にはしない（範囲外の意味を保つ）
    return max(0.0, min(score, 0.999))


# {"責務":"候補の中から契約に対する点数が最も高いものを選ぶ","処理":["候補が空なら ValueError にする","各候補の点数を trade_score で求める","同点は先に出てきた候補を残す","最も高い候補の辞書をそのまま返す"],"引数":{"candidates":"{name, seconds, memory_gb, accuracy} の辞書の非空リスト","contract":"make_contract の戻り値"},"戻り値":"選ばれた候補の辞書","エラー":"候補が空なら ValueError、候補の形式不正は TypeError または ValueError"}
def pick_best(candidates, contract):
    if not isinstance(candidates, list):
        raise TypeError("候補はリストで指定してください")
    if not candidates:
        raise ValueError("候補が空です")
    best = None
    best_score = -1.0
    for candidate in candidates:
        if not isinstance(candidate, dict) or "name" not in candidate:
            raise ValueError("候補には name を含む辞書を指定してください")
        score = trade_score(candidate, contract)
        # 厳密な大小比較にして、同点では先の候補を残す
        if score > best_score:
            best = candidate
            best_score = score
    return best


# {"責務":"1 件の計測結果を、契約との対比を含む日本語の 1 行にまとめる","処理":["名前が文字列か確認する","契約内か違反ありかを判定する","違反があれば違反内容を連結する","点数を添えて 1 行にする"],"引数":{"name":"候補の名前","measured":"計測値の辞書 {seconds, memory_gb, accuracy}","contract":"make_contract の戻り値"},"戻り値":"日本語の 1 行の文字列","エラー":"name が文字列でなければ TypeError、計測値の不正は check_within に従う"}
def report_line(name, measured, contract):
    if not isinstance(name, str):
        raise TypeError("name は文字列で指定してください")
    violations = check_within(contract, measured)
    score = trade_score(measured, contract)
    if violations:
        status = "契約外（" + "、".join(violations) + "）"
    else:
        status = "契約内"
    return f"{name}: {status}, 点数 {score:.3f}"
