# 判断: 純粋関数。副作用なし。
# 用途は仕様どおり describe・generate・edit の 3 件のみ対応し、他は ValueError とする。

# 画像の用途から表示名への対応表
_IMAGE_TASK_LABELS = {"describe": "説明", "generate": "生成", "edit": "編集"}


# {"責務": "画像の用途を表示名にする", "処理": "describe を説明、generate を生成、edit を編集にして返す。他の値は ValueError", "引数": {"task": "画像の用途。str で describe・generate・edit のいずれか"}, "戻り値": "表示名の str", "エラー": {"TypeError": "task が str でない（bool を含む）", "ValueError": "describe・generate・edit 以外の値"}}
def neo_image_task_label(task: str) -> str:
    # 型を先に確認する（str 以外は受け付けない）
    if not isinstance(task, str):
        raise TypeError("task は str で指定してください")
    # 対応表に無い値は範囲外として拒否する
    if task not in _IMAGE_TASK_LABELS:
        raise ValueError("task は describe・generate・edit のいずれかである必要があります")
    return _IMAGE_TASK_LABELS[task]
