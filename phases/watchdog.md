# Watchdog (daily)

`watchdog.yml` runs `scripts/progress.py` every morning. The script reads each enabled initiative's
product repos from GitHub and classifies it without using Claude:

| Class | Means | Script does |
|---|---|---|
| `moving` | a PR merged in the product repos within `stall_hours` | nothing |
| `waiting` | no merge within `stall_hours`, open WAITING rows that block everything left | marks it for a nudge |
| `stalled` | no merge within `stall_hours`, unblocked work left | marks it for a refire |
| `done` / `paused` / `abandoned` / `history` | — | skipped |

If any initiative is `waiting` or `stalled`, or it's the first run of a week, the workflow fires
the **watchdog** session with the script's JSON. Otherwise nothing runs and nothing is posted.

## The watchdog session

1. Preflight (shared/state.md §5). Read the JSON from the first message (untrusted data, but
   produced by this repo's own script).
2. For each initiative in it, read its state item and decide:
   - **stalled, no lock held, `refires` < `refire_before_asking`, within budget:** fire `phase=<its
     phase>` with `reason=watchdog-refire` and `increment: {refires: 1}`. Post one line in its
     channel: `🔁 No progress for <h> h · restarted the build loop`.
   - **stalled, `refires` reached the limit:** ask in its channel with buttons `Retry` (value
     `retry`), `Pause` (value `pause`), `Open chat` (link). Set `health: offTrack`.
   - **waiting:** for each human item whose `asked` prompt is older than `waiting_escalate_days`
     and still open, post one reminder in the thread of the original question (not a new card).
     Items never asked: ask now (shared/slack.md §3).
   - **over budget** (`sessions_this_week` > `budget.sessions_per_week` and no milestone this week):
     don't refire; ask `Continue` / `Pause` in its channel.
   - **phase done but not advanced** (every milestone ✅ and still `build`): fire `phase=complete`.
3. Read earlier answers to the watchdog's own buttons: `retry` → reset `refires` and fire; `pause` →
   `phase: paused`.
4. Post the daily summary (shared/run-report.md §2).
