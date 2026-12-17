#!/usr/bin/env python3
# JSON オブジェクトのキーが辞書順かを確かめる純粋な関数（構造化言語の学習前検査）。外部への通信やファイル I/O はしない。標準ライブラリのみ。
# 判断: キーの比較は Python の文字列比較（Unicode コードポイント順）とする
# 判断: ネストしたオブジェクトもすべて検査し、同じオブジェクトの中で最大のキーより小さくなったキーを順でないキーとして列挙する
# 判断: 同じ名前のキーの重複は順でないとはみなさず、列挙しない
# 判断: 列挙の順は、オブジェクトの解析が完了した順とする（内側のオブジェクトから先に並ぶ）

import json


# {"責務":{"json_key_order_check":"JSON のオブジェクトのキーが辞書順かを確かめ、順でないキーを列挙する"},
#  "処理":["文字列か、空でないかを確かめる","JSON として解析し、オブジェクトごとにキーを先頭から読む","それまでの最大のキーより小さいキーを順でないキーとして集める","順でないキーが無ければ ok を真とする"],
#  "引数":{"text":"検査する JSON の文字列"},
#  "戻り値":{"ok":"すべてのオブジェクトのキーが辞書順なら真","unsorted_keys":"順でないキーの名前の列（順でなければ空の列）"},
#  "副作用":"なし（解析の中で一時的な列を使うだけ）",
#  "エラー":["text が文字列でないときは TypeError","text が空文字列のときは ValueError","JSON として読めないときは ValueError"],
#  "補足":["配列や値だけの JSON はオブジェクトが無いので ok を真とする"]}
def json_key_order_check(text):
    if not isinstance(text, str):
        raise TypeError("text は文字列で指定してください")
    if text == "":
        raise ValueError("text は空にできません")

    unsorted_keys = []

    # {"責務":{"_hook":"オブジェクトのキーの並びを読み、順でないキーを unsorted_keys に追加する"},
    #  "引数":{"pairs":"解析器が渡す (キー, 値) の列"},
    #  "戻り値":"キーと値から作った dict（解析結果として使う）"}
    def _hook(pairs):
        # 最大のキーを覚えておき、それより小さいキーを順でないとする
        largest = None
        for key, _ in pairs:
            if largest is not None and key < largest:
                unsorted_keys.append(key)
            if largest is None or key > largest:
                largest = key
        return dict(pairs)

    try:
        json.loads(text, object_pairs_hook=_hook)
    except json.JSONDecodeError as e:
        raise ValueError("JSON として読めません: " + str(e)) from e

    return {"ok": not unsorted_keys, "unsorted_keys": unsorted_keys}
