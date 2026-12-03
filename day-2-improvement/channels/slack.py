"""Slack: DM Tinsel or @mention it in a channel. Set up by `mda deploy`.

No Slack app to create and no tokens in .env. On first deploy the CLI prints an
authorization link, and after that the bot DMs you.
"""

from managed_deepagents import channels

channel = channels.slack(
    name="Tinsel",
    description="Handles gift returns, refunds, and exchanges at Tinsel & Twig Toys.",
    background_color="#1C3C3C",
)
