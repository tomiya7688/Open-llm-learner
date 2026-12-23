# 保存データの暗号化（utility_secure_store_op）を、呼び出し側の規格に合わせて包む薄い層（U2107）。
# {"責務":{"module":"secure_store の seal と open_sealed を、操作の入出力の形（dict で受けて dict で返す）に合わせて呼ぶ"},
#  "処理":["params が dict でなければ TypeError にする","action・path・password と、seal の時の text を検査する","seal は保存の結果（文字列を含まない）を、open_sealed は復号した文字列を dict で返す"],
#  "引数":{"OP_NAME":"操作の名前（定数）"},
#  "戻り値":{"型":"なし","内容":"モジュールは操作の名前と run を提供する"},
#  "副作用":{"ファイル":"seal の時だけ path を原子的に置き換える（secure_store の仕様）","通信":"なし"},
#  "エラー":{"TypeError":"run の params が dict でない時","ValueError":"必須の項目の欠落・型違い・空、action の未対応、パスワードの不正、復号の失敗（secure_store の検査の誤り）"}}
import secure_store

# 操作の名前（呼び出し側が操作を選ぶ時に使う固定の文字列）
OP_NAME = "utility_secure_store_op"
# 受け付ける操作の種類（暗号化して保存・復号して読む）
_ACTIONS = ("seal", "open")


# {"責務":"params から文字列の項目を取り出し、型と空でないことを確かめる","処理":["キーが無ければ ValueError にする","文字列でなければ ValueError にする（型名だけを含め、値は含めない）","空の文字列は ValueError にする"],"引数":{"params":"呼び出し側の dict。読むだけで変更しない","key":"項目の名前","allow_empty":"空の文字列を許すかどうか（text だけ許す）"},"戻り値":{"型":"str","内容":"取り出した文字列"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"ValueError":"キーが無い、文字列でない、空で許さない時"}}
def _read_str(params: dict, key: str, allow_empty: bool = False) -> str:
    # 必須キーの欠落は日本語のエラーにする
    if key not in params:
        raise ValueError("必須のキーがありません: %s" % key)
    value = params[key]
    # 文字列以外は型違いとして拒否する（値そのものは載せない）
    if not isinstance(value, str):
        raise ValueError("%s は文字列で指定してください: %s でした" % (key, type(value).__name__))
    # 空を許さない項目は空の文字列を拒否する（パスワードの値は載せない）
    if value == "" and not allow_empty:
        raise ValueError("%s は空にできません" % key)
    return value


# {"責務":"params から action を取り出し、対応する操作の種類かを確かめる","処理":["_read_str で action を取り出す","_ACTIONS に無ければ ValueError にする"],"引数":{"params":"呼び出し側の dict。読むだけで変更しない"},"戻り値":{"型":"str","内容":"seal か open"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"ValueError":"action が無い・文字列でない・未対応の値"}}
def _read_action(params: dict) -> str:
    action = _read_str(params, "action")
    if action not in _ACTIONS:
        raise ValueError("action は seal か open にしてください")
    return action


# {"責務":"保存データを暗号化して保存するか、復号して文字列を返す","処理":["params が dict でなければ TypeError にする","action・path・password を検査する","seal は text を検査して暗号化保存し、保存したことと path だけを返す。open は復号した文字列を返す"],"引数":{"params":"action（seal・open）・path・password を持つ dict。seal の時は text も持つ。読むだけで変更しない"},"戻り値":{"型":"dict","内容":"seal は {\"saved\": True, \"path\"}（文字列は含めない）、open は {\"text\": 復号した文字列}"},"副作用":{"ファイル":"seal の時だけ path を原子的に置き換える。平文は一時ファイルに書かない","通信":"なし"},"エラー":{"TypeError":"params が dict でない時","ValueError":"必須の項目の欠落・型違い・空、action の未対応、パスワードが 8 文字未満、間違ったパスワード・壊れたファイル"}}
def run(params: dict) -> dict:
    # params は必ず dict にする（None や list は呼び出し側の誤り）
    if not isinstance(params, dict):
        raise TypeError("params は dict にしてください: %s" % type(params).__name__)
    action = _read_action(params)
    path = _read_str(params, "path")
    password = _read_str(params, "password")
    if action == "seal":
        # 保存する文字列は空でも良いが、必ず文字列で指定する
        text = _read_str(params, "text", allow_empty=True)
        secure_store.seal(path, password, text)
        # 結果に文字列やパスワードを含めない
        return {"saved": True, "path": path}
    # open は復号した文字列だけを返す
    return {"text": secure_store.open_sealed(path, password)}
