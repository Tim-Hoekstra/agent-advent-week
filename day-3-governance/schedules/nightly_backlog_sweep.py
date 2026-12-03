"""Nightly returns-backlog sweep, posted to a Slack channel.

The file name (`nightly_backlog_sweep`) is the schedule name. Declarations are
read at compile time without running this file, so every value must be a
literal. Don't deploy schedule changes with `mda deploy --no-wait`: it skips
schedule sync.
"""

from managed_deepagents import define_schedule

schedule = define_schedule(
    cron="0 22 * * *",
    timezone="America/Los_Angeles",
    prompt=(
        "Run the nightly returns-backlog sweep and post the summary. "
        "Do not issue any refunds."
    ),
    deliver_to={
        "channel": "slack",
        # TODO before deploying: the ID of the Slack channel to post in
        # (channel details > About > Channel ID). Invite the Tinsel bot there.
        "to": {"type": "provider_conversation", "conversation_id": "C_REPLACE_ME"},
    },
)
