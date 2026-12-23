# 利用者ごとの保存先の切り替え（utility_local_profiles_op）を、呼び出し側の規格に合わせて包む薄い層（U2102）。
# {"責務":{"module":"local_profiles の add・list_all・root_of を、操作の入出力の形（dict で受けて dict で返す）に合わせて呼ぶ"},
#  "処理":["params が dict でなければ TypeError にする","action・store_path と操作ごとの項目を検査する","local_profiles の関数を呼び、結果を dict で返す"],
#  "引数":{"OP_NAME":"操作の名前（定数）"},
#  "戻り値":{"型":"なし","内容":"モジュールは操作の名前と run を提供する"},
#  "副作用":{"ファイル":"add の時だけ store_path を原子的に置き換える（local_profiles の仕様）","通信":"なし"},
#  "エラー":{"TypeError":"run の params が dict でない時","ValueError":"必須の項目が無い・型違い・空、action が未対応、未登録の名前、local_profiles の検査の誤り"}}
import local_profiles

# 操作の名前（呼び出し側が操作を選ぶ時に使う固定の文字列）
OP_NAME = "utility_local_profiles_op"
# 受け付ける操作の種類（追加・一覧・保存先の取り出し）
_ACTIONS = ("add", "list", "root_of")


# {"責務":"params から文字列の項目を取り出し、型と空でないことを確かめる","処理":["キーが無ければ ValueError にする","文字列でなければ ValueError にする（型名だけを含め、値は含めない）","空の文字列は ValueError にする"],"引数":{"params":"呼び出し側の dict。読むだけで変更しない","key":"項目の名前"},"戻り値":{"型":"str","内容":"取り出した文字列"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"ValueError":"キーが無い、文字列でない、空の時"}}
def _read_str(params: dict, key: str) -> str:
    # 必須キーの欠落は日本語のエラーにする
    if key not in params:
        raise ValueError("必須のキーがありません: %s" % key)
    value = params[key]
    # 文字列以外は型違いとして拒否する（値そのものは載せない）
    if not isinstance(value, str):
        raise ValueError("%s は文字列で指定してください: %s でした" % (key, type(value).__name__))
    # 空の文字列は保存先や名前として使えないため拒否する
    if value == "":
        raise ValueError("%s は空にできません" % key)
    return value


# {"責務":"params から action を取り出し、対応する操作の種類かを確かめる","処理":["_read_str で action を取り出す","_ACTIONS に無ければ ValueError にする"],"引数":{"params":"呼び出し側の dict。読むだけで変更しない"},"戻り値":{"型":"str","内容":"add・list・root_of のいずれか"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"ValueError":"action が無い・文字列でない・未対応の値"}}
def _read_action(params: dict) -> str:
    action = _read_str(params, "action")
    if action not in _ACTIONS:
        raise ValueError("action は add・list・root_of のどれかにしてください")
    return action


# {"責務":"利用者の名前と保存先の対応を、操作の種類に応じて追加・一覧・取り出しする","処理":["params が dict でなければ TypeError にする","action と store_path を検査する","list は一覧を、root_of は保存先を、add は登録の結果を dict で返す"],"引数":{"params":"action（add・list・root_of）と store_path を持つ dict。add と root_of は name、add は root も持つ。読むだけで変更しない"},"戻り値":{"型":"dict","内容":"list は {\"profiles\": 一覧}、root_of は {\"name\", \"root\"}、add は {\"name\", \"root\"}"},"副作用":{"ファイル":"add の時だけ store_path を原子的に置き換える","通信":"なし"},"エラー":{"TypeError":"params が dict でない時","ValueError":"必須の項目の欠落・型違い・空、action の未対応、未登録の名前、local_profiles の検査の誤り"}}
def run(params: dict) -> dict:
    # params は必ず dict にする（None や list は呼び出し側の誤り）
    if not isinstance(params, dict):
        raise TypeError("params は dict にしてください: %s" % type(params).__name__)
    action = _read_action(params)
    store_path = _read_str(params, "store_path")
    # 一覧は名前も保存先も要らない
    if action == "list":
        return {"profiles": local_profiles.list_all(store_path)}
    name = _read_str(params, "name")
    if action == "root_of":
        try:
            root = local_profiles.root_of(store_path, name)
        except KeyError:
            # 未登録の名前は呼び出し側の入力の誤りとして ValueError にする
            raise ValueError("未登録の名前です") from None
        return {"name": name, "root": root}
    # add は保存先のパスも必要
    root = _read_str(params, "root")
    return local_profiles.add(store_path, name, root)
