# 記録済みの実測メモリと見積もりを照合する純粋関数群です（I/Oや測定は行いません）。
# {"責務":"見積もりと実測の差・比・許容内かを求め、記録の列を集計する。実測は行わず、渡された記録をデータとして扱う","処理":["記録の各行を JSON として読み、項目を検査する","見積もりと実測から差・比・許容内の判定を求める","記録の列から件数・最大誤差・全件許容内かを集計する"],"引数":{"モジュール":"外部から渡される記録と数値のみを扱う"},"戻り値":"各関数の辞書","副作用":{"ファイル":"なし","通信":"なし","GPU":"使わない"},"エラー":"入力の誤りは ValueError（日本語）"}
import json

# {"責務":{"_require_bytes":"バイト数が非負の整数（bool を除く）かを検査する"},
#  "処理":["値が bool でないことを確かめる","値が int であることを確かめる","値が 0 以上であることを確かめる"],
#  "引数":{"name":"項目の名前（メッセージ用）","value":"検査する値"},
#  "戻り値":"検査を通った値",
#  "副作用":"なし",
#  "エラー":"条件を満たさない時は ValueError（日本語）"}
def _require_bytes(name, value):
    # bool は int の派生型なので、先に除外します。
    if isinstance(value, bool) or not isinstance(value, int):
        raise ValueError(f"{name} は整数のバイト数で指定してください")
    if value < 0:
        raise ValueError(f"{name} は 0 以上で指定してください")
    return value


# {"責務":{"compare_estimate":"見積もりと実測を比べ、差・比・許容内かを返す"},
#  "処理":["見積もりと実測を非負の整数として検査する","見積もりが 0 より大きいことを確かめる","差（実測－見積もり）を求める","比（実測÷見積もり）を小数4桁に丸める","許容内かを整数の式（差の絶対値×10 ≦ 見積もり）で判定する"],
#  "引数":{"estimate_bytes":"見積もりのバイト数（0 より大きい整数）","measured_bytes":"記録された実測のバイト数（0 以上の整数）"},
#  "戻り値":"{\"difference\": 差の整数, \"ratio\": 比（小数4桁）, \"within_tolerance\": 許容内なら True}",
#  "副作用":"なし",
#  "エラー":"型・範囲が不正、または見積もりが 0 の時は ValueError（日本語）"}
def compare_estimate(estimate_bytes, measured_bytes):
    _require_bytes("estimate_bytes", estimate_bytes)
    _require_bytes("measured_bytes", measured_bytes)
    if estimate_bytes <= 0:
        raise ValueError("estimate_bytes は 0 より大きく指定してください")
    difference = measured_bytes - estimate_bytes
    ratio = round(measured_bytes / estimate_bytes, 4)
    # 比と 1 の差が許容誤差以内、は「|差| ≦ 0.1 × 見積もり」と同じです。浮動小数点の誤差を避けるため整数の式で判定します。
    within = abs(difference) * 10 <= estimate_bytes
    return {"difference": difference, "ratio": ratio, "within_tolerance": within}


# {"責務":{"load_records":"記録の行（文字列の列）を読み、見積もりと実測の辞書の列にする"},
#  "処理":["空行は読み飛ばす","各行を JSON として読む","行が辞書で estimate と measured を持つことを確かめる","両方の値を非負の整数として検査する","行番号つきで記録を積む"],
#  "引数":{"lines":"記録の行の列（各行は JSON 文字列）"},
#  "戻り値":"[{\"estimate\": int, \"measured\": int}, ...]",
#  "副作用":"なし",
#  "エラー":"不正な行があれば、行番号つきの ValueError（日本語）"}
def load_records(lines):
    records = []
    for number, line in enumerate(lines, start=1):
        text = line.strip()
        if not text:
            continue
        try:
            item = json.loads(text)
        except json.JSONDecodeError:
            raise ValueError(f"{number}行目は JSON として読めません")
        if not isinstance(item, dict):
            raise ValueError(f"{number}行目は JSON のオブジェクトで指定してください")
        for key in ("estimate", "measured"):
            if key not in item:
                raise ValueError(f"{number}行目に {key} がありません")
        try:
            estimate = _require_bytes("estimate", item["estimate"])
            measured = _require_bytes("measured", item["measured"])
        except ValueError as error:
            raise ValueError(f"{number}行目: {error}")
        records.append({"estimate": estimate, "measured": measured})
    return records


# {"責務":{"summarize":"記録の列を件数・最大の比の誤差・全件の許容内かに集計する"},
#  "処理":["記録が空でないことを確かめる","各記録を compare_estimate で比べる","比と 1 の差の絶対値の最大を求める","全件が許容内かを求める"],
#  "引数":{"records":"load_records が返す記録の列"},
#  "戻り値":"{\"count\": 件数, \"max_abs_ratio_error\": 比と1の差の絶対値の最大（小数4桁）, \"all_within\": 全件許容内なら True}",
#  "副作用":"なし",
#  "エラー":"記録が空、または見積もりが 0 の記録があれば ValueError（日本語）"}
def summarize(records):
    if not records:
        raise ValueError("集計する記録がありません")
    max_error = 0.0
    all_within = True
    for record in records:
        if record["estimate"] <= 0:
            raise ValueError("見積もりが 0 の記録は比較できません")
        result = compare_estimate(record["estimate"], record["measured"])
        error = abs(result["ratio"] - 1)
        if error > max_error:
            max_error = error
        if not result["within_tolerance"]:
            all_within = False
    return {
        "count": len(records),
        "max_abs_ratio_error": round(max_error, 4),
        "all_within": all_within,
    }
