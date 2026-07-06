from __future__ import annotations


RECORD_LIST_TYPE_LABELS: dict[int, str] = {
    1: "待办",
    2: "已办",
    3: "我发起的-已通过",
    4: "我发起的-已拒绝",
    5: "我发起的-草稿",
    6: "我发起的-待完善",
    7: "我发起的-流程中",
    8: "数据管理-全部数据",
    9: "数据管理-已通过",
    10: "数据管理-已拒绝",
    11: "数据管理-流程中",
    12: "抄送",
    13: "图表分享者",
    14: "我发起的",
    15: "数据管理-已结束",
    16: "我发起的-已结束",
}

SYSTEM_VIEW_DEFINITIONS: tuple[tuple[str, int, str], ...] = (
    ("system:all", 8, "全部数据"),
    ("system:initiated", 14, "我发起的"),
    ("system:todo", 1, "待办"),
    ("system:done", 2, "已办"),
    ("system:cc", 12, "抄送我的"),
)

SYSTEM_VIEW_ID_TO_LIST_TYPE: dict[str, int] = {view_id: list_type for view_id, list_type, _ in SYSTEM_VIEW_DEFINITIONS}
SYSTEM_VIEW_ID_TO_NAME: dict[str, str] = {view_id: name for view_id, _, name in SYSTEM_VIEW_DEFINITIONS}
SYSTEM_LIST_TYPE_TO_VIEW_ID: dict[int, str] = {list_type: view_id for view_id, list_type, _ in SYSTEM_VIEW_DEFINITIONS}

TASK_TYPE_LABELS: dict[int, str] = {
    1: "待办",
    2: "我发起的",
    3: "抄送",
    5: "已办",
}

APP_PUBLISH_STATUS_LABELS: dict[int, str] = {
    0: "未发布",
    1: "已发布-有修改",
    2: "已发布",
}


def get_record_list_type_label(list_type: int | None) -> str | None:
    if list_type is None:
        return None
    return RECORD_LIST_TYPE_LABELS.get(list_type)


def get_system_view_id(list_type: int | None) -> str | None:
    if list_type is None:
        return None
    return SYSTEM_LIST_TYPE_TO_VIEW_ID.get(list_type)


def get_system_view_name(view_id: str | None) -> str | None:
    if view_id is None:
        return None
    return SYSTEM_VIEW_ID_TO_NAME.get(view_id)


def get_task_type_label(type_value: int | None) -> str | None:
    if type_value is None:
        return None
    return TASK_TYPE_LABELS.get(type_value)


def get_app_publish_status_label(status: int | None) -> str | None:
    if status is None:
        return None
    return APP_PUBLISH_STATUS_LABELS.get(status)
