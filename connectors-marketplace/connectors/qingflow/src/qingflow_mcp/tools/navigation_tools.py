from __future__ import annotations

from mcp.server.fastmcp import FastMCP

from ..config import DEFAULT_PROFILE
from ..errors import QingflowApiError, raise_tool_error
from ..json_types import JSONObject
from .base import ToolBase, tool_cn_name


class NavigationTools(ToolBase):
    """导航工具（中文名：导航菜单管理）。

    类型：门户导航配置工具。
    主要职责：
    1. 查询导航结构与发布状态；
    2. 读取指定导航详情；
    3. 应用导航配置变更。
    """

    def register(self, mcp: FastMCP) -> None:
        """注册当前工具到 MCP 服务。"""
        @mcp.tool()
        def navigation_list_published(profile: str = DEFAULT_PROFILE, page_num: int = 1, page_size: int = 50) -> JSONObject:
            return self.navigation_list_published(profile=profile, page_num=page_num, page_size=page_size)

        @mcp.tool()
        def navigation_list_draft_page(
            profile: str = DEFAULT_PROFILE,
            page_num: int = 1,
            page_size: int = 50,
            query_key: str | None = None,
        ) -> JSONObject:
            return self.navigation_list_draft_page(profile=profile, page_num=page_num, page_size=page_size, query_key=query_key)

        @mcp.tool()
        def navigation_list_draft_all(profile: str = DEFAULT_PROFILE, query_key: str | None = None) -> JSONObject:
            return self.navigation_list_draft_all(profile=profile, query_key=query_key)

        @mcp.tool()
        def navigation_get_detail(profile: str = DEFAULT_PROFILE, navigation_item_id: int = 0, status: str = "draft") -> JSONObject:
            return self.navigation_get_detail(profile=profile, navigation_item_id=navigation_item_id, status=status)

        @mcp.tool()
        def navigation_get_status(profile: str = DEFAULT_PROFILE) -> JSONObject:
            return self.navigation_get_status(profile=profile)

        @mcp.tool()
        def navigation_set_visible(profile: str = DEFAULT_PROFILE, payload: JSONObject | None = None) -> JSONObject:
            return self.navigation_set_visible(profile=profile, payload=payload or {})

        @mcp.tool()
        def navigation_create(profile: str = DEFAULT_PROFILE, payload: JSONObject | None = None) -> JSONObject:
            return self.navigation_create(profile=profile, payload=payload or {})

        @mcp.tool(description=self._high_risk_tool_description(operation="update", target="navigation item configuration"))
        def navigation_update(profile: str = DEFAULT_PROFILE, navigation_item_id: int = 0, payload: JSONObject | None = None) -> JSONObject:
            return self.navigation_update(profile=profile, navigation_item_id=navigation_item_id, payload=payload or {})

        @mcp.tool(description=self._high_risk_tool_description(operation="delete", target="navigation item configuration"))
        def navigation_delete(profile: str = DEFAULT_PROFILE, navigation_item_id: int = 0) -> JSONObject:
            return self.navigation_delete(profile=profile, navigation_item_id=navigation_item_id)

        @mcp.tool()
        def navigation_publish(profile: str = DEFAULT_PROFILE, navigation_id: int = 0) -> JSONObject:
            return self.navigation_publish(profile=profile, navigation_id=navigation_id)

        @mcp.tool()
        def navigation_reorder(profile: str = DEFAULT_PROFILE, payload: list[JSONObject] | None = None) -> JSONObject:
            return self.navigation_reorder(profile=profile, payload=payload or [])

    @tool_cn_name("导航已发布列表")
    def navigation_list_published(self, *, profile: str, page_num: int = 1, page_size: int = 50) -> JSONObject:
        """执行工具方法逻辑。"""
        def runner(session_profile, context):
            result = self.backend.request("GET", context, "/navigation", params={"pageNum": page_num, "pageSize": page_size})
            return {"profile": profile, "ws_id": session_profile.selected_ws_id, "page": result}

        return self._run(profile, runner)

    @tool_cn_name("导航草稿分页")
    def navigation_list_draft_page(self, *, profile: str, page_num: int = 1, page_size: int = 50, query_key: str | None = None) -> JSONObject:
        """执行工具方法逻辑。"""
        def runner(session_profile, context):
            params: JSONObject = {"pageNum": page_num, "pageSize": page_size}
            if query_key:
                params["queryCondition"] = query_key
            result = self.backend.request("GET", context, "/navigation/page", params=params)
            return {"profile": profile, "ws_id": session_profile.selected_ws_id, "page": result}

        return self._run(profile, runner)

    @tool_cn_name("导航草稿全量")
    def navigation_list_draft_all(self, *, profile: str, query_key: str | None = None) -> JSONObject:
        """执行工具方法逻辑。"""
        def runner(session_profile, context):
            params: JSONObject = {}
            if query_key:
                params["queryCondition"] = query_key
            result = self.backend.request("GET", context, "/navigation/all", params=params)
            return {"profile": profile, "ws_id": session_profile.selected_ws_id, "items": result}

        return self._run(profile, runner)

    @tool_cn_name("导航详情")
    def navigation_get_detail(self, *, profile: str, navigation_item_id: int, status: str = "draft") -> JSONObject:
        """执行工具方法逻辑。"""
        self._require_navigation_item_id(navigation_item_id)

        def runner(session_profile, context):
            result = self.backend.request(
                "GET",
                context,
                f"/navigation/detail/{navigation_item_id}",
                params={"status": status},
            )
            return {"profile": profile, "ws_id": session_profile.selected_ws_id, "navigation_item_id": navigation_item_id, "result": result}

        return self._run(profile, runner)

    @tool_cn_name("导航发布状态")
    def navigation_get_status(self, *, profile: str) -> JSONObject:
        """执行工具方法逻辑。"""
        def runner(session_profile, context):
            result = self.backend.request("GET", context, "/navigation/status")
            return {"profile": profile, "ws_id": session_profile.selected_ws_id, "result": result}

        return self._run(profile, runner)

    @tool_cn_name("设置导航可见性")
    def navigation_set_visible(self, *, profile: str, payload: JSONObject) -> JSONObject:
        """执行工具方法逻辑。"""
        body = self._require_dict(payload)

        def runner(session_profile, context):
            result = self.backend.request("POST", context, "/navigation/visible", json_body=body)
            return {"profile": profile, "ws_id": session_profile.selected_ws_id, "result": result}

        return self._run(profile, runner)

    @tool_cn_name("创建导航项")
    def navigation_create(self, *, profile: str, payload: JSONObject) -> JSONObject:
        """执行工具方法逻辑。"""
        body = self._require_dict(payload)

        def runner(session_profile, context):
            result = self.backend.request("POST", context, "/navigation", json_body=body)
            return {"profile": profile, "ws_id": session_profile.selected_ws_id, "result": result}

        return self._run(profile, runner)

    @tool_cn_name("更新导航项")
    def navigation_update(self, *, profile: str, navigation_item_id: int, payload: JSONObject) -> JSONObject:
        """执行工具方法逻辑。"""
        self._require_navigation_item_id(navigation_item_id)
        body = self._require_dict(payload)

        def runner(session_profile, context):
            result = self.backend.request("PUT", context, f"/navigation/{navigation_item_id}", json_body=body)
            return self._attach_human_review_notice(
                {"profile": profile, "ws_id": session_profile.selected_ws_id, "navigation_item_id": navigation_item_id, "result": result},
                operation="update",
                target="navigation item configuration",
            )

        return self._run(profile, runner)

    @tool_cn_name("删除导航项")
    def navigation_delete(self, *, profile: str, navigation_item_id: int) -> JSONObject:
        """执行工具方法逻辑。"""
        self._require_navigation_item_id(navigation_item_id)

        def runner(session_profile, context):
            result = self.backend.request("DELETE", context, f"/navigation/{navigation_item_id}")
            return self._attach_human_review_notice(
                {"profile": profile, "ws_id": session_profile.selected_ws_id, "navigation_item_id": navigation_item_id, "result": result},
                operation="delete",
                target="navigation item configuration",
            )

        return self._run(profile, runner)

    @tool_cn_name("发布导航")
    def navigation_publish(self, *, profile: str, navigation_id: int) -> JSONObject:
        """执行工具方法逻辑。"""
        if navigation_id <= 0:
            raise_tool_error(QingflowApiError.config_error("navigation_id must be positive"))

        def runner(session_profile, context):
            result = self.backend.request("POST", context, f"/navigation/publish/{navigation_id}")
            return {"profile": profile, "ws_id": session_profile.selected_ws_id, "navigation_id": navigation_id, "result": result}

        return self._run(profile, runner)

    @tool_cn_name("导航排序")
    def navigation_reorder(self, *, profile: str, payload: list[JSONObject]) -> JSONObject:
        """执行工具方法逻辑。"""
        if not isinstance(payload, list) or not payload:
            raise_tool_error(QingflowApiError.config_error("payload must be a non-empty array"))

        def runner(session_profile, context):
            result = self.backend.request("POST", context, "/navigation/ordinal", json_body=payload)
            return {"profile": profile, "ws_id": session_profile.selected_ws_id, "result": result}

        return self._run(profile, runner)

    def _require_navigation_item_id(self, navigation_item_id: int) -> None:
        """执行内部辅助逻辑。"""
        if navigation_item_id <= 0:
            raise_tool_error(QingflowApiError.config_error("navigation_item_id must be positive"))
