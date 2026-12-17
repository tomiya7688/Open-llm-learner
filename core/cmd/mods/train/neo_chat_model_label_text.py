# 判断: モデル名と系統は前後の空白を除いてから使う。どちらかが空（空白のみを含む）なら ValueError とする。型違い（bool を含む）は TypeError とする。
# {"責務": "モデル名と系統を「名前 (系統)」の表示用文字列にする", "処理": "両方が str か確認し、前後の空白を除いて空でないことを確かめてから「名前 (系統)」の形に組み立てる", "引数": {"name": "モデル名（str、空でないこと）", "family": "系統（str、空でないこと）"}, "戻り値": "「名前 (系統)」の形の文字列", "エラー": {"TypeError": "name または family が str でない（bool を含む）", "ValueError": "name または family が空"}}
def chat_model_label_text(name: str, family: str) -> str:
    # 型を先に確認する
    if not isinstance(name, str):
        raise TypeError("name は str で指定してください")
    if not isinstance(family, str):
        raise TypeError("family は str で指定してください")
    # 前後の空白を除き、空なら拒否する
    clean_name = name.strip()
    clean_family = family.strip()
    if clean_name == "":
        raise ValueError("name は空でない必要があります")
    if clean_family == "":
        raise ValueError("family は空でない必要があります")
    return f"{clean_name} ({clean_family})"
