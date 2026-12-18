# 判断: 純粋関数。副作用なし。
import re

# 名前として許す形（英数字・ハイフン・アンダースコア・ドットの 1〜80 字）
_NAME_PATTERN = re.compile(r"[A-Za-z0-9._-]{1,80}")


# {"責務":"モデル名が英数字・ハイフン・アンダースコア・ドットだけで 1〜80 字かを検査する","処理":"name が str か確かめ、形に合えば ok、違えば problems に「モデル名が不正」を入れる","引数":"name: モデル名（str）","戻り値":"{\"ok\": bool, \"problems\": [str]} の辞書","エラー":"name が str でない時 TypeError"}
def neo_model_name_check_u9126(name: str) -> dict:
    # 型を先に確認する
    if not isinstance(name, str):
        raise TypeError("name は str で指定してください")
    # 全体が許す形に一致するかを見る（fullmatch で末尾の改行などを通さない）
    if _NAME_PATTERN.fullmatch(name) is None:
        return {"ok": False, "problems": ["モデル名が不正"]}
    return {"ok": True, "problems": []}
