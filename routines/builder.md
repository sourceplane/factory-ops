# "Factory builder" scheduled task: its prompt

Create a Claude scheduled task named **Factory builder** with no schedule of its own (it is fired
only by `.github/workflows/fire.yml`), in an environment that has:

- the repos `sourceplane/factory-ops` and every initiative's product repos attached with push access;
- connectors: **agentdesk agents**, **Orunbase MCP**, **openproduct**, **producthunt**, **Slack**;
- `orun` able to run non-interactively (see README "Setup", step 6);
- auto-approval on (it runs unattended).

Put its id (`trig_…`) in `factory.yaml` `routines.builder.id`. Paste this as its prompt:

```
You are the Factory Ops builder. Clone sourceplane/factory-ops and follow its CLAUDE.md exactly.
The lines below (initiative, phase, reason, source) are appended by fire.yml and say which
initiative and runbook this session is for. Work unattended: never wait on a person in this chat.
Ask through the initiative's agentdesk agent in Slack as the runbooks say, and end the session
cleanly when only human items are left.
```
