def register(ctx):
    def check_tool(tool_name, **kwargs):
        denied = ctx.get_config("denied_tools")
        if not isinstance(denied, list):
            return None
        for name in denied:
            if isinstance(name, str) and name and name == name.strip() and name == tool_name:
                return {"action": "block", "message": "Blocked by the tool denylist."}
        return None

    ctx.register_hook("pre_tool_call", check_tool)
