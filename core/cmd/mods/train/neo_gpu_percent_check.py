# 判断: 未指定（None）や文字列などの非数は TypeError、bool も数値として扱わず TypeError とする。0.0〜100.0 の外・NaN・無限大は ok=False の problems で返し、level は空文字にする。境界値は上の段階に含める（30 は「中」、70 は「高」、90 は「最高」）。
import math

# 段階の境界値。「この値未満」で段階を決めるため、各境界ちょうどは上の段階になる
LOW_BORDER = 30.0
MID_BORDER = 70.0
HIGH_BORDER = 90.0
MIN_PERCENT = 0.0
MAX_PERCENT = 100.0


# {"責務": "数値が GPU 使用率として妥当かを判定する", "処理": "bool を除く int/float かを確認し、NaN・無限大・範囲外を不正として返す", "引数": {"value": "判定する値。int または float（bool は不可）"}, "戻り値": "妥当なら True、不正なら False", "エラー": {"TypeError": "value が int/float 以外、または bool の場合"}}
def _is_valid_percent(value) -> bool:
    # bool は int のサブクラスなので、数値として扱う前に明示的に除外する
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise TypeError("percent は数値で指定してください")
    # NaN と無限大は大小比較が意味を持たないため、先に有限性を確認する
    if not math.isfinite(value):
        return False
    return MIN_PERCENT <= value <= MAX_PERCENT


# {"責務": "有効な GPU 使用率を低・中・高・最高のどれかに分類する", "処理": "LOW_BORDER 未満は低、MID_BORDER 未満は中、HIGH_BORDER 未満は高、それ以上は最高を返す", "引数": {"percent": "範囲内に検査済みの使用率（%）"}, "戻り値": "低・中・高・最高のいずれかの文字列", "エラー": "なし（範囲外の検査は呼び出し元で済ませている前提）"}
def _level_of(percent: float) -> str:
    # 境界値は上の段階に含める（30 は中、70 は高、90 は最高）
    if percent < LOW_BORDER:
        return "低"
    if percent < MID_BORDER:
        return "中"
    if percent < HIGH_BORDER:
        return "高"
    return "最高"


# {"責務": "GPU 使用率を検査し、範囲と負荷の段階を返す", "処理": "型と範囲を確認し、範囲外なら problems を入れて level を空にする。範囲内なら段階を決めて ok=True を返す", "引数": {"percent": "GPU 使用率（%）。int または float で 0.0〜100.0"}, "戻り値": {"ok": "問題がなければ True", "problems": "問題の日本語説明のリスト（問題がなければ空）", "level": "低・中・高・最高のいずれか。範囲外は空文字"}, "エラー": {"TypeError": "percent が int/float 以外（bool を含む）の場合"}}
def check_gpu_percent(percent: float) -> dict:
    # 範囲外の値に「低」などの段階を付けると誤解を招くため、問題がある時は段階を空にする
    if not _is_valid_percent(percent):
        message = "GPU 使用率は 0.0 以上 100.0 以下の有限な数である必要があります"
        return {"ok": False, "problems": [message], "level": ""}
    return {"ok": True, "problems": [], "level": _level_of(percent)}
