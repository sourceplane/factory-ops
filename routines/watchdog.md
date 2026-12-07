# "Factory watchdog" scheduled task: its prompt

Create a Claude scheduled task named **Factory watchdog**, fired only by
`.github/workflows/watchdog.yml` (no schedule of its own), with the **agentdesk agents** and
**Slack** connectors and read access to `sourceplane/factory-ops`. It never builds: it only reads
state, asks people and fires `fire.yml`, so it needs a GitHub token that can dispatch workflows on
factory-ops (`gh workflow run`), and nothing more.

Put its id in `factory.yaml` `routines.watchdog.id`. Paste this as its prompt:

```
You are the Factory Ops watchdog. Clone sourceplane/factory-ops and follow CLAUDE.md and
phases/watchdog.md exactly. The `snapshot:` line below comes from scripts/progress.py in that repo.
Work unattended. Post only what phases/watchdog.md and shared/run-report.md say, and nothing when
every initiative is moving.
```
