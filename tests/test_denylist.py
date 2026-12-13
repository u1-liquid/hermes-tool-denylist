import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest


PLUGIN = "hermes-tool-denylist"
ROOT = Path(__file__).resolve().parents[1]
TOOLSET = "mcp-example"
WRITE = "mcp_example_write"
READ = "mcp_example_read"


class DenylistTest(unittest.TestCase):
    def run_host(self, mode):
        with tempfile.TemporaryDirectory() as home:
            subprocess.run(
                [sys.executable, "-B", str(Path(__file__).resolve()), mode],
                check=True, cwd=home,
                env={"HOME": home, "HERMES_HOME": str(Path(home) / ".hermes"),
                     "PATH": os.defpath, "TMPDIR": home,
                     "PYTHONPATH": os.environ.get("PYTHONPATH", "")},
            )

    def test_configured_dispatch(self):
        self.run_host("enabled")

    def test_disabled_plugin(self):
        self.run_host("disabled")


def check_dispatch(mode):
    home = Path(os.environ["HERMES_HOME"])
    home.mkdir()
    target = home / "plugins" / PLUGIN
    target.mkdir(parents=True)
    for filename in ("plugin.yaml", "__init__.py"):
        shutil.copy(ROOT / filename, target)

    def configure(settings):
        plugins = {mode: [PLUGIN], "entries": {PLUGIN: {"settings": settings}}}
        (home / "config.yaml").write_text(json.dumps({"plugins": plugins}))

    configure({"denied_tools": [WRITE]})
    from hermes_cli.plugins import discover_plugins, get_plugin_manager
    from tools.calls import handle_function_call
    from tools.registry import registry

    discover_plugins()
    plugin = next(p for p in get_plugin_manager().list_plugins() if p["name"] == PLUGIN)
    assert plugin["enabled"] == (mode == "enabled"), plugin
    calls = []

    def handler(args, **kwargs):
        calls.append(args)
        return json.dumps({"ok": True})

    for name in (WRITE, READ, WRITE.upper(), WRITE + "_more"):
        registry.register(
            name=name, toolset=TOOLSET, handler=handler,
            schema={"name": name, "description": "Example",
                    "parameters": {"type": "object", "properties": {}}},
        )

    def check(name, blocked, deferred=False):
        calls.clear()
        args = {"value": "sample"}
        if deferred:
            result = handle_function_call(
                "tool_call", {"name": name, "arguments": args},
                enabled_toolsets=[TOOLSET], skip_pre_tool_call_hook=True,
            )
        else:
            result = handle_function_call(name, args)
        if blocked:
            assert calls == [], (name, result, calls)
            assert json.loads(result)["error"] == "Blocked by the tool denylist.", result
        else:
            assert json.loads(result) == {"ok": True}, result
            assert calls == [{"value": "sample"}], calls

    check(WRITE, mode == "enabled")
    if mode == "disabled":
        return
    check(READ, False)
    check(WRITE.upper(), False)
    check(WRITE + "_more", False)
    check(WRITE, True, deferred=True)
    check(READ, False, deferred=True)

    configure({"denied_tools": [WRITE, READ]})
    check(WRITE, True)
    check(READ, True)
    configure({"denied_tools": [None, 7, {}, [], "", " ", f" {WRITE}", WRITE + " ", "*", READ]})
    check(WRITE, False)
    check(READ, True)
    for value in ([], READ, {READ: True}, None, 5):
        configure({"denied_tools": value})
        check(READ, False)
    configure({})
    check(READ, False)


if __name__ == "__main__":
    if sys.argv[1:] in (["enabled"], ["disabled"]):
        check_dispatch(sys.argv[1])
    else:
        unittest.main()
