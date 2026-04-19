"""Tests for browser_tabs: action routing, validation, and CLI command mapping."""

import json
from unittest.mock import patch


def _invoke(**kwargs):
    import tools.browser_tool as bt
    return bt.browser_tabs(**kwargs)


class TestValidation:
    def test_unknown_action_returns_error(self):
        out = json.loads(_invoke(action="wat"))
        assert out["success"] is False
        assert "Unknown action" in out["error"]

    def test_new_without_target_errors(self):
        out = json.loads(_invoke(action="new"))
        assert out["success"] is False
        assert "target=<url>" in out["error"]

    def test_close_without_target_errors(self):
        out = json.loads(_invoke(action="close"))
        assert out["success"] is False
        assert "target=<tab_index>" in out["error"]


class TestCommandMapping:
    """Each action should invoke agent-browser's `tab` subcommand with the right args."""

    def test_list_maps_to_tab_list(self):
        with patch("tools.browser_tool._run_browser_command", return_value={"success": True, "data": {"tabs": []}}) as run:
            out = json.loads(_invoke(action="list"))
        assert out["success"] is True
        run.assert_called_once_with("default", "tab", ["list"])

    def test_new_maps_to_tab_new_url(self):
        with patch("tools.browser_tool._run_browser_command", return_value={"success": True, "data": {}}) as run:
            _invoke(action="new", target="https://example.com")
        run.assert_called_once_with("default", "tab", ["new", "https://example.com"])

    def test_close_maps_to_tab_close_index(self):
        with patch("tools.browser_tool._run_browser_command", return_value={"success": True, "data": {}}) as run:
            _invoke(action="close", target="2")
        run.assert_called_once_with("default", "tab", ["close", "2"])

    def test_numeric_action_switches_to_index(self):
        with patch("tools.browser_tool._run_browser_command", return_value={"success": True, "data": {}}) as run:
            _invoke(action="3")
        run.assert_called_once_with("default", "tab", ["3"])

    def test_task_id_is_passed_through(self):
        with patch("tools.browser_tool._run_browser_command", return_value={"success": True, "data": {}}) as run:
            _invoke(action="list", task_id="task-42")
        run.assert_called_once_with("task-42", "tab", ["list"])


class TestBackendGating:
    def test_camofox_mode_returns_unsupported_error(self):
        with patch("tools.browser_tool._is_camofox_mode", return_value=True):
            out = json.loads(_invoke(action="list"))
        assert out["success"] is False
        assert "Camofox" in out["error"]


class TestRegistration:
    def test_browser_tabs_in_schemas(self):
        from tools.browser_tool import BROWSER_TOOL_SCHEMAS
        names = [s["name"] for s in BROWSER_TOOL_SCHEMAS]
        assert "browser_tabs" in names

    def test_browser_tabs_registered(self):
        import tools.browser_tool  # noqa: F401 — triggers registration
        from tools.registry import registry
        assert registry.get_entry("browser_tabs") is not None
        assert registry.get_toolset_for_tool("browser_tabs") == "browser"
