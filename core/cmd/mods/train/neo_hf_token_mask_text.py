# 判断: 純粋関数。副作用なし。
# Hugging Face トークンを、画面や記録に出せる形へ隠す（U9121）。
# 値は返す文字列の末尾 4 字だけ残す。表示・保存・通信は行わない。

_PREFIX = "hf_"
_MASK = "****"
_KEEP = 4


# {"責務":"トークンを「hf_****末尾4字」の形に隠す","処理":["型と空を確かめる","4字以下なら「****」だけを返す","長ければ hf_ と伏字と末尾4字をつなぐ"],"引数":"token: トークン（str）","戻り値":"隠した文字列（str）","エラー":"str でない時は TypeError、空の時は ValueError"}
def neo_hf_token_mask_text(token):
    # bool は int と同じ扱いにせず、文字列以外は型違いとして拒否する
    if isinstance(token, bool) or not isinstance(token, str):
        raise TypeError("トークンは str で指定してください")
    # 空のトークンは隠す対象がないので拒否する
    if token == "":
        raise ValueError("トークンが空です")
    # 4 字以下は末尾を出すと全部見えてしまうため、伏字だけにする
    if len(token) <= _KEEP:
        return _MASK
    return _PREFIX + _MASK + token[-_KEEP:]
