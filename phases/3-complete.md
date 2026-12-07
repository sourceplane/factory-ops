# Phase 3: complete (cloud session)

**Starts when:** the last build session sets `phase: complete` and fires it.

1. Phase check (CLAUDE.md §2). Preflight (shared/state.md §5).
2. **Verify, don't trust:** every product's `IMPLEMENTATION-STATUS.md` shows every milestone ✅,
   README status `✅ Shipped`, and `task_get <epic>` shows every task done. If not, set
   `phase: build` back, record why, fire `phase=build`, stop.
3. **Prod check:** run each product's prod smoke (the epic names it). Red → back to `build` as above.
4. **openproduct.live** (openproduct initiatives): tick any milestone not yet reported; draft the
   stage move to `production` with `post: true` (`productionUrl`, `version`, `liveSince`, `access:
   everyone`) and a `version` post; both as approval cards (shared/approval-protocol.md).
5. **Slack:** in the initiative's channel:
   ```
   🎉 *<name>* is complete
   <one line: what it is and where it runs>
   <prod link> · <repo links> · <epic links>
   ```
   and one line in `#factory-runs`.
6. `store_update … merge: {phase: launch, status: idle}` (the approval cards may still be open; the
   launch session reads them). Fire `phase=launch`.
