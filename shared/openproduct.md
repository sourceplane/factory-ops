# openproduct.live

Only for initiatives with `openproduct.list: true` (an `openproduct-…` Orunbase account).
Use the **openproduct** connector.

## 1. The listing (phase 1, or adoption item A3)

`create_listing` needs the workspace's **listing grant**, which Orunbase hands out when the person
links the workspace to openproduct.live, and which is valid for ten minutes. So it runs only in a
**local session with the person present**:

1. `list_workspaces`: find the product's workspace. If it isn't linked, give the person the address
   `list_workspaces` returns and wait for them to link it and paste the grant into the chat.
2. `create_listing {workspace, grant, slug, tagline, pitch, repoUrl, liveUrl, stack}` from `pitch.md`
   (a draft, private).
3. `create_milestone` for each milestone in the epic's table, with `code` = the milestone id.
4. Post the publish card (shared/approval-protocol.md §2). On approval: `publish_listing`.
5. Record the slug in `initiative.yaml` (by PR) and `openproduct.slug` in the state.

## 2. Milestones (phase 2)

When a milestone is ✅ in the product repo's `IMPLEMENTATION-STATUS.md`:

1. If its code isn't in `openproduct.milestones_reported`: `list_milestones`, find it by `code`,
   `ship_milestone {shipped: true}`, then append the code to `milestones_reported`.
2. Draft a post for milestones that change what people can do (the epic says which; when unsure,
   draft one): kind `feature` (or `version` at a release), blocks from `describe_post_kinds`.
   Post the card; publish only on approval.

## 3. Stages

| When | `change_stage` to | Fields |
|---|---|---|
| The first build session after the listing exists | `building` | `repository`, `firstMilestone` |
| Stage serves the product end to end | `stage` | `stageUrl`, `tryWhat` (≤ 280 chars) |
| Phase 3 (epic complete, prod smoke green) | `production` | `productionUrl`, `version`, `liveSince`, `access` |

Each move with `post: true` goes through the approval card first.
