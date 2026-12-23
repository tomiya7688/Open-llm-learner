# 音声クリップの長さ（秒）が音声認識の実行上限以内で、かつ正の値かを検査する純粋関数を提供する。
import math


# {"責務":"引数が有限な実数（bool 以外の int と float）であることを確かめ、float に変換して返す","処理":["bool なら ValueError にする","int でも float でもなければ ValueError にする","float に変換し、変換できなければ ValueError にする","nan か無限大なら ValueError にする"],"引数":{"name":"エラー文に出す引数名","value":"検査する値"},"戻り値":{"型":"float","内容":"検査を通った値を float にしたもの"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"ValueError":"bool、非数値、変換不能、nan、無限大の時"},"補足":"int は float に変換して扱う"}
def _require_finite_real(name: str, value: object) -> float:
    # bool は int の部分型だが、数値として扱うと誤りになるので先に弾く
    if isinstance(value, bool):
        raise ValueError("%s は数値にしてください: bool は受け付けません" % name)
    if not isinstance(value, (int, float)):
        raise ValueError("%s は数値にしてください: %s でした" % (name, type(value).__name__))
    # 巨大な int は float に変換できないことがあるので、その場合も ValueError にする
    try:
        number = float(value)
    except OverflowError:
        raise ValueError("%s が大きすぎて扱えません: %r でした" % (name, value))
    # nan と無限大は長さとして意味が無いので弾く
    if not math.isfinite(number):
        raise ValueError("%s は有限な数にしてください: %r でした" % (name, value))
    return number


# {"責務":"音声クリップの長さが正であり、上限以内かを検査し、問題の一覧を返す","処理":["seconds と limit_seconds を有限な実数として検査する","limit_seconds が 0 以下なら ValueError にする（上限が無意味なため）","seconds が 0 以下なら問題を一つ追加する","seconds が上限を超えたら、超えた分を示す問題を一つ追加する","問題が一つも無ければ ok を True にする"],"引数":{"seconds":"音声クリップの長さ（秒）","limit_seconds":"音声認識の実行で許す長さの上限（秒）。正の値"},"戻り値":{"型":"dict","内容":"ok（問題が無い時 True）と problems（問題文の一覧）を持つ dict"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"ValueError":"引数が bool・非数値・nan・無限大の時、または limit_seconds が 0 以下の時"},"補足":"seconds が 0 以下と上限超えは同時に起きないので、problems は高々 1 件になる"}
def neo_audio_duration_limit_check(seconds: float, limit_seconds: float) -> dict:
    # 両方の引数を有限な実数として検査し、float にする
    sec = _require_finite_real("seconds", seconds)
    limit = _require_finite_real("limit_seconds", limit_seconds)
    # 上限が 0 以下だと比べる意味が無いので、呼び出し側の誤りとして扱う
    if limit <= 0:
        raise ValueError("limit_seconds は正の値にしてください: %r でした" % (limit_seconds,))

    problems: list[str] = []
    # 長さが 0 以下は音声として成り立たないので問題にする
    if sec <= 0:
        problems.append("seconds は正の値にしてください: %r 秒でした" % (seconds,))
    # 上限を超えた時は、超えた分を示す
    if sec > limit:
        excess = sec - limit
        problems.append("長さ %r 秒が上限 %r 秒を %r 秒超えています" % (sec, limit, excess))

    return {"ok": len(problems) == 0, "problems": problems}
