"""SDXL 生成の入力（prompt・幅・高さ・steps・cfg）を検査するモジュールです。

標準ライブラリのみを使い、画像の生成やモデルの読み込みは行いません。
検査の結果と、正規化した値を dict で返します。
"""

import math

# 入力の上限と下限です。幅と高さは 8 の倍数に揃えます。
PROMPT_MAX_LENGTH = 2000
SIZE_MIN = 256
SIZE_MAX = 2048
SIZE_STEP = 8
STEPS_MIN = 1
STEPS_MAX = 150
CFG_MIN = 1.0
CFG_MAX = 20.0


# {"責務":"bool を除いた int 値であることを確かめる","処理":["bool なら ValueError にする","int でなければ ValueError にする"],"引数":{"name":"項目名","value":"確かめる値"},"戻り値":"なし","エラー":"int でない時に ValueError"}
def _require_int(name, value):
    # bool は int の一種ですが、数値の入力としては受け付けません。
    if isinstance(value, bool) or not isinstance(value, int):
        raise ValueError(f"{name} は整数で指定してください。")


# {"責務":"数値を下限と上限の範囲に収める","処理":["下限より小さければ下限にする","上限より大きければ上限にする"],"引数":{"value":"収める値","low":"下限","high":"上限"},"戻り値":"範囲内の値","エラー":"なし"}
def _clamp(value, low, high):
    # 範囲外の値は端の値に置き換えます。
    if value < low:
        return low
    if value > high:
        return high
    return value


# {"責務":"幅または高さを検査し、正規化した値を返す","処理":["int であることを確かめる","範囲外なら範囲内に収めて問題を記録する","8 の倍数でなければ切り捨てて問題を記録する"],"引数":{"name":"項目名（width か height）","value":"指定された値","problems":"問題の文を追加するリスト"},"戻り値":"正規化した値","エラー":"int でない時に ValueError"}
def _normalize_size(name, value, problems):
    # 型の誤りは検査の前に例外として返します。
    _require_int(name, value)

    # 範囲外の値は問題として記録し、範囲内に収めます。
    clamped = _clamp(value, SIZE_MIN, SIZE_MAX)
    if clamped != value:
        problems.append(f"{name} は {SIZE_MIN} 以上 {SIZE_MAX} 以下で指定してください（指定: {value}）。")

    # 8 の倍数でない時は、下の 8 の倍数に切り捨てます。範囲の端は 8 の倍数なので下限を割りません。
    normalized = clamped - (clamped % SIZE_STEP)
    if normalized != clamped:
        problems.append(f"{name} は {SIZE_STEP} の倍数で指定してください（指定: {clamped}、補正後: {normalized}）。")
    return normalized


# {"責務":"steps を検査し、範囲内に収めた値を返す","処理":["int であることを確かめる","範囲外なら範囲内に収めて問題を記録する"],"引数":{"value":"指定された steps","problems":"問題の文を追加するリスト"},"戻り値":"正規化した steps","エラー":"int でない時に ValueError"}
def _normalize_steps(value, problems):
    # 型の誤りは検査の前に例外として返します。
    _require_int("steps", value)

    # 範囲外の値は問題として記録し、範囲内に収めます。
    clamped = _clamp(value, STEPS_MIN, STEPS_MAX)
    if clamped != value:
        problems.append(f"steps は {STEPS_MIN} 以上 {STEPS_MAX} 以下で指定してください（指定: {value}）。")
    return clamped


# {"責務":"cfg を検査し、範囲内に収めた値を返す","処理":["bool でない数値か確かめる","有限の数か確かめる","範囲外なら範囲内に収めて問題を記録する"],"引数":{"value":"指定された cfg","problems":"問題の文を追加するリスト"},"戻り値":"正規化した cfg（float）","エラー":"数値でない時・有限でない時に ValueError"}
def _normalize_cfg(value, problems):
    # bool と文字列などの数値以外は受け付けません。
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError("cfg は数値で指定してください。")

    # NaN や無限大は範囲の比較が成り立たないので、例外にします。
    number = float(value)
    if not math.isfinite(number):
        raise ValueError("cfg は有限の数で指定してください。")

    # 範囲外の値は問題として記録し、範囲内に収めます。
    clamped = _clamp(number, CFG_MIN, CFG_MAX)
    if clamped != number:
        problems.append(f"cfg は {CFG_MIN} 以上 {CFG_MAX} 以下で指定してください（指定: {value}）。")
    return clamped


# {"責務":"SDXL 生成の入力 5 項目を検査し、問題と正規化した値を返す","処理":["prompt が文字列で空でないか確かめる","prompt が 2000 文字以下か確かめる","width と height を寸法の規則で検査する","steps と cfg を範囲の規則で検査する","問題が無ければ ok を True にする"],"引数":{"prompt":"生成用の文字列","width":"画像の幅（整数）","height":"画像の高さ（整数）","steps":"推論の回数（整数）","cfg":"誘導の強さ（数値）"},"戻り値":"ok・problems・normalized（width・height・steps・cfg）を持つ dict","エラー":"型が規則に合わない時に ValueError（日本語）"}
def check_input(prompt, width, height, steps, cfg):
    # 検査で見つかった問題を、日本語の文として集めます。
    problems = []

    # prompt は文字列で、空白を除いて 1 文字以上、2000 文字以下でなければなりません。
    if not isinstance(prompt, str):
        raise ValueError("prompt は文字列で指定してください。")
    if prompt.strip() == "":
        problems.append("prompt が空です。")
    if len(prompt) > PROMPT_MAX_LENGTH:
        problems.append(f"prompt は {PROMPT_MAX_LENGTH} 文字以下で指定してください（指定: {len(prompt)} 文字）。")

    # 幅と高さ、steps と cfg は、それぞれの規則で正規化します。
    normalized = {
        "width": _normalize_size("width", width, problems),
        "height": _normalize_size("height", height, problems),
        "steps": _normalize_steps(steps, problems),
        "cfg": _normalize_cfg(cfg, problems),
    }

    # 問題が一つも無い時だけ合格とします。
    return {"ok": len(problems) == 0, "problems": problems, "normalized": normalized}
