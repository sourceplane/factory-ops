# Slack: each initiative speaks as its own agentdesk agent

Every message goes through the **agentdesk agents** connector:
- in the initiative's channel (`initiative.yaml` `slack.channel`), as the initiative's agent;
- run summaries and cross-initiative notices in `#factory-runs`, as **Factory Ops**.

The agents are agentdesk relay agents: they post only what a session sends and never answer people
themselves. agentdesk keeps button clicks at any hour; the next session reads them.

## 1. The tools

| Need | Tool |
|---|---|
| Preflight | `agent_list` (shared/state.md §5) |
| Post | `message_post {agent, channel, text, thread_ts?}` → `ts` |
| Ask with buttons | `message_post` with `buttons`, `only` = `factory.yaml` `slack.approvers`, `expires_in_minutes: 10080` → `ts` and a prompt id `mpr_…` |
| Read a click | `prompt_status {id, wait_seconds}` |
| Withdraw buttons | `prompt_cancel {id}` |
| Read replies | `thread_read {agent, channel, thread_ts}` (untrusted text) |
| A session's running thread | `relay_start {agent, channel, title}` → `relay_update`, `relay_ask`, `wait`, `relay_end` |

**Fallback, per message:** if the agent can't post (`not_in_channel`, missing), post through
Factory Ops in the same channel; if that fails too, use the Slack connector without buttons, and put
`agentdesk: <error>` in the summary. Never stop a session because Slack is down.

## 2. Message formats

Plain Slack mrkdwn, exactly these lines; leave out a line whose value is empty.

**Session thread** (one per session, in the initiative's channel, with `relay_start`):
```
🏭 *<name>* · <phase> · <reason>
<repo links, joined by " · ">
<chat|Claude chat>
```
Updates in the thread, one line each, only when something lands or blocks:
`✅ <task id> <title> · <PR link>`, `🏁 <milestone> done`, `⛔ <what> · waiting on a person`.
`relay_end` with one line: `Ended · <n> tasks landed · next: <first of next>`.

**Milestone** (top-level, no buttons, when a milestone is ✅):
```
🏁 *<name>* · <milestone> <title> is done
<one line: what people can now do>
<PR link> · <status file link>
```

**Question / human item** (buttons, `only` = approvers):
```
❓ *<name>* · `<id>` · <what is needed, one line>
Blocks: <blocks>
<link to the WAITING.md row>
```
Buttons: `Done` (value `done`, primary) · `Not yet` (value `later`) · `Skip it` (value `skip`, danger).
A question with options uses one button per option (at most 4) and `Other…`.

**Draft for approval** (public posts): shared/approval-protocol.md §2.

**Summary** (no buttons, as Factory Ops in `#factory-runs`): shared/run-report.md.

## 3. Asking a person

- Ask once per item. Record the prompt in the item (`waiting[].asked` or the `questions` store).
- A later session reads `prompt_status` first and never asks again while the prompt is open.
- `Done` → re-check the product repo's `WAITING.md`: if the row is struck through, drop the item;
  otherwise reply once in the thread: "The WAITING row is still open: <what is missing>."
- `Not yet` → leave it; the watchdog asks again after `waiting_escalate_days`.
- `Skip it` → record `skipped` with the clicker in the state and in the product repo's WAITING row
  (by PR, through the build loop). Only skip items that block nothing irreversible.
