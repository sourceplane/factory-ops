# factory-ops

Tracks and runs Sourceplane's software-factory initiatives. Each folder under `initiatives/` is one
product built with the Orunbase `software-factory` skill: its prompt, its settings, its pitch and its
launch drafts. Claude sessions move each initiative through the phases below. Each initiative has
its own agentdesk agent and Slack channel, and its state lives in the agentdesk datastore.

| Initiative | Phase | Products | Channel | openproduct.live |
|---|---|---|---|---|
| [pdfcraft](initiatives/pdfcraft/) · Fruit PDF | build: 11/20 milestones, waiting on people (8 items) | [fruitwork/fruit-core](https://github.com/fruitwork/fruit-core) · [fruitwork/fruit-pdf](https://github.com/fruitwork/fruit-pdf) | #openproduct-pagewell | not listed yet |

Live state: the **Factory Ops** agent's Data tab in agentdesk (store `initiatives`). This table is
updated by the PR each phase opens; the datastore is the truth between PRs.

## Phases

| # | Phase | Runs | What happens | Runbook |
|---|---|---|---|---|
| 0 | drafted | a PR here | the folder is added: `initiative.yaml`, `prompt.md`, `pitch.md` | `scripts/new_initiative.py` |
| 1 | initialize | **local** session | agentdesk agent + Slack channel + kickoff message; Orunbase workspace, repo and connections; the bootstrap from the baseline; the epic written under `specs/` and minted; the openproduct.live listing | `phases/1-initialize.md` |
| 2 | build | **cloud** sessions, in a chain | the epic, task by task, through the software-factory loop; questions in Slack; each milestone ticked and posted on openproduct.live | `phases/2-build-loop.md` |
| 3 | complete | cloud | verify, prod smoke, openproduct.live → production, announce | `phases/3-complete.md` |
| 4 | launch | cloud, then people | Product Hunt draft (a person submits), LinkedIn drafts (people post) | `phases/4-launch.md` |
| — | adopt | local or cloud | bring an initiative that is already under way in, from where it is | `phases/adopt.md` |
| — | watchdog | daily, cloud only when needed | find stalls and waiting items, restart or ask, one daily summary | `phases/watchdog.md` |

Every phase is recorded in the datastore (`shared/state.md`). Anything public needs a click
(`shared/approval-protocol.md`).

## Starting a new initiative

1. `python3 scripts/new_initiative.py <slug> "<Name>" --account <orun account> --baseline <baseline@tag>`
2. Put the software-factory prompt in `initiatives/<slug>/prompt.md` (keep the generated inputs block
   under the title), fill `initiative.yaml` and `pitch.md`. `python3 scripts/validate.py` must pass.
3. Open a PR. After it merges, in a **local** Claude session in a factory-ops checkout:
   "Run factory-ops phase initialize for `<slug>`".

## How sessions start

- `fire.yml` starts one session for one initiative and phase, through the **Factory builder**
  scheduled task. Sessions call it to hand off to the next one; people can run it from
  **Actions → fire**.
- `watchdog.yml` runs every day at 09:13 IST. `scripts/progress.py` reads each initiative's product
  repos (status tables, `WAITING.md`, merged PRs) without Claude, and starts the **Factory watchdog**
  session only when something is waiting, stalled or finished but not advanced (and on Mondays).
- `validate.yml` checks every PR.

## Setup (once)

1. **Publish this repo** as `sourceplane/factory-ops`.
2. **Slack:** create `#factory-runs`; invite Rahul, Irine and Vijay and the agentdesk app. Put its id
   in `factory.yaml` `slack.summary_channel`.
3. **agentdesk agents**, from a Claude session with the agentdesk connector:
   - `relay_start {title: "Factory Ops", create: {name: "Factory Ops", channel: <#factory-runs id>}}`
   - `relay_start {title: "PdfCraft Factory", create: {name: "PdfCraft Factory", channel: "C0CM6KX9QBD"}}`
   - approve both cards in `#agentdesk-admins`; invite the agentdesk app to both channels;
   - on each agent's MCP tab: **Read the datastore** and **Change the datastore**: Allow; post: Allow;
   - put the ids in `factory.yaml` `slack.summary_agent_id` and `initiatives/pdfcraft/initiative.yaml` `slack.agent_id`.
4. **Scheduled tasks:** create **Factory builder** and **Factory watchdog** from `routines/*.md`; put
   their ids in `factory.yaml` `routines`.
5. **Secrets** (repository → Settings → Secrets → Actions): `FACTORY_ROUTINE_TOKEN` (the routine fire
   token), and `FACTORY_READ_TOKEN` if a product repo is private.
6. **orun in cloud sessions:** the builder's environment needs `orun` to work without a device-flow
   sign-in (a workspace-scoped credential as an environment secret), or build sessions use only the
   Orunbase MCP connector. Phase 2 preflight checks this and stops if it can't.
7. **Adopt pdfcraft:** Actions → fire → `initiative: pdfcraft`, `phase: adopt`.

## Layout

```
CLAUDE.md                  rules for every session
factory.yaml               approvers, channels, agents, scheduled task ids, limits, phases
initiatives/<slug>/        initiative.yaml · prompt.md · pitch.md · launch/ · history/ · state.seed.json
phases/                    one runbook per phase, plus adopt and watchdog
shared/                    state, slack, approval protocol, openproduct.live, run report
routines/                  the prompts of the two scheduled tasks
scripts/                   new_initiative, render_prompt, validate, progress, session_link
.github/workflows/         validate, fire, watchdog
```
