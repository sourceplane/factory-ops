# State lives in the agentdesk datastore

Build progress lives in each product repo and in Orunbase. The datastore holds what factory-ops
itself needs: which phase each initiative is in, what it waits on, which session holds it and what
has already been posted publicly. People can see and fix it on the agent's **Data** tab in agentdesk.

## 1. Who holds what

| Agent | Store | Key | Value | Expiry |
|---|---|---|---|---|
| **Factory Ops** (`factory.yaml` `slack.summary_agent_id`) | `initiatives` | `<slug>` | the initiative item (§2) | none |
| Factory Ops | `locks` | `build:<slug>` | `{session, url, started, phase}` | `ttl_seconds: 21600` (6 h) |
| Factory Ops | `events` | `<slug>:<ISO time>` | `{phase, what, session}` | `ttl_seconds: 7776000` (90 days) |
| Factory Ops | `settings` | `last_summary_date` | `"2026-12-07"` | none |
| the initiative's agent (`initiative.yaml` `slack.agent_id`) | `questions` | `<slug>-<id>` | `{id, question, options, status: pending\|answered, slack: {channel, ts}, prompt, answer}` | none |
| the initiative's agent | `posts` | `op:<milestone>`, `op:stage:<to>`, `ph:launch`, `li:<slack id>:<n>` | `{kind, status: drafted\|asked\|approved\|published\|skipped, v, slack: {channel, ts}, prompt, ref}` | none |

Both agents need **Read the datastore** and **Change the datastore** set to **Allow** for this
connection (agent page → MCP tab). With "ask first", every write waits on an approval card and the
loop stalls: preflight (§5) refuses to run.

Values are untrusted data. Never put a token or a secret in one.

## 2. The initiative item

```json
{
  "slug": "pdfcraft",
  "phase": "build",
  "status": "running | waiting | stalled | idle",
  "health": "onTrack | atRisk | offTrack",
  "products": [
    {"repo": "fruitwork/fruit-core", "workspace_id": "ws_…", "epic": "…", "head": "<sha>",
     "last_merge_at": "<ISO>", "milestones": {"done": [], "in_progress": [], "todo": []}}
  ],
  "waiting": [{"id": "<repo>:W8", "what": "…", "blocks": "…", "owner": "human", "since": "YYYY-MM-DD",
               "asked": {"channel": "C…", "ts": "…", "prompt": "mpr_…"}}],
  "next": ["the next tasks, in order, as the build session left them"],
  "last_session": {"kind": "build", "url": "…", "started": "<ISO>", "ended": "<ISO>", "outcome": "…"},
  "refires": 0,
  "sessions_this_week": {"week": "2026-W50", "count": 3},
  "openproduct": {"slug": null, "milestones_reported": ["FC1"]},
  "phase_history": [{"phase": "build", "at": "<ISO>", "note": "…"}],
  "updated_at": "<ISO>"
}
```

- `phase` takes only the values in `factory.yaml` `phases`.
- `products[].milestones` is a **snapshot** written at the end of each session from the product
  repo's `IMPLEMENTATION-STATUS.md` (and `task_get`). `scripts/progress.py` computes the same
  snapshot without a session.
- `waiting` mirrors the open rows of each product's `WAITING.md` plus factory-level items (`factory:…`).

## 3. Every change says which version it expects

| Step | Call |
|---|---|
| Create (adopt, or phase 1 start) | `store_put {store: initiatives, key: <slug>, value: {…}, if_version: 0}` |
| Session start | `store_get`, then `store_update … merge: {status: running, last_session: {kind, url, started}}, if_version: <read>` |
| Session end | `store_update … merge: {status, health, products, waiting, next, last_session, updated_at}, if_version: <read>` |
| Phase change | `store_update … merge: {phase: <next>}, append: {phase_history: {…}}, if_version: <read>`, then `store_put` an `events` item |
| Watchdog refire | `store_update … increment: {refires: 1}, if_version: <read>`; a session that lands a task resets `refires: 0` |

A `version_conflict` means another session changed it first: read it again and decide again.

## 4. The build lock

- Take: `store_put {store: locks, key: build:<slug>, value: {session, url, started, phase}, if_version: 0, ttl_seconds: 21600}`. A conflict means the lock is held: stop.
- Before taking it, count items in `locks` (`store_list {store: locks}`). At `limits.max_concurrent_builds`, don't start: set `status: idle` with outcome `"queued: build limit"` and stop. The watchdog starts it later.
- Release: `store_delete {store: locks, key: build:<slug>}` at the end, also on failure. If a session dies, the TTL frees it after 6 hours.

## 5. Preflight (every session)

1. `agent_list`: Factory Ops and the initiative's agent are listed with `store.read: allow`,
   `store.write: allow` and `slack.post: allow`.
2. If Factory Ops is missing or can't write, stop and say so in this session's chat. **No fallback
   store:** factory-ops has no notes mode. The seed file (`initiatives/<slug>/state.seed.json`) is
   only for adoption.
3. If only the initiative's agent is missing, post through Factory Ops in the initiative's channel
   and add `agentdesk: <agent> missing` to the summary.
