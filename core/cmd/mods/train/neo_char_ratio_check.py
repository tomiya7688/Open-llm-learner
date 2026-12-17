# 判断: 空文字は ratio 0.0・表示 0% とする（0 除算を避け、根拠のない値を作らない）。ASCII は code 0〜127 のみ。ratio は小数 3 桁に丸め、表示の % は .5 を切り上げた整数にする。str 以外は TypeError。
# ASCII とみなす文字コードの上限（0 から 127 まで）
ASCII_MAX_CODE = 127


# {"責務": "文字列に占める ASCII 文字の割合を数値と表示文字列で返す", "処理": "code 0〜127 の文字数を数え、割合を小数 3 桁の ratio と「ASCII 42%」の形の text にする", "引数": {"text": "割合を調べる文字列"}, "戻り値": "ratio（float、小数 3 桁）と text（表示文字列）を持つ dict", "エラー": {"TypeError": "text が str でない"}}
def ascii_ratio(text: str) -> dict:
    # 型を先に確認する
    if not isinstance(text, str):
        raise TypeError("text は str で指定してください")
    total = len(text)
    # 空文字は割る対象がないため、割合 0 として扱う
    if total == 0:
        return {"ratio": 0.0, "text": "ASCII 0%"}
    ascii_count = sum(1 for ch in text if ord(ch) <= ASCII_MAX_CODE)
    # 数値の割合は仕様どおり小数 3 桁に丸める
    ratio = round(ascii_count / total, 3)
    # 表示の % は小数の割り算を経由すると .5 の判定が誤差で揺れるため、整数演算で求める。
    # floor(100 * a / t + 0.5) と同じ値を (200a + t) // 2t で得る（.5 は切り上げ）。
    percent = (ascii_count * 200 + total) // (2 * total)
    return {"ratio": ratio, "text": f"ASCII {percent}%"}
