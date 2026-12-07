# Phase 4: launch (cloud session, then people)

**Starts when:** phase 3 fires it. It can run again any number of times (the watchdog refires it
while cards are open); each run picks up where the `posts` store says.

1. Phase check; preflight. Read open cards in the agent's `posts` store and act on answers
   (shared/approval-protocol.md §3).
2. **Product Hunt** (`launch.producthunt: true`):
   - Fill `launch/producthunt.md` (by PR) from `pitch.md`, the README and what shipped: tagline
     (≤ 60), description (≤ 260), first comment, gallery list, topics.
   - Use the **producthunt** connector: `get_launch_context`, `suggest_launch_days`, then
     `start_launch` and `update_launch` to build the **draft**, and `prepare_launch_asset` for the
     gallery.
   - Post one card: the draft's summary, the suggested days, and the editor link
     (`open_launch_editor`). **A person submits or schedules in the Product Hunt editor.** A session
     never calls `submit_launch` or schedules.
   - When the person says the date (button or reply), record `launch_day` in the file and the state.
3. **LinkedIn** (`launch.linkedin`): for each person, draft posts in `launch/linkedin.md` following
   its plan (launch day: the build story; launch day + 3: what people did with it). Post each as an
   approval card in the channel, addressed to that person. On approval, reply with the final text to
   copy. Agents never post on LinkedIn.
4. **openproduct.live:** after the Product Hunt launch day, draft a post linking the launch.
5. **Done:** when the Product Hunt launch is live (the person confirms or `get_launch` shows it) and
   every LinkedIn card is approved or skipped, set `phase: done` and post `🚀 *<name>* launched ·
   <PH link>` in the channel and in `#factory-runs`.
