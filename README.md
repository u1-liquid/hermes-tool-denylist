# hermes-tool-denylist

Block Hermes tool calls by exact name before the handler runs. The default list is empty.

## Set up a local copy

From this repository's root, use the Hermes home for the profile you want to configure. The commands below assume the default profile unless you set `HERMES_HOME`. If the destination already exists, inspect it before copying anything.

```sh
dest="${HERMES_HOME:-$HOME/.hermes}/plugins/hermes-tool-denylist"
mkdir -p "$dest" && cp plugin.yaml __init__.py "$dest/"
hermes plugins enable hermes-tool-denylist
```

Start a new Hermes session after enabling the plugin. Restart any running gateway that has not picked up the change.

## Choose the tools to block

Replace the example names with actual tool names. Pass the entire list as a JSON array, then check that the saved list contains both names:

```sh
hermes config set plugins.entries.hermes-tool-denylist.settings.denied_tools '["example_write","example_delete"]'
hermes config get plugins.entries.hermes-tool-denylist.settings.denied_tools
```

Each `set` replaces the list. To allow `example_write` again while keeping `example_delete` blocked:

```sh
hermes config set plugins.entries.hermes-tool-denylist.settings.denied_tools '["example_delete"]'
```

To clear all entries without disabling the plugin:

```sh
hermes config set plugins.entries.hermes-tool-denylist.settings.denied_tools '[]'
```

The plugin reads the setting on each call. Names are case-sensitive; `*` is literal, not a wildcard. Blank strings, names with surrounding whitespace and non-string entries are ignored without discarding valid names. A missing, empty or non-list setting blocks nothing.

## Scope

A match returns `Blocked by the tool denylist.` The plugin does not inspect or log arguments. It only applies when Hermes invokes `pre_tool_call` and honors its result. For deferred calls, list the underlying tool name, not `tool_call`.

This is not a sandbox. It does not hide tools, stop another tool from performing the same operation, or protect calls that skip the hook. A failed or unloaded hook may leave calls unblocked.

## Disable or remove

To keep the files but stop blocking calls, run `hermes plugins disable hermes-tool-denylist`. To delete the local plugin copy as well, run `hermes plugins remove hermes-tool-denylist`. Start a new session and restart any gateway that did not reload.

## Verify the source

With Hermes available in the active Python environment, run these checks from the repository root. The tests use temporary homes and harmless local handlers.

```sh
python -m unittest discover -s tests -v
hermes plugins validate . --json
hermes plugins doctor . --ci
```
