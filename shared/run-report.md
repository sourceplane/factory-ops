# Run report

## 1. At the end of every session

- Update the initiative item (shared/state.md §3, "Session end").
- `relay_end` the session thread with its one line (shared/slack.md §2).
- Post a milestone message for each milestone that became ✅.

## 2. The daily summary (the watchdog only)

One message a day in `#factory-runs`, as Factory Ops. Post it only if something needs a person or
an initiative changed phase; otherwise post nothing. Check `settings/last_summary_date` first
(compare-and-set, as program-ops does with its digest) so only one run posts it.

```
<🟢 | 🟡 | 🔴> Factory · <date> · <n> building, <n> waiting on people · <chat|Claude chat>
*<name>* · <phase> · <milestones done>/<total> · <moving | stalled <h> h | waiting> · <channel link>
→ <attention item> · <attention item>
```

- One `*<name>*` line per initiative that isn't `done`, `paused` or `abandoned`.
- `attention`: at most 3 items, oldest first: human items older than `waiting_escalate_days`,
  initiatives stalled after `refire_before_asking` refires, budgets exceeded.
- 🟢 all moving · 🟡 something waits on a person · 🔴 a stall the watchdog couldn't restart.
