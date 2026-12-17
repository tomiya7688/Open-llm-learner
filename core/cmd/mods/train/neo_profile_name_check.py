# 判断: 長さは str の文字数（コードポイント数）で数え、30 を超えたら問題にする（30 ちょうどは可）。空の判定は str.strip() で空白を除いて空になるかで行う。問題は「空」「長すぎ」「制御文字」の順に入れ、同じ種類は一度だけ入れる。
# プロフィール名の検査関数。ファイル I/O・ネットワーク・GUI は使わない。標準ライブラリのみ。

import unicodedata


# 名前の最大文字数（これを超えると問題にする）
NAME_MAX_LENGTH = 30


# {"責務":"プロフィール名が空でないか・長すぎないか・制御文字を含まないかを検査する","処理":["name が str か確かめ、違えば TypeError にする","空白を除いて空なら「空」の問題を入れる","30 文字を超えたら「長すぎ」の問題を入れる","unicodedata.category が 'Cc' の文字があれば「制御文字」の問題を入れる","問題が無ければ ok を True にする"],"引数":{"name":"検査するプロフィール名（str）"},"戻り値":{"ok":"問題が無ければ True、有れば False","problems":"問題の説明の日本語文字列のリスト（問題が無ければ空リスト）"},"副作用":"なし","エラー":{"TypeError":"name が str でない時"}}
def check_profile_name(name: str) -> dict:
    # 型を確かめる
    if not isinstance(name, str):
        raise TypeError("name は str で指定してください")

    problems = []

    # 空白だけの名前も空として扱う
    if name.strip() == "":
        problems.append("名前が空です")

    # 文字数が上限を超えているか
    if len(name) > NAME_MAX_LENGTH:
        problems.append(f"名前は {NAME_MAX_LENGTH} 文字以内にしてください")

    # 制御文字（改行・タブなど）が含まれていないか
    if any(unicodedata.category(ch) == "Cc" for ch in name):
        problems.append("名前に制御文字を含めることはできません")

    return {"ok": len(problems) == 0, "problems": problems}
