# Phase 2: the build loop (cloud sessions)

The epic is built by a chain of sessions, not one long session. Each one takes the lock, lands as
many tasks as it can in `limits.build_session_hours`, records the state, and starts the next one.

**Starts when:** `fire.yml` fires the builder with `initiative: <slug>`, `phase: build`.

## Steps

1. **Phase check and lock** (CLAUDE.md §2; shared/state.md §4). Over the build limit → queue and stop.
2. **Preflight.**
   - shared/state.md §5.
   - `orun auth status` works **non-interactively** in this environment, and the Orunbase MCP
     connector answers `whoami`. If neither works, this environment can't build: add the factory
     item `factory:orun-cloud-auth` to `waiting`, ask once in `#factory-runs`, release the lock and
     stop. (A device-flow sign-in can't happen in a cloud session.)
   - Each product repo is reachable with push access. If not, add `factory:repo-access:<repo>`.
3. **Open the session thread** (`relay_start`, shared/slack.md §2).
4. **Resume.** Read `prompt.md` sections the product's milestones need, then follow its
   "State and memory → Resuming" section: each product's ledger, notes, `task_get` for its epic,
   `IMPLEMENTATION-STATUS.md`, `WAITING.md` and `gh pr list --state all`. The state's `next` list
   is a hint, never the truth.
5. **Answers first.** For each `waiting` item with an `asked.prompt`, read `prompt_status`
   (shared/slack.md §3). For each struck-through `WAITING.md` row, drop the item. Unblocked work
   moves to the front.
6. **Loop** until `build_session_hours` have passed, or nothing unblocked is left:
   - Take the next task in the prompt's order (for pdfcraft: `prompt.md` §8 "Order").
   - Run it exactly as the product's skill and prompt say: task → branch → PR → green → verify →
     land → confirm. One task at a time.
   - Post `✅ <task> · <PR>` in the thread.
   - When a milestone becomes ✅: post the milestone message; for openproduct initiatives, do
     shared/openproduct.md §2.
   - A new human item: write it to the product's `WAITING.md` through the task's PR (the prompt's
     blocker protocol), add it to the state's `waiting`, ask once (shared/slack.md §3), and move on.
   - After each landed task: `store_update … merge: {products, waiting, next, refires: 0, updated_at}`.
7. **End the session.**
   - Update the state (shared/state.md §3 "Session end"): `status` is `waiting` if only human items
     remain, `idle` otherwise.
   - `relay_end`; release the lock.
   - **Epic complete** (every milestone ✅ in every product): `store_update … merge: {phase:
     complete}` and fire `phase=complete`.
   - **Unblocked work remains:** fire the next build session: `gh workflow run fire.yml -R
     sourceplane/factory-ops -f initiative=<slug> -f phase=build -f reason=handoff`, and increment
     `sessions_this_week`.
   - **Only human items remain:** don't fire. The watchdog checks daily and restarts the loop when
     an item is answered.

## Never

- Never work on two tasks at once, or in two products' repos in the same PR.
- Never start a session for an initiative whose lock is held.
- Never fire a new session from inside a failing loop: three failures on the same task → record it
  (the prompt's blocker protocol), skip to the next task, and mention it in `relay_end`.
