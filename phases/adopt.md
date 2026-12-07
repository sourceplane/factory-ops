# Adopt: bring an initiative that is already under way into factory-ops

For a product that started before factory-ops existed (pdfcraft is the first). Adoption writes
the state from what the product repos say today; it never re-runs work that has landed.

**Starts when:** the initiative's folder is merged with an `initiative.yaml` describing the live
repos and workspaces, and a `state.seed.json` written from them.

1. **Preflight** (shared/state.md §5). Factory Ops must be able to write.
2. **Refresh the seed.** For each product, read `status_file` and `waiting_file` at the current
   `main`, and `task_get <epic>` if the Orunbase connector answers. Update the seed's `products`,
   `waiting` and `next` in memory where they changed. (`scripts/progress.py --initiative <slug>`
   prints the same snapshot.)
3. **Write the state:** `store_put {store: initiatives, key: <slug>, value: <refreshed seed>,
   if_version: 0}`. A conflict means it was already adopted: stop.
4. **Adoption items** (factory-level, added to `waiting` if not done):
   - **A1** the initiative's agent exists, is in the channel, and has store and post set to Allow.
   - **A2** the product repos are reachable by the builder's cloud environment, and `orun` works
     there non-interactively (phase 2 preflight).
   - **A3** (openproduct initiatives without `openproduct.slug`) the listing: a **local** session
     with the person present (shared/openproduct.md §1).
5. **Ask** for each open human item, once (shared/slack.md §3), in the initiative's channel:
   the product repos' open WAITING rows and A1–A3.
6. **Announce** in the channel:
   ```
   🏭 *<name>* is now tracked by factory-ops · phase <phase>
   <milestones done>/<total> milestones · <n> items waiting on people
   <state on the Data tab> · <initiative folder link>
   ```
7. **Resume:** if unblocked work remains, fire `phase=build` with `reason=adopt`. Otherwise leave it
   for the watchdog.
