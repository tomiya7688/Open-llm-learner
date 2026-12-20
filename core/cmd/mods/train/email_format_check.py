# メールアドレスの形を検査する（R31）。送信や通信は行わず、文字列の形だけを見る。
# 検査は純粋関数で、同じ入力には常に同じ結果を返す。


# {"責務":{"check_email_format":"利用者が入力した文字列が、メールアドレスとして妥当な形かを確かめる（送信はしない）"},
#  "処理":["文字列でなければ TypeError にする","空白を含めば不可とする","@ の個数が 1 でなければ不可とする","ローカル部が空なら不可とする","ドメイン部が空なら不可とする","ドメイン部に . が無ければ不可とする"],
#  "引数":{"address":"検査する文字列（str）"},
#  "戻り値":{"ok":"妥当なら True、不正なら False（bool）","message":"結果を伝える日本語の一文（str）"},
#  "エラー":"address が str でない時は TypeError",
#  "補足":"空白は半角・全角を問わず、文字として空白に当たるものを含む。"}
def check_email_format(address):
    # 文字列以外は推測せずに拒否する（bool も int も str ではないので弾かれる）
    if not isinstance(address, str):
        raise TypeError("メールアドレスは文字列で指定してください")

    # 空白を含む時は、形の検査より先に拒否する
    if any(ch.isspace() for ch in address):
        return False, "空白を含めないでください"

    # @ が無い、または 2 個以上ある時は、どこで区切るか決められないので拒否する
    if address.count("@") != 1:
        return False, "@ は 1 個だけ含めてください"

    local_part, domain = address.split("@", 1)

    # ローカル部（@ より前）が空なら拒否する
    if local_part == "":
        return False, "@ より前（ローカル部）を入力してください"

    # ドメイン部（@ より後）が空なら拒否する
    if domain == "":
        return False, "@ より後（ドメイン部）を入力してください"

    # ドメイン部に . が無い時は、ドメインとして不十分なので拒否する
    if "." not in domain:
        return False, "ドメイン部に . を含めてください"

    return True, "メールアドレスの形は妥当です"
