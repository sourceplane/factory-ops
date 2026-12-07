# Phase 1: initialize (local session)

Runs on a person's computer, with the person present for three moments: the `orun` sign-in, the
agentdesk agent approval and the openproduct.live listing grant. Everything else is unattended.

**Starts when:** the initiative's folder is merged with `phase: drafted` and someone runs it:
"Run factory-ops phase initialize for <slug>" in a local Claude session opened in a factory-ops
checkout.

## Steps

1. **Preflight.**
   - `orun auth status` must show the account in `orun.account`. If not, sign in with `orun-cli`
     §Sign in (device flow); never handle a credential.
   - `scripts/validate.py` passes for this initiative.
   - Factory Ops is in `agent_list` with store and post set to allow (shared/state.md §5).
2. **Create the state.** `store_put {store: initiatives, key: <slug>, value: {slug, phase:
   initialize, status: running, …}, if_version: 0}`. A conflict means phase 1 already started:
   read the item and continue from its `phase_history`.
3. **Slack.**
   - Create the channel `#factory-<slug>` (or use `slack.channel` if set), invite the approvers.
   - Create the initiative's agent: `relay_start {title: "<name> · initialize", create: {name:
     slack.agent, channel: <channel id>}}`. Ask the person to approve the card in
     `#agentdesk-admins` and to invite the agentdesk app to the channel. Continue with steps 4–5
     while it waits.
   - Once approved: set the agent's MCP capabilities (**Read/Change the datastore: Allow**, post:
     Allow) in the console (the person does this), then post the **kickoff message** in the channel:
     ```
     🏭 *<name>* · starting
     <tagline from pitch.md>
     Plan: <n> milestones · <repos> · baseline <baseline or none>
     <prompt.md link in factory-ops>
     ```
4. **Run the software-factory flow up to the spec.** Open `prompt.md` and follow it, with the
   `software-factory` skill, through:
   - workspace creation under `orun.account` and attaching `orun.connections` (never new ones);
   - the repo(s) under the GitHub owner in `products[].repo`;
   - the bootstrap from `orun.baseline` (skip if null);
   - the epic authored, minted in Orunbase, and landed as the spec PR (`<CLUSTER>-1`), plus the
     listing-ready PR (`<CLUSTER>-2`).
   Record each id in the state as soon as it exists (`products[].workspace_id`, `head`).
5. **openproduct.live** (only with `openproduct.list: true`): shared/openproduct.md §1, with the
   person present for the grant.
6. **Record in factory-ops.** Open a PR `<slug>: initialized` that fills `initiative.yaml`
   (`workspace_id`s, `slack.agent_id`, `slack.channel`, `openproduct.slug`) and sets `phase:
   build`. Run `scripts/render_prompt.py <slug>` so `prompt.md`'s inputs block matches.
7. **Hand off.**
   - `store_update … merge: {phase: build, status: idle, products, waiting, next}, append:
     {phase_history}, if_version: <read>`; write an `events` item.
   - Post in the channel: `✅ Initialized · workspace <ws> · repo <link> · spec <PR> · next: build loop`.
   - Start the cloud loop: `gh workflow run fire.yml -R sourceplane/factory-ops -f initiative=<slug>
     -f phase=build -f reason=handoff`.

## Done when

The state is `phase: build`, the spec PR(s) are landed, the agent and channel work, the listing
exists (if applicable), the factory-ops PR is merged and the first build session has started.
