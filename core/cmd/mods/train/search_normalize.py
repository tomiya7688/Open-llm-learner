# 検索用に語句を正規化する純粋な関数（normalize_term）。
# NFKC で全角・半角を統一し、小文字にし、前後と連続の空白を 1 つの半角空白にする。標準ライブラリ（unicodedata）だけを使い、画面や学習本体には関わらない。


import unicodedata


# {"責務":{"normalize_term":"検索用の語句を、NFKC・小文字・空白の統一で正規化する"},
#  "処理":["str であることを確かめる","NFKC で全角・半角を統一する","小文字にする","空白で区切り直し、半角空白 1 つで結ぶ（前後と連続の空白は消える）"],
#  "引数":{"text":"正規化する語句（str）"},
#  "戻り値":"正規化した str。空白だけの入力は空文字",
#  "副作用":"なし",
#  "エラー":{"ValueError":"text が str でない場合（bool・None・bytes を含む）"}}
def normalize_term(text):
    # 型は先に確かめ、str 以外は拒否する
    if not isinstance(text, str):
        raise ValueError("text は str で指定してください")
    # 全角英数・半角カナなどを NFKC で統一してから小文字にする
    folded = unicodedata.normalize("NFKC", text).lower()
    # split() は連続の空白と前後の空白を除くため、結果は空白 1 つ区切りになる
    return " ".join(folded.split())
