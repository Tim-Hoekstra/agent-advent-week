"""Show-only example: limiting which hosts a sandbox can reach.

NOT active in this project, on purpose. In managed-deepagents 0.10.2, when a
sandbox is present the runtime drops every FilesystemPermission rule (they would
disable shell access), so the /policies and /memories rules in
stages/07-guardrails/agent.py only work when there is no sandbox. This agent doesn't need
a shell, so it has none.

To show network control on screen, put this in sandbox/__init__.py of an agent
that does need a sandbox:
"""

from managed_deepagents import define_sandbox

sandbox = define_sandbox(
    idle_ttl_seconds=600,
    default_timeout=600,
    proxy_config={
        "access_control": {
            # The sandbox can reach these hosts and nothing else.
            "allow_list": ["api.tinselandtwig.example", "pypi.org", "files.pythonhosted.org"],
        },
    },
)
