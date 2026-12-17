#!/usr/bin/env python3
# TAH の早期終了の判定（設計書 4.4）。中間層の信頼度が閾値に達した層で後の層を省く判定を行う。外部への通信やファイル I/O はしない。標準ライブラリのみ。
# 判断: 層の番号は中間層の列の添字（0 始まり）とし、exit_layer もこの添字で返す
# 判断: 省く層の数は、最後の層までの残りの層の数とする（止めた層より後ろの層の数）
# 判断: 無効（既定）の時も信頼度の検査は行う（不正な入力は設定に関係なく拒否する）
# 判断: 信頼度の列は空であってはならない（層が無い時は判定できないため ValueError）

# {"責務":{"_check_confidence":"一つの信頼度が 0 以上 1 以下の数かを確かめる"},
#  "引数":{"value":"信頼度","index":"その層の添字（0 始まり）"},
#  "戻り値":"なし（不正なら例外）",
#  "エラー":["数でない（bool を含む）時は TypeError","NaN、または 0 未満・1 を超える値の時は ValueError"],
#  "補足":["NaN は範囲の比較が成り立たないため、明示的に拒否する"]}
def _check_confidence(value, index):
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise TypeError("信頼度は数で指定してください（層の添字 %d）" % index)
    if value != value:
        raise ValueError("信頼度は NaN であってはいけません（層の添字 %d）" % index)
    if value < 0 or value > 1:
        raise ValueError("信頼度は 0 以上 1 以下で指定してください（層の添字 %d）" % index)


# {"責務":{"decide_exit":"中間層の信頼度から、最初に閾値に達した層で止めるかを判定する"},
#  "処理":["閾値、有効の指定、信頼度の列を確かめる","無効（既定）なら止めずに既定の結果を返す","有効なら先頭から順に、信頼度が閾値以上になった最初の層で止める","どの層も閾値に達しなければ止めない"],
#  "引数":{"confidences":"層ごとの信頼度の列（0〜1 の数、中間層の順）","threshold":"閾値（0 より大きく 1 以下）","enabled":"早期終了を使うかどうか（既定は False）"},
#  "戻り値":{"exit_layer":"止めた層の添字（止めない時は None）","skipped_layers":"省く層の数","reason":"判定の理由の文言"},
#  "エラー":["confidences が列でない、threshold が数でない、enabled が bool でない時は TypeError","confidences が空、threshold が範囲外、信頼度の要素が範囲外の時は ValueError"],
#  "副作用":"なし",
#  "補足":["enabled が False の時は exit_layer=None、skipped_layers=0、reason=\"無効（既定）\" を返す"]}
def decide_exit(confidences, threshold, enabled=False):
    if not isinstance(confidences, (list, tuple)):
        raise TypeError("confidences は信頼度の列（list または tuple）で指定してください")
    if isinstance(threshold, bool) or not isinstance(threshold, (int, float)):
        raise TypeError("threshold は数で指定してください")
    if not isinstance(enabled, bool):
        raise TypeError("enabled は True か False で指定してください")
    if len(confidences) == 0:
        raise ValueError("confidences が空です。少なくとも 1 層分の信頼度を指定してください")
    if not (0 < threshold <= 1):
        raise ValueError("threshold は 0 より大きく 1 以下で指定してください")

    # 有効か否かに関係なく、全ての信頼度を検査する
    for index, value in enumerate(confidences):
        _check_confidence(value, index)

    if not enabled:
        return {"exit_layer": None, "skipped_layers": 0, "reason": "無効（既定）"}

    # 先頭の層から順に、閾値に達した最初の層を探す
    for index, value in enumerate(confidences):
        if value >= threshold:
            skipped = len(confidences) - (index + 1)
            return {"exit_layer": index, "skipped_layers": skipped, "reason": "信頼度が閾値に達した"}

    return {"exit_layer": None, "skipped_layers": 0, "reason": "閾値に達しなかったため止めない"}
