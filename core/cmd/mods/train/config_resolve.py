# 設定の解決（N201）。Task・Recipe の既定値に、利用者の指定を最後に重ねて Resolved Config を作る純粋関数。
# {"責務":{"module":"既定値と利用者の指定から Resolved Config（新しい dict）を作る。入力は変更しない。未知のキーは拒否する"}}
import copy


# {"責務":"既定値に利用者の指定を重ね、Resolved Config を新しい dict として返す。","処理":["defaults を深くコピーして土台にする","user_override の値が None のものは無視する","既定値に無いキーが含まれていれば ValueError にする（キーを列挙する）","残りの値で土台を上書きする"],"引数":{"defaults":"既定値の dict（キーは既知の設定名）","user_override":"利用者の指定の dict。None なら指定無しとみなす"},"戻り値":{"resolved":"解決後の新しい dict（入力の dict は変更しない）"},"副作用":{"ファイル":"なし","入力":"なし"},"エラー":{"ValueError":"user_override に defaults に無いキーがある時（キーの一覧を含む日本語メッセージ）"}}
def resolve_config(defaults: dict, user_override: dict | None) -> dict:
    # 既定値は深くコピーし、入力の dict を変更しないようにする
    resolved = copy.deepcopy(defaults)
    if user_override is None:
        return resolved

    # 既知でないキーを先にまとめて検出し、一覧を示して拒否する
    unknown = [key for key in user_override if key not in defaults]
    if unknown:
        names = "、".join(str(key) for key in unknown)
        raise ValueError(f"未知の設定名があります: {names}")

    # None は指定無しとして扱い、それ以外の値で既定値を上書きする
    for key, value in user_override.items():
        if value is None:
            continue
        resolved[key] = copy.deepcopy(value)
    return resolved
