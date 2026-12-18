# 判断: 純粋関数。副作用なし。
# 評価報告の名前を前後の空白を除き、「報告: 名前」の表示文字列にする。空白だけの名前は拒否する。


# {"責務":"評価報告の名前を表示用の文字列にする","処理":"前後の空白を除き、空でなければ「報告: 名前」を返す。空白だけなら拒否する","引数":{"name":"評価報告の名前。str"},"戻り値":"「報告: 名前」の str","エラー":{"TypeError":"name が str でない","ValueError":"前後の空白を除くと空になる"}}
def neo_eval_report_name_text(name: str) -> str:
    # 型を先に確認する
    if not isinstance(name, str):
        raise TypeError("name は str で指定してください")
    # 前後の空白を除き、空なら拒否する
    stripped = name.strip()
    if stripped == "":
        raise ValueError("name は空白以外の文字を含めてください")
    return f"報告: {stripped}"
