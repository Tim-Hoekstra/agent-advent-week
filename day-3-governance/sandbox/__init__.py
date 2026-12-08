"""The agent's managed sandbox, an isolated box MDA provisions per thread.

Tinsel's work is all tool calls, so it has no need to run code here. The
declaration stays minimal: MDA's defaults for image, TTL, and timeout.
"""

from managed_deepagents import define_sandbox

sandbox = define_sandbox()
